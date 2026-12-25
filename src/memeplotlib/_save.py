"""Saving figures: one place for output paths, defaults and alt text metadata."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import matplotlib as mpl

from memeplotlib._alt import savefig_metadata

if TYPE_CHECKING:
    from matplotlib.figure import Figure


def output_path(path: str | Path) -> Path:
    """Return the file ``savefig`` really writes for *path*.

    Expands ``~`` and, like matplotlib, adds the default format's suffix to
    a name that has none.
    """
    out = Path(path).expanduser()
    if out.suffix not in ("", "."):  # Python 3.14+ calls the "." of "out." a suffix
        return out
    return out.with_name(f"{out.name.rstrip('.')}.{mpl.rcParams['savefig.format']}")


def save_figure(fig: Figure, path: str | Path, alt_text: str | None, **kwargs: Any) -> Path:
    """Save *fig* without borders, embedding *alt_text*; return the file written.

    Entries in *kwargs* (including those inside ``metadata``) take
    precedence over the defaults.
    """
    fmt = kwargs.get("format")
    out = output_path(path) if fmt is None else Path(path).expanduser()
    metadata = {**savefig_metadata(out, alt_text, fmt), **(kwargs.pop("metadata", None) or {})}
    if metadata:
        kwargs["metadata"] = metadata
    fig.savefig(str(out), **{"bbox_inches": "tight", "pad_inches": 0, **kwargs})
    return out
