"""Hypothesis invents captions; none may crash, and all stay inside their boxes."""

from __future__ import annotations

import re
from urllib.parse import unquote

import numpy as np
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from memeplotlib._backends import pillow as _pillow
from memeplotlib._backends.pillow import (
    _FIT_MIN_FONTSIZE,
    _fit_font_to_box,
    _measure,
    _stroke_width,
    caption_font,
    render_caption_bar,
    render_pillow,
    wrap_paragraph,
)
from memeplotlib._fonts import resolve_font
from memeplotlib._template import TextPosition
from memeplotlib._text import clean_caption, encode_text_for_url

pytestmark = pytest.mark.filterwarnings("ignore::UserWarning")

FONT = resolve_font("Mona Sans Condensed Black")[1]
STYLE = {
    "font": "Mona Sans Condensed Black",
    "color": "white",
    "outline_color": "black",
    "outline_width": 2.0,
    "fontsize": None,
    "style": "upper",
}
# The same captions every time: a release must not fail by chance.
steady = settings(
    max_examples=60, deadline=None, derandomize=True, suppress_health_check=list(HealthCheck)
)
captions = st.one_of(
    st.text(max_size=80),
    st.text(alphabet="ab ,.WiéПри漢字שלום😂❤️\n", max_size=200),
)


@steady
@given(captions)
def test_cleaned_captions_can_be_saved(text):
    cleaned = clean_caption(text)
    cleaned.encode("utf-8")
    assert clean_caption(cleaned) == cleaned
    assert not re.search(r"[\x00-\x09\x0b-\x1f]", cleaned)


@steady
@given(captions, st.integers(20, 300), st.integers(20, 300))
def test_captions_stay_inside_their_box(text, width, height):
    text = clean_caption(text)
    font, wrapped = _fit_font_to_box(text, FONT, (width, height), height // 2, 2.0)
    if font.size > _FIT_MIN_FONTSIZE:
        text_width, text_height = _measure(font, wrapped, _stroke_width(font.size, 2.0))
        assert text_width <= width
        assert text_height <= height
    # Wrapping changes only spaces.
    assert "".join(wrapped.split()) == "".join(text.split())


@pytest.mark.parametrize("text", ["word " * 12, "word " * 60, "a\nb\nc", "漢字" * 40, "W" * 30])
def test_letters_are_as_large_as_possible(text, monkeypatch):
    # A quick check skips sizes that can't fit. It must not skip one that does.
    for box in ((300, 60), (200, 100), (150, 300)):
        font, wrapped = _fit_font_to_box(text, FONT, box, 200, 2.0)
        with monkeypatch.context() as patch:
            patch.setattr(_pillow, "_is_too_long", lambda *args: False)
            slowly = _fit_font_to_box(text, FONT, box, 200, 2.0)
        assert (font.size, wrapped) == (slowly[0].size, slowly[1])


@steady
@given(captions)
def test_nothing_is_drawn_outside_the_box(text):
    image = np.full((200, 300, 4), 128, dtype=np.uint8)
    box = TextPosition(anchor_x=0.25, anchor_y=0.25, scale_x=0.5, scale_y=0.5)
    font, _ = _fit_font_to_box(clean_caption(text).upper(), FONT, (150, 100), 50, 2.0)
    drawn = render_pillow(image, [clean_caption(text)], [box], **STYLE)
    if font.size > _FIT_MIN_FONTSIZE:
        rows, columns = np.nonzero((drawn != image).any(axis=-1))
        assert not rows.size or (rows.min() >= 49 and rows.max() <= 150)
        assert not columns.size or (columns.min() >= 74 and columns.max() <= 225)


@steady
@given(captions, st.integers(1, 400))
def test_bar_keeps_the_picture(text, width):
    image = np.full((20, width, 4), 128, dtype=np.uint8)
    result = render_caption_bar(image, [clean_caption(text)], **STYLE)
    assert result.shape[1] == width
    assert (result[-20:] == 128).all()


@steady
@given(captions, st.integers(1, 300))
def test_wrapped_lines_fit(text, width):
    text = clean_caption(text)
    font = caption_font(FONT, 20, text)
    wrapped = wrap_paragraph(text, font, width)
    assert "".join(wrapped.split()) == "".join(text.split())
    for line in wrapped.split("\n"):
        assert font.getlength(line) <= width or len(line) == 1


@steady
@given(captions)
def test_url_has_no_character_that_breaks_a_path(text):
    encoded = encode_text_for_url(clean_caption(text))
    assert not set(encoded) & set(' ?&%#/\\<>"\n')
    assert unquote(encoded) == encoded
