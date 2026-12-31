"""Captions drawn as matplotlib text, on charts and with the ``matplotlib`` backend."""

from __future__ import annotations

import contextlib
import logging
import textwrap
from typing import TYPE_CHECKING, Any, cast

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.cbook import normalize_kwargs
from matplotlib.figure import Figure, SubFigure
from matplotlib.text import Text

from memeplotlib._backends.pillow import warn_unfittable
from memeplotlib._cache import TemplateCache
from memeplotlib._config import config
from memeplotlib._fallback import is_right_to_left, is_wide, stand_in_fonts, without_color
from memeplotlib._fonts import caption_weight, resolve_font
from memeplotlib._layout import figure_for_image
from memeplotlib._template import Template, TextPosition
from memeplotlib._text import apply_style
from memeplotlib._warn import warn_user

if TYPE_CHECKING:
    from collections.abc import Iterator

    from matplotlib.backend_bases import RendererBase

_WRAP_CHARS_PER_FULL_WIDTH = 25  # estimated chars that fill full figure width at ~36pt
_MIN_WRAP_WIDTH = 10  # minimum characters per wrapped line
_FIT_TOLERANCE = 1.1  # allow text to exceed box by 10% before shrinking
_FIT_MAX_ITERATIONS = 20  # maximum iterations for text-fitting loop
_FIT_SHRINK_FACTOR = 0.95  # multiply by this when shrinking font to fit
_MIN_TEXT_EXTENT = 0.01  # guard against near-zero text dimensions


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


def get_renderer(fig: Figure | SubFigure) -> RendererBase:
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
    renderer = get_renderer(fig)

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


def _caption_point(pos: TextPosition) -> tuple[float, float]:
    """Return the axes coordinates that a caption aligned to its box hangs from."""
    offset = {"left": 0.0, "right": pos.scale_x}.get(pos.align, pos.scale_x / 2)
    return pos.anchor_x + offset, 1.0 - (pos.anchor_y + pos.scale_y / 2)


def warn_backward(text: str) -> None:
    """Warn if this version of matplotlib draws *text* in the wrong direction."""
    if is_right_to_left(text) and mpl.__version_info__ < (3, 11):
        warn_user(
            f"matplotlib {mpl.__version__} draws right-to-left text, such as Hebrew and "
            f"Arabic, backward. Install matplotlib 3.11 or later."
        )


def draw_caption(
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

    warn_backward(display_text)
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
    with quiet_font_search(bool(stand_ins)):
        _fit_text_to_box(ax, txt, pos.scale_x, pos.scale_y)

    return txt


@contextlib.contextmanager
def quiet_font_search(quiet: bool) -> Iterator[None]:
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


def render_via_matplotlib(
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
    fig, ax_out = figure_for_image(img, ax, figsize, dpi)

    try:
        for text, pos in zip(lines, template.text_positions, strict=False):
            if text:
                draw_caption(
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
