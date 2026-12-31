"""Tests for captions with characters that the caption font or memegen lacks."""

from __future__ import annotations

import logging
import re
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pytest
import responses
from matplotlib.font_manager import fontManager
from PIL import ImageFont

import memeplotlib as memes
from memeplotlib import _fallback
from memeplotlib import _rendering as rendering
from memeplotlib._backends import pillow as _pillow
from memeplotlib._backends.pillow import MixedFont, caption_font, render_pillow, wrap_paragraph
from memeplotlib._fallback import is_emoji, is_wide, split_symbols, stand_in_fonts, without_color
from memeplotlib._fonts import resolve_font
from memeplotlib._template import DEFAULT_TEXT_POSITIONS, Template
from memeplotlib._url import memegen_drops
from tests.conftest import user_warnings

# Not "impact": Windows and macOS have the real one, which has more characters.
FONT = resolve_font("Mona Sans Condensed Black")[1]
STYLE = {
    "font": "impact",
    "color": "white",
    "outline_color": "black",
    "outline_width": 2.0,
    "fontsize": None,
    "style": "none",
}


@pytest.fixture(autouse=True)
def _bundled_fonts_only(monkeypatch):
    """Use only the fonts that come with matplotlib, so that every computer agrees."""
    data = str(Path(memes.__file__).parent), "mpl-data"
    fonts = [entry for entry in fontManager.ttflist if any(part in entry.fname for part in data)]
    monkeypatch.setattr(fontManager, "ttflist", fonts)
    monkeypatch.setitem(plt.rcParams, "font.family", ["DejaVu Sans"])
    monkeypatch.setattr(_fallback, "findSystemFonts", list)
    monkeypatch.setattr(_pillow, "emoji_font", lambda: None)
    cached = (_fallback._best_font, _fallback._find_new_fonts, _pillow._load_emoji_font)
    for function in cached:
        function.cache_clear()
    yield
    for function in cached:
        function.cache_clear()


class TestSymbols:
    @pytest.mark.parametrize("symbol", ["👨‍👩‍👧", "❤️", "👍🏽", "🇺🇸", "1️⃣", "é", "你"])
    def test_combined_symbols_stay_in_one_piece(self, symbol):
        assert split_symbols(f"a{symbol}b") == ["a", symbol, "b"]

    def test_emoji(self):
        assert all(map(is_emoji, ["😂", "❤️", "☕", "1️⃣", "🇺🇸"]))
        assert not any(map(is_emoji, ["a", "1", "❤", "★", "你"]))

    def test_extras_of_color_emoji(self):
        assert without_color("👍🏽 ❤️ 1️⃣ é") == "👍 ❤ 1 é"

    def test_wide(self):
        assert is_wide("ok 你好")
        assert not is_wide("ok 😂 привет")


class TestStandIns:
    def test_none_for_ordinary_text(self):
        assert stand_in_fonts("Plain “text”, naïve", FONT) == []
        assert not isinstance(caption_font(FONT, 20, "plain"), MixedFont)

    def test_found_for_each_alphabet(self):
        (entry,) = stand_in_fonts("привет Ελλάς ♥", FONT)
        assert entry.name == "DejaVu Sans"

    def test_finds_fonts_that_matplotlib_does_not_know_yet(self, monkeypatch):
        path = str(_fallback.box_font())
        monkeypatch.setattr(fontManager, "ttflist", [])
        monkeypatch.setattr(_fallback, "findSystemFonts", lambda: ["gone.ttf", path])
        found = _fallback._best_font(frozenset("a"))
        assert found is not None
        assert found.fname == path

    def test_placeholder_fonts_do_not_count(self):
        # matplotlib's "Last Resort" font draws a box for every character.
        assert stand_in_fonts("你", FONT) == []


class TestMixedFont:
    def test_missing_characters_are_boxes(self):
        # Mona Sans would draw a logo.
        font = caption_font(FONT, 20, "你")
        ((_, chosen),) = font._runs("你")
        assert Path(chosen.path).stem == "DejaVuSans"

    def test_emoji_in_one_color(self, recwarn):
        blank = np.zeros((100, 300, 4), dtype=np.uint8)
        plain, colored = (
            render_pillow(blank, [text], DEFAULT_TEXT_POSITIONS, **STYLE)
            for text in ("1❤", "1️⃣❤️")
        )
        assert (plain == colored).all()
        assert not user_warnings(recwarn)

    def test_draws_borrowed_letters(self):
        blank = np.full((100, 300, 4), 128, dtype=np.uint8)
        drawn = [
            render_pillow(blank, [text], DEFAULT_TEXT_POSITIONS, **STYLE)
            for text in ("aa", "aaж", "aaш")
        ]
        assert (drawn[0] != blank).any()
        # Two different letters, not two boxes.
        assert (drawn[1] != drawn[2]).any()

    @pytest.mark.parametrize("align", ["left", "center", "right"])
    def test_measures_what_it_draws(self, align):
        from PIL import Image

        text = "Ab ж\nпривет ♥ x"
        font = caption_font(FONT, 40, text)
        assert isinstance(font, MixedFont)
        img = Image.new("RGBA", (500, 200))
        font.draw(
            img,
            (50, 20),
            text,
            fill=(255, 0, 0, 255),
            stroke=3,
            stroke_fill=(0, 0, 0, 255),
            align=align,
        )
        box = font.getbbox(text, align, 3)
        expected = [offset + edge for offset, edge in zip((50, 20, 50, 20), box, strict=True)]
        assert img.getbbox() == pytest.approx(expected, abs=4)

    def test_wrapping_measures_every_font(self):
        text = "привет " * 6
        font = caption_font(FONT, 20, text)
        lines = wrap_paragraph(text, font, 150).split("\n")
        assert len(lines) > 1
        assert all(font.getlength(line) <= 150 for line in lines)

    def test_color_emoji(self, monkeypatch):
        monkeypatch.undo()  # look at all fonts again
        _pillow._load_emoji_font.cache_clear()
        if _pillow._load_emoji_font() is None:
            pytest.skip("this computer has no color emoji font")
        blank = np.full((200, 400, 4), 255, dtype=np.uint8)
        image = render_pillow(blank, ["😂"], DEFAULT_TEXT_POSITIONS, **STYLE).astype(int)
        colorful = np.abs(image[..., 0] - image[..., 2]) > 50
        assert colorful.sum() > 50
        assert (image[..., 3] == 255).all()


class TestMatplotlib:
    def test_charts_borrow_letters_quietly(self, tmp_path, caplog, recwarn):
        fig, _ = plt.subplots()
        with caplog.at_level(logging.WARNING, "matplotlib.font_manager"):
            memes.memify(fig, "привет ❤️", savefig=tmp_path / "a.png")
        assert fig.axes[-1].texts[0].get_fontfamily()[1:] == ["DejaVu Sans"]
        assert not caplog.records
        assert not [w for w in recwarn if "Glyph" in str(w.message)]

    def test_caption_bar(self):
        fig, _ = plt.subplots()
        memes.memify(fig, "привет", layout="top")
        assert fig.axes[-1].texts[0].get_fontfamily()[1:] == ["DejaVu Sans"]


class TestMemegen:
    def test_dropped_characters(self):
        assert memegen_drops(["Naïve “façade” 100% — 😂❤️", ""]) == []
        assert memegen_drops(["2–3 ♥", "ж ♥"]) == ["–", "♥", "ж"]
        assert memegen_drops(["こんにちは"], font="jp") == []

    @pytest.fixture
    def buzz(self, sample_image_file):
        return Template(id="buzz", name="Buzz", image_url=sample_image_file, is_memegen=True)

    def test_auto_draws_them_locally(self, buzz, monkeypatch, recwarn):
        monkeypatch.setattr(rendering, "render_via_memegen", None)
        memes.meme(buzz, "привет")
        assert not user_warnings(recwarn)

    @responses.activate
    def test_memegen_warns(self, buzz, sample_image_file):
        responses.add(
            responses.GET,
            re.compile(".*/images/buzz/.*"),
            body=Path(sample_image_file).read_bytes(),
        )
        with pytest.warns(UserWarning, match="memegen can't draw 'п', 'р'"):
            memes.meme(buzz, "пр", backend="memegen")


class TestRightToLeft:
    """Some versions of matplotlib and Pillow draw this text backward."""

    HEBREW = "שלום עולם"

    @pytest.mark.parametrize("options", [{}, {"layout": "top"}])
    def test_warns_on_charts_with_old_matplotlib(self, options, monkeypatch):
        monkeypatch.setattr(matplotlib, "__version_info__", (3, 10, 9, "final", 0))
        with pytest.warns(UserWarning, match="Install matplotlib 3.11 or later"):
            memes.memify(plt.figure(), self.HEBREW, **options)

    @pytest.mark.parametrize("options", [{}, {"layout": "top"}])
    def test_warns_without_raqm(self, options, monkeypatch, sample_image_file):
        monkeypatch.setattr(ImageFont.core, "HAVE_RAQM", False)
        with pytest.warns(UserWarning, match="backend='matplotlib'"):
            memes.meme(sample_image_file, self.HEBREW, **options)

    def test_no_warning_otherwise(self, monkeypatch, sample_image_file):
        monkeypatch.setattr(matplotlib, "__version_info__", (3, 11, 0, "final", 0))
        memes.memify(plt.figure(), self.HEBREW)
        monkeypatch.setattr(ImageFont.core, "HAVE_RAQM", True)
        memes.meme(sample_image_file, self.HEBREW)
