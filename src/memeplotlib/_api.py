"""Functional (simple) API for memeplotlib."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, TypeVar

import matplotlib.pyplot as plt

from memeplotlib._alt import (
    default_meme_alt_text,
    default_memify_alt_text,
    get_alt_text,
    set_alt_text,
)
from memeplotlib._cache import default_cache
from memeplotlib._config import config
from memeplotlib._memify import render_memify
from memeplotlib._rendering import render_meme
from memeplotlib._save import SaveTarget, check_not_a_source, save_figure
from memeplotlib._template import _resolve_template
from memeplotlib._text import check_options, check_sizes
from memeplotlib._url import OverlaySpec
from memeplotlib._warn import warn_user

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

    from memeplotlib._template import ImageSource, Template


_cache = default_cache()

# memify() returns the same kind of object that it is given.
_Target = TypeVar("_Target", "Figure", "Axes")


# Sentinel used to detect whether the caller explicitly supplied a value.
# We need this because `None` is also a legal user-supplied default for
# several knobs and the default-from-config behavior was already in place.
class _Unset:
    def __repr__(self) -> str:
        return "<default>"  # shown in help() and in the API reference


_UNSET: Any = _Unset()


def meme(
    template: ImageSource | Template,
    *lines: str,
    font: str | None = _UNSET,
    color: str | None = _UNSET,
    outline_color: str | None = _UNSET,
    outline_width: float | None = _UNSET,
    fontsize: float | None = _UNSET,
    style: str | None = _UNSET,
    backend: str | None = None,
    extension: str | None = None,
    width: int | None = None,
    height: int | None = None,
    layout: str | None = None,
    background: str | None = None,
    overlays: Sequence[OverlaySpec] | None = None,
    template_style: str | None = None,
    alt_text: str | None = None,
    show: bool = False,
    savefig: SaveTarget | None = None,
    figsize: tuple[float, float] | None = None,
    dpi: int | None = None,
    ax: Axes | None = None,
    **text_kwargs: Any,
) -> tuple[Figure, Axes]:
    """Create a meme from a template with text lines.

    The default ``backend="auto"`` selects the memegen rendering API for
    memegen-catalog templates, and falls back to a Pillow client-side
    renderer for custom local images or whenever the user supplies a
    feature memegen can't express (explicit ``fontsize`` or a custom
    outline). Extra ``Axes.text`` kwargs select the matplotlib renderer,
    the only one that can apply them.

    Parameters
    ----------
    template : str, Path, picture, or Template
        Template identifier -- memegen ID, file path, or URL -- or a picture
        that is already in Python: a Pillow image, a NumPy array or a
        matplotlib figure. A :class:`Template` works too.
    *lines : str
        Text lines for each text position (top, bottom, etc.). On your own
        picture, three or more are spread evenly from top to bottom.
    font : str, optional
        Font family name (default ``config["font"]``).
    color : str, optional
        Text fill color for every caption (default ``config["color"]``).
        On the memegen backend, a comma-separated list such as
        ``"white,red"`` sets one color per line; when no color is chosen,
        memegen templates keep their own caption colors.
    outline_color : str, optional
        Text outline color. Passing one forces the Pillow backend under
        ``backend="auto"``, since memegen renders a hard-coded black stroke.
    outline_width : float, optional
        Outline stroke width. Under Pillow the stroke scales with the
        fitted font size (each unit adds 1/24 of it, so the default 2.0
        matches memegen's size / 12). Passing one forces the Pillow backend
        under ``backend="auto"``.
    fontsize : float, optional
        Explicit font size. Forces the Pillow backend under
        ``backend="auto"`` (memegen always auto-fits). Units depend on the
        backend: points under ``"matplotlib"``; under ``"pillow"``, pixels
        at the template image's native resolution, used as a maximum
        (captions still shrink to fit their box).
    style : str, optional
        Text transform -- ``"upper"``, ``"lower"``, or ``"none"``. memegen
        applies each template's own casing (usually upper), so under
        ``backend="auto"`` anything but ``"upper"`` selects the Pillow
        backend.
    backend : str, optional
        ``"auto"`` (default), ``"memegen"``, ``"pillow"``, or
        ``"matplotlib"`` (legacy, draws captions with
        :meth:`matplotlib.axes.Axes.text`).
    extension : str, optional
        Output format requested from memegen -- ``"png"``, ``"jpg"``,
        ``"gif"``, or ``"webp"``. memegen backend only. GIF and WebP memes
        are animated. A figure can only show their last frame, where every
        caption is visible. To keep the animation, save to a file with the
        same ending: ``extension="gif", savefig="meme.gif"``. That file is
        memegen's own, so *width* and *height* set its size, not *dpi*.
    width, height : int, optional
        Size in pixels of the picture to request from memegen; use
        ``figsize`` and ``dpi`` to set the size of a saved file. memegen
        backend only.
    layout : str, optional
        ``"top"`` writes the captions in a white bar above the picture, in
        black and as typed. The bar grows with the text, and nothing in the
        picture is covered. Pillow draws it unless you use an option that
        only memegen has; memegen's bar has a fixed height.
    background : str, optional
        Image URL to use **instead of** the template image. memegen only
        supports this on its ``custom`` template, so the render uses that
        template with your captions. memegen backend only.
    overlays : sequence of OverlaySpec, optional
        Ad-hoc overlay image placements. memegen backend only.
    template_style : str, optional
        Template-specific memegen style (e.g. ``"maga"`` for ``"ds"``).
        memegen backend only.
    alt_text : str, optional
        Text alternative describing the meme for screen-reader users. If
        omitted, one is generated from the template name and captions; an
        empty string marks the image as decorative.
        Retrieve it with :func:`get_alt_text`; it is also embedded in the
        file written by ``savefig`` (PNG/SVG ``Description``, PDF
        ``Subject``).
    show : bool, optional
        Whether to call :func:`matplotlib.pyplot.show` after rendering.
    savefig : str, Path, file object, or None, optional
        Path to save the meme image to, or an open file such as
        ``io.BytesIO()``. An open file gets a PNG, or the animation if
        ``extension`` asks for one.
    figsize : tuple of (float, float) or None, optional
        Figure size as ``(width, height)`` in inches.
    dpi : int or None, optional
        Dots per inch.
    ax : Axes or None, optional
        Existing matplotlib Axes to render onto.
    **text_kwargs
        Additional keyword arguments forwarded to :meth:`matplotlib.axes.Axes.text`. Only
        the ``"matplotlib"`` backend applies them, so passing any under
        ``backend="auto"`` selects it; an explicit ``"memegen"`` or
        ``"pillow"`` backend ignores them with a ``UserWarning``.

    Returns
    -------
    fig : matplotlib.figure.Figure
        The matplotlib Figure containing the rendered meme.
    ax : matplotlib.axes.Axes
        The matplotlib Axes containing the rendered meme.

    Raises
    ------
    TemplateNotFoundError
        If *template* looks like a memegen ID but memegen doesn't know it.
    FileNotFoundError
        If *template* looks like a file path but the file doesn't exist.
    TypeError
        If a caption is not text, or an option doesn't exist.
    ValueError
        If ``backend``, ``style``, or ``extension`` is not a valid choice.
    requests.HTTPError
        If memegen or an image URL returns an error status.

    Examples
    --------
    >>> import memeplotlib as memes
    >>> fig, ax = memes.meme("buzz", "memes", "memes everywhere")

    >>> fig, ax = memes.meme(
    ...     "drake", "writing tests", "shipping to prod",
    ...     font="impact", color="yellow",
    ... )

    >>> fig, ax = memes.meme(
    ...     "buzz", "hello", "world",
    ...     fontsize=48,  # forces pillow backend under auto
    ... )
    """
    check_options(meme, text_kwargs)
    tmpl = _resolve_template(template)._with_room_for(lines)
    if savefig is not None:
        check_not_a_source(savefig, tmpl)

    # Resolve sentinels: detect whether the caller passed each knob, then
    # collapse to the effective value (config default if not).
    # None means "the default" too, as it does on Meme.
    user_outline_color = outline_color is not _UNSET and outline_color is not None
    user_outline_width = outline_width is not _UNSET and outline_width is not None
    user_fontsize = fontsize is not _UNSET and fontsize is not None

    eff_font = font if font is not _UNSET else None
    eff_color = color if color is not _UNSET else None
    eff_outline_color = outline_color if user_outline_color else None
    eff_outline_width = outline_width if user_outline_width else None
    eff_fontsize = fontsize if user_fontsize else None
    eff_style = style if style is not _UNSET else None

    # Force the pillow path when memegen can't honor the request:
    # explicit fontsize or non-default outline. (Extra Axes.text kwargs are
    # routed to the matplotlib backend by the dispatcher instead.)
    force_pillow = bool(user_fontsize or user_outline_color or user_outline_width)

    backend_val = backend if backend is not None else config["backend"]

    fig, ax_out = render_meme(
        tmpl,
        list(lines),
        ax=ax,
        figsize=figsize,
        dpi=dpi,
        font=eff_font,
        color=eff_color,
        outline_color=eff_outline_color,
        outline_width=eff_outline_width,
        fontsize=eff_fontsize,
        style=eff_style,
        cache=_cache,
        backend=backend_val,
        extension=extension,
        width=width,
        height=height,
        layout=layout,
        background=background,
        overlays=overlays,
        template_style=template_style,
        force_pillow=force_pillow,
        **text_kwargs,
    )
    if alt_text is None:
        bar = layout if layout is not None else config["layout"]
        alt_text = default_meme_alt_text(tmpl, lines, bar)
    set_alt_text(ax_out, alt_text)

    if savefig is not None:
        # The file shows the whole figure, which may hold other memes.
        save_figure(fig, savefig, get_alt_text(fig), dpi=dpi if dpi is not None else config["dpi"])

    if show:
        plt.show()

    return fig, ax_out


def memify(
    fig: _Target,
    *lines: str,
    position: str = "top-bottom",
    font: str | None = None,
    color: str | None = None,
    outline_color: str | None = None,
    outline_width: float | None = None,
    fontsize: float | None = None,
    style: str | None = None,
    layout: str | None = None,
    make_room: bool = False,
    alt_text: str | None = None,
    show: bool = False,
    savefig: SaveTarget | None = None,
    dpi: int | None = None,
    **text_kwargs: Any,
) -> _Target:
    """Add meme-style text to an existing matplotlib figure or chart.

    Overlays bold, outlined text on top of any matplotlib figure -- useful
    for turning plots, charts, or other visualizations into memes.

    .. note::

       ``memify`` always renders text with matplotlib's ``Axes.text``
       (the figure isn't a memegen template, so the API doesn't apply).
       The ``backend`` parameter on :func:`meme` is intentionally not
       exposed here.

    Parameters
    ----------
    fig : matplotlib.figure.Figure or matplotlib.axes.Axes
        The matplotlib figure to add text to, or one of its axes to caption
        only that chart.
    *lines : str
        Text lines to overlay.
    position : str, optional
        Layout -- ``"top-bottom"`` (default), ``"top"``, ``"bottom"``,
        or ``"center"``.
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
        Text transform -- ``"upper"``, ``"lower"``, or ``"none"``.
    layout : str or None, optional
        ``"top"`` writes the captions in a white bar above the figure, in
        black and as typed, and makes the figure taller to fit them. The font,
        color, outline and style come from this call, not from ``config``.
    make_room : bool, optional
        Make the figure taller, so that the captions cover no part of the
        chart (default: ``False``). Automatic layouts such as
        ``fig.tight_layout()`` have to come before this.
    alt_text : str or None, optional
        Text alternative describing the result for screen-reader users.
        If omitted, the captions are described and appended to any alt
        text the figure already carries. Retrieve it with
        :func:`get_alt_text`; it is also embedded in the ``savefig`` file.
    show : bool, optional
        Whether to call :func:`matplotlib.pyplot.show` after rendering
        (default: ``False``).
    savefig : str, Path, file object, or None, optional
        Path to save the result to, or an open file such as ``io.BytesIO()``.
    dpi : int or None, optional
        Dots per inch of the file that ``savefig`` writes (default:
        ``config["dpi"]``). The figure keeps its own.
    **text_kwargs
        Additional keyword arguments forwarded to :meth:`matplotlib.axes.Axes.text` for each
        rendered caption.

    Returns
    -------
    matplotlib.figure.Figure or matplotlib.axes.Axes
        The object passed as *fig*, modified.

    Raises
    ------
    TypeError
        If a caption is not text, or an option doesn't exist.
    ValueError
        If ``position``, ``layout``, ``style``, or a color is not a valid
        choice, or if ``layout`` or ``make_room`` is used on an Axes or on a
        figure with subfigures.

    Examples
    --------
    >>> import matplotlib.pyplot as plt
    >>> import memeplotlib as memes
    >>> fig, ax = plt.subplots()
    >>> lines = ax.plot([1, 2, 3], [1, 4, 9])
    >>> fig = memes.memify(fig, "stonks", make_room=True)
    """
    check_options(memify, text_kwargs)
    check_sizes(dpi=dpi)
    if dpi is not None and savefig is None:
        warn_user("dpi has no effect without savefig. Use fig.set_dpi() to change the figure.")
    render_memify(
        fig,
        list(lines),
        position=position,
        font=font,
        color=color,
        outline_color=outline_color,
        outline_width=outline_width,
        fontsize=fontsize,
        style=style,
        layout=layout,
        make_room=make_room,
        **text_kwargs,
    )
    if alt_text is None:
        existing = get_alt_text(fig)
        caption = default_memify_alt_text(position, lines, layout)
        alt_text = f"{existing} {caption}" if existing else caption
    set_alt_text(fig, alt_text)

    if savefig is not None:
        # From an axes, or from a subfigure, to the figure that holds it.
        root = fig.figure.figure
        save_figure(
            root, savefig, get_alt_text(root), dpi=dpi if dpi is not None else config["dpi"]
        )

    if show:
        plt.show()

    return fig
