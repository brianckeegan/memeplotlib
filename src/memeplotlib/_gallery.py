"""Browse templates as pictures."""

from __future__ import annotations

import textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt

from memeplotlib._alt import get_alt_text, set_alt_text
from memeplotlib._cache import default_cache
from memeplotlib._config import config
from memeplotlib._save import save_figure
from memeplotlib._template import Template, TemplateNotFoundError, _default_registry

if TYPE_CHECKING:
    import numpy as np
    from matplotlib.figure import Figure

_CELL_INCHES = 2.4
_DOWNLOADS = 4  # at the same time


def gallery(
    query: str = "",
    *,
    limit: int = 12,
    columns: int = 4,
    show: bool = False,
    savefig: str | Path | None = None,
) -> tuple[Figure, np.ndarray]:
    """Show templates as a grid of pictures, each labeled with its ID.

    Parameters
    ----------
    query : str, optional
        Words to look for in the templates' IDs, names and keywords, as in
        :meth:`TemplateRegistry.search`. Without one, the gallery starts at the
        top of the list of all templates.
    limit : int, optional
        The most templates to show (default: 12). Each one is downloaded the
        first time.
    columns : int, optional
        Pictures per row (default: 4).
    show : bool, optional
        Whether to call :func:`matplotlib.pyplot.show` (default: ``False``).
    savefig : str, Path, or None, optional
        Path to save the gallery to.

    Returns
    -------
    fig : matplotlib.figure.Figure
        The figure with the pictures.
    axes : numpy.ndarray of matplotlib.axes.Axes
        One axes per template, in order.

    Raises
    ------
    TemplateNotFoundError
        If no template matches *query*.
    ValueError
        If *limit* or *columns* is less than 1.

    Examples
    --------
    >>> import memeplotlib as memes
    >>> fig, axes = memes.gallery("dog")  # doctest: +SKIP
    """
    if limit < 1 or columns < 1:
        raise ValueError("limit and columns must be >= 1")

    registry = _default_registry()
    matches = registry.search(query)
    if not matches:
        raise TemplateNotFoundError(f"No templates match {query!r}. Try another word.")
    shown = [registry.get(item["id"]) for item in matches[:limit]]

    def download(template: Template) -> np.ndarray:
        return template.get_image(cache=default_cache())

    with ThreadPoolExecutor(_DOWNLOADS) as pool:
        images = list(pool.map(download, shown))

    columns = min(columns, len(shown))
    rows = -(-len(shown) // columns)
    fig, grid = plt.subplots(
        rows,
        columns,
        figsize=(columns * _CELL_INCHES, rows * _CELL_INCHES),
        dpi=config["dpi"],
        layout="constrained",
        squeeze=False,
    )
    for ax in grid.flat:
        ax.axis("off")
    axes = grid.ravel()[: len(shown)]
    for ax, template, image in zip(axes, shown, images, strict=True):
        ax.imshow(image)
        name = textwrap.fill(template.name, 26)
        ax.set_title(f'"{template.id}"\n{name}', fontsize=9, parse_math=False)

    description = "Meme templates: " + ", ".join(f"{t.id} ({t.name})" for t in shown) + "."
    if len(matches) > len(shown):
        note = f"Showing {len(shown)} of {len(matches)} templates. Use limit= to see more."
        fig.supxlabel(note, fontsize=9)
        description += f" {note}"
    set_alt_text(fig, description)

    if savefig is not None:
        save_figure(fig, savefig, get_alt_text(fig), dpi=config["dpi"], pad_inches=0.1)
    if show:
        plt.show()
    return fig, axes
