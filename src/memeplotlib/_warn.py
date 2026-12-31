"""Messages about the caller's code: warnings that point at it, and what to write instead."""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

import numpy as np
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from collections.abc import Sequence

_PACKAGE_DIR = os.path.join(str(Path(__file__).parent), "")


def warn_user(message: str) -> None:
    """Emit a ``UserWarning`` located at the first stack frame outside memeplotlib.

    It then points at the user's ``meme()`` / ``Meme.render()`` call however
    deep in the rendering pipeline the problem was found.
    """
    stacklevel = 2  # level 2 is our caller, i.e. sys._getframe(1)
    frame = sys._getframe(1)
    while frame is not None and frame.f_code.co_filename.startswith(_PACKAGE_DIR):
        frame = frame.f_back  # type: ignore[assignment]
        stacklevel += 1
    warnings.warn(message, UserWarning, stacklevel=stacklevel)


def warn_dropped_lines(lines: Sequence[str], capacity: int, where: str) -> None:
    """Warn when non-empty caption lines have no slot to render into."""
    dropped = [line for line in lines[capacity:] if line]
    if dropped:
        warn_user(
            f"{where} has {capacity} caption slot(s); ignoring extra text: "
            f"{', '.join(repr(line) for line in dropped)}"
        )


def warn_ignored_options(options: dict[str, bool], backend: str) -> None:
    """Warn about options (name -> whether set) that *backend* can't apply."""
    ignored = [name for name, is_set in options.items() if is_set]
    if ignored:
        warn_user(f"{', '.join(ignored)} ignored: not supported by backend={backend!r}.")


def wrong_target(problem: str, target: object) -> str:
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
