"""MCP server: expose memeplotlib over the Model Context Protocol.

Run with the ``memeplotlib-mcp`` console script. The server speaks
JSON-RPC over stdio, so it's compatible with Claude Desktop, Claude
Code, and any other MCP client that supports the stdio transport.

Tools exposed:

- ``meme``: render a meme to a file and return it as MCP image content,
  plus a text block and structured content with the saved path and alt
  text.
- ``search_templates``: return memegen template metadata matching a
  query string.
- ``list_templates``: return the full memegen template catalog.

This module is gated behind the optional ``[mcp]`` extra::

    pip install "memeplotlib[mcp]"
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import matplotlib

# Force the Agg backend before any matplotlib import touches a GUI loop.
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

try:
    from mcp.server.mcpserver import Image, MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import CallToolResult, TextContent, ToolAnnotations
except ImportError as exc:  # pragma: no cover - exercised only without [mcp] extra
    raise ImportError(
        "memeplotlib-mcp requires the [mcp] extra (mcp>=2,<3). "
        f"Install with: pip install 'memeplotlib[mcp]'. Original error: {exc}"
    ) from exc

from memeplotlib import __version__, get_alt_text
from memeplotlib import meme as _meme
from memeplotlib._save import output_path
from memeplotlib._template import EXPECTED_ERRORS, TemplateRegistry

server = MCPServer(
    name="memeplotlib",
    version=__version__,
    instructions=(
        "memeplotlib MCP server. Render image-macro memes via matplotlib + "
        "memegen.link. The meme tool returns the image itself as image "
        "content, plus the saved file path and alt text."
    ),
)


# Sync tools run in worker threads, but pyplot isn't thread-safe and each call
# closes the figures opened since it started, so renders take turns.
_render_lock = threading.Lock()

# Formats MCP clients can show inline; anything else gets a PNG preview.
_WEB_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

_READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=True)


@contextlib.contextmanager
def _explain_errors() -> Iterator[None]:
    """Turn expected failures into ``ToolError``.

    It is the only exception whose message the SDK passes on to the model;
    for any other, the model sees just "Error executing tool ...".
    """
    try:
        yield
    except EXPECTED_ERRORS as exc:
        raise ToolError(str(exc)) from exc


@server.tool(
    name="meme",
    # Writes a file, and with overwrite=True can replace an existing one.
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=False, open_world_hint=True
    ),
    description=(
        "Render a meme image. Returns the image, plus the saved file path "
        "and alt_text describing the image (use it as the image's alt text "
        "when posting it). The template can be a memegen ID "
        "(e.g. 'drake', 'doge', 'gru'), a local file path, or an "
        "HTTP(S) URL. Use 'top'/'bottom' for two-slot templates, or "
        "'lines' for templates with three or more caption slots. An existing "
        "file at 'out_path' is left alone unless 'overwrite' is true."
    ),
)
@_explain_errors()
def render_meme_tool(
    template: str,
    top: str | None = None,
    bottom: str | None = None,
    lines: list[str] | None = None,
    out_path: str | None = None,
    backend: str | None = None,
    extension: str | None = None,
    width: int | None = None,
    height: int | None = None,
    layout: str | None = None,
    background: str | None = None,
    template_style: str | None = None,
    font: str | None = None,
    color: str | None = None,
    outline_color: str | None = None,
    outline_width: float | None = None,
    fontsize: float | None = None,
    style: str | None = None,
    dpi: int | None = None,
    alt_text: str | None = None,
    overwrite: bool = False,
) -> CallToolResult:
    """Render a meme and return it as image content.

    Parameters
    ----------
    template : str
        Memegen template ID, file path, or URL.
    top : str, optional
        Top caption text.
    bottom : str, optional
        Bottom caption text.
    lines : list of str, optional
        Caption text for every slot, in order. Use instead of
        ``top``/``bottom`` for templates with three or more slots, or for
        more than two captions on your own image.
    out_path : str, optional
        Where to save the image; the suffix picks the format (PNG if there
        is none). If None, a PNG tempfile is used.
    backend : str, optional
        Override the renderer (``"auto"``, ``"memegen"``, ``"pillow"``,
        ``"matplotlib"``).
    extension : str, optional
        Output format requested from memegen (``"png"``, ``"jpg"``,
        ``"gif"``, ``"webp"``).
    width, height : int, optional
        Memegen output dimensions.
    layout : str, optional
        ``"top"`` puts the text in a white bar above the picture.
    background : str, optional
        Custom background image URL forwarded to memegen.
    template_style : str, optional
        Memegen template-specific style (e.g. ``"padding"`` for ``"drake"``).
    font, color : str, optional
        Caption styling.
    outline_color : str, optional
        Caption outline color; forces the Pillow backend under ``"auto"``.
    outline_width : float, optional
        Caption outline width; forces the Pillow backend under ``"auto"``.
    fontsize : float, optional
        Explicit font size; forces the Pillow backend under ``"auto"``.
    style : str, optional
        Text transform -- ``"upper"``, ``"lower"``, or ``"none"``.
    dpi : int, optional
        Resolution of the saved PNG.
    alt_text : str, optional
        Description for screen-reader users. Generated from the template
        and captions when omitted.
    overwrite : bool, optional
        Replace an existing file at ``out_path``. By default the call fails
        instead, so a model can't clobber a file by mistake.

    Returns
    -------
    mcp.types.CallToolResult
        ``content`` holds an image block (the rendered meme, as PNG if the
        saved format isn't a web image, e.g. PDF) and a text
        block with JSON ``{"path": ..., "alt_text": ...}``;
        ``structured_content`` holds the same dict.

    Raises
    ------
    ToolError
        If ``lines`` is combined with ``top`` or ``bottom``, if ``out_path``
        exists and *overwrite* is false, or if the meme can't be rendered or
        saved.
    """
    if lines is not None:
        if top is not None or bottom is not None:
            raise ValueError("Pass either 'lines' or 'top'/'bottom', not both.")
        captions = list(lines)
    else:
        captions = [] if top is None and bottom is None else [top or ""]
        if bottom is not None:
            captions.append(bottom)

    is_temporary = out_path is None
    if out_path is None:
        fd, temp_path = tempfile.mkstemp(prefix="memeplotlib-", suffix=".png")
        os.close(fd)
        saved = Path(temp_path)
    else:
        saved = output_path(out_path)

    options = {
        "backend": backend,
        "extension": extension,
        "width": width,
        "height": height,
        "layout": layout,
        "background": background,
        "template_style": template_style,
        "font": font,
        "color": color,
        "outline_color": outline_color,
        "outline_width": outline_width,
        "fontsize": fontsize,
        "style": style,
        "dpi": dpi,
        "alt_text": alt_text,
    }
    # Only forward what the client set so meme()'s sentinel defaults (which
    # drive backend selection) stay intact.
    kwargs: dict[str, Any] = {k: v for k, v in options.items() if v is not None}
    kwargs.update(savefig=saved, show=False)

    with _render_lock:
        # Checked under the lock, so two calls can't both claim a new path.
        if not (is_temporary or overwrite) and saved.exists():
            raise FileExistsError(
                f"{saved} already exists. Choose another out_path, or pass "
                f"overwrite=true to replace it."
            )
        # The server is long-lived and pyplot keeps a reference to every
        # figure it creates, so release whatever this call opened -- even on
        # error.
        open_before = set(plt.get_fignums())
        try:
            fig, _ = _meme(template, *captions, **kwargs)
            alt_text_out = get_alt_text(fig) or ""
            if saved.suffix.lower() in _WEB_IMAGE_SUFFIXES:
                image = Image(path=saved)
            else:
                preview = io.BytesIO()
                fig.savefig(preview, format="png", bbox_inches="tight", pad_inches=0)
                image = Image(data=preview.getvalue(), format="png")
        except BaseException:
            if is_temporary:
                with contextlib.suppress(OSError):
                    saved.unlink()
            raise
        finally:
            for num in set(plt.get_fignums()) - open_before:
                plt.close(num)
    info = {"path": str(saved), "alt_text": alt_text_out}
    return CallToolResult(
        content=[
            image.to_image_content(),
            TextContent(type="text", text=json.dumps(info)),
        ],
        structured_content=info,
    )


@server.tool(
    name="search_templates",
    annotations=_READ_ONLY,
    description=(
        "Search the memegen template catalog by ID, name, or keyword. "
        "Returns a list of template metadata dicts with id, name, and "
        "preview_url fields."
    ),
)
@_explain_errors()
def search_templates_tool(query: str) -> list[dict[str, Any]]:
    """Return template metadata matching the query."""
    registry = TemplateRegistry()
    results = registry.search(query)
    return [
        {
            "id": item.get("id", ""),
            "name": item.get("name", ""),
            "preview_url": item.get("blank", ""),
        }
        for item in results
    ]


@server.tool(
    name="list_templates",
    annotations=_READ_ONLY,
    description=(
        "Return the full memegen template catalog. Useful for browsing "
        "available templates by ID and name."
    ),
)
@_explain_errors()
def list_templates_tool() -> list[dict[str, str]]:
    """Return every template's id and name."""
    registry = TemplateRegistry()
    return [
        {"id": item.get("id", ""), "name": item.get("name", "")} for item in registry.list_all()
    ]


def main() -> int:
    """Console-script entry point."""
    # stdout is the JSON-RPC channel on the stdio transport; anything else
    # written there corrupts the stream, so diagnostics go to stderr.
    print(f"memeplotlib-mcp {__version__} (stdio JSON-RPC)", file=sys.stderr, flush=True)
    server.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
