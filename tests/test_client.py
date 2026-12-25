"""Tests for the memegen client: API key handling, server selection, decoding."""

from __future__ import annotations

import io

import numpy as np
import pytest
import responses
from PIL import Image

from memeplotlib import Meme, Template, TemplateRegistry, build_memegen_url, config, rc_context
from memeplotlib import _template as template_module
from memeplotlib._cache import TemplateCache, decode_image

PUBLIC = "https://api.memegen.link"
OWN = "https://memes.example"


def _png(size=(8, 6)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, "gray").save(buf, format="PNG")
    return buf.getvalue()


def _entry(template_id, base):
    return {
        "id": template_id,
        "name": template_id.title(),
        "lines": 2,
        "blank": f"{base}/images/{template_id}.png",
    }


@pytest.fixture(autouse=True)
def _fresh_default_registry(monkeypatch):
    monkeypatch.setattr(template_module, "_registry", None)


class TestApiKeyOnRedirect:
    @pytest.mark.parametrize(
        ("target", "forwarded"),
        [
            ("https://elsewhere.example/x.png", False),
            ("http://api.memegen.link/x.png", False),
            (f"{PUBLIC}/images/canonical.png", True),
        ],
    )
    @responses.activate
    def test_key_only_follows_same_host_redirects(self, target, forwarded, monkeypatch):
        monkeypatch.setitem(config, "api_key", "SECRET")
        responses.get(f"{PUBLIC}/images/buzz.png", status=302, headers={"Location": target})
        responses.get(target, body=_png())

        Template._from_api_data(_entry("buzz", PUBLIC), PUBLIC).get_image()

        first, second = (call.request.headers for call in responses.calls)
        assert first["X-API-KEY"] == "SECRET"
        assert ("X-API-KEY" in second) is forwarded


class TestCustomApiBase:
    @responses.activate
    def test_catalogs_of_different_servers_are_cached_separately(self):
        responses.get(f"{PUBLIC}/templates/", json=[_entry("buzz", PUBLIC)])
        responses.get(f"{OWN}/templates/", json=[_entry("mine", OWN)])

        for _ in range(2):  # the second round is served from disk
            assert [t["id"] for t in TemplateRegistry().list_all()] == ["buzz"]
            assert [t["id"] for t in TemplateRegistry(OWN + "/").list_all()] == ["mine"]
        assert len(responses.calls) == 2

    def test_default_registry_follows_config(self):
        assert template_module._default_registry()._api_base == PUBLIC
        with rc_context({"api_base": OWN + "/"}):
            assert template_module._default_registry()._api_base == OWN
        assert template_module._default_registry()._api_base == PUBLIC

    @responses.activate
    def test_template_renders_on_the_server_it_came_from(self):
        responses.get(f"{OWN}/templates/mine", json=_entry("mine", OWN))
        responses.get(f"{OWN}/images/mine/HI.png", body=_png())

        Meme(Template.from_memegen("mine", api_base=OWN), "hi", backend="memegen").render()

        assert responses.calls[-1].request.url.startswith(OWN)

    @responses.activate
    def test_template_ids_are_quoted(self):
        responses.get(f"{PUBLIC}/templates/a%23b%3Fc", json=_entry("x", PUBLIC))
        Template.from_memegen("a#b?c")
        url = build_memegen_url("a#b?c", ["hi"], api_base=PUBLIC)
        assert url == f"{PUBLIC}/images/a%23b%3Fc/hi.png"


class TestDecodeImage:
    def test_exif_orientation_is_applied(self, tmp_path):
        # Orientation 6 = "rotate 90 degrees clockwise to display".
        exif = Image.Exif()
        exif[0x0112] = 6
        stored = Image.new("RGB", (40, 20), "black")
        stored.paste("white", (0, 0, 20, 20))  # left half -> top half when upright
        path = tmp_path / "portrait.png"
        stored.save(path, exif=exif)

        for arr in (
            Template.from_image(str(path)).get_image(),
            decode_image(path.read_bytes()),
        ):
            assert arr.shape == (40, 20, 4)
            assert arr[:20, :, 0].min() == 255 and arr[20:, :, 0].max() == 0

    @responses.activate
    def test_cached_images_are_read_only(self, tmp_path):
        url = "https://example.com/a.png"
        responses.get(url, body=_png())
        cache = TemplateCache(tmp_path / "cache")
        arr = Template.from_image(url).get_image(cache=cache)
        with pytest.raises(ValueError, match="read-only"):
            arr[:] = 0
        assert isinstance(arr.copy(), np.ndarray) and arr.copy().flags.writeable
