"""Choose how to draw a meme: :func:`render_meme`.

There is one module in ``_backends`` for each way:

- ``"memegen"`` — build a memegen rendering URL via
  :func:`memeplotlib._url.build_memegen_url`, fetch the rendered image, and
  display it. Server-side rendering only; honors ``style`` /
  ``font`` / ``color`` / ``width`` / ``height`` / ``layout`` /
  ``background`` / ``overlays`` / ``template_style``.
- ``"pillow"`` — fetch the blank, draw captions client-side with
  ``PIL.ImageDraw``. Honors per-line ``fontsize``, custom outlines, and
  custom ``TextPosition`` overrides.
- ``"matplotlib"`` — legacy path, draws captions with ``Axes.text`` plus
  ``patheffects.Stroke``. Kept for backwards compatibility.

The dispatcher's ``"auto"`` policy picks ``"matplotlib"`` when ``Axes.text``
keyword arguments are passed (it is the only backend that can apply them),
``"memegen"`` for memegen templates with no client-only knobs, and
``"pillow"`` otherwise.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import requests
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from memeplotlib._backends.matplotlib import render_via_matplotlib
from memeplotlib._backends.memegen import render_via_memegen
from memeplotlib._backends.pillow import render_caption_bar, render_via_pillow
from memeplotlib._cache import TemplateCache
from memeplotlib._config import (
    DEFAULT_COLOR,
    DEFAULT_EXTENSION,
    DEFAULT_FONT,
    DEFAULT_OUTLINE_COLOR,
    DEFAULT_OUTLINE_WIDTH,
    DEFAULT_STYLE,
    config,
)
from memeplotlib._layout import figure_for_image
from memeplotlib._template import Template
from memeplotlib._text import check_captions, check_sizes, clean_caption
from memeplotlib._url import (
    OverlaySpec,
    check_web_pictures,
    memegen_drops,
    memegen_font_for,
)
from memeplotlib._warn import warn_dropped_lines, warn_ignored_options, warn_user, wrong_target

if TYPE_CHECKING:
    from collections.abc import Sequence


def render_meme(
    template: Template,
    lines: list[str],
    ax: Axes | None = None,
    figsize: tuple[float, float] | None = None,
    dpi: int | None = None,
    font: str | None = None,
    color: str | None = None,
    outline_color: str | None = None,
    outline_width: float | None = None,
    fontsize: float | None = None,
    style: str | None = None,
    cache: TemplateCache | None = None,
    backend: str = "auto",
    extension: str | None = None,
    width: int | None = None,
    height: int | None = None,
    layout: str | None = None,
    background: str | None = None,
    overlays: Sequence[OverlaySpec] | None = None,
    template_style: str | None = None,
    force_pillow: bool = False,
    per_line_overrides: dict[int, dict[str, object]] | None = None,
    **text_kwargs: Any,
) -> tuple[Figure, Axes]:
    """Render a meme using the configured backend.

    The ``"auto"`` backend selects ``"matplotlib"`` when ``text_kwargs`` are
    given, ``"memegen"`` when the template originates from the memegen
    catalog and the user requested no client-only feature, and ``"pillow"``
    otherwise. Pass ``backend="matplotlib"`` for the legacy
    ``Axes.text`` rendering retained for backwards compatibility.

    Parameters
    ----------
    template : Template
        Resolved template.
    lines : list of str
        Caption text per slot.
    ax : Axes or None, optional
        Existing axes to render onto.
    figsize : tuple of (float, float) or None, optional
        Figure size in inches.
    dpi : int or None, optional
        Dots per inch.
    font : str or None, optional
        Font family name.
    color : str or None, optional
        Text fill color.
    outline_color, outline_width : optional
        Stroke parameters (Pillow / matplotlib backends only).
    fontsize : float or None, optional
        Explicit font size; forces the Pillow backend under ``"auto"``.
    style : str or None, optional
        Text transform: ``"upper"``, ``"lower"``, or ``"none"``.
    cache : TemplateCache or None, optional
        Cache instance for image retrieval.
    backend : str, optional
        ``"auto"``, ``"memegen"``, ``"pillow"``, or ``"matplotlib"``.
    extension : str or None, optional
        Output format requested from memegen (``"png"``, ``"jpg"``,
        ``"gif"``, ``"webp"``). Defaults to ``config["extension"]``.
    width, height : int or None, optional
        Output dimensions for memegen.
    layout : str or None, optional
        ``"top"`` puts the captions in a white bar above the image.
    background : str or None, optional
        Custom background image URL for memegen.
    overlays : sequence of OverlaySpec or None, optional
        Ad-hoc overlay placements for memegen.
    template_style : str or None, optional
        Template-specific style name (e.g. ``"padding"``).
    force_pillow : bool, optional
        When ``True``, ``backend="auto"`` resolves to ``"pillow"``.
    per_line_overrides : dict, optional
        Per-line ``{font, color, fontsize, position}`` overrides for the
        Pillow renderer.
    **text_kwargs
        Forwarded to :meth:`Axes.text` (matplotlib backend only). Under
        ``"auto"`` they select the matplotlib backend; under an explicit
        ``"memegen"`` or ``"pillow"`` they are ignored with a warning.

    Returns
    -------
    tuple of (Figure, Axes)
        The matplotlib Figure and Axes containing the rendered meme.
    """
    check_captions(lines)
    lines = [clean_caption(line) if line else line for line in lines]
    if ax is not None and not isinstance(ax, Axes):
        raise TypeError(wrong_target("ax must be one chart (ax)", ax))
    check_sizes(
        fontsize=fontsize, outline_width=outline_width, dpi=dpi, width=width, height=height
    )
    for override in (per_line_overrides or {}).values():
        check_sizes(**{k: override.get(k) for k in ("fontsize", "outline_width")})
    if layout not in (None, "", "default", "top"):
        raise ValueError(f"Invalid layout {layout!r}. Must be 'top' or None.")
    dpi_val = dpi if dpi is not None else config["dpi"]
    font_val = font or config["font"]
    color_val = color or config["color"]
    outline_color_val = outline_color or config["outline_color"]
    outline_width_val = outline_width if outline_width is not None else config["outline_width"]
    style_val = style or config["style"]
    extension_val = extension or config["extension"]
    width_val = width if width is not None else config["width"]
    height_val = height if height is not None else config["height"]
    layout_val = layout if layout is not None else config["layout"]
    background_val = background if background is not None else config["background"]
    check_web_pictures(overlays, background_val)

    # `auto` first delegates to ``config["backend"]`` (which may itself be
    # ``"auto"``) so callers reach into the same global override.
    backend_input = backend
    if backend_input == "auto":
        backend_input = config["backend"]

    # memegen always draws its own black outline.
    custom_outline = (
        outline_color_val != DEFAULT_OUTLINE_COLOR or outline_width_val != DEFAULT_OUTLINE_WIDTH
    )

    # Options passed for this call (not config defaults) that only the
    # memegen service can apply.
    memegen_only = {
        "extension": extension is not None and extension != DEFAULT_EXTENSION,
        "width": width is not None,
        "height": height is not None,
        "background": background is not None,
        "overlays": bool(overlays),
        "template_style": template_style is not None,
    }

    has_bar = layout_val == "top"
    if has_bar and style is None and style_val == DEFAULT_STYLE:
        style_val = "none"  # captions in a bar are written as typed

    dropped = memegen_drops(lines, font_val) if template.is_memegen else []
    chosen = _select_backend(
        backend_input,
        template,
        font=font_val,
        # Pillow makes the bar as tall as the text. memegen's has a fixed height
        # and cuts long captions off, so use it only for what it alone can do.
        force_pillow=(
            force_pillow
            or custom_outline
            or bool(dropped)
            or (has_bar and not any(memegen_only.values()))
        ),
        text_kwargs=text_kwargs,
        per_line_overrides=per_line_overrides,
        # memegen keeps the casing of text in a bar.
        style=DEFAULT_STYLE if has_bar else style_val,
    )

    if chosen == "memegen" and dropped:
        warn_user(
            f"memegen can't draw {', '.join(map(repr, dropped))} and leaves it out. "
            f"Use backend='auto' to draw the captions on your computer."
        )

    if chosen == "memegen" and background_val:
        # memegen draws a custom background on its two-line "custom" template.
        warn_dropped_lines(lines, 2, "A meme with a custom background")
    elif not (has_bar and chosen == "pillow"):
        capacity = template.lines_count if chosen == "memegen" else len(template.text_positions)
        warn_dropped_lines(lines, capacity, f"Template {template.id!r}")

    if chosen == "memegen":
        warn_ignored_options(
            {
                "fontsize": fontsize is not None,
                "outline_color": outline_color is not None
                and outline_color != DEFAULT_OUTLINE_COLOR,
                "outline_width": outline_width is not None
                and outline_width != DEFAULT_OUTLINE_WIDTH,
                "per-line overrides": bool(per_line_overrides),
            },
            chosen,
        )
        # memegen's `color=` sets per-line text colors, and templates define
        # their own (some captions are black). Only send it when the caller
        # chose a color, per call or by changing config["color"].
        use_template_color = color is None and config["color"] == DEFAULT_COLOR
        # memegen templates each have designed fonts (mostly "thick"); only
        # override them when the caller chose a font, either per call or by
        # changing config["font"] from its default.
        use_template_font = font is None and config["font"] == DEFAULT_FONT
        memegen_font = "default" if use_template_font else font_val
        try:
            return render_via_memegen(
                template,
                lines,
                ax=ax,
                figsize=figsize,
                dpi=dpi_val,
                font=memegen_font,
                color=None if use_template_color else color_val,
                style=style_val,
                extension=extension_val,
                width=width_val,
                height=height_val,
                layout=layout_val,
                background=background_val,
                overlays=overlays,
                template_style=template_style,
                cache=cache,
            )
        except requests.HTTPError as exc:
            # memegen answers an invalid customization (unknown font or
            # style, bad color, tiny width...) with 422 plus a default
            # render. Render it client-side instead of failing outright.
            if exc.response is None or exc.response.status_code != 422:
                raise
            warn_user(
                f"memegen rejected the request ({exc.response.url}) with 422 "
                f"Unprocessable Entity; rendering with the Pillow backend instead."
            )
            chosen = "pillow"

    warn_ignored_options(
        {
            **memegen_only,
            "layout": layout is not None and not (has_bar and chosen == "pillow"),
            "per-line overrides": chosen == "matplotlib" and bool(per_line_overrides),
        },
        chosen,
    )

    if chosen == "pillow" and has_bar:
        plain_color = color is None and config["color"] == DEFAULT_COLOR
        composed = render_caption_bar(
            template.get_image(cache=cache),
            lines,
            font=font_val,
            color="black" if plain_color else color_val,
            outline_color=outline_color_val,
            outline_width=(
                outline_width_val
                if custom_outline or outline_color is not None or outline_width is not None
                else 0.0
            ),
            fontsize=fontsize,
            style=style_val,
            per_line_overrides=per_line_overrides,
        )
        return figure_for_image(composed, ax, figsize, dpi_val)

    if chosen == "pillow":
        return render_via_pillow(
            template,
            lines,
            ax=ax,
            figsize=figsize,
            dpi=dpi_val,
            font=font_val,
            color=color_val,
            outline_color=outline_color_val,
            outline_width=outline_width_val,
            fontsize=fontsize,
            style=style_val,
            per_line_overrides=per_line_overrides,
            cache=cache,
        )

    return render_via_matplotlib(
        template,
        lines,
        ax=ax,
        figsize=figsize,
        dpi=dpi_val,
        font=font_val,
        color=color_val,
        outline_color=outline_color_val,
        outline_width=outline_width_val,
        fontsize=fontsize,
        style=style_val,
        cache=cache,
        text_kwargs=text_kwargs,
    )


def _select_backend(
    requested: str,
    template: Template,
    *,
    font: str,
    force_pillow: bool,
    text_kwargs: dict[str, Any],
    per_line_overrides: dict[int, dict[str, object]] | None,
    style: str = "upper",
) -> str:
    """Resolve ``backend="auto"`` to a concrete backend name."""
    if requested != "auto":
        if requested == "memegen" and style != "upper":
            # memegen re-applies each template line's own casing (mostly
            # upper) after our transform; there is no query parameter for it.
            warn_user(
                f"style={style!r} may have no effect on backend='memegen': "
                f"memegen applies each template's own text casing. Use "
                f"backend='pillow' (or 'auto') to control it."
            )
        if requested not in {"memegen", "pillow", "matplotlib"}:
            raise ValueError(
                f"Unknown backend {requested!r}. Must be one of: "
                f"'auto', 'memegen', 'pillow', 'matplotlib'."
            )
        if text_kwargs and requested in {"memegen", "pillow"}:
            warn_user(
                f"Axes.text keyword arguments {sorted(text_kwargs)} are ignored by "
                f"backend={requested!r}; use backend='matplotlib' (or 'auto') "
                f"to apply them."
            )
        if requested == "memegen" and not template.is_memegen:
            warn_user(
                "backend='memegen' requested but template is not from the "
                "memegen catalog; falling back to 'pillow'."
            )
            return "pillow"
        return requested

    # Only the matplotlib backend draws with Axes.text, so it is the only
    # one that can honor arbitrary text kwargs (rotation, alpha, ...).
    if text_kwargs:
        return "matplotlib"
    if force_pillow:
        return "pillow"
    if not template.is_memegen:
        return "pillow"
    if per_line_overrides:
        return "pillow"
    if memegen_font_for(font) is None:
        return "pillow"
    if style != "upper":
        # memegen would re-uppercase most templates' captions.
        return "pillow"
    return "memegen"
