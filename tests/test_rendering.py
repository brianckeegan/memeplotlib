"""Tests for the matplotlib rendering pipeline."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib import patheffects
from matplotlib.backend_bases import FigureCanvasBase

from memeplotlib._rendering import (
    _auto_fontsize,
    _draw_meme_text,
    _smart_wrap,
    render_meme,
    render_memify,
)
from memeplotlib._template import Template, TextPosition


class TestAutoFontsize:
    def test_returns_positive_float(self):
        size = _auto_fontsize("hello", 1.0, 0.2)
        assert size > 0

    def test_longer_text_smaller_font(self):
        short = _auto_fontsize("hi", 1.0, 0.2)
        long = _auto_fontsize("this is a much longer piece of text for the meme", 1.0, 0.2)
        assert long < short

    def test_multi_line_smaller_font(self):
        single = _auto_fontsize("hello", 1.0, 0.2)
        multi = _auto_fontsize("hello\nworld\nfoo", 1.0, 0.2)
        assert multi < single

    def test_wider_box_larger_font(self):
        narrow = _auto_fontsize("hello", 0.3, 0.2)
        wide = _auto_fontsize("hello", 1.0, 0.2)
        assert wide > narrow


class TestAutoFontsizeConfig:
    def test_default_base_size_is_72(self):
        from memeplotlib._config import DEFAULT_FONTSIZE

        assert DEFAULT_FONTSIZE == 72.0

    def test_config_fontsize_affects_auto_size(self):
        from memeplotlib._config import config, rc_context

        with rc_context({"fontsize": 100.0}):
            large = _auto_fontsize("hello", 1.0, 0.2, base_size=config["fontsize"])
        with rc_context({"fontsize": 50.0}):
            small = _auto_fontsize("hello", 1.0, 0.2, base_size=config["fontsize"])
        assert large > small

    def test_explicit_fontsize_overrides_auto(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "hello", pos, fontsize=24.0)
        # The text object should start at the explicit size (may be shrunk by
        # _fit_text_to_box, but never larger)
        assert txt.get_fontsize() <= 24.0


class TestSmartWrap:
    def test_short_text_no_wrap(self):
        assert _smart_wrap("hello", 1.0) == "hello"

    def test_long_text_wrapped(self):
        text = "this is a really long text that should definitely be wrapped into lines"
        result = _smart_wrap(text, 1.0)
        assert "\n" in result

    def test_already_wrapped_unchanged(self):
        text = "line1\nline2"
        assert _smart_wrap(text, 1.0) == text


class TestDrawMemeText:
    def test_creates_text_object(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "hello", pos)
        assert txt is not None
        assert txt.get_text() == "HELLO"  # default style is upper

    def test_text_has_path_effects(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "hello", pos)
        effects = txt.get_path_effects()
        assert len(effects) == 2
        assert isinstance(effects[0], patheffects.Stroke)

    def test_custom_color(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "hello", pos, color="yellow")
        assert txt.get_color() == "yellow"

    def test_style_none_preserves_case(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "Hello World", pos, style="none")
        assert txt.get_text() == "Hello World"

    def test_style_lower(self):
        fig, ax = plt.subplots()
        pos = TextPosition()
        txt = _draw_meme_text(ax, "HELLO", pos, style="lower")
        assert txt.get_text() == "hello"


class TestRenderMeme:
    def test_returns_figure_and_axes(self, sample_template):
        fig, ax = render_meme(sample_template, ["top", "bottom"])
        assert isinstance(fig, plt.Figure)
        assert ax is not None

    def test_axis_is_off(self, sample_template):
        fig, ax = render_meme(sample_template, ["hello", "world"])
        # Check that axis frame/ticks are hidden
        assert not ax.axison

    def test_renders_with_no_text(self, sample_template):
        fig, ax = render_meme(sample_template, [])
        assert isinstance(fig, plt.Figure)

    def test_renders_with_one_line(self, sample_template):
        fig, ax = render_meme(sample_template, ["top only"])
        assert isinstance(fig, plt.Figure)

    def test_renders_onto_existing_axes(self, sample_template):
        fig, ax = plt.subplots()
        fig_out, ax_out = render_meme(sample_template, ["hi", "there"], ax=ax)
        assert fig_out is fig
        assert ax_out is ax

    def test_custom_figsize(self, sample_template):
        fig, ax = render_meme(sample_template, ["test"], figsize=(4, 3))
        w, h = fig.get_size_inches()
        assert w == pytest.approx(4)
        assert h == pytest.approx(3)

    def test_custom_dpi(self, sample_template):
        fig, ax = render_meme(sample_template, ["test"], dpi=72)
        assert fig.dpi == 72

    def test_text_objects_present(self, sample_template):
        fig, ax = render_meme(sample_template, ["top text", "bottom text"])
        texts = ax.texts
        assert len(texts) == 2

    def test_extra_lines_ignored(self, sample_template):
        # Template has 2 positions, 3 lines given — third should be ignored
        with pytest.warns(UserWarning, match="caption slot"):
            fig, ax = render_meme(sample_template, ["one", "two", "three"])
        texts = ax.texts
        assert len(texts) == 2


@pytest.mark.parametrize("backend", ["pillow", "matplotlib"])
@pytest.mark.parametrize(("align", "edge"), [("left", 0.1), ("center", 0.5), ("right", 0.9)])
def test_captions_keep_to_their_side_of_the_box(backend, align, edge):
    box = TextPosition(anchor_x=0.1, anchor_y=0.3, scale_x=0.8, scale_y=0.4, align=align)
    template = Template(id="t", name="t", image_url="unused", text_positions=[box])
    template._image_array = np.full((200, 400, 4), (0, 0, 0, 255), np.uint8)

    fig, _ = render_meme(template, ["HI"], backend=backend)
    fig.canvas.draw()
    pixels = np.asarray(fig.canvas.buffer_rgba())
    columns = np.flatnonzero((pixels == 255).all(axis=2).any(axis=0))
    near = {"left": columns.min(), "right": columns.max(), "center": np.median(columns)}[align]
    assert near / pixels.shape[1] == pytest.approx(edge, abs=0.03)


def test_failure_closes_the_new_figure(sample_template):
    before = plt.get_fignums()
    with pytest.raises(ValueError):
        render_meme(sample_template, ["hi"], color="bogus", backend="matplotlib")
    assert plt.get_fignums() == before


class TestRenderMemify:
    def test_adds_overlay_axes(self):
        fig, ax = plt.subplots()
        ax.plot([1, 2, 3], [1, 4, 9])
        result = render_memify(fig, ["stonks"])
        assert result is fig
        # Should have added an overlay axes
        assert len(fig.axes) == 2

    def test_overlay_has_text(self):
        fig, ax = plt.subplots()
        render_memify(fig, ["top", "bottom"])
        overlay_ax = fig.axes[-1]
        assert len(overlay_ax.texts) == 2

    def test_position_top_only(self):
        fig, ax = plt.subplots()
        render_memify(fig, ["header"], position="top")
        overlay_ax = fig.axes[-1]
        assert len(overlay_ax.texts) == 1

    def test_position_bottom_only(self):
        fig, ax = plt.subplots()
        render_memify(fig, ["footer"], position="bottom")
        overlay_ax = fig.axes[-1]
        assert len(overlay_ax.texts) == 1

    def test_position_center(self):
        fig, ax = plt.subplots()
        render_memify(fig, ["centered"], position="center")
        overlay_ax = fig.axes[-1]
        assert len(overlay_ax.texts) == 1

    def test_invalid_position_raises(self):
        fig, ax = plt.subplots()
        with pytest.raises(ValueError, match="Invalid position"):
            render_memify(fig, ["text"], position="diagonal")

    @pytest.mark.parametrize("close", [plt.close, FigureCanvasBase])
    def test_closed_figure_matches_open_figure(self, close):
        """Notebooks close a figure when its cell ends; caption it in the next.

        matplotlib 3.11 leaves a closed figure with a plain canvas that can't
        render. ``FigureCanvasBase(fig)`` attaches one on any version.
        """
        sizes = []
        for prepare in (lambda fig: None, close):
            fig, ax = plt.subplots()
            ax.bar(["Mon", "Tue"], [1, 7])
            prepare(fig)
            render_memify(fig, ["a caption that has to shrink to fit"], fontsize=90)
            sizes.append(fig.axes[-1].texts[0].get_fontsize())
        assert sizes[0] == sizes[1] < 90

    def test_dollar_signs_are_text(self):
        fig = plt.figure()
        render_memify(fig, ["$5 & 10% of $20"])
        fig.canvas.draw()  # raised ParseException
        assert not fig.axes[-1].texts[0].get_parse_math()

    def test_captions_cover_every_chart(self):
        fig, ax = plt.subplots()
        ax.twinx()
        ax.set_zorder(5)
        render_memify(fig, ["hello"])
        assert fig.axes[-1].get_zorder() > 5

    def test_chart_stays_the_current_axes(self):
        fig, ax = plt.subplots()
        render_memify(fig, ["hello"])
        assert plt.gca() is ax

    @pytest.mark.parametrize("bad", [{"style": "bogus"}, {"color": "bogus"}])
    def test_failure_leaves_no_overlay(self, bad):
        fig, ax = plt.subplots()
        with pytest.raises(ValueError):
            render_memify(fig, ["hello"], **bad)
        assert fig.axes == [ax]

    def test_subfigure_of_closed_figure(self, sample_template):
        fig = plt.figure()
        ax = fig.subfigures(1, 2)[0].subplots()
        FigureCanvasBase(fig)
        render_meme(sample_template, ["top"], ax=ax, backend="matplotlib")
        assert len(ax.texts) == 1


class TestAnimatedMemegenResponses:
    @staticmethod
    def _gif(frames):
        import io

        from PIL import Image

        imgs = [Image.new("RGB", (8, 8), c) for c in frames]
        buf = io.BytesIO()
        imgs[0].save(buf, format="GIF", save_all=True, append_images=imgs[1:], duration=50)
        return buf.getvalue()

    def test_animated_gif_shows_last_frame(self):
        import io

        import numpy as np
        from PIL import Image

        from memeplotlib._rendering import _still_frame

        still = Image.open(io.BytesIO(_still_frame(self._gif(["black", "red"])))).convert("RGB")
        assert tuple(np.array(still)[0, 0]) == (255, 0, 0)

    def test_static_images_pass_through_unchanged(self):
        from memeplotlib._rendering import _still_frame

        single = self._gif(["blue"])
        assert _still_frame(single) == single


class TestUnfittableCaptionWarning:
    _LONG = " ".join(["unreasonably"] * 120)

    def test_matplotlib_backend_warns_for_unfittable_caption(self, sample_template):
        with pytest.warns(UserWarning, match="does not fit its text box") as record:
            render_meme(sample_template, [self._LONG])
        assert record[0].filename == __file__

    def test_pillow_backend_warns_for_unfittable_caption(self, sample_template):
        with pytest.warns(UserWarning, match="does not fit its text box") as record:
            render_meme(sample_template, [self._LONG], backend="pillow")
        assert record[0].filename == __file__

    @pytest.mark.parametrize("backend", ["matplotlib", "pillow"])
    def test_short_caption_does_not_warn(self, sample_template, backend, recwarn):
        render_meme(sample_template, ["short", "caption"], backend=backend)
        assert not [w for w in recwarn if "does not fit" in str(w.message)]


class TestDroppedLinesWarning:
    def test_extra_lines_warn(self, sample_template):
        with pytest.warns(UserWarning, match=r"2 caption slot\(s\); ignoring extra text: 'three'"):
            render_meme(sample_template, ["one", "two", "three"])

    def test_empty_extra_lines_do_not_warn(self, sample_template, recwarn):
        render_meme(sample_template, ["one", "two", ""])
        assert not [w for w in recwarn if "caption slot" in str(w.message)]

    def test_memify_extra_lines_warn(self):
        fig, _ = plt.subplots()
        with pytest.warns(UserWarning, match="memify position 'top' has 1 caption slot"):
            render_memify(fig, ["kept", "dropped"], position="top")

    def test_warning_points_at_caller(self, sample_template):
        from memeplotlib import meme

        sample_template.is_memegen = True
        with pytest.warns(UserWarning, match="caption slot") as record:
            meme(sample_template, "a", "b", "c")
        assert record[0].filename == __file__


class TestPillowFontCaching:
    def test_loaded_fonts_are_reused(self):
        from memeplotlib._fonts import resolve_font
        from memeplotlib._pillow import load_font

        _, path = resolve_font("anton")
        assert load_font(path, 40) is load_font(path, 40)
        assert load_font(path, 40) is not load_font(path, 41)


class TestPillowOutlineScaling:
    def test_default_width_matches_memegen_ratio(self):
        from memeplotlib._pillow import _stroke_width

        # outline_width=2.0 (the default) gives font_size / 12, like memegen.
        assert _stroke_width(48, 2.0) == 4
        assert _stroke_width(240, 2.0) == 20

    def test_scales_with_outline_width(self):
        from memeplotlib._pillow import _stroke_width

        assert _stroke_width(120, 4.0) == 2 * _stroke_width(120, 2.0)

    def test_zero_width_disables_outline(self):
        from memeplotlib._pillow import _stroke_width

        assert _stroke_width(200, 0.0) == 0

    def test_small_text_keeps_a_visible_outline(self):
        from memeplotlib._pillow import _stroke_width

        assert _stroke_width(8, 0.5) == 1

    def test_large_caption_gets_proportional_stroke(self, monkeypatch):
        import numpy as np
        from PIL import ImageDraw

        from memeplotlib import _pillow as pil
        from memeplotlib._template import TextPosition

        calls = []
        original = ImageDraw.ImageDraw.multiline_text

        def spy(self, xy, text, *args, **kwargs):
            calls.append(kwargs)
            return original(self, xy, text, *args, **kwargs)

        monkeypatch.setattr(ImageDraw.ImageDraw, "multiline_text", spy)
        image = np.full((1200, 1200, 4), 255, dtype=np.uint8)
        pil.render_pillow(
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
