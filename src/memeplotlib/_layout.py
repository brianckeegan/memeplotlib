"""Make a figure taller, so that captions get space of their own."""

from __future__ import annotations

from typing import TYPE_CHECKING

from matplotlib.transforms import Affine2D, Bbox

if TYPE_CHECKING:
    from matplotlib.figure import Figure


def extend_figure(fig: Figure, top: float = 0.0, bottom: float = 0.0) -> None:
    """Add empty space above and below everything in *fig*.

    Charts, titles and legends keep their size and their place relative to each
    other. Negative values take the space away again.

    An automatic layout (``tight_layout``, ``layout="constrained"``) is applied
    one last time and then turned off, because it would fill the new space.

    Parameters
    ----------
    fig : Figure
        The figure to change. Subfigures are not supported.
    top, bottom : float, optional
        Space to add, in inches.
    """
    if fig.get_layout_engine() is not None:
        fig.draw_without_rendering()
        fig.set_layout_engine("none")

    # Read everything first: charts that share a place move together.
    axes = [(ax, ax.get_position(original=True), ax.get_in_layout()) for ax in fig.axes]
    to_figure = fig.transFigure.inverted()
    legends = [
        (legend, legend.get_bbox_to_anchor().transformed(to_figure)) for legend in fig.legends
    ]

    old_height = fig.get_figheight()
    new_height = old_height + top + bottom
    move = Affine2D().scale(1, old_height / new_height).translate(0, bottom / new_height)
    fig.set_size_inches(fig.get_figwidth(), new_height)

    for ax, position, in_layout in axes:
        ax.set_position(Bbox(move.transform(position)))
        ax.set_in_layout(in_layout)  # set_position turns this off
    for legend, box in legends:
        legend.set_bbox_to_anchor(Bbox(move.transform(box)), transform=fig.transFigure)
    for artist in (*fig.texts, *fig.lines, *fig.patches, *fig.artists):
        # For a patch, get_transform() also includes the patch's own shape.
        get_transform = getattr(artist, "get_data_transform", artist.get_transform)
        if get_transform().contains_branch(fig.transFigure):
            artist.set_transform(get_transform() - fig.transFigure + move + fig.transFigure)

    # Where later calls such as plt.subplots() put new charts.
    edges = move.transform([(0, fig.subplotpars.bottom), (0, fig.subplotpars.top)])
    fig.subplotpars.update(bottom=edges[0][1], top=edges[1][1])
