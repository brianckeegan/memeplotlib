"""Tests for pictures that are already in Python, and for many captions on a picture."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pytest
from PIL import Image

from memeplotlib import Meme, Template, TextPosition, get_alt_text, meme
from tests.conftest import user_warnings

pytestmark = pytest.mark.uses_default_backend


class TestSources:
    @pytest.mark.parametrize(
        "picture",
        [
            Image.new("RGB", (700, 50), (255, 0, 0)),
            np.full((50, 700, 3), (255, 0, 0)),
            np.full((50, 700, 4), (1.0, 0.0, 0.0, 1.0)),
        ],
        ids=["pillow", "whole numbers", "fractions"],
    )
    def test_same_picture(self, picture):
        image = Template.from_image(picture).get_image()
        assert image.shape == (50, 700, 4)
        assert (image == (255, 0, 0, 255)).all()

    @pytest.mark.parametrize("dtype", [bool, np.uint8, float, np.float32])
    def test_gray_array(self, dtype):
        image = Template.from_image(np.ones((600, 2), dtype=dtype)).get_image()
        assert (image[..., 0] == (1 if dtype is np.uint8 else 255)).all()

    def test_small_arrays_are_enlarged(self):
        image = Template.from_image(np.eye(8)).get_image()
        assert image.shape == (600, 600, 4)
        assert (image[:75, :75, 0] == 255).all()
        assert (image[:75, 75:150, 0] == 0).all()

    @pytest.mark.parametrize("closed", [False, True])
    def test_figure(self, closed):
        fig = plt.figure(figsize=(4, 3), dpi=100, facecolor="red")
        if closed:
            plt.close(fig)
        image = Template.from_image(fig).get_image()
        assert image.shape == (300, 400, 4)
        assert (image == (255, 0, 0, 255)).all()

    def test_later_changes_do_not_matter(self):
        picture = np.zeros((600, 10))
        template = Template.from_image(picture)
        picture[:] = 1
        assert (template.get_image()[..., 0] == 0).all()

    @pytest.mark.parametrize(
        ("picture", "error", "message"),
        [
            (np.zeros(3), ValueError, "shape"),
            (np.zeros((2, 2, 5)), ValueError, "shape"),
            (np.zeros((0, 3)), ValueError, "shape"),
            (np.array([[300]]), ValueError, "0 to 255"),
            (np.array([[1.5]]), ValueError, "0 to 1"),
            (np.array([[np.nan]]), ValueError, "0 to 1"),
            (["buzz"], TypeError, "not list"),
            (None, TypeError, "not NoneType"),
        ],
    )
    def test_mistakes(self, picture, error, message):
        for function in (meme, Meme):
            with pytest.raises(error, match=message):
                function(picture, "hello")

    def test_descriptions(self):
        picture = Image.new("RGB", (100, 100))
        fig, _ = meme(picture, "hello")
        assert get_alt_text(fig) == 'Meme using a picture. Top text: "hello".'
        assert Template.from_image(picture, name="My cat").name == "My cat"
        assert repr(Meme(picture, "hello")) == "Meme('image', 'hello')"


class TestManyCaptions:
    def test_each_gets_its_own_place(self, recwarn):
        black = Image.new("RGB", (300, 300))
        for make in (meme, lambda *args: Meme(*args).render()):
            fig, ax = make(black, "a", "b", "c", "d")
            rows = (ax.images[0].get_array()[..., 0] > 200).any(axis=1).reshape(4, 75)
            assert rows.any(axis=1).all()
            assert 'Line 4 text: "d"' in get_alt_text(fig)
        assert not user_warnings(recwarn)

    def test_empty_ones_at_the_end_need_no_place(self):
        fig, _ = meme(Image.new("RGB", (99, 99)), "a", "b", "", "")
        assert "Bottom text" in get_alt_text(fig)

    def test_a_layout_of_your_own_is_kept(self):
        template = Template.from_image(Image.new("RGB", (99, 99)))
        template.text_positions = [TextPosition(0.5, 0.5, 0.5, 0.5)]
        with pytest.warns(UserWarning, match="ignoring extra text: 'b'"):
            meme(template, "a", "b")

    def test_a_caption_with_a_position_moves_no_other(self, recwarn):
        black = Image.new("RGB", (300, 300))
        middle = TextPosition(0.0, 0.4, 1.0, 0.2)
        entry = Meme(black, "a", "b").line(2, "c", position=middle)
        _, ax = entry.render()
        rows = np.flatnonzero((ax.images[0].get_array()[..., 0] > 200).any(axis=1))
        assert set(rows // 60) == {0, 2, 4}  # the top, middle and bottom fifths
        assert not user_warnings(recwarn)
