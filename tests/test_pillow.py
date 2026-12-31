"""Tests for Pillow caption placement, sizing, wrapping and colors."""

from __future__ import annotations

import numpy as np
import pytest
from PIL import ImageDraw

from memeplotlib import TextPosition
from memeplotlib._backends.matplotlib import _smart_wrap
from memeplotlib._backends.memegen import _memegen_color
from memeplotlib._backends.pillow import (
    _fit_font_to_box,
    _measure,
    _stroke_width,
    _to_rgba,
    render_pillow,
)
from memeplotlib._fonts import resolve_font
from tests.conftest import user_warnings

BOTTOM = TextPosition(anchor_y=0.8, scale_y=0.2)


def _ink(text, pos, size=600, **overrides):
    """Render on black and return the drawn pixels' (top, bottom, left, right)."""
    canvas = np.zeros((size, size, 4), np.uint8)
    canvas[..., 3] = 255
    style = {
        "font": "anton",
        "color": "white",
        "outline_color": "white",
        "outline_width": 2.0,
        "fontsize": None,
        "style": "upper",
        **overrides,
    }
    drawn = render_pillow(canvas, [text], [pos], **style)[..., 0] > 0
    rows, cols = np.nonzero(drawn)
    return rows.min(), rows.max(), cols.min(), cols.max()


class TestPlacement:
    @pytest.mark.parametrize("text", ["HI", "two\nlines", "gypsy jugs"])
    @pytest.mark.parametrize("outline_width", [0.0, 2.0, 6.0])
    def test_caption_is_centered_inside_its_box(self, text, outline_width):
        top, bottom, left, right = _ink(
            text, BOTTOM, fontsize=100, outline_width=outline_width, style="none"
        )
        assert top >= 480 and bottom < 600
        # Equal margins above/below and left/right, give or take rounding.
        assert abs((top - 480) - (599 - bottom)) <= 2
        assert abs(left - (599 - right)) <= 2

    def test_full_width_caption_keeps_its_outline(self):
        # A long word fills the box's width; its outline must not touch the edge
        # because it is part of the measured text.
        _, _, left, right = _ink("M" * 40, TextPosition(scale_y=0.5), outline_width=6)
        assert left >= 0 and right <= 599
        assert abs(left - (599 - right)) <= 2

    @pytest.mark.parametrize("align", ["left", "right"])
    def test_side_alignment_touches_the_box_edge(self, align):
        pos = TextPosition(anchor_x=0.25, scale_x=0.5, scale_y=0.2, align=align)
        _, _, left, right = _ink("HI", pos)
        edge, expected = (left, 150) if align == "left" else (right, 449)
        assert edge == pytest.approx(expected, abs=2)


class TestFitting:
    def test_long_caption_on_a_large_image_fits(self, recwarn):
        _, bottom, _, _ = _ink("lorem ipsum dolor sit amet " * 40, TextPosition(), size=3000)
        assert bottom < 600
        assert not user_warnings(recwarn)

    def test_words_shrink_instead_of_splitting(self):
        _, path = resolve_font("anton")
        font, wrapped = _fit_font_to_box("MEMES EVERYWHERE", path, (180, 300), initial=150)
        assert wrapped.split() == ["MEMES", "EVERYWHERE"]
        assert _measure(font, wrapped)[0] <= 180

    def test_word_too_long_at_the_minimum_size_is_split(self):
        _, path = resolve_font("anton")
        font, wrapped = _fit_font_to_box("X" * 200, path, (60, 400), initial=50)
        assert "\n" in wrapped
        assert _measure(font, wrapped)[0] <= 60

    def test_matplotlib_wrapping_keeps_words_whole(self):
        wrapped = _smart_wrap("UNCHARACTERISTICALLY QUIET", 0.4)
        assert wrapped.split() == ["UNCHARACTERISTICALLY", "QUIET"]


class TestColors:
    @pytest.mark.parametrize(
        ("spec", "rgba"),
        [
            ("yellow", (255, 255, 0, 255)),
            ("#ff000080", (255, 0, 0, 128)),
            ("tab:blue", (31, 119, 180, 255)),
            ("k", (0, 0, 0, 255)),
            ((1.0, 0.0, 0.0), (255, 0, 0, 255)),
            ("rgb(1, 2, 3)", (1, 2, 3, 255)),
        ],
    )
    def test_matplotlib_and_pillow_specs(self, spec, rgba):
        assert _to_rgba(spec) == rgba

    def test_unknown_color_raises(self):
        with pytest.raises(ValueError, match="notacolor"):
            _to_rgba("notacolor")

    @pytest.mark.parametrize(
        ("spec", "sent"),
        [
            ("yellow", "yellow"),
            ("#ff0000", "#ff0000"),
            ("white,red", "white,red"),
            ("tab:blue", "#1f77b4"),
            ((1.0, 0.0, 0.0), "#ff0000"),
            ("notacolor", "notacolor"),
        ],
    )
    def test_memegen_gets_names_or_hex(self, spec, sent):
        assert _memegen_color(spec) == sent


class TestFontCaching:
    def test_loaded_fonts_are_reused(self):
        from memeplotlib._backends.pillow import load_font
        from memeplotlib._fonts import resolve_font

        _, path = resolve_font("anton")
        assert load_font(path, 40) is load_font(path, 40)
        assert load_font(path, 40) is not load_font(path, 41)


class TestOutlineScaling:
    def test_default_width_matches_memegen_ratio(self):
        # outline_width=2.0 (the default) gives font_size / 12, like memegen.
        assert _stroke_width(48, 2.0) == 4
        assert _stroke_width(240, 2.0) == 20

    def test_scales_with_outline_width(self):
        assert _stroke_width(120, 4.0) == 2 * _stroke_width(120, 2.0)

    def test_zero_width_disables_outline(self):
        assert _stroke_width(200, 0.0) == 0

    def test_small_text_keeps_a_visible_outline(self):
        assert _stroke_width(8, 0.5) == 1

    def test_large_caption_gets_proportional_stroke(self, monkeypatch):
        calls = []
        original = ImageDraw.ImageDraw.multiline_text

        def spy(self, xy, text, *args, **kwargs):
            calls.append(kwargs)
            return original(self, xy, text, *args, **kwargs)

        monkeypatch.setattr(ImageDraw.ImageDraw, "multiline_text", spy)
        image = np.full((1200, 1200, 4), 255, dtype=np.uint8)
        render_pillow(
            image,
            ["big"],
            [TextPosition(anchor_x=0.0, anchor_y=0.0, scale_x=1.0, scale_y=0.3)],
            font="anton",
            color="white",
            outline_color="black",
            outline_width=2.0,
            fontsize=None,
            style="upper",
        )
        (kwargs,) = calls
        font_size = kwargs["font"].size
        assert font_size > 100
        assert kwargs["stroke_width"] == round(font_size / 12)
