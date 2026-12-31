"""Tests for the memegen / pillow rendering backends and the dispatcher."""

from __future__ import annotations

import io
import re

import matplotlib.pyplot as plt
import numpy as np
import pytest
import responses
from PIL import Image

import memeplotlib as memes
from memeplotlib import Meme, meme
from memeplotlib import _rendering as rendering
from memeplotlib._rendering import _select_backend
from memeplotlib._template import Template
from tests.conftest import memegen_rendered_pattern, user_warnings

API_BASE = "https://api.memegen.link"

pytestmark = pytest.mark.uses_default_backend


@pytest.fixture
def fake_png_bytes():
    rng = np.random.default_rng(seed=7)
    img = Image.fromarray(rng.integers(0, 255, (80, 160, 3), dtype=np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def buzz_metadata_response():
    """Register a memegen catalog + per-template metadata mock."""
    responses.add(responses.GET, f"{API_BASE}/templates/", json=[])
    responses.add(
        responses.GET,
        f"{API_BASE}/templates/buzz",
        json={
            "id": "buzz",
            "name": "Buzz Lightyear",
            "lines": 2,
            "overlays": 0,
            "styles": [],
            "blank": f"{API_BASE}/images/buzz.png",
            "keywords": [],
            "example": {"text": []},
        },
    )


@pytest.fixture(autouse=True)
def _isolate_registry_and_cache(tmp_path, monkeypatch):
    import memeplotlib._template as t
    from memeplotlib import config

    monkeypatch.setitem(config, "cache_dir", str(tmp_path / "cache"))
    monkeypatch.setitem(config, "cache_enabled", False)
    original = t._registry
    t._registry = None
    yield
    t._registry = original


class TestBackendSelection:
    def _tmpl(self, *, is_memegen: bool):
        return Template(
            id="x",
            name="x",
            image_url="https://example.com/x.png",
            is_memegen=is_memegen,
        )

    def test_explicit_backend_passes_through(self):
        assert (
            _select_backend(
                "pillow",
                self._tmpl(is_memegen=True),
                font="impact",
                force_pillow=False,
                text_kwargs={},
                per_line_overrides=None,
            )
            == "pillow"
        )

    def test_unknown_backend_raises(self):
        with pytest.raises(ValueError, match="Unknown backend"):
            _select_backend(
                "qubit",
                self._tmpl(is_memegen=True),
                font="impact",
                force_pillow=False,
                text_kwargs={},
                per_line_overrides=None,
            )

    def test_memegen_falls_back_when_template_not_memegen(self):
        with pytest.warns(UserWarning, match="not from the memegen catalog"):
            chosen = _select_backend(
                "memegen",
                self._tmpl(is_memegen=False),
                font="impact",
                force_pillow=False,
                text_kwargs={},
                per_line_overrides=None,
            )
        assert chosen == "pillow"

    def test_auto_picks_memegen_for_memegen_template(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=True),
            font="impact",
            force_pillow=False,
            text_kwargs={},
            per_line_overrides=None,
        )
        assert chosen == "memegen"

    def test_auto_picks_pillow_for_custom_template(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=False),
            font="impact",
            force_pillow=False,
            text_kwargs={},
            per_line_overrides=None,
        )
        assert chosen == "pillow"

    def test_auto_picks_pillow_when_force_pillow(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=True),
            font="impact",
            force_pillow=True,
            text_kwargs={},
            per_line_overrides=None,
        )
        assert chosen == "pillow"

    def test_auto_picks_pillow_for_unknown_font(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=True),
            font="papyrus",  # not in MEMEGEN_FONT_ALIASES
            force_pillow=False,
            text_kwargs={},
            per_line_overrides=None,
        )
        assert chosen == "pillow"

    @pytest.mark.parametrize("is_memegen", [True, False])
    @pytest.mark.parametrize("force_pillow", [True, False])
    def test_auto_picks_matplotlib_with_text_kwargs(self, is_memegen, force_pillow):
        # Only the matplotlib backend draws with Axes.text, so it wins even
        # when other knobs would otherwise pick Pillow.
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=is_memegen),
            font="impact",
            force_pillow=force_pillow,
            text_kwargs={"alpha": 0.5},
            per_line_overrides=None,
        )
        assert chosen == "matplotlib"

    @pytest.mark.parametrize("backend", ["memegen", "pillow"])
    def test_explicit_backend_warns_about_ignored_text_kwargs(self, backend):
        with pytest.warns(UserWarning, match="ignored by backend"):
            chosen = _select_backend(
                backend,
                self._tmpl(is_memegen=True),
                font="impact",
                force_pillow=False,
                text_kwargs={"rotation": 15},
                per_line_overrides=None,
            )
        assert chosen == backend

    def test_explicit_matplotlib_does_not_warn(self, recwarn):
        _select_backend(
            "matplotlib",
            self._tmpl(is_memegen=True),
            font="impact",
            force_pillow=False,
            text_kwargs={"rotation": 15},
            per_line_overrides=None,
        )
        assert not [w for w in recwarn if issubclass(w.category, UserWarning)]

    def test_auto_picks_pillow_with_per_line_overrides(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(is_memegen=True),
            font="impact",
            force_pillow=False,
            text_kwargs={},
            per_line_overrides={1: {"fontsize": 48}},
        )
        assert chosen == "pillow"


class TestMemeMemegenBackend:
    @responses.activate
    def test_meme_calls_memegen_render_url(self, buzz_metadata_response, fake_png_bytes, tmp_path):
        # The dispatcher constructs an `/images/buzz/<lines>.png` URL; mock
        # the whole pattern so any caption text returns the same fake PNG.
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        out = tmp_path / "out.png"
        fig, ax = meme("buzz", "memes", "everywhere", savefig=out, backend="auto")
        assert out.exists()
        # The blank URL must NOT have been fetched under the memegen backend.
        called = [str(c.request.url) for c in responses.calls]
        assert any("/images/buzz/" in u for u in called)
        assert not any(u.endswith("/images/buzz.png") for u in called)

    @responses.activate
    def test_meme_with_template_style_and_dimensions(
        self, buzz_metadata_response, fake_png_bytes, tmp_path
    ):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme(
            "buzz",
            "hi",
            "world",
            template_style="x",
            width=600,
            height=400,
            extension="jpg",
            backend="memegen",
            savefig=tmp_path / "x.jpg",
        )
        assert any(
            "style=x" in str(c.request.url) and "width=600" in str(c.request.url)
            for c in responses.calls
        )

    @responses.activate
    def test_fontsize_forces_pillow_under_auto(
        self, buzz_metadata_response, fake_png_bytes, tmp_path
    ):
        # When the user passes fontsize=, auto must fall through to pillow,
        # which fetches the blank (NOT a rendered URL).
        responses.add(
            responses.GET,
            f"{API_BASE}/images/buzz.png",
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "hello", fontsize=48, savefig=tmp_path / "p.png")
        called = [str(c.request.url) for c in responses.calls]
        assert any(u.endswith("/images/buzz.png") for u in called)
        # No rendered-URL request.
        assert not any("/images/buzz/" in u for u in called)


class TestMemeCustomTemplate:
    @responses.activate
    def test_custom_url_uses_pillow(self, fake_png_bytes, tmp_path):
        responses.add(
            responses.GET,
            "https://example.com/foo.png",
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme(
            "https://example.com/foo.png",
            "hello",
            "world",
            savefig=tmp_path / "out.png",
        )
        called = [str(c.request.url) for c in responses.calls]
        # The custom URL was fetched; nothing routed to memegen.
        assert any(u == "https://example.com/foo.png" for u in called)
        assert not any("api.memegen.link" in u for u in called)


class TestBuildMemegenUrlReexport:
    def test_reexported(self):
        assert hasattr(memes, "build_memegen_url")
        url = memes.build_memegen_url("buzz", ["hi"], api_base="https://api.memegen.link")
        assert url == "https://api.memegen.link/images/buzz/hi.png"


class TestMemegenBackground:
    @responses.activate
    def test_background_renders_via_custom_template(self, buzz_metadata_response, fake_png_bytes):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("custom"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", "b", backend="memegen", background="https://example.com/bg.png")
        rendered = [
            str(c.request.url) for c in responses.calls if "/images/custom/" in c.request.url
        ]
        assert rendered and "background=https://example.com/bg.png" in rendered[0]


class TestMemegenFontDefault:
    """memegen renders keep each template's designed font unless asked."""

    def _render(self, fake_png_bytes, **kwargs):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", "b", backend="memegen", **kwargs)
        return [str(c.request.url) for c in responses.calls if "/images/buzz/" in c.request.url][0]

    @responses.activate
    def test_default_font_is_not_sent(self, buzz_metadata_response, fake_png_bytes):
        assert "font=" not in self._render(fake_png_bytes)

    @responses.activate
    def test_explicit_font_is_sent(self, buzz_metadata_response, fake_png_bytes):
        assert "font=impact" in self._render(fake_png_bytes, font="impact")

    @responses.activate
    def test_config_font_change_is_sent(self, buzz_metadata_response, fake_png_bytes, monkeypatch):
        monkeypatch.setitem(memes.config, "font", "comic")
        assert "font=comic" in self._render(fake_png_bytes)

    @responses.activate
    def test_font_default_keyword_sends_nothing(self, buzz_metadata_response, fake_png_bytes):
        assert "font=" not in self._render(fake_png_bytes, font="default")


class TestMemegenColor:
    """memegen's color= is per line; templates keep their colors by default."""

    def _render(self, fake_png_bytes, **kwargs):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", "b", backend="memegen", **kwargs)
        return [str(c.request.url) for c in responses.calls if "/images/buzz/" in c.request.url][0]

    @responses.activate
    def test_default_color_is_not_sent(self, buzz_metadata_response, fake_png_bytes):
        assert "color=" not in self._render(fake_png_bytes)

    @responses.activate
    def test_single_color_applies_to_every_line(self, buzz_metadata_response, fake_png_bytes):
        assert "color=yellow,yellow" in self._render(fake_png_bytes, color="yellow")

    @responses.activate
    def test_per_line_colors_pass_through(self, buzz_metadata_response, fake_png_bytes):
        assert "color=white,red" in self._render(fake_png_bytes, color="white,red")

    @responses.activate
    def test_config_color_change_is_sent(
        self, buzz_metadata_response, fake_png_bytes, monkeypatch
    ):
        monkeypatch.setitem(memes.config, "color", "yellow")
        assert "color=yellow,yellow" in self._render(fake_png_bytes)


class TestStyleRouting:
    def _tmpl(self):
        return Template(id="buzz", name="buzz", image_url="https://x/b.png", is_memegen=True)

    @pytest.mark.parametrize("style", ["lower", "none"])
    def test_auto_routes_non_upper_style_to_pillow(self, style):
        chosen = _select_backend(
            "auto",
            self._tmpl(),
            font="impact",
            force_pillow=False,
            text_kwargs={},
            per_line_overrides=None,
            style=style,
        )
        assert chosen == "pillow"

    def test_auto_keeps_memegen_for_upper(self):
        chosen = _select_backend(
            "auto",
            self._tmpl(),
            font="impact",
            force_pillow=False,
            text_kwargs={},
            per_line_overrides=None,
            style="upper",
        )
        assert chosen == "memegen"

    def test_explicit_memegen_with_lower_style_warns(self):
        with pytest.warns(UserWarning, match="own text casing"):
            chosen = _select_backend(
                "memegen",
                self._tmpl(),
                font="impact",
                force_pillow=False,
                text_kwargs={},
                per_line_overrides=None,
                style="none",
            )
        assert chosen == "memegen"


class TestMemegen422Fallback:
    @responses.activate
    def test_422_falls_back_to_pillow(self, buzz_metadata_response, fake_png_bytes):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            status=422,
            content_type="image/png",
        )
        responses.add(
            responses.GET,
            f"{API_BASE}/images/buzz.png",
            body=fake_png_bytes,
            content_type="image/png",
        )
        with (
            pytest.warns(UserWarning, match="template_style ignored"),
            pytest.warns(UserWarning, match="422") as record,
        ):
            fig, ax = meme("buzz", "a", "b", backend="memegen", template_style="nope")
        assert record[0].filename == __file__
        # The blank was fetched for the client-side render.
        assert any(str(c.request.url).endswith("/images/buzz.png") for c in responses.calls)

    @responses.activate
    def test_other_errors_still_raise(self, buzz_metadata_response):
        import requests

        responses.add(responses.GET, memegen_rendered_pattern("buzz"), status=404)
        with pytest.raises(requests.HTTPError):
            meme("buzz", "a", "b", backend="memegen")


class TestApiKey:
    @pytest.fixture
    def keyed(self, monkeypatch):
        monkeypatch.delenv("MEMEPLOTLIB_API_KEY", raising=False)
        monkeypatch.setitem(memes.config, "api_key", "secret-key")

    @responses.activate
    def test_key_sent_to_memegen_only_with_watermark_off(
        self, keyed, buzz_metadata_response, fake_png_bytes
    ):
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", "b", backend="memegen")
        for call in responses.calls:
            assert call.request.headers.get("X-API-KEY") == "secret-key"
        rendered = [c.request.url for c in responses.calls if "/images/buzz/" in c.request.url]
        assert "watermark=none" in rendered[0]
        assert "secret-key" not in rendered[0]  # header only, never in the URL

    @responses.activate
    def test_key_never_sent_to_other_hosts(self, keyed, fake_png_bytes):
        url = "https://example.com/photo.png"
        responses.add(responses.GET, url, body=fake_png_bytes, content_type="image/png")
        meme(url, "a")
        assert "X-API-KEY" not in responses.calls[0].request.headers

    @responses.activate
    def test_env_var_is_used(self, monkeypatch, buzz_metadata_response, fake_png_bytes):
        monkeypatch.setenv("MEMEPLOTLIB_API_KEY", "from-env")
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", backend="memegen")
        assert responses.calls[-1].request.headers.get("X-API-KEY") == "from-env"

    @responses.activate
    def test_no_key_no_header_no_watermark_param(
        self, monkeypatch, buzz_metadata_response, fake_png_bytes
    ):
        monkeypatch.delenv("MEMEPLOTLIB_API_KEY", raising=False)
        responses.add(
            responses.GET,
            memegen_rendered_pattern("buzz"),
            body=fake_png_bytes,
            content_type="image/png",
        )
        meme("buzz", "a", backend="memegen")
        last = responses.calls[-1].request
        assert "X-API-KEY" not in last.headers and "watermark=" not in last.url

    def test_repr_masks_key(self, keyed):
        assert "secret-key" not in repr(memes.config)
        assert "'api_key': '***'" in repr(memes.config)


class TestAnimatedFiles:
    @pytest.fixture
    def animation(self, buzz_metadata_response):
        frames = [Image.new("RGB", (40, 30), color) for color in ("red", "green", "blue")]
        buffer = io.BytesIO()
        frames[0].save(buffer, format="GIF", save_all=True, append_images=frames[1:])
        responses.add(responses.GET, memegen_rendered_pattern("buzz"), body=buffer.getvalue())
        return buffer.getvalue()

    @responses.activate
    def test_gif_file_is_animated(self, animation, tmp_path):
        meme("buzz", "a", extension="gif", savefig=tmp_path / "a.GIF")
        assert (tmp_path / "a.GIF").read_bytes() == animation
        m = Meme("buzz", "a", extension="gif")
        m.save(tmp_path / "b.gif")
        assert (tmp_path / "b.gif").read_bytes() == animation

    @responses.activate
    def test_other_files_hold_one_frame(self, animation, fake_png_bytes, tmp_path):
        responses.add(responses.GET, f"{API_BASE}/images/buzz.png", body=fake_png_bytes)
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
        for name in ("_render_via_memegen", "render_caption_bar"):
            original = getattr(rendering, name)

            def spy(*args, _name=name, _original=original, **kwargs):
                used.append((_name, args[1]))
                return _original(*args, **kwargs)

            monkeypatch.setattr(rendering, name, spy)
        return used

    @responses.activate
    def test_memegen_draws_the_bar_only_when_it_has_to(
        self, used, buzz_metadata_response, fake_png_bytes, recwarn
    ):
        responses.add(responses.GET, re.compile(r".*/images/buzz.*"), body=fake_png_bytes)
        meme("buzz", "As typed", layout="top")
        meme("buzz", "As typed", layout="top", width=300)
        meme("buzz", "As typed", layout="top", backend="memegen")
        assert [name for name, _ in used] == ["render_caption_bar"] + ["_render_via_memegen"] * 2
        assert "As_typed.png?" in responses.calls[-1].request.url
        assert not user_warnings(recwarn)
