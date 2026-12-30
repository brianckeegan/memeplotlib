"""Pillow-based meme renderer.

Used as the fallback path for the ``meme()`` dispatcher when the memegen
rendering API can't express the requested operation:

- The template is a custom local file or arbitrary URL (memegen has no
  rendered endpoint for it).
- The user supplied an explicit ``fontsize`` (memegen always auto-fits).
- The user supplied a non-default ``outline_color`` / ``outline_width``
  (memegen draws a hard-coded black stroke).
- The user supplied per-line overrides via ``Meme.line`` (memegen has no
  equivalent).

The rendered image is a NumPy RGBA array which the dispatcher then displays
in matplotlib via ``ax.imshow``.
"""

from __future__ import annotations

import functools
import math
import textwrap
from pathlib import Path
from typing import Any

import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.font_manager import get_font
from PIL import Image, ImageColor, ImageDraw, ImageFont

from memeplotlib._fonts import resolve_font
from memeplotlib._template import TextPosition
from memeplotlib._text import apply_style
from memeplotlib._warn import warn_user

_FIT_MIN_FONTSIZE = 8
_FIT_SHRINK_FACTOR = 0.92

# Stroke width scales with the fitted font size: each unit of
# ``outline_width`` adds 1/24 of the font size. The default
# ``outline_width=2.0`` gives size / 12, the same ratio memegen uses
# (``app/utils/images.py::get_stroke_width``), so large templates keep a
# legible outline instead of a fixed-pixel hairline.
_OUTLINE_FONTSIZE_DIVISOR = 24.0
_WRAP_BASE_CHARS = 28


@functools.lru_cache(maxsize=256)
def _load_font(font_path: Path, size: int) -> ImageFont.FreeTypeFont:
    """Load *font_path* at *size*, cached so fit loops don't re-parse the TTF."""
    return ImageFont.truetype(str(font_path), size=size)


# A 1x1 scratch canvas used only for text measurement. textbbox doesn't
# draw, so one shared instance is enough.
_MEASURE_DRAW = ImageDraw.Draw(Image.new("RGBA", (1, 1)))


def _text_bbox(
    font: ImageFont.FreeTypeFont, text: str, *, stroke: int = 0, align: str = "center"
) -> tuple[int, int, int, int]:
    """Pixel box ``(left, top, right, bottom)`` of *text*, outline included.

    ``left`` and ``top`` are offsets from the drawing origin and usually
    aren't zero: Pillow places the origin at the font's ascender line, above
    the visible glyphs.
    """
    left, top, right, bottom = _MEASURE_DRAW.multiline_textbbox(
        (0, 0), text, font=font, align=align, stroke_width=stroke
    )
    return math.floor(left), math.floor(top), math.ceil(right), math.ceil(bottom)


def _measure(font: ImageFont.FreeTypeFont, text: str, stroke: int = 0) -> tuple[int, int]:
    """Return ``(width, height)`` of *text* rendered with *font*."""
    left, top, right, bottom = _text_bbox(font, text, stroke=stroke)
    return right - left, bottom - top


def _wrap_for_box(
    text: str,
    font: ImageFont.FreeTypeFont,
    box_width: int,
    stroke: int = 0,
    break_words: bool = False,
) -> str:
    """Word-wrap *text* greedily to fit *box_width* in pixels.

    Words wider than the box are kept whole unless *break_words* is set.
    """
    if "\n" in text:
        return text

    # Estimate average char width to pick a starting wrap width, then refine.
    avg_w = max(1, _measure(font, "abcdefghijklmnopqrstuvwxyz")[0] // 26)
    chars_per_line = max(_WRAP_BASE_CHARS // 4, box_width // avg_w)

    def fill() -> str:
        return textwrap.fill(text, width=chars_per_line, break_long_words=break_words)

    wrapped = fill()

    # If still too wide, shrink wrap width until it fits.
    while chars_per_line > 4 and _measure(font, wrapped, stroke)[0] > box_width:
        chars_per_line = max(4, chars_per_line - 2)
        wrapped = fill()

    return wrapped


def _fit_font_to_box(
    text: str,
    font_path: Path,
    box: tuple[int, int],
    initial: int,
    outline_width: float = 0.0,
) -> tuple[ImageFont.FreeTypeFont, str]:
    """Shrink the font size until *text*, outline included, fits in *box*.

    Parameters
    ----------
    text : str
        Text to render (already style-transformed).
    font_path : pathlib.Path
        Path to the font file.
    box : tuple of (int, int)
        Available ``(width, height)`` in pixels.
    initial : int
        Starting font size in pixels.
    outline_width : float, optional
        Outline width setting (see :func:`_stroke_width`).

    Returns
    -------
    tuple
        ``(font, wrapped_text)``. The text may overflow *box* only at the
        minimum font size.
    """
    box_w, box_h = box
    size = max(_FIT_MIN_FONTSIZE, int(initial))
    while True:
        font = _load_font(font_path, size)
        stroke = _stroke_width(size, outline_width)
        # Shrink rather than split a long word, until shrinking runs out.
        at_minimum = size <= _FIT_MIN_FONTSIZE
        wrapped = _wrap_for_box(text, font, box_w, stroke, break_words=at_minimum)
        w, h = _measure(font, wrapped, stroke)
        if at_minimum or (w <= box_w and h <= box_h):
            return font, wrapped
        size = max(_FIT_MIN_FONTSIZE, int(size * _FIT_SHRINK_FACTOR))


def warn_unfittable(text: str) -> None:
    """Warn that caption *text* overflows its box even at the minimum font size."""
    preview = text if len(text) <= 40 else text[:37] + "..."
    warn_user(
        f"Caption {preview!r} does not fit its text box even at the minimum "
        f"font size; it may be unreadable. Shorten the text or use a template "
        f"with more room."
    )


def _warn_missing_characters(text: str, font_path: Path) -> None:
    """Warn about characters that *font_path* would draw as empty boxes."""
    font = get_font(font_path)
    missing = [
        c for c in dict.fromkeys(text) if not c.isspace() and not font.get_char_index(ord(c))
    ]
    if missing:
        warn_user(
            f"The font {font.family_name!r} has no {', '.join(map(repr, missing))}; "
            f"a box appears instead. Choose a font that has it."
        )


def _to_rgba(color: Any) -> tuple[int, ...]:
    """Resolve any matplotlib or Pillow color spec to an 8-bit RGBA tuple."""
    try:
        return tuple(round(255 * channel) for channel in to_rgba(color))
    except ValueError:
        # Forms only Pillow knows, such as "rgb(...)" and "hsl(...)".
        rgba = ImageColor.getcolor(str(color), "RGBA")
        return rgba if isinstance(rgba, tuple) else (rgba,)


def _stroke_width(font_size: float, outline_width: float) -> int:
    """Stroke width in pixels for *font_size*, scaled by *outline_width*."""
    if outline_width <= 0:
        return 0
    return max(1, int(round(font_size * outline_width / _OUTLINE_FONTSIZE_DIVISOR)))


def _draw_caption(
    img: Image.Image,
    text: str,
    pos: TextPosition,
    *,
    font: str,
    color: Any,
    outline_color: Any,
    outline_width: float,
    fontsize: float | None,
    style: str,
) -> None:
    """Draw a single caption onto *img* in-place."""
    if not text:
        return

    display_text = apply_style(text, style)

    img_w, img_h = img.size
    box_w = max(1, int(round(pos.scale_x * img_w)))
    box_h = max(1, int(round(pos.scale_y * img_h)))
    box_x = int(round(pos.anchor_x * img_w))
    box_y = int(round(pos.anchor_y * img_h))

    initial_size = (
        int(round(fontsize)) if fontsize is not None else max(_FIT_MIN_FONTSIZE, box_h // 2)
    )

    _, font_path = resolve_font(font)
    _warn_missing_characters(display_text, font_path)
    pil_font, wrapped = _fit_font_to_box(
        display_text, font_path, (box_w, box_h), initial=initial_size, outline_width=outline_width
    )

    align = pos.align if pos.align in ("left", "right") else "center"
    stroke = _stroke_width(pil_font.size, outline_width)
    left, top, right, bottom = _text_bbox(pil_font, wrapped, stroke=stroke, align=align)
    text_w, text_h = right - left, bottom - top
    if text_w > box_w or text_h > box_h:
        warn_unfittable(text)

    if align == "left":
        text_x = box_x
    elif align == "right":
        text_x = box_x + box_w - text_w
    else:
        text_x = box_x + (box_w - text_w) // 2
    text_y = box_y + (box_h - text_h) // 2

    draw = ImageDraw.Draw(img)
    draw.multiline_text(
        # Drawing starts at the origin, not at the visible text's corner.
        (text_x - left, text_y - top),
        wrapped,
        font=pil_font,
        fill=_to_rgba(color),
        stroke_width=stroke,
        stroke_fill=_to_rgba(outline_color),
        align=align,
    )


def render_pillow(
    image: np.ndarray,
    lines: list[str],
    positions: list[TextPosition],
    *,
    font: str,
    color: str,
    outline_color: str,
    outline_width: float,
    fontsize: float | None,
    style: str,
    per_line_overrides: dict[int, dict[str, object]] | None = None,
) -> np.ndarray:
    """Composite caption text onto *image* using Pillow.

    Parameters
    ----------
    image : numpy.ndarray
        Background image as an RGBA array of shape ``(H, W, 4)``.
    lines : list of str
        Caption text per slot.
    positions : list of TextPosition
        Caption box per slot.
    font, color, outline_color, outline_width, fontsize, style :
        Default styling used for every slot unless overridden.
    per_line_overrides : dict, optional
        Mapping of ``line_index → {field: value}`` to override styling
        on a per-slot basis. Supported fields: ``font``, ``color``,
        ``fontsize``, ``position``, ``outline_color``, ``outline_width``,
        ``style``.

    Returns
    -------
    numpy.ndarray
        New RGBA image with captions drawn on top.
    """
    overrides = per_line_overrides or {}
    img = Image.fromarray(image).convert("RGBA")

    for i, text in enumerate(lines):
        if not text:
            continue
        if i >= len(positions):
            break

        line_override = overrides.get(i, {})
        eff_font = str(line_override.get("font", font))
        eff_color = line_override.get("color", color)
        raw_fs = line_override.get("fontsize", fontsize)
        eff_fontsize: float | None = None if raw_fs is None else float(raw_fs)  # type: ignore[arg-type]
        pos_override = line_override.get("position")
        eff_pos = pos_override if isinstance(pos_override, TextPosition) else positions[i]
        eff_outline_color = line_override.get("outline_color", outline_color)
        raw_ow = line_override.get("outline_width", outline_width)
        eff_outline_width = float(raw_ow)  # type: ignore[arg-type]
        eff_style = str(line_override.get("style", style))

        _draw_caption(
            img,
            text,
            eff_pos,
            font=eff_font,
            color=eff_color,
            outline_color=eff_outline_color,
            outline_width=eff_outline_width,
            fontsize=eff_fontsize,
            style=eff_style,
        )

    return np.array(img)
