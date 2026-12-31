"""Saving figures: one place for output paths, defaults and alt text metadata."""

from __future__ import annotations

import os
from pathlib import Path
from typing import IO, TYPE_CHECKING, Any, TypeAlias

import matplotlib as mpl

from memeplotlib._alt import savefig_metadata
from memeplotlib._backends.memegen import fetch_animation

if TYPE_CHECKING:
    from matplotlib.figure import Figure

    from memeplotlib._template import Template


# What savefig= accepts: the name of a file, or an open file such as io.BytesIO().
SaveTarget: TypeAlias = "str | Path | IO[bytes]"


def output_path(path: str | Path) -> Path:
    """Return the file ``savefig`` really writes for *path*.

    Expands ``~`` and, like matplotlib, adds the default format's suffix to
    a name that has none.
    """
    out = Path(path).expanduser()
    if out.suffix not in ("", "."):  # Python 3.14+ calls the "." of "out." a suffix
        return out
    return out.with_name(f"{out.name.rstrip('.')}.{mpl.rcParams['savefig.format']}")


def check_not_a_source(path: SaveTarget, *templates: Template) -> None:
    """Raise ``ValueError`` if saving to *path* would replace a picture used in the meme."""
    if not isinstance(path, str | os.PathLike):
        return
    out = output_path(path)
    for template in templates:
        # Web addresses and pictures from memory never exist as files.
        source = Path(template.image_url or "/")
        if not template.is_memegen and out.is_file() and _same_file(out, source):
            raise ValueError(
                f"Saving as {str(path)!r} would replace your own picture. "
                f"Choose another file name."
            )


def _same_file(first: Path, second: Path) -> bool:
    try:
        return first.samefile(second)
    except OSError:
        return False


def save_figure(fig: Figure, path: SaveTarget, alt_text: str | None, **kwargs: Any) -> None:
    """Save *fig* without borders, embedding *alt_text*.

    Entries in *kwargs* (including those inside ``metadata``) take
    precedence over the defaults. An animated meme saved in its own format is
    written as memegen made it, because a figure holds only one frame. An open file
    has no name to tell its format, so it gets the animation unless *kwargs* names
    another format.
    """
    fmt = kwargs.get("format")
    metadata = kwargs.pop("metadata", None) or {}
    if isinstance(path, str | os.PathLike):
        out = output_path(path) if fmt is None else Path(path).expanduser()
        animation = fetch_animation(fig, out.suffix) if fmt is None else None
        if animation is not None:
            out.write_bytes(animation)
            return
        metadata = {**savefig_metadata(out, alt_text, fmt), **metadata}
    else:
        animation = fetch_animation(fig, None if fmt is None else f".{fmt}")
        if animation is not None:
            path.write(animation)
            return
        fmt = fmt or mpl.rcParams["savefig.format"]
        metadata = {**savefig_metadata("", alt_text, fmt), **metadata}
    if metadata:
        kwargs["metadata"] = metadata
    target = str(out) if isinstance(path, str | os.PathLike) else path
    fig.savefig(target, **{"bbox_inches": "tight", "pad_inches": 0, **kwargs})
