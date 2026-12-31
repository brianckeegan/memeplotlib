"""Unusual input: it works, or it fails with a message that says what to do."""

from __future__ import annotations

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pytest
from PIL import Image, ImageDraw

import memeplotlib as memes
from memeplotlib import Meme, Template, TextPosition, _gallery, config, rc_context
from memeplotlib._backends import pillow as _pillow
from memeplotlib._backends.pillow import MixedFont, load_font, render_caption_bar
from memeplotlib._cache import TemplateCache
from memeplotlib._fallback import box_font
from memeplotlib._fonts import resolve_font
from memeplotlib._text import clean_caption
from tests.conftest import user_warnings

FONT = "Mona Sans Condensed Black"


@pytest.fixture
def photo(tmp_path):
    path = tmp_path / "photo.png"
    Image.new("RGB", (300, 200), "steelblue").save(path)
    return path


def picture(ax) -> np.ndarray:
    return ax.images[0].get_array()


class TestCaptions:
    @pytest.mark.parametrize("line_break", ["\r\n", "\r", "\v", "\f", "\x85", "\u2028", "\u2029"])
    def test_every_line_break_is_a_line_break(self, photo, line_break):
        _, expected = memes.meme(photo, "one\ntwo")
        _, ax = memes.meme(photo, f"one{line_break}two")
        assert (picture(ax) == picture(expected)).all()

    @pytest.mark.parametrize("layout", [None, "top"])
    @pytest.mark.parametrize("backend", ["pillow", "matplotlib"])
    @pytest.mark.parametrize(
        "caption", ["a\r\nb", "a\tb", "a\x00b", "a\ud800b", "\n", " ", "\x07"]
    )
    def test_drawn_and_saved(self, photo, tmp_path, recwarn, caption, backend, layout):
        out = tmp_path / "out.png"
        if backend == "pillow":
            memes.meme(photo, caption, layout=layout, savefig=out)
        else:
            memes.memify(plt.figure(), caption, layout=layout, savefig=out)
        assert out.exists()
        assert not [w for w in recwarn if "Glyph" in str(w.message)]

    def test_clean_caption(self):
        assert clean_caption("1\r\n2\t3\x004") == "1\n2 34"
        assert clean_caption("é 😂 👨‍👩‍👧 ✌️") == "é 😂 👨‍👩‍👧 ✌️"
        assert clean_caption("\ud83d\ude02 \ud83d") == "😂 \ufffd"


class TestNumbers:
    @pytest.mark.parametrize(
        ("option", "value"),
        [("fontsize", v) for v in (0, -1, float("nan"), float("inf"), np.float32("nan"))]
        + [("dpi", 0), ("width", 0), ("height", 0)],
    )
    def test_sizes_are_more_than_zero(self, photo, option, value):
        with pytest.raises(ValueError, match=f"{option} must be more than 0"):
            memes.meme(photo, "hello", **{option: value})

    @pytest.mark.parametrize("option", ["fontsize", "outline_width"])
    def test_checked_everywhere(self, photo, option):
        fig, _ = plt.subplots()
        for draw in (
            lambda: memes.meme(photo, "hello", **{option: -1}),
            lambda: memes.memify(fig, "hello", **{option: -1}),
            lambda: Meme(photo, "hello", **{option: -1}).render(),
            lambda: Meme(photo).line(0, "hello", **{option: -1}).render(),
        ):
            with pytest.raises(ValueError, match=f"{option} must be"):
                draw()

    def test_no_outline_is_fine(self, photo):
        memes.meme(photo, "hello", outline_width=0)

    def test_pixels_are_whole(self, photo):
        with pytest.raises(ValueError, match="width must be a whole number of pixels, not 1.5"):
            memes.meme(photo, "hello", width=1.5)

    def test_huge_letters_shrink_to_fit(self, photo):
        # Smaller steps lead to slightly different sizes, so compare roughly.
        _, normal = memes.meme(photo, "hello", fontsize=100)
        _, huge = memes.meme(photo, "hello", fontsize=10**6)
        inks = [int((picture(ax) != picture(ax)[100, 0]).any(-1).sum()) for ax in (normal, huge)]
        assert inks[1] == pytest.approx(inks[0], rel=0.2)

    @pytest.mark.parametrize(
        "key", ["fontsize", "dpi", "width", "height", "api_timeout", "image_timeout"]
    )
    def test_settings(self, key):
        with pytest.raises(ValueError, match=f"'{key}' must be more than 0"):
            config[key] = 0

    def test_settings_are_finite(self):
        with pytest.raises(ValueError, match="'fontsize' must be finite"):
            config["fontsize"] = float("nan")

    @pytest.mark.parametrize("layout", ["bottom", "TOP", True])
    def test_layout(self, photo, layout):
        with pytest.raises(ValueError, match="Invalid layout"):
            memes.meme(photo, "hello", layout=layout)
        with pytest.raises(ValueError, match="'layout' must be 'top' or None"):
            config["layout"] = layout

    @pytest.mark.parametrize(
        "box",
        [
            {"scale_x": 0},
            {"scale_y": -0.1},
            {"scale_x": float("inf")},
            {"anchor_x": float("nan")},
            {"align": "middle"},
        ],
    )
    def test_text_boxes(self, box):
        with pytest.raises(ValueError, match=next(iter(box))):
            TextPosition(**box)


class TestExactLimits:
    """One more or one less than each of these behaves differently."""

    def test_one_line(self):
        assert len(Template.from_image(np.ones((9, 9)), lines=1).text_positions) == 1

    def test_one_column(self, photo):
        _, axes = memes.grid([(photo, "a"), (photo, "b")], columns=1)
        assert axes[0].get_position().y0 > axes[1].get_position().y1

    def test_columns_are_whole(self, photo):
        with pytest.raises(TypeError, match="float"):
            memes.grid([(photo, "a")], columns=1.5)

    @pytest.mark.parametrize(("value", "is_valid"), [(0, 1), (255, 1), (256, 0), (-1, 0)])
    def test_whole_numbers_in_arrays(self, value, is_valid):
        array = np.full((9, 9), value)
        if is_valid:
            assert Template.from_image(array).get_image()[0, 0, 0] == value
        else:
            with pytest.raises(ValueError, match="from 0 to 255"):
                Template.from_image(array)

    @pytest.mark.parametrize("value", [-1e-9, 1.0000001])
    def test_rounding_errors_in_arrays(self, value):
        pixel = Template.from_image(np.full((9, 9), value)).get_image()[0, 0, 0]
        assert pixel == round(value) * 255

    @pytest.mark.parametrize("value", [-0.01, 1.01, float("nan")])
    def test_fractions_out_of_range(self, value):
        with pytest.raises(ValueError, match="from 0 to 1"):
            Template.from_image(np.full((9, 9), value))

    def test_arrays_hold_numbers(self):
        with pytest.raises(TypeError, match="must hold numbers"):
            Template.from_image(np.full((9, 9), "a"))


class TestPlaces:
    """Where captions, emoji and pictures end up, exactly."""

    def test_bar_has_the_same_margin_on_every_side(self):
        image = np.full((50, 280, 4), 255, dtype=np.uint8)
        style = {"font": FONT, "color": "black", "outline_color": "black", "outline_width": 4}
        bar = render_caption_bar(image, ["H" * 200], **style, fontsize=20, style="none")
        rows, columns = np.nonzero(bar[..., 0] < 255)
        below = bar.shape[0] - 50 - 1 - rows.max()
        assert (columns.min(), rows.min(), below) == (10, 10, 10)
        # On the right, a letter may be missing that didn't fit.
        assert 10 <= 280 - 1 - columns.max() < 20 + 10

    def test_emoji_is_where_a_letter_would_be(self, monkeypatch):
        # Any font can play the emoji font, so this runs on every computer. A "j"
        # starts to the left of its place and reaches below the line.
        picture_font = load_font(box_font(), 109)
        monkeypatch.setattr(_pillow, "_load_emoji_font", lambda: picture_font)
        font = MixedFont(resolve_font(FONT)[1], 40, [])
        emoji, letter = (Image.new("RGBA", (200, 200), "red") for _ in range(2))
        style = {"stroke": 0, "stroke_fill": (0,), "align": "left"}
        font.draw(emoji, (30, 50), "j\ufe0f", fill=(255, 255, 255, 255), **style)
        baseline = 50 + font._ascent
        ImageDraw.Draw(letter).text(
            (30, baseline), "j", "white", load_font(box_font(), 40), anchor="ls"
        )
        edges = []
        for image in (emoji, letter):
            rows, columns = np.nonzero(np.array(image)[..., 1] > 100)
            edges.append([columns.min(), columns.max(), rows.min(), rows.max()])
        assert edges[0] == pytest.approx(edges[1], abs=1)

    @pytest.mark.parametrize("columns", [1, 2, 3])
    def test_grid_pictures_are_large_and_apart(self, columns):
        square = Image.new("RGB", (100, 100))
        fig, axes = memes.grid([(square, "a")] * 3, columns=columns)
        fig.draw_without_rendering()
        inches = fig.dpi_scale_trans.inverted()
        boxes = [ax.get_window_extent().transformed(inches) for ax in axes]
        for i, box in enumerate(boxes):
            assert box.width == pytest.approx(box.height, rel=0.01)
            assert 3.8 < box.width <= 4
            assert not any(box.overlaps(other) for other in boxes[:i])

    def test_labels_have_space(self):
        # A row of square pictures, and a row of flat ones.
        pictures = [np.zeros((100, 100, 3))] * 2 + [np.zeros((25, 100, 3))] * 2
        fig, axes = _gallery._draw_grid(pictures, 2, 2.4, ["one\ntwo"] * 4)
        fig.draw_without_rendering()
        for ax in axes:
            assert ax.get_window_extent().width / fig.dpi > 2.2
        label = axes[2].title.get_window_extent()
        assert label.y1 < axes[0].get_window_extent().y0


class TestShapes:
    @pytest.mark.parametrize("size", [(1, 1), (1, 3000), (3000, 1), (4, 4), (40, 9000)])
    def test_extreme_pictures(self, tmp_path, size):
        out = tmp_path / "out.png"
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*does not fit its text box")
            fig, _ = memes.meme(Image.new("RGB", size, "navy"), "a", savefig=out)
        assert out.exists()
        assert max(fig.get_size_inches()) * fig.dpi <= 30_001

    def test_ordinary_size_is_unchanged(self):
        # A long screenshot of a phone.
        fig, _ = memes.meme(Image.new("RGB", (400, 6000)), "a")
        assert tuple(fig.get_size_inches()) == (8.0, 120.0)

    @pytest.mark.parametrize("mode", ["1", "L", "LA", "P", "I;16", "CMYK", "RGBA"])
    def test_kinds_of_pictures(self, tmp_path, mode):
        path = tmp_path / ("photo.jpg" if mode == "CMYK" else "photo.png")
        Image.new(mode, (300, 200)).save(path)
        _, ax = memes.meme(path, "hello")
        assert picture(ax).shape == (200, 300, 4)


class TestWrongObjects:
    @pytest.mark.parametrize(
        ("make", "hint"),
        [
            (lambda: plt, "not matplotlib.pyplot. Write fig = plt.gcf()"),
            (lambda: "exam week", "it is the text 'exam week'"),
            (lambda: plt.subplots(1, 2)[1], "it holds several. Choose one of them"),
            (lambda: plt.subplots()[1].bar([1], [1]), "not BarContainer. .* fig = plt.gcf()"),
            (lambda: None, "not NoneType"),
        ],
    )
    def test_memify(self, make, hint):
        with pytest.raises(TypeError, match=hint):
            memes.memify(make(), "hello")

    def test_ax(self, photo):
        with pytest.raises(TypeError, match="not the whole figure"):
            memes.meme(photo, "hello", ax=plt.figure())
        with pytest.raises(TypeError, match="Choose one of them"):
            memes.meme(photo, "hello", ax=plt.subplots(1, 2)[1])


class TestOwnPictureIsSafe:
    @pytest.mark.parametrize(
        "save",
        [
            lambda path: memes.meme(path, "hello", savefig=path),
            lambda path: memes.meme(path, "hello", savefig=path.with_suffix("")),
            lambda path: Meme(path, "hello").save(path),
            lambda path: memes.grid([("other.png", "a"), (path, "b")], savefig=path),
        ],
    )
    def test_not_replaced(self, photo, monkeypatch, save):
        monkeypatch.chdir(photo.parent)
        Image.new("RGB", (30, 20)).save("other.png")
        before = photo.read_bytes()
        with pytest.raises(ValueError, match="would replace your own picture"):
            save(photo)
        assert photo.read_bytes() == before

    def test_another_name_is_fine(self, photo):
        memes.meme(photo, "hello", savefig=photo.with_name("meme.png"))
        memes.meme(photo, "again", savefig=photo.with_name("meme.png"))


class TestCacheFolder:
    @pytest.fixture
    def blocked(self, tmp_path):
        """A folder that can't be created, because a file is in its place."""
        (tmp_path / "file").write_text("")
        with rc_context({"cache_dir": str(tmp_path / "file" / "cache")}):
            yield TemplateCache()

    def test_works_without_it(self, blocked, photo):
        data = photo.read_bytes()
        with pytest.warns(UserWarning, match="Can't save downloads in the folder") as record:
            image = blocked.set_image("https://example.com/a.png", data)
            blocked.set_image("https://example.com/b.png", data)
            blocked.set_catalog([])
        assert len(user_warnings(record)) == 1
        assert image.shape == (200, 300, 4)
        assert blocked.get_image("https://example.com/a.png") is image  # from memory
        assert blocked.get_catalog() is None

    def test_damaged_files_are_ignored(self, photo):
        TemplateCache().set_image("https://example.com/a.png", photo.read_bytes())
        TemplateCache().set_catalog([{"id": "buzz"}])
        files = [p for p in TemplateCache()._cache_dir.rglob("*") if p.is_file()]
        assert len(files) == 2
        for path in files:
            path.write_bytes(path.read_bytes()[:20])
        assert TemplateCache().get_image("https://example.com/a.png") is None
        assert TemplateCache().get_catalog() is None


class TestCharts:
    @pytest.mark.parametrize("options", [{"make_room": True}, {"layout": "top"}])
    @pytest.mark.parametrize("projection", ["polar", "3d"])
    def test_projections(self, tmp_path, projection, options):
        fig, ax = plt.subplots(subplot_kw={"projection": projection})
        height = fig.get_figheight()
        memes.memify(fig, "hello", savefig=tmp_path / "out.png", **options)
        assert fig.get_figheight() > height
        assert ax.get_position().y1 < 1

    def test_repeated_captions_make_room_each_time(self):
        fig, _ = plt.subplots()
        heights = [fig.get_figheight()]
        for _ in range(3):
            memes.memify(fig, "hello", make_room=True)
            heights.append(fig.get_figheight())
        assert heights == sorted(set(heights))
