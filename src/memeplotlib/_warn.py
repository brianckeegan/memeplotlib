"""Warnings attributed to the caller's code rather than to memeplotlib."""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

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
