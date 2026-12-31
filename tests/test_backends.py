"""Tests for the memegen / pillow rendering backends and the dispatcher."""

from __future__ import annotations

import io

import matplotlib.pyplot as plt
import pytest
import requests
from PIL import Image

import memeplotlib as memes
from memeplotlib import Meme, meme
from memeplotlib import _rendering as rendering
from memeplotlib._rendering import _select_backend
from memeplotlib._template import Template
from tests.conftest import RENDERED_BUZZ, memegen_rendered_pattern, requested, user_warnings


def select(backend, *, is_memegen=True, **changes):
    """Choose a backend as if the options in *changes* were given."""
    options = {
        "font": "impact",
        "force_pillow": False,
        "text_kwargs": {},
        "per_line_overrides": None,
        "style": "upper",
        **changes,
    }
    template = Template(id="x", name="x", image_url="unused", is_memegen=is_memegen)
    return _select_backend(backend, template, **options)


class TestBackendSelection:
    @pytest.mark.parametrize(
        ("options", "chosen"),
        [
            ({}, "memegen"),
            ({"is_memegen": False}, "pillow"),
            ({"force_pillow": True}, "pillow"),
            ({"font": "papyrus"}, "pillow"),
            ({"style": "lower"}, "pillow"),
            ({"style": "none"}, "pillow"),
            ({"per_line_overrides": {1: {"fontsize": 48}}}, "pillow"),
            # Only matplotlib can apply these, whatever else is asked for.
            ({"text_kwargs": {"alpha": 0.5}}, "matplotlib"),
            ({"text_kwargs": {"alpha": 0.5}, "force_pillow": True}, "matplotlib"),
            ({"text_kwargs": {"alpha": 0.5}, "is_memegen": False}, "matplotlib"),
        ],
    )
    def test_auto(self, options, chosen, recwarn):
        assert select("auto", **options) == chosen
        assert not user_warnings(recwarn)

    @pytest.mark.parametrize(
        ("backend", "options", "warning", "chosen"),
        [
            ("memegen", {"is_memegen": False}, "not from the memegen catalog", "pillow"),
            ("memegen", {"text_kwargs": {"rotation": 15}}, "ignored by backend", "memegen"),
            ("pillow", {"text_kwargs": {"rotation": 15}}, "ignored by backend", "pillow"),
            ("memegen", {"style": "none"}, "own text casing", "memegen"),
        ],
    )
    def test_your_choice_with_a_warning(self, backend, options, warning, chosen):
        with pytest.warns(UserWarning, match=warning):
            assert select(backend, **options) == chosen

    def test_matplotlib_takes_every_option(self, recwarn):
        assert select("matplotlib", text_kwargs={"rotation": 15}) == "matplotlib"
        assert not user_warnings(recwarn)

    def test_unknown_backend_raises(self):
        with pytest.raises(ValueError, match="Unknown backend"):
            select("qubit")


class TestRequests:
    """What memeplotlib asks of memegen and other servers."""

    def test_memegen_draws_its_own_templates(self, memegen, tmp_path):
        out = tmp_path / "out.png"
        meme("buzz", "memes", "everywhere", savefig=out)
        assert out.exists()
        assert requested(memegen)[-1].endswith("/images/buzz/MEMES/EVERYWHERE.png")
        assert not any(url.endswith("/images/buzz.png") for url in requested(memegen))

    def test_options_for_memegen_are_sent(self, memegen):
        meme("buzz", "a", template_style="x", width=600, height=400, extension="jpg")
        url = requested(memegen)[-1]
        assert "/images/buzz/A.jpg?" in url
        for option in ("style=x", "width=600", "height=400"):
            assert option in url

    def test_fontsize_needs_only_the_blank(self, memegen):
        meme("buzz", "hello", fontsize=48)
        assert requested(memegen)[-1].endswith("/images/buzz.png")
        assert not any("/images/buzz/" in url for url in requested(memegen))

    def test_other_pictures_do_not_involve_memegen(self, memegen, png_bytes):
        memegen.get("https://example.com/foo.png", body=png_bytes)
        meme("https://example.com/foo.png", "hello", "world")
        assert requested(memegen) == ["https://example.com/foo.png"]

    def test_background_uses_the_custom_template(self, memegen, png_bytes):
        memegen.get(memegen_rendered_pattern("custom"), body=png_bytes)
        meme("buzz", "a", "b", background="https://example.com/bg.png")
        url = requested(memegen)[-1]
        assert "/images/custom/" in url
        assert "background=https://example.com/bg.png" in url

    @pytest.mark.parametrize(
        ("options", "settings", "sent"),
        [
            # A template keeps its own font and colors unless you change them.
            ({}, {}, None),
            ({"font": "default"}, {}, None),
            ({"font": "impact"}, {}, "font=impact"),
            ({}, {"font": "comic"}, "font=comic"),
            ({"color": "yellow"}, {}, "color=yellow,yellow"),  # one for each line
            ({"color": "white,red"}, {}, "color=white,red"),
            ({}, {"color": "yellow"}, "color=yellow,yellow"),
        ],
    )
    def test_font_and_color(self, memegen, options, settings, sent):
        with memes.rc_context(settings):
            meme("buzz", "a", "b", **options)
        url = requested(memegen)[-1]
        if sent:
            assert sent in url
        else:
            assert "font=" not in url
            assert "color=" not in url


class TestCachedMemes:
    @staticmethod
    def _drawn(memegen):
        """How many memes memegen has drawn."""
        return len([url for url in requested(memegen) if "/images/buzz/" in url])

    def test_the_same_meme_is_requested_once(self, memegen):
        pictures = [meme("buzz", "a", "b")[1].images[0].get_array() for _ in range(2)]
        assert (pictures[0] == pictures[1]).all()
        assert self._drawn(memegen) == 1
        meme("buzz", "a", "c")
        assert self._drawn(memegen) == 2

    def test_cache_can_be_turned_off(self, memegen):
        with memes.rc_context({"cache_enabled": False}):
            meme("buzz", "a", "b")
            meme("buzz", "a", "b")
        assert self._drawn(memegen) == 2


class TestMemegenProblems:
    def test_422_falls_back_to_pillow(self, memegen, png_bytes):
        memegen.upsert("GET", RENDERED_BUZZ, body=png_bytes, status=422)
        with (
            pytest.warns(UserWarning, match="template_style ignored"),
            pytest.warns(UserWarning, match="422") as record,
        ):
            meme("buzz", "a", "b", template_style="nope")
        assert record[0].filename == __file__
        assert requested(memegen)[-1].endswith("/images/buzz.png")

    def test_other_errors_still_raise(self, memegen):
        memegen.upsert("GET", RENDERED_BUZZ, status=404)
        with pytest.raises(requests.HTTPError):
            meme("buzz", "a", "b")


class TestApiKey:
    @pytest.fixture(autouse=True)
    def _no_key(self, monkeypatch):
        monkeypatch.delenv("MEMEPLOTLIB_API_KEY", raising=False)

    @pytest.fixture
    def keyed(self, monkeypatch):
        monkeypatch.setitem(memes.config, "api_key", "secret-key")

    def test_key_sent_to_memegen_only_with_watermark_off(self, keyed, memegen):
        meme("buzz", "a", "b")
        assert {c.request.headers["X-API-KEY"] for c in memegen.calls} == {"secret-key"}
        assert "watermark=none" in requested(memegen)[-1]
        assert not any("secret-key" in url for url in requested(memegen))

    def test_key_never_sent_to_other_hosts(self, keyed, memegen, png_bytes):
        memegen.get("https://example.com/photo.png", body=png_bytes)
        meme("https://example.com/photo.png", "a")
        assert "X-API-KEY" not in memegen.calls[0].request.headers

    def test_env_var_is_used(self, monkeypatch, memegen):
        monkeypatch.setenv("MEMEPLOTLIB_API_KEY", "from-env")
        meme("buzz", "a")
        assert memegen.calls[-1].request.headers["X-API-KEY"] == "from-env"

    def test_no_key_no_header_no_watermark_param(self, memegen):
        meme("buzz", "a")
        assert "X-API-KEY" not in memegen.calls[-1].request.headers
        assert "watermark=" not in requested(memegen)[-1]

    def test_repr_masks_key(self, keyed):
        assert "secret-key" not in repr(memes.config)
        assert "'api_key': '***'" in repr(memes.config)


class TestAnimatedFiles:
    @pytest.fixture
    def animation(self, memegen):
        frames = [Image.new("RGB", (40, 30), color) for color in ("red", "green", "blue")]
        buffer = io.BytesIO()
        frames[0].save(buffer, format="GIF", save_all=True, append_images=frames[1:])
        memegen.upsert("GET", RENDERED_BUZZ, body=buffer.getvalue())
        return buffer.getvalue()

    def test_gif_file_is_animated(self, animation, tmp_path):
        meme("buzz", "a", extension="gif", savefig=tmp_path / "a.GIF")
        assert (tmp_path / "a.GIF").read_bytes() == animation
        Meme("buzz", "a", extension="gif").save(tmp_path / "b.gif")
        assert (tmp_path / "b.gif").read_bytes() == animation

    def test_open_file_is_animated_unless_it_has_another_format(self, animation):
        file, still = io.BytesIO(), io.BytesIO()
        meme("buzz", "a", extension="gif", savefig=file)
        Meme("buzz", "a", extension="gif").save(still, format="png")
        assert file.getvalue() == animation
        with Image.open(still) as image:
            assert image.format == "PNG"

    def test_other_files_hold_one_frame(self, animation, tmp_path):
        meme("buzz", "a", extension="webp", savefig=tmp_path / "a.png")
        _, axes = plt.subplots(1, 2)
        meme("buzz", "a", extension="webp", ax=axes[0], savefig=tmp_path / "two.webp")
        _, ax = meme("buzz", "a", extension="webp")
        meme("buzz", "a", ax=ax, backend="pillow", savefig=tmp_path / "reused.webp")
        for name in ("a.png", "two.webp", "reused.webp"):
            with Image.open(tmp_path / name) as img:
                assert getattr(img, "n_frames", 1) == 1, name


class TestBarBackend:
    @pytest.fixture
    def used(self, monkeypatch):
        used = []
        for name in ("render_via_memegen", "render_caption_bar"):
            original = getattr(rendering, name)

            def spy(*args, _name=name, _original=original, **kwargs):
                used.append((_name, args[1]))
                return _original(*args, **kwargs)

            monkeypatch.setattr(rendering, name, spy)
        return used

    def test_memegen_draws_the_bar_only_when_it_has_to(self, used, memegen, recwarn):
        meme("buzz", "As typed", layout="top")
        meme("buzz", "As typed", layout="top", width=300)
        meme("buzz", "As typed", layout="top", backend="memegen")
        assert [name for name, _ in used] == ["render_caption_bar"] + ["render_via_memegen"] * 2
        assert "As_typed.png?" in requested(memegen)[-1]
        assert not user_warnings(recwarn)
