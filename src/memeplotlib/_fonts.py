"""Font lookup shared by the Pillow and matplotlib backends.

Both use matplotlib's font manager, which already indexes the system and
user font directories on every platform, so a font name means the same
thing whichever backend draws the caption.
"""

from __future__ import annotations

import threading
from pathlib import Path

from matplotlib.font_manager import FontProperties, findfont, fontManager, weight_dict

from memeplotlib._warn import warn_user

_FONTS_DIR = Path(__file__).parent / "fonts"

_FALLBACK_FAMILY = "Anton"  # bundled; close to Impact

# User-friendly font name -> font family name.
_FONT_MAP = {
    "impact": "Impact",
    "arial": "Arial",
    "comic": "Comic Sans MS",
    "times": "Times New Roman",
    "courier": "Courier New",
}

_bundled_font_registered = False
_font_lock = threading.Lock()


def _register_bundled_fonts() -> None:
    """Register bundled fonts with matplotlib's font manager (once)."""
    global _bundled_font_registered
    with _font_lock:
        if not _bundled_font_registered:
            for font_path in _FONTS_DIR.glob("*.ttf"):
                fontManager.addfont(str(font_path))
            _bundled_font_registered = True


def _lookup(font: str) -> tuple[str, str] | None:
    """Return ``(family, path)`` of an installed font, or ``None``."""
    family = _FONT_MAP.get(font.lower(), font)
    try:
        # matplotlib caches both hits and misses.
        return family, str(findfont(FontProperties(family=family), fallback_to_default=False))
    except ValueError:
        pass
    # Not a family name; accept a font file's name too ("Roboto-Bold").
    for entry in fontManager.ttflist:
        if Path(entry.fname).stem.lower() == font.lower():
            return entry.name, entry.fname
    return None


def caption_weight(family: str) -> str:
    """Return ``"bold"`` if *family* has a bold font installed, else ``"normal"``.

    Asking matplotlib for a weight that a font lacks prints a message for every
    new font size. Display fonts such as Anton have only one weight.
    """
    for entry in fontManager.ttflist:
        if entry.name == family:
            weight = entry.weight
            if (weight_dict[weight] if isinstance(weight, str) else weight) >= 600:
                return "bold"
    return "normal"


def resolve_font(font: str) -> tuple[str, Path]:
    """Find *font*, falling back to the bundled Anton font.

    Parameters
    ----------
    font : str
        Friendly name (e.g. ``"impact"``, ``"comic"``), font family name, or
        font file name without its extension.

    Returns
    -------
    tuple of (str, pathlib.Path)
        The font family name and the path of its font file.
    """
    _register_bundled_fonts()
    found = _lookup(font)
    if found is None:
        # Anton is the intended stand-in for Impact, so that swap is silent.
        if font.lower() != "impact":
            warn_user(
                f"Font {font!r} not found. Using the bundled {_FALLBACK_FAMILY} font instead. "
                f"Install {font!r} for best results."
            )
        found = _lookup(_FALLBACK_FAMILY)
    if found is None:
        raise FileNotFoundError(
            f"Could not find font {font!r}, and the bundled {_FALLBACK_FAMILY} font is "
            f"missing from {_FONTS_DIR}; this installation of memeplotlib is incomplete."
        )
    family, path = found
    return family, Path(path)
