"""Figures with several pictures: template galleries, previews and meme grids."""

from __future__ import annotations

import textwrap
from collections.abc import Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from operator import index
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt

from memeplotlib._alt import get_alt_text, set_alt_text
from memeplotlib._cache import default_cache
from memeplotlib._config import config
from memeplotlib._meme import Meme
from memeplotlib._save import SaveTarget, check_not_a_source, save_figure
from memeplotlib._template import Template, TemplateNotFoundError, _default_registry

if TYPE_CHECKING:
    import numpy as np
    from matplotlib.figure import Figure

_GALLERY_INCHES = 2.4  # the width of one picture
_GRID_INCHES = 4.0
_DOWNLOADS = 4  # at the same time


def _draw_grid(
    images: Sequence[np.ndarray],
    columns: int,
    width: float,
    labels: Sequence[str] = (),
) -> tuple[Figure, np.ndarray]:
    """Draw *images* in rows, each *width* inches wide or less, without stretching them."""
    columns = min(columns, len(images))
    rows = [images[i : i + columns] for i in range(0, len(images), columns)]
    # As tall as the tallest picture in the row, but no more than a square.
    heights = [min(1.0, max(img.shape[0] / img.shape[1] for img in row)) for row in rows]
    label_height = 0.45 if labels else 0.0
    fig, grid = plt.subplots(
        len(rows),
        columns,
        figsize=(columns * width, sum(heights) * width + len(rows) * label_height),
        height_ratios=[height * width + label_height for height in heights],
        dpi=config["dpi"],
        layout="constrained",
        squeeze=False,
    )
    for ax in grid.flat:
        ax.axis("off")
    axes = grid.ravel()[: len(images)]
    for ax, image in zip(axes, images, strict=True):
        ax.imshow(image)
    for ax, label in zip(axes, labels, strict=False):
        ax.set_title(label, fontsize=9, parse_math=False)
    return fig, axes


def _finish(
    fig: Figure, axes: np.ndarray, show: bool, savefig: SaveTarget | None
) -> tuple[Figure, np.ndarray]:
    if savefig is not None:
        save_figure(fig, savefig, get_alt_text(fig), dpi=config["dpi"], pad_inches=0.1)
    if show:
        plt.show()
    return fig, axes


def gallery(
    query: str = "",
    *,
    limit: int = 12,
    columns: int = 4,
    show: bool = False,
    savefig: SaveTarget | None = None,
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
    savefig : str, Path, file object, or None, optional
        Path to save the gallery to, or an open file such as ``io.BytesIO()``.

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
    >>> fig, axes = memes.gallery("dog")
    """
    limit, columns = index(limit), index(columns)  # raises TypeError for 1.5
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

    labels = [f'"{t.id}"\n{textwrap.fill(t.name, 26)}' for t in shown]
    fig, axes = _draw_grid(images, columns, _GALLERY_INCHES, labels)

    description = "Meme templates: " + ", ".join(f"{t.id} ({t.name})" for t in shown) + "."
    if len(matches) > len(shown):
        note = f"Showing {len(shown)} of {len(matches)} templates. Raise the limit to see more."
        fig.supxlabel(note, fontsize=9)
        description += f" {note}"
    set_alt_text(fig, description)

    return _finish(fig, axes, show, savefig)


def grid(
    memes: Iterable[Meme | Sequence[str]],
    *,
    columns: int = 2,
    show: bool = False,
    savefig: SaveTarget | None = None,
) -> tuple[Figure, np.ndarray]:
    """Put several memes in one figure, without stretching them.

    Parameters
    ----------
    memes : iterable of Meme, tuple or list
        The memes, in reading order. A tuple or list holds what :func:`meme`
        takes: the template, and then the captions.
    columns : int, optional
        Memes per row (default: 2).
    show : bool, optional
        Whether to call :func:`matplotlib.pyplot.show` (default: ``False``).
    savefig : str, Path, file object, or None, optional
        Path to save the figure to, or an open file such as ``io.BytesIO()``.

    Returns
    -------
    fig : matplotlib.figure.Figure
        The figure with the memes.
    axes : numpy.ndarray of matplotlib.axes.Axes
        One axes per meme, in order.

    Raises
    ------
    TypeError
        If an entry is neither a :class:`Meme` nor a list or tuple.
    ValueError
        If there are no memes, or *columns* is less than 1.

    Examples
    --------
    >>> import memeplotlib as memes
    >>> fig, axes = memes.grid([
    ...     ("yodawg", "yo dawg I heard you like plots", "so I put subplots in your plot"),
    ...     memes.Meme("oprah", "you get a subplot", color="yellow"),
    ... ])
    """
    columns = index(columns)
    if columns < 1:
        raise ValueError("columns must be >= 1")
    entries = []
    for entry in memes:
        if not isinstance(entry, Meme | list | tuple) or not entry:
            raise TypeError(
                f"Each meme must be a Meme or a tuple such as "
                f'("buzz", "top", "bottom"), not {entry!r}.'
            )
        entries.append(entry if isinstance(entry, Meme) else Meme(*entry))
    if not entries:
        raise ValueError("There are no memes to show.")
    if savefig is not None:
        check_not_a_source(savefig, *(entry._get_template() for entry in entries))

    fig, axes = _draw_grid([entry._picture() for entry in entries], columns, _GRID_INCHES)
    for ax, entry in zip(axes, entries, strict=True):
        set_alt_text(ax, entry.alt_text)
    return _finish(fig, axes, show, savefig)


def preview(
    template: str,
    *,
    show: bool = False,
    savefig: SaveTarget | None = None,
) -> tuple[Figure, np.ndarray]:
    """Show where each caption of a template goes, next to a finished example.

    Parameters
    ----------
    template : str
        The ID of a memegen template, such as ``"db"``.
    show : bool, optional
        Whether to call :func:`matplotlib.pyplot.show` (default: ``False``).
    savefig : str, Path, file object, or None, optional
        Path to save the figure to, or an open file such as ``io.BytesIO()``.

    Returns
    -------
    fig : matplotlib.figure.Figure
        The figure with both pictures.
    axes : numpy.ndarray of matplotlib.axes.Axes
        The axes with the numbered captions, and the one with memegen's
        example. The second is missing if the template has no example.

    Raises
    ------
    TemplateNotFoundError
        If memegen doesn't know the template.

    Examples
    --------
    >>> import memeplotlib as memes
    >>> fig, axes = memes.preview("db")
    """
    found = _default_registry().get(template)
    count = found.lines_count
    numbers = [str(i + 1) for i in range(count)]
    entries = [Meme(found, *numbers)]
    labels = [f"{count} caption{'s' if count > 1 else ''}, in this order"]
    if any(found.example):
        entries.append(Meme(found, *found.example[:count]))
        labels.append("Example")

    fig, axes = _draw_grid([e._picture() for e in entries], len(entries), _GRID_INCHES, labels)
    fig.suptitle(f'"{found.id}": {found.name}', fontsize=11, parse_math=False)
    for ax, entry, label in zip(axes, entries, labels, strict=True):
        set_alt_text(ax, f"{label}: {entry.alt_text}")
    return _finish(fig, axes, show, savefig)
