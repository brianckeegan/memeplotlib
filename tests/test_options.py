"""Tests for options a backend can't apply, and for rendering into existing axes."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pytest

from memeplotlib import Meme, Template, _fallback, meme, memify, rc_context
from memeplotlib import _rendering as rendering
from tests.conftest import user_warnings


@pytest.fixture
def buzz(sample_image):
    tmpl = Template(id="buzz", name="Buzz", image_url="unused", is_memegen=True)
    tmpl._image_array = sample_image
    return tmpl


@pytest.fixture
def used_backend(monkeypatch):
    """Record which backend draws, without any network access."""
    used = []
    for name in ("memegen", "pillow", "matplotlib"):

        def fake(*args, _name=name, **kwargs):
            used.append(_name)
            return plt.subplots()

        monkeypatch.setattr(rendering, f"_render_via_{name}", fake)
    return used


class TestConfiguredOutline:
    @pytest.mark.parametrize("rc", [{"outline_color": "red"}, {"outline_width": 5.0}])
    def test_selects_pillow_under_auto(self, buzz, used_backend, rc):
        with rc_context(rc):
            Meme(buzz, "hi").render()
        assert used_backend == ["pillow"]

    def test_default_outline_keeps_memegen(self, buzz, used_backend, recwarn):
        Meme(buzz, "hi").render()
        assert used_backend == ["memegen"]
        assert not user_warnings(recwarn)


class TestIgnoredOptions:
    def test_memegen_only_options_warn_elsewhere(self, sample_image_file):
        with pytest.warns(UserWarning, match=r"width, template_style ignored.*'pillow'") as rec:
            meme(sample_image_file, "hi", width=300, template_style="maga")
        assert user_warnings(rec)[0].filename == __file__

    def test_client_side_options_warn_under_memegen(self, buzz, used_backend):
        m = Meme(buzz, fontsize=40, outline_color="red", backend="memegen").line(
            0, "a", color="red"
        )
        expected = r"fontsize, outline_color, per-line overrides ignored.*'memegen'"
        with pytest.warns(UserWarning, match=expected):
            m.render()

    def test_per_line_overrides_warn_under_matplotlib(self, buzz, used_backend):
        with pytest.warns(UserWarning, match=r"per-line overrides ignored.*'matplotlib'"):
            Meme(buzz, backend="matplotlib").line(0, "a", color="red").render()

    def test_config_defaults_and_no_op_values_do_not_warn(self, sample_image_file, recwarn):
        with rc_context({"width": 300, "layout": "top"}):
            meme(sample_image_file, "hi", extension="png")
        assert not user_warnings(recwarn)


class TestExistingAxes:
    def test_neighboring_plots_keep_their_layout(self, sample_image_file):
        fig, (left, right) = plt.subplots(1, 2)
        before = left.get_position().bounds, right.get_position().bounds
        meme(sample_image_file, "hi", ax=left)
        assert (left.get_position().bounds, right.get_position().bounds) == before

    def test_constrained_layout_is_respected(self, sample_image_file, recwarn):
        _, axes = plt.subplots(1, 2, layout="constrained")
        meme(sample_image_file, "hi", ax=axes[0])
        assert not user_warnings(recwarn)

    def test_new_figures_are_still_borderless(self, sample_image_file):
        _, ax = meme(sample_image_file, "hi")
        assert ax.get_position().bounds == (0, 0, 1, 1)

    def test_subfigure_axes_return_and_save_the_root_figure(self, sample_image_file, tmp_path):
        root = plt.figure()
        ax = root.subfigures(1, 2)[0].subplots()
        fig, _ = meme(sample_image_file, "hi", ax=ax, savefig=tmp_path / "out.png")
        assert fig is root
        assert (tmp_path / "out.png").exists()


class TestTextOptions:
    """Extra options go to matplotlib's ``Axes.text``."""

    def test_every_caption_gets_them(self, sample_image_file):
        # Asking for these chooses the matplotlib backend; Pillow can't rotate text.
        _, ax = meme(sample_image_file, "hello", "world", alpha=0.5, rotation=15, zorder=99)
        assert len(ax.texts) == 2
        for text in ax.texts:
            assert (text.get_alpha(), text.get_rotation(), text.get_zorder()) == (0.5, 15, 99)

    def test_memify(self):
        fig = memify(plt.figure(), "caption", alpha=0.7, rotation=45)
        (text,) = fig.axes[-1].texts
        assert (text.get_alpha(), text.get_rotation()) == (0.7, 45)

    def test_alias_overrides_the_default(self, sample_image_file):
        _, ax = meme(sample_image_file, "hi", weight="normal", ha="left")
        (text,) = ax.texts
        assert text.get_fontweight() == "normal"
        assert text.get_horizontalalignment() == "left"


@pytest.mark.parametrize("backend", ["pillow", "matplotlib"])
def test_captions_must_be_text(sample_image_file, backend):
    for captions, message in [(["a", "b"], "star before"), (2026, "2026 .int.")]:
        with pytest.raises(TypeError, match=message):
            meme(sample_image_file, captions, backend=backend)
        with pytest.raises(TypeError, match=message):
            memify(plt.figure(), captions)


def test_none_is_an_empty_caption(sample_image_file):
    _, ax = meme(sample_image_file, None, "below", backend="matplotlib")
    assert [text.get_text() for text in ax.texts] == ["BELOW"]


@pytest.mark.parametrize("value", [{"layout": "bottom"}, {"layout": "top", "position": "top"}])
def test_memify_rejects_unusable_layouts(value):
    with pytest.raises(ValueError, match="layout"):
        memify(plt.figure(), "hello", **value)


def test_none_means_the_default(buzz, used_backend):
    meme(buzz, "hi", fontsize=None, outline_color=None, outline_width=None)
    assert used_backend == ["memegen"]


def test_background_has_two_captions(buzz, used_backend):
    buzz.lines_count = 4
    with pytest.warns(UserWarning, match="custom background has 2 .* ignoring extra text: 'c'"):
        meme(buzz, "a", "b", "c", background="https://example.com/bg.png")


def test_pillow_warns_about_characters_that_no_font_has(sample_image_file, monkeypatch):
    monkeypatch.setattr(_fallback, "_best_font", lambda characters: None)
    with pytest.warns(UserWarning, match="your fonts has '你', '好'; a box") as record:
        meme(sample_image_file, "hi 你好 你")
    assert len(record) == 1


@pytest.mark.parametrize("captions", [(), ("hello",)])
@pytest.mark.parametrize(
    ("options", "hint"),
    [
        ({"colour": "red"}, "Did you mean 'color'"),
        ({"top": "a", "bottom": "b"}, "'top'. Write each caption after"),
        ({"xyzzy": 1}, r"See help\(memeplotlib"),
    ],
)
def test_unknown_options_are_errors(buzz, captions, options, hint):
    with pytest.raises(TypeError, match=hint):
        meme(buzz, *captions, **options)
    with pytest.raises(TypeError, match=r"memify\(\) has no option"):
        memify(plt.figure(), *captions, **options)
