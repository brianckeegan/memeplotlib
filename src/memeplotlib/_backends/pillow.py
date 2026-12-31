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
import re
import textwrap
from pathlib import Path
from typing import Any

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import to_rgba
from matplotlib.figure import Figure
from PIL import Image, ImageColor, ImageDraw, ImageFont, features

from memeplotlib._cache import TemplateCache
from memeplotlib._fallback import (
    box_font,
    emoji_font,
    is_emoji,
    is_right_to_left,
    is_wide,
    missing_characters,
    split_symbols,
    stand_in_fonts,
    without_color,
)
from memeplotlib._fonts import resolve_font
from memeplotlib._layout import figure_for_image
from memeplotlib._template import Template, TextPosition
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

# The white bar of layout="top": its width in letters of the default size, and
# the margin around the text as a share of the font size.
BAR_WIDTH_PER_FONTSIZE = 14.0
BAR_PADDING = 0.5
_MAX_FONTSIZE = 5000  # Pillow fails at some size above this


@functools.lru_cache(maxsize=256)
def load_font(font_path: Path, size: int) -> ImageFont.FreeTypeFont:
    """Load *font_path* at *size*, cached so fit loops don't re-parse the TTF."""
    return ImageFont.truetype(str(font_path), size=size)


# Color emoji fonts hold pictures in a few fixed sizes, which differ by system.
_EMOJI_SIZES = (109, 160, 136, 128, 96, 64)


@functools.lru_cache(maxsize=1)
def _load_emoji_font() -> ImageFont.FreeTypeFont | None:
    path = emoji_font()
    for size in _EMOJI_SIZES if path is not None else ():
        try:
            return ImageFont.truetype(str(path), size=size)
        except OSError:
            continue
    return None


class MixedFont:
    """A font that borrows the characters it lacks from other fonts.

    Offers what this module needs of :class:`PIL.ImageFont.FreeTypeFont`, which
    can't do this. Use :func:`caption_font` to get one only where it is needed.
    """

    def __init__(self, font_path: Path, size: int, stand_ins: list[Path]) -> None:
        self.size = size
        self._paths = [font_path, *stand_ins]
        self._fonts = [load_font(path, size) for path in self._paths]
        self._emoji = _load_emoji_font()
        self._ascent = max(font.getmetrics()[0] for font in self._fonts)
        self._line_height = max(sum(font.getmetrics()) for font in self._fonts)

    def _font_for(self, symbol: str) -> ImageFont.FreeTypeFont:
        if self._emoji is not None and is_emoji(symbol):
            return self._emoji
        for path, font in zip(self._paths, self._fonts, strict=True):
            if not missing_characters(symbol, path):
                return font
        return load_font(box_font(), self.size)

    def _runs(self, line: str) -> list[tuple[str, ImageFont.FreeTypeFont]]:
        """Split *line* into pieces that one font can draw."""
        runs: list[tuple[str, ImageFont.FreeTypeFont]] = []
        for part in re.split(r"(\s+)", line):
            if part.isspace():
                runs.append((part, self._fonts[0]))
                continue
            for symbol in split_symbols(part):
                if self._emoji is None or not is_emoji(symbol):
                    symbol = without_color(symbol)
                if not symbol:
                    continue
                font = self._font_for(symbol)
                if runs and runs[-1][1] is font:
                    runs[-1] = (runs[-1][0] + symbol, font)
                elif (
                    len(runs) > 1
                    and runs[-1][0].isspace()
                    and runs[-2][1] is font
                    and font is not self._emoji
                ):
                    # Words of one alphabet stay together, which keeps a
                    # right-to-left sentence in order.
                    space, _ = runs.pop()
                    runs[-1] = (runs[-1][0] + space + symbol, font)
                else:
                    runs.append((symbol, font))
        return runs

    def _scale(self, font: ImageFont.FreeTypeFont) -> float:
        return self.size / font.size if font is self._emoji else 1.0

    def getlength(self, text: str) -> float:
        """Return the width of one line of text in pixels."""
        return sum(font.getlength(run) * self._scale(font) for run, font in self._runs(text))

    def _layout(
        self, text: str, align: str
    ) -> list[tuple[float, float, str, ImageFont.FreeTypeFont]]:
        """Return ``(x, baseline, text, font)`` for every piece of *text*."""
        lines = text.split("\n")
        widths = [self.getlength(line) for line in lines]
        share = {"left": 0.0, "right": 1.0}.get(align, 0.5)
        placed: list[tuple[float, float, str, ImageFont.FreeTypeFont]] = []
        for i, (line, width) in enumerate(zip(lines, widths, strict=True)):
            x = (max(widths) - width) * share
            baseline = self._ascent + i * self._line_height
            for run, font in self._runs(line):
                placed.append((x, baseline, run, font))
                x += font.getlength(run) * self._scale(font)
        return placed

    def getbbox(self, text: str, align: str, stroke: int) -> tuple[float, float, float, float]:
        """Return the box around *text* relative to where it is drawn."""
        boxes = []
        for x, y, run, font in self._layout(text, align):
            scale = self._scale(font)
            box = font.getbbox(run, anchor="ls", stroke_width=0 if font is self._emoji else stroke)
            boxes.append(
                [offset + scale * edge for offset, edge in zip((x, y, x, y), box, strict=True)]
            )
        lefts, tops, rights, bottoms = zip(*boxes, strict=True)
        return min(lefts), min(tops), max(rights), max(bottoms)

    def draw(
        self,
        img: Image.Image,
        origin: tuple[float, float],
        text: str,
        *,
        fill: tuple[int, ...],
        stroke: int,
        stroke_fill: tuple[int, ...],
        align: str,
    ) -> None:
        """Draw *text* on *img*."""
        draw = ImageDraw.Draw(img)
        placed = [
            ((origin[0] + x, origin[1] + y), run, font)
            for x, y, run, font in self._layout(text, align)
        ]
        letters = [piece for piece in placed if piece[2] is not self._emoji]
        if stroke:
            # First, so that no outline covers the letter before it.
            for xy, run, font in letters:
                draw.text(xy, run, stroke_fill, font, "ls", stroke_width=stroke)
        for xy, run, font in letters:
            draw.text(xy, run, fill, font, "ls")
        for xy, run, font in placed:
            if font is self._emoji:
                self._paste_emoji(img, xy, run, font)

    def _paste_emoji(
        self,
        img: Image.Image,
        xy: tuple[float, float],
        run: str,
        font: ImageFont.FreeTypeFont,
    ) -> None:
        left, top, right, bottom = font.getbbox(run, anchor="ls")
        picture = Image.new("RGBA", (math.ceil(right - left), math.ceil(bottom - top)))
        ImageDraw.Draw(picture).text(
            (-left, -top), run, font=font, anchor="ls", embedded_color=True
        )
        scale = self._scale(font)
        width, height = (max(1, round(side * scale)) for side in picture.size)
        picture = picture.resize((width, height), Image.Resampling.LANCZOS)
        corner = (round(xy[0] + left * scale), round(xy[1] + top * scale))
        # Pasting RGB keeps the image opaque where the emoji's edge is not.
        img.paste(picture.convert("RGB"), corner, picture.getchannel("A"))


Font = ImageFont.FreeTypeFont | MixedFont


def _letters(text: str) -> str:
    """Return the part of *text* that a color emoji font doesn't draw."""
    if _load_emoji_font() is None:
        return without_color(text)
    return "".join(symbol for symbol in split_symbols(text) if not is_emoji(symbol))


def caption_font(font_path: Path, size: int, text: str) -> Font:
    """Load *font_path* at *size*, with stand-ins if *text* needs them."""
    letters = _letters(text)
    if letters == text and not missing_characters(text, font_path):
        return load_font(font_path, size)
    return MixedFont(font_path, size, [Path(e.fname) for e in stand_in_fonts(letters, font_path)])


def _warn_backward(text: str) -> None:
    """Warn if Pillow draws *text* in the wrong direction on this computer."""
    # Pillow needs two libraries to put such text in order: raqm and FriBiDi. This
    # is False if either is missing, which is usual on Windows.
    if is_right_to_left(text) and not features.check("raqm"):
        warn_user(
            "Pillow draws right-to-left text, such as Hebrew and Arabic, backward on this "
            "computer. Install matplotlib 3.11 or later, and add backend='matplotlib'."
        )


def _warn_missing_characters(text: str, font_path: Path) -> None:
    """Warn about characters that no installed font has."""
    letters = _letters(text)
    missing = missing_characters(letters, font_path)
    for entry in stand_in_fonts(letters, font_path):
        missing = missing_characters("".join(missing), entry.fname)
    if missing:
        warn_user(
            f"None of your fonts has {', '.join(map(repr, missing))}; "
            f"a box appears instead. Install a font that has it."
        )


def _draw_text(
    img: Image.Image,
    origin: tuple[float, float],
    text: str,
    font: Font,
    *,
    fill: tuple[int, ...],
    stroke: int,
    stroke_fill: tuple[int, ...],
    align: str,
) -> None:
    """Draw wrapped *text*, which :func:`_text_bbox` measures."""
    if isinstance(font, MixedFont):
        font.draw(
            img, origin, text, fill=fill, stroke=stroke, stroke_fill=stroke_fill, align=align
        )
        return
    ImageDraw.Draw(img).multiline_text(
        origin,
        text,
        font=font,
        fill=fill,
        stroke_width=stroke,
        stroke_fill=stroke_fill,
        align=align,
    )


# A 1x1 scratch canvas used only for text measurement. textbbox doesn't
# draw, so one shared instance is enough.
_MEASURE_DRAW = ImageDraw.Draw(Image.new("RGBA", (1, 1)))


def _text_bbox(
    font: Font, text: str, *, stroke: int = 0, align: str = "center"
) -> tuple[int, int, int, int]:
    """Pixel box ``(left, top, right, bottom)`` of *text*, outline included.

    ``left`` and ``top`` are offsets from the drawing origin and usually
    aren't zero: Pillow places the origin at the font's ascender line, above
    the visible glyphs.
    """
    left, top, right, bottom = (
        font.getbbox(text, align, stroke)
        if isinstance(font, MixedFont)
        else _MEASURE_DRAW.multiline_textbbox(
            (0, 0), text, font=font, align=align, stroke_width=stroke
        )
    )
    return math.floor(left), math.floor(top), math.ceil(right), math.ceil(bottom)


def _measure(font: Font, text: str, stroke: int = 0) -> tuple[int, int]:
    """Return ``(width, height)`` of *text* rendered with *font*."""
    left, top, right, bottom = _text_bbox(font, text, stroke=stroke)
    return right - left, bottom - top


def _wrap_for_box(
    text: str,
    font: Font,
    box_width: int,
    stroke: int = 0,
    break_words: bool = False,
) -> str:
    """Word-wrap *text* greedily to fit *box_width* in pixels.

    Words wider than the box are kept whole unless *break_words* is set.
    """
    if "\n" in text:
        return text
    break_words = break_words or is_wide(text)

    # Estimate average char width to pick a starting wrap width, then refine.
    avg_w = max(1, _measure(font, "abcdefghijklmnopqrstuvwxyz")[0] // 26)
    chars_per_line = max(_WRAP_BASE_CHARS // 4, box_width // avg_w)

    def fill() -> str:
        return textwrap.fill(text, width=chars_per_line, break_long_words=break_words)

    wrapped = fill()

    def is_too_wide() -> bool:
        # One long line is quicker to measure than the whole text.
        longest = max(wrapped.split("\n"), key=len)
        return (
            font.getlength(longest) > box_width + font.size
            or _measure(font, wrapped, stroke)[0] > box_width
        )

    # If still too wide, shrink wrap width until it fits.
    while chars_per_line > 4 and is_too_wide():
        chars_per_line = max(4, chars_per_line - 2)
        wrapped = fill()

    return wrapped


def wrap_paragraph(text: str, font: Font, width: int) -> str:
    """Fill lines with as many words as fit in *width*, keeping line breaks.

    Only words that are wider than a whole line are split.
    """
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split():
            longer = f"{line} {word}" if line else word
            if font.getlength(longer) <= width:
                line = longer
                continue
            if line:
                lines.append(line)
            while len(word) > 1:
                # Find the most characters that fit, but at least one. Doubling the
                # number avoids measuring all of a long text for every line.
                end, too_many = 1, 2
                while too_many < len(word) and font.getlength(word[:too_many]) <= width:
                    end, too_many = too_many, too_many * 2
                if too_many >= len(word):
                    if font.getlength(word) <= width:
                        break
                    too_many = len(word)
                while too_many - end > 1:
                    middle = (end + too_many) // 2
                    if font.getlength(word[:middle]) <= width:
                        end = middle
                    else:
                        too_many = middle
                lines.append(word[:end])
                word = word[end:]
            line = word
        lines.append(line)
    return "\n".join(lines)


def _is_too_long(text: str, font: Font, box: tuple[int, int]) -> bool:
    """Tell quickly that *text* can't fit in *box*, however it is wrapped.

    Wrapping a long caption to find that out takes much longer. ``False`` means
    that it may fit.
    """
    width, height = box
    slack = font.size  # letters may be a little narrower than the space they take
    if "\n" in text:
        return font.getlength(max(text.split("\n"), key=len)) > width + slack
    words = text.split() or [""]
    if not is_wide(text) and font.getlength(max(words, key=len)) > width + slack:
        return True
    # The start of a very long text is enough to tell.
    lines = font.getlength("".join(words)[:2000]) // (width + slack)
    # Lines are never closer together than two thirds of the font size.
    return (lines - 1) * font.size * 2 / 3 > height


def _fit_font_to_box(
    text: str,
    font_path: Path,
    box: tuple[int, int],
    initial: int,
    outline_width: float = 0.0,
) -> tuple[Font, str]:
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
    # No letter is wide enough to need more than this.
    size = max(_FIT_MIN_FONTSIZE, int(min(initial, _MAX_FONTSIZE)))
    while True:
        font = caption_font(font_path, size, text)
        stroke = _stroke_width(size, outline_width)
        # Shrink rather than split a long word, until shrinking runs out.
        at_minimum = size <= _FIT_MIN_FONTSIZE
        if at_minimum or not _is_too_long(text, font, box):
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
    _warn_backward(display_text)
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

    _draw_text(
        img,
        # Drawing starts at the origin, not at the visible text's corner.
        (text_x - left, text_y - top),
        wrapped,
        pil_font,
        fill=_to_rgba(color),
        stroke=stroke,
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


def render_caption_bar(
    image: np.ndarray,
    lines: list[str],
    *,
    font: str,
    color: str,
    outline_color: str,
    outline_width: float,
    fontsize: float | None,
    style: str,
    per_line_overrides: dict[int, dict[str, object]] | None = None,
) -> np.ndarray:
    """Put *lines* in a white bar on top of *image*, as tall as they need.

    Parameters
    ----------
    image : numpy.ndarray
        Background image as an RGBA array of shape ``(H, W, 4)``.
    lines : list of str
        Captions, written one below the other.
    font, color, outline_color, outline_width, fontsize, style :
        Default styling used for every caption unless overridden.
    per_line_overrides : dict, optional
        As for :func:`render_pillow`; ``position`` has no effect.

    Returns
    -------
    numpy.ndarray
        New, taller RGBA image.
    """
    width = image.shape[1]
    base_size = fontsize if fontsize is not None else width / BAR_WIDTH_PER_FONTSIZE
    margin = min(max(1, round(base_size * BAR_PADDING)), width // 4)

    paragraphs = []
    y = margin
    for i, line in enumerate(lines):
        if not line:
            continue
        options: dict[str, Any] = {
            "font": font,
            "color": color,
            "outline_color": outline_color,
            "outline_width": outline_width,
            "fontsize": base_size,
            "style": style,
            **(per_line_overrides or {}).get(i, {}),
        }
        _, font_path = resolve_font(options["font"])
        text = apply_style(line, options["style"])
        _warn_missing_characters(text, font_path)
        _warn_backward(text)
        size = max(1, round(min(options["fontsize"], _MAX_FONTSIZE)))
        pil_font = caption_font(font_path, size, text)
        stroke = _stroke_width(pil_font.size, options["outline_width"])
        text = wrap_paragraph(text, pil_font, width - 2 * margin - 2 * stroke)
        left, top, _, bottom = _text_bbox(pil_font, text, stroke=stroke, align="left")
        paragraphs.append(((margin - left, y - top), text, pil_font, stroke, options))
        y += bottom - top + margin

    if not paragraphs:
        return image
    result = Image.new("RGBA", (width, y + image.shape[0]), "white")
    result.paste(Image.fromarray(image), (0, y))
    for origin, text, pil_font, stroke, options in paragraphs:
        _draw_text(
            result,
            origin,
            text,
            pil_font,
            fill=_to_rgba(options["color"]),
            stroke=stroke,
            stroke_fill=_to_rgba(options["outline_color"]),
            align="left",
        )
    return np.array(result)


def render_via_pillow(
    template: Template,
    lines: list[str],
    *,
    ax: Axes | None,
    figsize: tuple[float, float] | None,
    dpi: int,
    font: str,
    color: str,
    outline_color: str,
    outline_width: float,
    fontsize: float | None,
    style: str,
    per_line_overrides: dict[int, dict[str, object]] | None,
    cache: TemplateCache | None,
) -> tuple[Figure, Axes]:
    """Render via ``PIL.ImageDraw`` and ``imshow`` the result."""
    blank = template.get_image(cache=cache)
    composed = render_pillow(
        blank,
        lines,
        template.text_positions,
        font=font,
        color=color,
        outline_color=outline_color,
        outline_width=outline_width,
        fontsize=fontsize,
        style=style,
        per_line_overrides=per_line_overrides,
    )
    return figure_for_image(composed, ax, figsize, dpi)
