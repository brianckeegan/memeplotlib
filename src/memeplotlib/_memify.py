"""Captions on a chart or figure that the user drew."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any, cast

from matplotlib import patheffects
from matplotlib.axes import Axes
from matplotlib.cbook import normalize_kwargs
from matplotlib.figure import Figure, SubFigure
from matplotlib.patches import Rectangle
from matplotlib.text import Text
from matplotlib.transforms import Bbox

from memeplotlib._backends.matplotlib import (
    draw_caption,
    get_renderer,
    quiet_font_search,
    warn_backward,
)
from memeplotlib._backends.pillow import (
    BAR_PADDING,
    BAR_WIDTH_PER_FONTSIZE,
    caption_font,
    wrap_paragraph,
)
from memeplotlib._config import config
from memeplotlib._fallback import stand_in_fonts, without_color
from memeplotlib._fonts import caption_weight, resolve_font
from memeplotlib._layout import extend_figure
from memeplotlib._template import DEFAULT_TEXT_POSITIONS, TextPosition
from memeplotlib._text import apply_style, check_captions, check_sizes, clean_caption
from memeplotlib._warn import warn_dropped_lines, wrong_target

if TYPE_CHECKING:

    pass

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
        raise TypeError(wrong_target("The first argument must be a figure (fig)", target))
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
    warn_dropped_lines(lines, len(positions), f"memify position {position!r}")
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
            draw_caption(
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

    warn_backward(text)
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
        with quiet_font_search(bool(stand_ins)):
            text_height = caption.get_window_extent(get_renderer(fig)).height / fig.dpi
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
