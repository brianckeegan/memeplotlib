"""Memes that the memegen service draws, and we download."""

from __future__ import annotations

import io
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import to_hex
from matplotlib.figure import Figure
from PIL import Image, ImageColor

from memeplotlib._cache import TemplateCache, decode_image
from memeplotlib._client import api_key, auth_headers, get_session
from memeplotlib._config import config
from memeplotlib._layout import ANIMATION_ATTR, figure_for_image
from memeplotlib._template import Template
from memeplotlib._text import apply_style
from memeplotlib._url import OverlaySpec, build_memegen_url, memegen_font_for

if TYPE_CHECKING:
    from collections.abc import Sequence


def _still_frame(image_bytes: bytes) -> bytes:
    """Return *image_bytes*, or a PNG of its last frame if it is animated.

    memegen times animated captions (e.g. buzz's lines start at 5% and 50%
    of the clip), so frame 0 often has no text at all. A matplotlib figure
    can only show one frame; the last one has every caption visible.
    """
    img = Image.open(io.BytesIO(image_bytes))
    n_frames = getattr(img, "n_frames", 1)
    if n_frames <= 1:
        return image_bytes
    img.seek(n_frames - 1)
    buf = io.BytesIO()
    img.convert("RGBA").save(buf, format="PNG")
    return buf.getvalue()


def fetch_animation(fig: Figure, suffix: str | None) -> bytes | None:
    """Return memegen's own file if *fig* holds just one animated meme.

    Parameters
    ----------
    fig : Figure
        The figure to save.
    suffix : str or None
        The file name's ending, such as ``".gif"``, or ``None`` for any format.

    Returns
    -------
    bytes or None
        ``None`` if the meme isn't animated or *suffix* names another format.
    """
    source = getattr(fig.axes[0], ANIMATION_ATTR, None) if len(fig.axes) == 1 else None
    if source is None:
        return None
    url, api_base = source
    if suffix is not None and PurePosixPath(urlsplit(url).path).suffix != suffix.lower():
        return None
    content = _download(url, api_base)
    with Image.open(io.BytesIO(content)) as img:
        return content if getattr(img, "n_frames", 1) > 1 else None


def _download(url: str, api_base: str | None) -> bytes:
    """Fetch an image that memegen rendered."""
    resp = get_session().get(
        url, timeout=config["image_timeout"], headers=auth_headers(url, api_base)
    )
    resp.raise_for_status()
    return resp.content


def _fetch_rendered_image(
    url: str, cache: TemplateCache | None, api_base: str | None = None
) -> np.ndarray:
    """Fetch a memegen-rendered image (PNG/JPG/GIF/WebP) as an RGBA array.

    Animated GIF/WebP responses are reduced to their last frame (see
    :func:`_still_frame`); the animation is not preserved in the figure.
    """
    if cache is not None and config["cache_enabled"]:
        cached = cache.get_image(url)
        if cached is not None:
            return cached

    image_bytes = _still_frame(_download(url, api_base))

    if cache is not None and config["cache_enabled"]:
        decoded = cache.set_image(url, image_bytes)
        if decoded is not None:
            return decoded

    return decode_image(image_bytes)


def _memegen_color(color: Any) -> str:
    """Convert matplotlib-only color specs ("tab:blue", "C0", tuples) to hex.

    memegen understands HTML names and hex. Anything unrecognized passes
    through, so memegen reports it.
    """

    def convert(spec: Any) -> str:
        try:
            ImageColor.getrgb(spec)
        except (ValueError, AttributeError):  # AttributeError: not a string
            try:
                return to_hex(spec)
            except ValueError:
                pass
        return str(spec)

    if isinstance(color, str):
        return ",".join(convert(part) for part in color.split(","))
    return convert(color)


def render_via_memegen(
    template: Template,
    lines: list[str],
    *,
    ax: Axes | None,
    figsize: tuple[float, float] | None,
    dpi: int,
    font: str,
    color: str | None,
    style: str,
    extension: str,
    width: int | None,
    height: int | None,
    layout: str | None,
    background: str | None,
    overlays: Sequence[OverlaySpec] | None,
    template_style: str | None,
    cache: TemplateCache | None,
) -> tuple[Figure, Axes]:
    """Render via the memegen API and ``imshow`` the result."""
    # Style transforms (upper/lower/none) are client-side; apply before
    # encoding so memegen receives the final visible string.
    transformed = [apply_style(line, style) if line else line for line in lines]

    # memegen's `color=` is one value per line, so a single color would only
    # paint line 1. memeplotlib's `color` means "all captions", as on the
    # Pillow/matplotlib backends; repeat it. Comma lists pass through as-is.
    if color:
        color = _memegen_color(color)
        if "," not in color:
            color = ",".join([color] * max(1, len(lines)))

    # "" means "template default": omit the parameter entirely.
    memegen_font = memegen_font_for(font) or None
    # memegen only honors `background=` on its "custom" template; on any
    # other ID it is silently ignored. A background replaces the template
    # image, so render it via "custom".
    template_id = "custom" if background else template.id
    api_base = template.api_base or config["api_base"]
    url = build_memegen_url(
        template_id,
        transformed,
        api_base=api_base,
        extension=extension,
        template_style=template_style,
        font=memegen_font,
        color=color,
        width=width,
        height=height,
        layout=layout,
        background=background,
        overlays=overlays,
        # An API key with image access lets memegen drop its watermark.
        watermark="none" if api_key() else None,
    )

    img = _fetch_rendered_image(url, cache, api_base)
    fig, ax_out = figure_for_image(img, ax, figsize, dpi)
    if extension in ("gif", "webp"):
        setattr(ax_out, ANIMATION_ATTR, (url, api_base))
    return fig, ax_out
