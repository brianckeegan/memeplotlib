"""Tests for the Meme OO API."""

from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest
from PIL import Image

from memeplotlib._meme import Meme


class TestMemeInit:
    def test_from_template_object(self, sample_template):
        m = Meme(sample_template)
        assert m._get_template() is sample_template

    def test_from_template_object_not_clobbered(self, sample_template):
        """Verify that passing a Template object doesn't get overwritten."""
        m = Meme(sample_template)
        assert m._template is sample_template
        assert m._template_ref is None

    def test_from_template_object_renders(self, sample_template):
        """Verify Meme(template_obj) can render without AttributeError."""
        m = Meme(sample_template, "top", "bottom")
        fig, ax = m.render()
        assert isinstance(fig, plt.Figure)

    def test_from_string_with_lines(self, sample_template):
        m = Meme(sample_template, "top", "bottom")
        assert m._lines == ["top", "bottom"]


class TestMemeChaining:
    def test_top_returns_self(self, sample_template):
        m = Meme(sample_template)
        result = m.top("hello")
        assert result is m

    def test_bottom_returns_self(self, sample_template):
        m = Meme(sample_template)
        result = m.bottom("world")
        assert result is m

    def test_text_returns_self(self, sample_template):
        m = Meme(sample_template)
        result = m.text(0, "hello")
        assert result is m

    def test_chain_top_bottom(self, sample_template):
        m = Meme(sample_template).top("hello").bottom("world")
        assert m._lines == ["hello", "world"]

    def test_top_overwrites(self, sample_template):
        m = Meme(sample_template, "original")
        m.top("replaced")
        assert m._lines[0] == "replaced"

    def test_bottom_pads_empty(self, sample_template):
        m = Meme(sample_template)
        m.bottom("world")
        assert m._lines == ["", "world"]

    def test_text_at_index(self, sample_template):
        m = Meme(sample_template)
        m.text(3, "fourth")
        assert len(m._lines) == 4
        assert m._lines[3] == "fourth"


class TestMemeRender:
    def test_render_returns_figure_axes(self, sample_template):
        m = Meme(sample_template, "top", "bottom")
        fig, ax = m.render()
        assert isinstance(fig, plt.Figure)
        assert ax is not None

    def test_render_onto_existing_axes(self, sample_template):
        fig, ax = plt.subplots()
        m = Meme(sample_template, "hello")
        fig_out, ax_out = m.render(ax=ax)
        assert fig_out is fig
        assert ax_out is ax

    def test_save(self, sample_template, tmp_path):
        m = Meme(sample_template, "save", "test")
        output = tmp_path / "output.png"
        m.save(str(output))
        assert output.exists()
        assert output.stat().st_size > 0

    def test_show_triggers_render(self, sample_template, mocker):
        mocker.patch("matplotlib.pyplot.show")
        m = Meme(sample_template, "hello")
        m.show()
        plt.show.assert_called_once()  # type: ignore[attr-defined]
        assert m._fig is not None


class TestLineOutlineAndStyleOverrides:
    def test_overrides_are_recorded_and_chainable(self, sample_template):
        m = Meme(sample_template, "a", "b")
        assert m.line(1, "b", outline_color="white", outline_width=5, style="none") is m
        assert m._per_line_overrides[1] == {
            "outline_color": "white",
            "outline_width": 5,
            "style": "none",
        }

    def test_pillow_applies_per_line_outline_and_style(self, monkeypatch, sample_image):
        import memeplotlib._pillow as pil
        from memeplotlib._template import DEFAULT_TEXT_POSITIONS

        calls: list[dict] = []
        monkeypatch.setattr(pil, "_draw_caption", lambda img, text, pos, **kw: calls.append(kw))
        pil.render_pillow(
            sample_image,
            ["top", "bottom"],
            list(DEFAULT_TEXT_POSITIONS),
            font="impact",
            color="white",
            outline_color="black",
            outline_width=2.0,
            fontsize=None,
            style="upper",
            per_line_overrides={
                1: {"outline_color": "white", "outline_width": 5, "style": "none"}
            },
        )
        assert calls[0]["outline_color"] == "black" and calls[0]["style"] == "upper"
        assert calls[1]["outline_color"] == "white"
        assert calls[1]["outline_width"] == 5.0
        assert calls[1]["style"] == "none"


class TestEditsAfterRender:
    """Edits made after a render must show up in the next save()/show()."""

    def test_save_after_edit_rerenders(self, sample_template, tmp_path):
        m = Meme(sample_template, "first", "draft")
        m.render()
        m.bottom("final")
        m.save(tmp_path / "out.png")
        texts = [t.get_text() for t in m._ax.texts]
        assert "FINAL" in texts
        assert "DRAFT" not in texts

    @pytest.mark.parametrize(
        "edit",
        [
            lambda m: m.top("x"),
            lambda m: m.bottom("x"),
            lambda m: m.text(2, "x"),
            lambda m: m.line(0, "x", color="red"),
            lambda m: m.with_backend("pillow"),
        ],
    )
    def test_every_mutator_invalidates(self, sample_template, edit):
        m = Meme(sample_template, "a", "b")
        m.render()
        assert edit(m) is m  # still chainable
        assert m._fig is None


class TestMemeForcesPillow:
    """``Meme`` must route client-only knobs to Pillow, exactly like ``meme()``."""

    @pytest.fixture
    def captured(self, monkeypatch, sample_template):
        import memeplotlib._meme as meme_mod

        calls: list[dict] = []

        def fake_render_meme(template, lines, **kwargs):
            calls.append(kwargs)
            return plt.subplots()

        monkeypatch.setattr(meme_mod, "render_meme", fake_render_meme)
        return calls

    @pytest.mark.parametrize(
        "kwargs",
        [{"fontsize": 48}, {"outline_color": "white"}, {"outline_width": 4.0}],
    )
    def test_client_only_knobs_force_pillow(self, captured, sample_template, kwargs):
        Meme(sample_template, "a", "b", **kwargs).render()
        assert captured[0]["force_pillow"] is True

    def test_plain_meme_does_not_force_pillow(self, captured, sample_template):
        Meme(sample_template, "a", "b", font="impact", color="yellow").render()
        assert captured[0]["force_pillow"] is False


@pytest.mark.parametrize("method", ["text", "line"])
def test_negative_index_is_rejected(method, sample_template):
    m = Meme(sample_template, "a", "b")
    with pytest.raises(ValueError, match="index must be >= 0"):
        getattr(m, method)(-1, "z")
    assert m._lines == ["a", "b"]


def test_line_without_styling_clears_the_old_styling(sample_template):
    m = Meme(sample_template).line(0, "a", color="red").line(0, "b")
    assert m._per_line_overrides == {}


def test_show_draws_again_after_the_figure_was_closed(sample_template, monkeypatch):
    open_when_shown = []
    monkeypatch.setattr(plt, "show", lambda: open_when_shown.append(len(plt.get_fignums())))
    m = Meme(sample_template, "a")
    m.show()
    m.show()
    plt.close("all")
    plt.figure()  # takes over the closed figure's number
    m.show()
    assert open_when_shown == [1, 1, 2]


def test_save_keeps_the_dpi_of_render(sample_template, tmp_path):
    def width(**kwargs):
        m.save(tmp_path / "m.png", **kwargs)
        with Image.open(tmp_path / "m.png") as img:
            return img.width

    m = Meme(sample_template, "a")
    assert width(dpi=50) == 400
    assert width() == 1200  # config["dpi"]: save()'s dpi was for that file only
    m.render(dpi=100)
    assert width() == 800
    assert width(dpi=50) == 400


class TestNotebookDisplay:
    def test_shows_the_picture_once(self, sample_template):
        m = Meme(sample_template, "a")
        png, metadata = m._repr_png_()
        with Image.open(io.BytesIO(png)) as img:
            assert img.format == "PNG"
        assert metadata == {"alt": m.alt_text}
        assert not plt.get_fignums()  # or the notebook would show it again

    def test_leaves_a_figure_that_was_already_there(self, sample_template):
        fig, axes = plt.subplots(1, 2)
        m = Meme(sample_template, "a")
        m.render(ax=axes[0])
        m._repr_png_()
        assert plt.fignum_exists(fig.number)

    def test_repr_needs_no_network(self):
        assert repr(Meme("buzz").bottom("b")) == "Meme('buzz', '', 'b')"
