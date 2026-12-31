"""Tests for captions beside a picture: make_room, layout="top" and single charts."""

from __future__ import annotations

import pickle

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from PIL import ImageFont

from memeplotlib import Meme, get_alt_text, meme, memify, rc_context
from memeplotlib._layout import extend_figure
from memeplotlib._pillow import wrap_paragraph
from tests.conftest import user_warnings

pytestmark = pytest.mark.uses_default_backend


def _pixels(fig) -> np.ndarray:
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba()).astype(int)


def _busy_figure(layout):
    """A figure with one of everything that has a place on it."""
    fig, axes = plt.subplots(1, 2, figsize=(6, 4), dpi=100, layout=layout)
    image = axes[0].imshow([[1, 2], [3, 4]])
    fig.colorbar(image, ax=axes[0])
    axes[1].plot([1, 4, 9], label="up")
    axes[1].twinx().plot([3, 2, 1])
    fig.suptitle("Title")
    fig.supxlabel("below")
    fig.legend(loc="upper left")
    fig.text(0.6, 0.9, "note")
    fig.add_artist(Line2D([0.1, 0.9], [0.5, 0.6]))
    fig.add_artist(Rectangle((0.4, 0.2), 0.1, 0.1, transform=fig.transFigure))
    return fig


class TestExtendFigure:
    @pytest.mark.parametrize("layout", [None, "tight", "constrained"])
    def test_everything_keeps_its_look(self, layout):
        before = _pixels(_busy_figure(layout))
        fig = _busy_figure(layout)
        extend_figure(fig, top=1, bottom=0.5)
        after = _pixels(fig)

        assert after.shape == (550, 600, 4)
        assert (after[:100] == 255).all()
        assert (after[-50:] == 255).all()
        # Text may be drawn at a slightly different fraction of a pixel.
        assert np.abs(after[100:-50] - before).mean() < 0.5

    def test_negative_space_undoes_it(self):
        fig = _busy_figure(None)
        before = _pixels(fig)
        extend_figure(fig, top=1, bottom=0.5)
        extend_figure(fig, top=-1, bottom=-0.5)
        assert np.abs(_pixels(fig) - before).mean() < 0.5

    def test_subfigures_are_refused(self):
        fig = plt.figure()
        part = fig.subfigures(1, 2)[0]
        for target in (fig, part):
            with pytest.raises(ValueError, match="subfigures"):
                memify(target, "hello", make_room=True)


class TestMakeRoom:
    @pytest.mark.parametrize(
        ("captions", "height"), [(("a", "b"), 5.6), (("a",), 4.8), (("", "b"), 4.8), (("",), 4.0)]
    )
    def test_adds_a_strip_for_each_caption(self, captions, height):
        fig, ax = plt.subplots(figsize=(6, 4))
        memify(fig, *captions, make_room=True)
        assert fig.get_figheight() == pytest.approx(height)

    def test_captions_do_not_touch_the_chart(self):
        fig, ax = plt.subplots()
        ax.set_title("title")
        ax.set_xlabel("label")
        memify(fig, "top", "bottom", make_room=True)
        fig.canvas.draw()
        chart = ax.get_tightbbox()
        top, bottom = (text.get_window_extent() for text in fig.axes[-1].texts)
        assert top.y0 > chart.y1
        assert bottom.y1 < chart.y0
        assert top.y1 < fig.bbox.y1
        assert bottom.y0 > 0

    def test_works_on_a_closed_figure(self):
        fig, _ = plt.subplots(layout="constrained")
        plt.close(fig)
        assert memify(fig, "hello", make_room=True) is fig

    def test_failure_leaves_the_figure_as_it_was(self):
        fig, ax = plt.subplots(figsize=(6, 4))
        for options in ({"make_room": True}, {"layout": "top"}):
            with pytest.raises(ValueError):
                memify(fig, "hello", color="bogus", **options)
            assert fig.get_figheight() == pytest.approx(4)
            assert fig.axes == [ax]

    def test_center_has_no_room_to_make(self):
        with pytest.raises(ValueError, match="top or bottom"):
            memify(plt.figure(), "hello", position="center", make_room=True)


class TestSingleChart:
    def test_caption_stays_on_its_chart(self):
        fig, axes = plt.subplots(1, 2, layout="constrained")
        assert memify(axes[1], "right") is axes[1]
        axes[0].set_ylabel("this moves\nboth charts\nto the right")
        fig.canvas.draw()
        caption = fig.axes[-1].texts[0].get_window_extent()
        chart = axes[1].get_window_extent()
        assert chart.x0 < caption.x0
        assert caption.x1 < chart.x1
        assert (caption.x0 + caption.x1) / 2 == pytest.approx((chart.x0 + chart.x1) / 2, abs=2)

    def test_alt_text_and_saving_cover_the_whole_figure(self, tmp_path):
        fig, axes = plt.subplots(1, 2)
        memify(axes[0], "left")
        memify(axes[1], "right", savefig=tmp_path / "both.png")
        alt = get_alt_text(fig)
        assert '"left"' in alt
        assert '"right"' in alt
        assert (tmp_path / "both.png").exists()

    def test_figure_can_be_pickled(self):
        fig, ax = plt.subplots()
        memify(ax, "hello")
        assert len(pickle.loads(pickle.dumps(fig)).axes) == 2

    @pytest.mark.parametrize("options", [{"make_room": True}, {"layout": "top"}])
    def test_whole_figure_options_are_refused(self, options):
        _, ax = plt.subplots()
        with pytest.raises(ValueError, match=r"Pass the figure \(fig\)"):
            memify(ax, "hello", **options)


class TestCaptionBar:
    def test_bar_goes_above_a_photo(self, sample_image, sample_image_file):
        _, ax = meme(sample_image_file, "as typed", layout="top")
        image = ax.images[0].get_array()
        height = image.shape[0] - sample_image.shape[0]
        assert height > 0
        assert (image[height:, :, :3] == sample_image[..., :3]).all()
        bar = image[:height, :, :3]
        assert (bar[0] == 255).all()
        assert (bar == 0).any()  # black text

    def test_bar_grows_with_the_text(self, sample_image_file):
        heights = [
            meme(sample_image_file, *captions, layout="top")[1].images[0].get_array().shape[0]
            for captions in [("one",), ("one", "two"), ("one", "two", "three " * 30)]
        ]
        assert heights == sorted(set(heights))

    def test_no_captions_means_no_bar(self, sample_image, sample_image_file):
        _, ax = meme(sample_image_file, "", layout="top")
        assert ax.images[0].get_array().shape == sample_image.shape

    def test_every_caption_is_drawn_and_described(self, sample_image_file, recwarn):
        fig, _ = meme(sample_image_file, "a", "b", "c", layout="top")
        assert get_alt_text(fig).endswith('Text above it: "a b c".')
        assert not user_warnings(recwarn)

    def test_config_and_per_line_styling(self, sample_image_file):
        with rc_context({"layout": "top"}):
            _, ax = Meme(sample_image_file).line(0, "a", color="red").line(1, "b").render()
        image = ax.images[0].get_array()
        assert (image[..., :3] == (255, 0, 0)).all(axis=2).any()

    def test_bar_above_a_chart(self):
        fig, ax = plt.subplots(figsize=(6, 4))
        memify(fig, "as typed", "a second, much longer caption " * 4, layout="top")
        (caption,) = fig.axes[-1].texts
        assert caption.get_text().startswith("as typed\na second")
        assert caption.get_color() == "black"
        assert not caption.get_path_effects()
        fig.canvas.draw()
        box, bar = caption.get_window_extent(), fig.axes[-1].get_window_extent()
        assert bar.y0 < box.y0
        assert box.y1 < bar.y1
        assert box.x1 < bar.x1
        assert bar.y1 == pytest.approx(fig.bbox.y1)
        assert ax.get_tightbbox().y1 < bar.y0
        assert get_alt_text(fig).startswith('Figure. Text above it: "as typed a second')

    def test_bar_text_can_be_styled(self):
        fig = plt.figure()
        memify(fig, "Hi", layout="top", style="upper", color="red", outline_width=1, alpha=0.5)
        (caption,) = fig.axes[-1].texts
        assert (caption.get_text(), caption.get_color(), caption.get_alpha()) == ("HI", "red", 0.5)
        assert caption.get_path_effects()


class TestWrapParagraph:
    @pytest.fixture
    def font(self):
        return ImageFont.load_default(size=10)

    def test_lines_are_full_but_never_too_long(self, font):
        words = ["the", "quick", "brown", "fox", "jumps", "over", "the", "lazy", "dog"]
        lines = wrap_paragraph(" ".join(words), font, 80).split("\n")
        assert " ".join(lines).split() == words
        for line, following in zip(lines, lines[1:], strict=False):
            assert font.getlength(line) <= 80
            assert font.getlength(f"{line} {following.split()[0]}") > 80

    def test_line_breaks_are_kept(self, font):
        assert wrap_paragraph("a\n\nb", font, 80) == "a\n\nb"

    @pytest.mark.parametrize("width", [40, 1, -5])
    def test_long_words_are_split(self, font, width):
        lines = wrap_paragraph("x" * 50, font, width).split("\n")
        assert "".join(lines) == "x" * 50
        assert len(lines) > 1
