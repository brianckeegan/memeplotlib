"""Rendering pipeline for meme images.

Three backends share a single dispatcher (:func:`render_meme`):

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

import contextlib
import io
import logging
import textwrap
from dataclasses import replace
from pathlib import PurePosixPath
from types import ModuleType
from typing import TYPE_CHECKING, Any, cast
from urllib.parse import urlsplit

import matplotlib.pyplot as plt
import numpy as np
import requests
from matplotlib import patheffects
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.cbook import normalize_kwargs
from matplotlib.colors import to_hex
from matplotlib.figure import Figure, SubFigure
from matplotlib.patches import Rectangle
from matplotlib.text import Text
from matplotlib.transforms import Bbox
from PIL import Image, ImageColor

from memeplotlib._cache import TemplateCache, decode_image
from memeplotlib._config import (
    DEFAULT_COLOR,
    DEFAULT_EXTENSION,
    DEFAULT_FIGSIZE_WIDTH,
    DEFAULT_FONT,
    DEFAULT_OUTLINE_COLOR,
    DEFAULT_OUTLINE_WIDTH,
    DEFAULT_STYLE,
    config,
)
from memeplotlib._fallback import is_wide, stand_in_fonts, without_color
from memeplotlib._fonts import caption_weight, resolve_font
from memeplotlib._layout import extend_figure
from memeplotlib._pillow import (
    BAR_PADDING,
    BAR_WIDTH_PER_FONTSIZE,
    caption_font,
    render_caption_bar,
    render_pillow,
    warn_unfittable,
    wrap_paragraph,
)
from memeplotlib._template import (
    DEFAULT_TEXT_POSITIONS,
    Template,
    TextPosition,
    _api_key,
    _auth_headers,
    _get_session,
)
from memeplotlib._text import apply_style, check_captions, check_sizes, clean_caption
from memeplotlib._url import OverlaySpec, build_memegen_url, memegen_drops, memegen_font_for
from memeplotlib._warn import warn_user

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from matplotlib.backend_bases import RendererBase

# --- Constants ---

_WRAP_CHARS_PER_FULL_WIDTH = 25  # estimated chars that fill full figure width at ~36pt
_MIN_WRAP_WIDTH = 10  # minimum characters per wrapped line
_FIT_TOLERANCE = 1.1  # allow text to exceed box by 10% before shrinking
_FIT_MAX_ITERATIONS = 20  # maximum iterations for text-fitting loop
_FIT_SHRINK_FACTOR = 0.95  # multiply by this when shrinking font to fit
_MIN_TEXT_EXTENT = 0.01  # guard against near-zero text dimensions
_MAX_FIGURE_PIXELS = 30_000  # height of the figure for one meme

# --- Auto font sizing ---


def _auto_fontsize(
    text: str,
    box_width_frac: float,
    box_height_frac: float,
    base_size: float = 36.0,
) -> float:
    """Estimate an initial font size based on text length and box dimensions.

    This is a starting heuristic; :func:`_fit_text_to_box` refines it
    further using the actual renderer.

    Parameters
    ----------
    text : str
        The text to size.
    box_width_frac : float
        Bounding box width as a fraction of the figure (0.0 to 1.0).
    box_height_frac : float
        Bounding box height as a fraction of the figure (0.0 to 1.0).
    base_size : float, optional
        Starting font size in points (default: 36.0).

    Returns
    -------
    float
        Estimated font size in points.
    """
    num_lines = text.count("\n") + 1
    max_line_len = max(len(line) for line in text.split("\n"))

    # Scale down for longer text
    length_factor = max(0.3, 1.0 - max_line_len / 60)
    # Scale down for more lines
    lines_factor = max(0.4, 1.0 / (num_lines**0.5))
    # Scale by box area
    area_factor = (box_width_frac * box_height_frac) ** 0.25

    return float(base_size * length_factor * lines_factor * area_factor)


def _get_renderer(fig: Figure | SubFigure) -> RendererBase:
    """Get a renderer for measuring text on a figure.

    A closed figure may have no canvas that can render: matplotlib 3.11 gives
    it a plain ``FigureCanvasBase``. Notebooks close each figure when its cell
    ends, so this is common. A separate Agg renderer measures text there.

    Parameters
    ----------
    fig : Figure or SubFigure
        The matplotlib figure (or subfigure) whose canvas should provide a
        renderer.

    Returns
    -------
    matplotlib.backend_bases.RendererBase
        The figure's renderer.
    """
    get_renderer = getattr(fig.canvas, "get_renderer", None)
    if get_renderer is not None:
        try:
            return cast("RendererBase", get_renderer())
        except (RuntimeError, AttributeError):
            pass
    root = fig.canvas.figure
    # RendererAgg has no type annotations in matplotlib.
    return RendererAgg(root.bbox.width, root.bbox.height, root.dpi)  # type: ignore[no-untyped-call]


def _fit_text_to_box(
    ax: Axes,
    txt: Text,
    box_w: float,
    box_h: float,
    min_fontsize: float = 8.0,
) -> None:
    """Iteratively reduce font size until text fits within the bounding box.

    Uses matplotlib's renderer to measure actual text extent in axes
    coordinates.

    Parameters
    ----------
    ax : Axes
        The axes containing the text.
    txt : Text
        The matplotlib Text object to resize.
    box_w : float
        Maximum width in axes-fraction coordinates.
    box_h : float
        Maximum height in axes-fraction coordinates.
    min_fontsize : float, optional
        Minimum allowed font size in points (default: 8.0).
    """
    fig = ax.get_figure()
    if fig is None:
        return  # detached axes; nothing to render against
    renderer = _get_renderer(fig)

    def measure() -> tuple[float, float]:
        bbox = txt.get_window_extent(renderer=renderer)
        # Convert to axes fraction
        bbox_axes = bbox.transformed(ax.transAxes.inverted())
        return bbox_axes.width, bbox_axes.height

    def fits(w: float, h: float) -> bool:
        return w <= box_w * _FIT_TOLERANCE and h <= box_h * _FIT_TOLERANCE

    for _ in range(_FIT_MAX_ITERATIONS):
        text_w, text_h = measure()
        if fits(text_w, text_h):
            return

        # mpl's Text.get_fontsize() is annotated as float|str, but it returns
        # a numeric size at runtime once the text has been added to an axes.
        current = float(txt.get_fontsize())
        if current <= min_fontsize:
            break

        # Scale down proportionally
        scale = min(
            box_w / max(text_w, _MIN_TEXT_EXTENT),
            box_h / max(text_h, _MIN_TEXT_EXTENT),
        )
        new_size = max(min_fontsize, current * scale * _FIT_SHRINK_FACTOR)
        txt.set_fontsize(new_size)

    if float(txt.get_fontsize()) <= min_fontsize and not fits(*measure()):
        warn_unfittable(txt.get_text())


# --- Core drawing ---


def _caption_point(pos: TextPosition) -> tuple[float, float]:
    """Return the axes coordinates that a caption aligned to its box hangs from."""
    offset = {"left": 0.0, "right": pos.scale_x}.get(pos.align, pos.scale_x / 2)
    return pos.anchor_x + offset, 1.0 - (pos.anchor_y + pos.scale_y / 2)


def _draw_meme_text(
    ax: Axes,
    text: str,
    pos: TextPosition,
    font: str = "impact",
    color: str = "white",
    outline_color: str = "black",
    outline_width: float = 2.0,
    fontsize: float | None = None,
    style: str = "upper",
    **text_kwargs: Any,
) -> Text:
    """Draw meme-style text with outline inside the box that *pos* describes.

    Parameters
    ----------
    ax : Axes
        The matplotlib axes to draw on.
    text : str
        The text to render.
    pos : TextPosition
        TextPosition describing the text box dimensions and alignment.
    font : str, optional
        Font family name (default: ``"impact"``).
    color : str, optional
        Text fill color (default: ``"white"``).
    outline_color : str, optional
        Text outline/stroke color (default: ``"black"``).
    outline_width : float, optional
        Outline stroke width (default: 2.0).
    fontsize : float or None, optional
        Font size in points. Auto-calculated if ``None``.
    style : str, optional
        Text style (``"upper"``, ``"lower"``, ``"none"``).
    **text_kwargs
        Additional keyword arguments forwarded to :meth:`Axes.text`. User
        values take precedence over the meme-specific defaults above.

    Returns
    -------
    Text
        The matplotlib Text object.
    """
    display_text = without_color(apply_style(text, style))

    # Word-wrap long text
    display_text = _smart_wrap(display_text, pos.scale_x)

    if fontsize is None:
        fontsize = _auto_fontsize(
            display_text, pos.scale_x, pos.scale_y, base_size=config["fontsize"]
        )

    font_family, font_path = resolve_font(font)
    stand_ins = [entry.name for entry in stand_in_fonts(display_text, font_path)]

    text_call_kwargs: dict[str, Any] = dict(
        transform=ax.transAxes,
        fontsize=fontsize,
        fontfamily=[font_family, *stand_ins],
        fontweight=caption_weight(font_family),
        color=color,
        ha=pos.align,
        va="center",
        linespacing=1.1,
        parse_math=False,  # a "$" in a caption is a dollar sign
        path_effects=[
            patheffects.Stroke(linewidth=outline_width * 2, foreground=outline_color),
            patheffects.Normal(),
        ],
    )
    # Expand aliases ("ha", "weight", ...) on both sides so that the user's
    # value replaces ours instead of clashing with it.
    text_call_kwargs = {
        **normalize_kwargs(text_call_kwargs, Text),
        **normalize_kwargs(text_kwargs, Text),
    }

    txt = ax.text(*_caption_point(pos), display_text, **text_call_kwargs)

    # Refine font size to fit the bounding box
    with _quiet_font_search(bool(stand_ins)):
        _fit_text_to_box(ax, txt, pos.scale_x, pos.scale_y)

    return txt


@contextlib.contextmanager
def _quiet_font_search(quiet: bool) -> Iterator[None]:
    """Hide matplotlib's messages about stand-in fonts that aren't bold.

    It remembers the fonts it finds here, so drawing the text later is quiet too.
    """
    logger = logging.getLogger("matplotlib.font_manager")
    level = logger.level
    if quiet:
        logger.setLevel(logging.ERROR)
    try:
        yield
    finally:
        logger.setLevel(level)


def _smart_wrap(text: str, box_width_frac: float) -> str:
    """Wrap text based on the available box width.

    Already-wrapped text (containing newlines) is left as-is.

    Parameters
    ----------
    text : str
        The text to potentially wrap.
    box_width_frac : float
        Available box width as a fraction of the figure (0.0 to 1.0).

    Returns
    -------
    str
        Text with newlines inserted at wrap points, if needed.
    """
    if "\n" in text:
        return text

    # Estimate characters that fit based on box width fraction
    # At ~36pt on a typical figure, ~20 chars fill the full width
    chars_per_line = max(_MIN_WRAP_WIDTH, int(box_width_frac * _WRAP_CHARS_PER_FULL_WIDTH))
    if len(text) <= chars_per_line:
        return text

    # Keep long words whole; the fitting step shrinks the font instead.
    return "\n".join(textwrap.wrap(text, width=chars_per_line, break_long_words=is_wide(text)))


# --- Main rendering functions ---


def _warn_dropped_lines(lines: Sequence[str], capacity: int, where: str) -> None:
    """Warn when non-empty caption lines have no slot to render into."""
    dropped = [line for line in lines[capacity:] if line]
    if dropped:
        warn_user(
            f"{where} has {capacity} caption slot(s); ignoring extra text: "
            f"{', '.join(repr(line) for line in dropped)}"
        )


def _warn_ignored_options(options: dict[str, bool], backend: str) -> None:
    """Warn about options (name -> whether set) that *backend* can't apply."""
    ignored = [name for name, is_set in options.items() if is_set]
    if ignored:
        warn_user(f"{', '.join(ignored)} ignored: not supported by backend={backend!r}.")


def _wrong_target(problem: str, target: object) -> str:
    """Explain what to pass instead of *target*, which isn't what the caller needs."""
    if isinstance(target, str):
        return f"{problem}, but it is the text {target!r}. Write the captions after it."
    if isinstance(target, ModuleType):
        return f"{problem}, not {target.__name__}. Write fig = plt.gcf() to get the figure."
    if type(target) in (np.ndarray, list, tuple):
        return f"{problem}, but it holds several. Choose one of them, such as axes[0]."
    if isinstance(target, Figure):
        return f"{problem}, not the whole figure. Write fig, ax = plt.subplots() to get both."
    return (
        f"{problem}, not {type(target).__name__}. "
        f"After you draw a chart, fig = plt.gcf() gets its figure and ax = plt.gca() its axes."
    )


def _figure_for_image(
    img: np.ndarray,
    ax: Axes | None,
    figsize: tuple[float, float] | None,
    dpi: int,
) -> tuple[Figure, Axes]:
    """Create or reuse a Figure/Axes pair sized to *img*'s aspect ratio."""
    h, w = img.shape[:2]
    aspect = w / max(1, h)

    if ax is None:
        if figsize is None:
            fig_w = DEFAULT_FIGSIZE_WIDTH
            fig_h = fig_w / aspect
            # A long, thin picture would need more memory than a computer has.
            shrink = min(1.0, _MAX_FIGURE_PIXELS / dpi / fig_h)
            smallest = 2 / dpi  # a figure of less than one pixel can't be saved
            figsize = (max(smallest, fig_w * shrink), max(smallest, fig_h * shrink))
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        # Only for figures we create; a caller's layout is theirs to manage.
        fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    else:
        parent_fig = ax.get_figure()
        if parent_fig is None:
            raise RuntimeError("Provided ax has no associated Figure")
        # For an axes in a SubFigure, `.figure` is the root Figure.
        fig = parent_fig.figure

    ax.imshow(img, aspect="auto")
    ax.axis("off")
    setattr(ax, _ANIMATION_ATTR, None)  # an earlier meme's, on a reused axes
    return fig, ax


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


# Set on an axes that shows one frame of an animation, to the animation's URL and
# the memegen server it is on.
_ANIMATION_ATTR = "_memeplotlib_animation"


def fetch_animation(fig: Figure, suffix: str) -> bytes | None:
    """Return memegen's own file if *fig* holds just one animated meme.

    Parameters
    ----------
    fig : Figure
        The figure to save.
    suffix : str
        The file name's ending, such as ``".gif"``.

    Returns
    -------
    bytes or None
        ``None`` if the meme isn't animated or *suffix* names another format.
    """
    source = getattr(fig.axes[0], _ANIMATION_ATTR, None) if len(fig.axes) == 1 else None
    if source is None:
        return None
    url, api_base = source
    if PurePosixPath(urlsplit(url).path).suffix != suffix.lower():
        return None
    content = _download(url, api_base)
    with Image.open(io.BytesIO(content)) as img:
        return content if getattr(img, "n_frames", 1) > 1 else None


def _download(url: str, api_base: str | None) -> bytes:
    """Fetch an image that memegen rendered."""
    resp = _get_session().get(
        url, timeout=config["image_timeout"], headers=_auth_headers(url, api_base)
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


def _render_via_memegen(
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
        watermark="none" if _api_key() else None,
    )

    img = _fetch_rendered_image(url, cache, api_base)
    fig, ax_out = _figure_for_image(img, ax, figsize, dpi)
    if extension in ("gif", "webp"):
        setattr(ax_out, _ANIMATION_ATTR, (url, api_base))
    return fig, ax_out


def _render_via_pillow(
    template: Template,
    lines: list[str],
    *,
    ax: Axes | None,
    figsize: tuple[float, float] | None,
    dpi: int,
    font: str,
    color: str,
    outline_color: str,
    outline_width: float,
    fontsize: float | None,
    style: str,
    per_line_overrides: dict[int, dict[str, object]] | None,
    cache: TemplateCache | None,
) -> tuple[Figure, Axes]:
    """Render via ``PIL.ImageDraw`` and ``imshow`` the result."""
    blank = template.get_image(cache=cache)
    composed = render_pillow(
        blank,
        lines,
        template.text_positions,
        font=font,
        color=color,
        outline_color=outline_color,
        outline_width=outline_width,
        fontsize=fontsize,
        style=style,
        per_line_overrides=per_line_overrides,
    )
    return _figure_for_image(composed, ax, figsize, dpi)


def _render_via_matplotlib(
    template: Template,
    lines: list[str],
    *,
    ax: Axes | None,
    figsize: tuple[float, float] | None,
    dpi: int,
    font: str,
    color: str,
    outline_color: str,
    outline_width: float,
    fontsize: float | None,
    style: str,
    cache: TemplateCache | None,
    text_kwargs: dict[str, Any],
) -> tuple[Figure, Axes]:
    """Legacy renderer: draw captions with matplotlib's ``Axes.text``."""
    img = template.get_image(cache=cache)
    fig, ax_out = _figure_for_image(img, ax, figsize, dpi)

    try:
        for text, pos in zip(lines, template.text_positions, strict=False):
            if text:
                _draw_meme_text(
                    ax_out,
                    text,
                    pos,
                    font=font,
                    color=color,
                    outline_color=outline_color,
                    outline_width=outline_width,
                    fontsize=fontsize,
                    style=style,
                    **text_kwargs,
                )
    except BaseException:
        if ax is None:
            plt.close(fig)
        raise

    return fig, ax_out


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
        Template-specific style name (e.g. ``"maga"``).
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
        raise TypeError(_wrong_target("ax must be one chart (ax)", ax))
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
        _warn_dropped_lines(lines, 2, "A meme with a custom background")
    elif not (has_bar and chosen == "pillow"):
        capacity = template.lines_count if chosen == "memegen" else len(template.text_positions)
        _warn_dropped_lines(lines, capacity, f"Template {template.id!r}")

    if chosen == "memegen":
        _warn_ignored_options(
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
            return _render_via_memegen(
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

    _warn_ignored_options(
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
        return _figure_for_image(composed, ax, figsize, dpi_val)

    if chosen == "pillow":
        return _render_via_pillow(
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

    return _render_via_matplotlib(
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


_MEMIFY_POSITIONS = {
    "top-bottom": DEFAULT_TEXT_POSITIONS,
    "top": DEFAULT_TEXT_POSITIONS[:1],
    "bottom": DEFAULT_TEXT_POSITIONS[1:],
    "center": [TextPosition(anchor_x=0.0, anchor_y=0.4, scale_x=1.0, scale_y=0.2)],
}


def render_memify(
    target: Figure | Axes,
    lines: list[str],
    position: str = "top-bottom",
    font: str | None = None,
    color: str | None = None,
    outline_color: str | None = None,
    outline_width: float | None = None,
    fontsize: float | None = None,
    style: str | None = None,
    layout: str | None = None,
    make_room: bool = False,
    **text_kwargs: Any,
) -> Figure | Axes:
    """Add meme text to an existing matplotlib figure, or to one axes in it.

    Parameters
    ----------
    target : Figure or Axes
        What to caption.
    lines : list of str
        Text lines to overlay.
    position : str, optional
        Layout preset -- ``"top-bottom"`` (default), ``"top"``,
        ``"bottom"``, or ``"center"``.
    font : str or None, optional
        Font family name.
    color : str or None, optional
        Text fill color.
    outline_color : str or None, optional
        Text outline color.
    outline_width : float or None, optional
        Outline stroke width.
    fontsize : float or None, optional
        Font size in points (auto if ``None``).
    style : str or None, optional
        Text style (``"upper"``, ``"lower"``, ``"none"``).
    layout : str or None, optional
        ``"top"`` writes the captions in a white bar above the figure.
    make_room : bool, optional
        Make the figure taller, so that the captions cover nothing.
    **text_kwargs
        Additional keyword arguments forwarded to :meth:`Axes.text` for each
        rendered caption.

    Returns
    -------
    Figure or Axes
        *target*, with the captions added.
    """
    if not isinstance(target, Figure | SubFigure | Axes):
        raise TypeError(_wrong_target("The first argument must be a figure (fig)", target))
    check_captions(lines)
    lines = [clean_caption(line) if line else line for line in lines]
    check_sizes(fontsize=fontsize, outline_width=outline_width)
    if layout not in (None, "top"):
        raise ValueError(f"Invalid layout {layout!r}. Must be 'top' or None.")
    if position not in _MEMIFY_POSITIONS:
        raise ValueError(
            f"Invalid position {position!r}. Must be one of: "
            f"{', '.join(sorted(_MEMIFY_POSITIONS))}"
        )
    if layout or make_room:
        if isinstance(target, Axes):
            raise ValueError(
                "make_room and layout='top' change the whole figure. "
                "Pass the figure (fig), not one of its charts (ax)."
            )
        if target.figure is not target or target.subfigs:
            raise ValueError("make_room and layout='top' don't work with subfigures.")
    if layout and position != "top-bottom":
        raise ValueError("position has no effect with layout='top'. Use one of them.")
    if make_room and position == "center":
        raise ValueError("make_room needs a caption at the top or bottom, not the center.")

    if layout:
        # Bars are plain black on white, as typed, unless this call says otherwise.
        _add_caption_bar(
            cast("Figure", target),
            lines,
            font=font or config["font"],
            color=color or "black",
            outline_color=outline_color,
            outline_width=outline_width,
            fontsize=fontsize,
            style=style or "none",
            text_kwargs=text_kwargs,
        )
        return target

    positions = list(_MEMIFY_POSITIONS[position])
    _warn_dropped_lines(lines, len(positions), f"memify position {position!r}")
    captions = [(text, pos) for text, pos in zip(lines, positions, strict=False) if text]
    top = bottom = 0.0
    if make_room:
        fig = cast("Figure", target)
        old_height = fig.get_figheight()
        # Each caption gets a strip as tall as the box that it would cover.
        strips = {pos.anchor_y == 0.0: pos.scale_y * old_height for _, pos in captions}
        top, bottom = strips.get(True, 0.0), strips.get(False, 0.0)
        extend_figure(fig, top, bottom)
        shrink = old_height / fig.get_figheight()
        captions = [
            (
                text,
                replace(
                    pos,
                    anchor_y=0.0 if pos.anchor_y == 0.0 else 1.0 - pos.scale_y * shrink,
                    scale_y=pos.scale_y * shrink,
                ),
            )
            for text, pos in captions
        ]

    overlay_ax = _overlay_axes(target)
    try:
        for text, pos in captions:
            _draw_meme_text(
                overlay_ax,
                text,
                pos,
                font=font or config["font"],
                color=color or config["color"],
                outline_color=outline_color or config["outline_color"],
                outline_width=(
                    outline_width if outline_width is not None else config["outline_width"]
                ),
                fontsize=fontsize,
                style=style or config["style"],
                **text_kwargs,
            )
    except BaseException:
        overlay_ax.remove()
        if make_room:
            extend_figure(cast("Figure", target), -top, -bottom)
        raise
    return target


class _SamePlace:
    """An axes locator that follows another axes. Unlike a lambda, it can be pickled."""

    def __init__(self, ax: Axes) -> None:
        self.ax = ax

    def __call__(self, ax: Any, renderer: Any) -> Bbox:
        return self.ax.get_position()


def _overlay_axes(target: Figure | Axes) -> Axes:
    """Add an invisible axes that covers *target*, in front of every chart."""
    if isinstance(target, Axes):
        fig = target.get_figure()
        if fig is None:
            raise ValueError("The axes is not part of a figure.")
        root = fig.figure
        if root.get_layout_engine() is not None:
            # Captions are measured now, so the chart has to be in its final place.
            root.draw_without_rendering()
        bounds = target.get_position().bounds
    else:
        fig, bounds = target, (0.0, 0.0, 1.0, 1.0)

    current = fig.gca() if fig.axes else None
    zorder = 1 + max((ax.get_zorder() for ax in fig.axes), default=0)
    overlay_ax = fig.add_axes(bounds, facecolor="none", zorder=zorder)
    overlay_ax.set_xlim(0, 1)
    overlay_ax.set_ylim(0, 1)
    overlay_ax.axis("off")
    if isinstance(target, Axes):
        # Stay on the chart when it moves, for example when a layout is applied.
        overlay_ax.set_axes_locator(_SamePlace(target))
    if current is not None:
        fig.sca(current)  # so that plt.xlabel() and friends still reach the chart
    return overlay_ax


def _add_caption_bar(
    fig: Figure,
    lines: list[str],
    *,
    font: str,
    color: str,
    outline_color: str | None,
    outline_width: float | None,
    fontsize: float | None,
    style: str,
    text_kwargs: dict[str, Any],
) -> None:
    """Add a white bar with *lines* on top of *fig*, as tall as they need."""
    points_wide = fig.get_figwidth() * 72
    size = fontsize if fontsize is not None else points_wide / BAR_WIDTH_PER_FONTSIZE
    family, font_path = resolve_font(font)
    text = "\n".join(
        wrap_paragraph(
            without_color(apply_style(line, style)),
            caption_font(font_path, max(1, round(size)), line),
            int(points_wide - 2 * size * BAR_PADDING),
        )
        for line in lines
        if line
    )
    effects = []
    if outline_color is not None or outline_width is not None:
        width = outline_width if outline_width is not None else config["outline_width"]
        edge = outline_color or config["outline_color"]
        effects = [
            patheffects.Stroke(linewidth=width * 2, foreground=edge),
            patheffects.Normal(),
        ]

    stand_ins = [entry.name for entry in stand_in_fonts(text, font_path)]
    bar_ax = _overlay_axes(fig)
    try:
        caption = bar_ax.text(
            BAR_PADDING * size / points_wide,
            0.5,
            text,
            **{
                **normalize_kwargs(
                    dict(
                        fontsize=size,
                        fontfamily=[family, *stand_ins],
                        fontweight=caption_weight(family),
                        color=color,
                        ha="left",
                        va="center",
                        linespacing=1.0,
                        parse_math=False,
                        path_effects=effects,
                    ),
                    Text,
                ),
                **normalize_kwargs(text_kwargs, Text),
            },
        )
        with _quiet_font_search(bool(stand_ins)):
            text_height = caption.get_window_extent(_get_renderer(fig)).height / fig.dpi
        bar_height = text_height + 2 * BAR_PADDING * size / 72
        extend_figure(fig, top=bar_height)
    except BaseException:
        bar_ax.remove()
        raise
    share = bar_height / fig.get_figheight()
    bar_ax.set_position((0.0, 1.0 - share, 1.0, share))
    bar_ax.add_patch(
        Rectangle((0, 0), 1, 1, transform=bar_ax.transAxes, facecolor="white", linewidth=0)
    )
