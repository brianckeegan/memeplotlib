"""Find fonts for the characters that a caption's own font doesn't have."""

from __future__ import annotations

import contextlib
import functools
import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path

from matplotlib import get_data_path
from matplotlib.font_manager import (
    FontEntry,
    findSystemFonts,
    fontManager,
    get_font,
    weight_dict,
)

# Characters that are emoji on their own, below U+1F000. The others there, such as
# "❤", are plain symbols unless U+FE0F follows.
_EMOJI = (
    "\u231a\u231b\u23e9-\u23ec\u23f0\u23f3\u25fd\u25fe\u2614\u2615\u2648-\u2653\u267f\u2693"
    "\u26a1\u26aa\u26ab\u26bd\u26be\u26c4\u26c5\u26ce\u26d4\u26ea\u26f2\u26f3\u26f5\u26fa\u26fd"
    "\u2705\u270a\u270b\u2728\u274c\u274e\u2753-\u2755\u2757\u2795-\u2797\u27b0\u27bf"
    "\u2b1b\u2b1c\u2b50\u2b55\U0001f000-\U0001faff"
)
_FLAG = "[\U0001f1e6-\U0001f1ff]{2}"
# Skin tones, accents and joiners that change the character before them.
_MODIFIER = "[\u0300-\u036f\u20e3\ufe00-\ufe0f\U0001f3fb-\U0001f3ff\U000e0020-\U000e007f]"
_COLOR_EXTRAS = re.compile("[\u20e3\ufe00-\ufe0f\U0001f3fb-\U0001f3ff\U000e0020-\U000e007f]")
# One visible symbol, which may be several characters: a flag, or a family of emoji
# held together by U+200D.
_SYMBOL = re.compile(f"{_FLAG}|.{_MODIFIER}*(?:\u200d.{_MODIFIER}*)*", re.DOTALL)
_EMOJI_SYMBOL = re.compile(f"[{_EMOJI}]|.\ufe0f")

# Color emoji fonts of Linux, macOS and Windows. matplotlib doesn't list the first two.
_EMOJI_FONT_FILES = ("notocoloremoji.ttf", "apple color emoji.ttc", "seguiemj.ttf")


def split_symbols(text: str) -> list[str]:
    """Split *text* into visible symbols, keeping combined emoji in one piece."""
    return _SYMBOL.findall(text)


def is_emoji(symbol: str) -> bool:
    """Whether *symbol*, from :func:`split_symbols`, is shown in color."""
    return _EMOJI_SYMBOL.match(symbol) is not None


def without_color(text: str) -> str:
    """Return *text* without skin tones, frames and other extras of color emoji.

    Fonts with letters and one-color symbols would draw them as separate boxes.
    """
    return _COLOR_EXTRAS.sub("", text)


def is_wide(text: str) -> bool:
    """Whether *text* has Chinese, Japanese or Korean, which needs no spaces to wrap."""
    return any(unicodedata.east_asian_width(c) in "WF" and c.isalpha() for c in text)


def _needs_glyph(char: str) -> bool:
    return unicodedata.category(char) not in ("Cf", "Cc", "Zs", "Zl", "Zp")


def missing_characters(text: str, font_path: str | Path) -> list[str]:
    """Return the characters of *text* that the font can't draw."""
    font = get_font(str(font_path))
    return [c for c in dict.fromkeys(text) if _needs_glyph(c) and not font.get_char_index(ord(c))]


def box_font() -> Path:
    """Return a font that draws a plain box for characters it lacks.

    Mona Sans draws a cat instead, the logo of the company that made it.
    """
    return Path(get_data_path(), "fonts", "ttf", "DejaVuSans.ttf")


@functools.lru_cache(maxsize=1)
def emoji_font() -> Path | None:
    """Return the system's color emoji font, or ``None`` if it has none.

    Pillow can draw with it. Older versions of matplotlib can't even open it.
    """
    for path in map(Path, findSystemFonts()):
        if path.name.lower() in _EMOJI_FONT_FILES:
            return path
    return None


def _preference(entry: FontEntry) -> tuple[bool, bool, bool, int, str]:
    """Sort key that puts bold, upright, plain fonts first."""
    name = entry.name.lower()
    weight = weight_dict[entry.weight] if isinstance(entry.weight, str) else entry.weight
    return (
        name != "dejavu sans",  # comes with matplotlib, and has many alphabets
        entry.style != "normal",
        any(word in name for word in ("serif", "mono", "unifont", "stix")),
        abs(weight - weight_dict["bold"]),
        entry.fname,
    )


@functools.lru_cache(maxsize=1)
def _find_new_fonts() -> list[FontEntry]:
    """Return fonts that were installed after matplotlib made its list of fonts.

    matplotlib keeps that list between sessions, and updates it only when it can't
    find a font by name.
    """
    count = len(fontManager.ttflist)
    known = {Path(entry.fname) for entry in fontManager.ttflist}
    for path in map(Path, findSystemFonts()):
        if path not in known and path.name.lower() not in _EMOJI_FONT_FILES:
            with contextlib.suppress(Exception):  # a font that matplotlib can't read
                fontManager.addfont(path)
    return fontManager.ttflist[count:]


@functools.lru_cache(maxsize=256)
def _best_font(characters: frozenset[str]) -> FontEntry | None:
    """Return the installed font that has the most of *characters*."""
    best, count = _best_of(fontManager.ttflist, characters)
    if count < len(characters):
        new, new_count = _best_of(_find_new_fonts(), characters)
        if new_count > count:
            best = new
    return best


def _best_of(
    entries: Iterable[FontEntry], characters: frozenset[str]
) -> tuple[FontEntry | None, int]:
    """Return the font that has the most of *characters*, and how many it has."""
    best, best_count = None, 0
    for entry in sorted(entries, key=_preference):
        # Has a placeholder for every character there is.
        if "last resort" in entry.name.lower() or "lastresort" in entry.name.lower():
            continue
        try:
            count = len(characters) - len(missing_characters("".join(characters), entry.fname))
        except (OSError, RuntimeError):
            continue  # a font that was removed or that FreeType can't read
        if count > best_count:
            best, best_count = entry, count
        if best_count == len(characters):
            break
    return best, best_count


def is_right_to_left(text: str) -> bool:
    """Return whether *text* has letters that are written from right to left."""
    return any(unicodedata.bidirectional(char) in ("R", "AL") for char in text)


def _alphabet(char: str) -> str:
    """Return ``"GREEK"``, ``"CJK"`` and so on, the first word of the character's name."""
    return unicodedata.name(char, "").partition(" ")[0]


def stand_in_fonts(text: str, font_path: str | Path) -> list[FontEntry]:
    """Return installed fonts that have the characters which *font_path* lacks.

    Parameters
    ----------
    text : str
        The text to draw.
    font_path : str or Path
        The font chosen for it.

    Returns
    -------
    list of FontEntry
        Fonts to try in this order. Empty if none is needed or none helps.
    """
    fonts: list[FontEntry] = []
    missing = missing_characters(text, font_path)
    while missing:
        # One alphabet at a time: a font for all of them at once is rarely a good one.
        alphabet = [c for c in missing if _alphabet(c) == _alphabet(missing[0])]
        entry = _best_font(frozenset(alphabet))
        if entry is not None and entry not in fonts:
            fonts.append(entry)
        missing = [c for c in missing if c not in alphabet]
        if entry is not None:
            missing = missing_characters("".join(missing), entry.fname)
    return fonts
