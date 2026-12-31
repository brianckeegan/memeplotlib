"""Tests for the template system."""

from __future__ import annotations

import numpy as np
import pytest
import responses

from memeplotlib._cache import TemplateCache
from memeplotlib._template import (
    DEFAULT_TEXT_POSITIONS,
    Template,
    TemplateNotFoundError,
    TemplateRegistry,
    TextPosition,
    _default_text_positions,
    _resolve_template,
)

API_BASE = "https://api.memegen.link"


@pytest.fixture
def isolated_cache(tmp_path) -> TemplateCache:
    """A cache in a temp directory so tests don't share state."""
    return TemplateCache(cache_dir=tmp_path / "test_cache")


class TestTextPosition:
    def test_defaults(self):
        tp = TextPosition()
        assert tp.anchor_x == 0.0
        assert tp.anchor_y == 0.0
        assert tp.scale_x == 1.0
        assert tp.scale_y == 0.2
        assert tp.align == "center"
        assert tp.style == "upper"
        assert tp.angle == 0.0

    def test_frozen(self):
        tp = TextPosition()
        with pytest.raises(AttributeError):
            tp.anchor_x = 0.5  # type: ignore[misc]


class TestDefaultTextPositions:
    def test_has_two_positions(self):
        assert len(DEFAULT_TEXT_POSITIONS) == 2

    def test_top_position(self):
        top = DEFAULT_TEXT_POSITIONS[0]
        assert top.anchor_y == 0.0
        assert top.scale_y == 0.2

    def test_bottom_position(self):
        bottom = DEFAULT_TEXT_POSITIONS[1]
        assert bottom.anchor_y == 0.8
        assert bottom.scale_y == 0.2


class TestTemplate:
    def test_basic_creation(self):
        t = Template(id="test", name="Test", image_url="https://example.com/test.png")
        assert t.id == "test"
        assert t.name == "Test"
        assert len(t.text_positions) == 2

    @responses.activate
    def test_from_memegen_success(self):
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/buzz",
            json={
                "id": "buzz",
                "name": "Buzz Lightyear",
                "lines": 2,
                "blank": f"{API_BASE}/images/buzz.png",
                "keywords": ["toy story", "everywhere"],
                "example": {"text": ["memes", "memes everywhere"]},
            },
            status=200,
        )

        t = Template.from_memegen("buzz", api_base=API_BASE)
        assert t.id == "buzz"
        assert t.name == "Buzz Lightyear"
        assert len(t.text_positions) == 2
        assert "toy story" in t.keywords

    @responses.activate
    def test_from_memegen_not_found(self):
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/nonexistent",
            json={"error": "not found"},
            status=404,
        )

        with pytest.raises(TemplateNotFoundError):
            Template.from_memegen("nonexistent", api_base=API_BASE)

    @responses.activate
    def test_from_memegen_multi_line(self):
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/multi",
            json={
                "id": "multi",
                "name": "Multi Line",
                "lines": 4,
                "blank": f"{API_BASE}/images/multi.png",
                "keywords": [],
                "example": {"text": ["a", "b", "c", "d"]},
            },
            status=200,
        )

        t = Template.from_memegen("multi", api_base=API_BASE)
        assert len(t.text_positions) == 4
        # Positions should be evenly distributed
        assert t.text_positions[0].anchor_y == 0.0
        assert t.text_positions[1].anchor_y == pytest.approx(0.25)

    def test_from_image_local(self, sample_image_file):
        t = Template.from_image(sample_image_file)
        assert t.id == "test_image"
        assert len(t.text_positions) == 2

    def test_from_image_url(self):
        t = Template.from_image("https://example.com/meme.png", lines=3)
        assert t.id == "meme"
        assert len(t.text_positions) == 3

    def test_from_image_custom_name(self, sample_image_file):
        t = Template.from_image(sample_image_file, name="My Template")
        assert t.name == "My Template"

    def test_from_image_rejects_invalid_line_count(self):
        with pytest.raises(ValueError, match="lines must be >= 1"):
            Template.from_image("https://example.com/meme.png", lines=0)

    def test_from_memegen_invalid_lines_falls_back_to_default(self):
        t = Template._from_api_data(
            {
                "id": "buzz",
                "name": "Buzz",
                "lines": "invalid",
                "blank": f"{API_BASE}/images/buzz.png",
            },
            API_BASE,
        )
        assert len(t.text_positions) == 2

    def test_get_image_preloaded(self, sample_template, sample_image):
        img = sample_template.get_image()
        assert isinstance(img, np.ndarray)
        assert img.shape == sample_image.shape

    def test_get_image_from_local_file(self, sample_image_file):
        t = Template.from_image(sample_image_file)
        img = t.get_image()
        assert isinstance(img, np.ndarray)
        assert img.ndim == 3
        assert img.shape[2] == 4  # RGBA


class TestTemplateRegistry:
    @responses.activate
    def test_get_from_catalog(self, isolated_cache):
        catalog = [
            {
                "id": "buzz",
                "name": "Buzz Lightyear",
                "lines": 2,
                "blank": f"{API_BASE}/images/buzz.png",
                "keywords": ["toy story"],
                "example": {"text": ["memes", "memes everywhere"]},
            },
        ]
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/",
            json=catalog,
            status=200,
        )

        reg = TemplateRegistry(api_base=API_BASE, cache=isolated_cache)
        t = reg.get("buzz")
        assert t.id == "buzz"

    @responses.activate
    def test_search(self, isolated_cache):
        catalog = [
            {"id": "buzz", "name": "Buzz Lightyear", "keywords": ["toy story"]},
            {"id": "doge", "name": "Doge", "keywords": ["dog", "shiba"]},
        ]
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/",
            json=catalog,
            status=200,
        )

        reg = TemplateRegistry(api_base=API_BASE, cache=isolated_cache)
        results = reg.search("dog")
        assert len(results) == 1
        assert results[0]["id"] == "doge"

    @responses.activate
    def test_list_all(self, isolated_cache):
        catalog = [
            {"id": "buzz", "name": "Buzz"},
            {"id": "doge", "name": "Doge"},
        ]
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/",
            json=catalog,
            status=200,
        )

        reg = TemplateRegistry(api_base=API_BASE, cache=isolated_cache)
        all_templates = reg.list_all()
        assert len(all_templates) == 2


class TestResolveTemplate:
    def test_resolves_file_path(self, sample_image_file):
        t = _resolve_template(sample_image_file)
        assert isinstance(t, Template)

    def test_resolves_url(self):
        t = _resolve_template("https://example.com/meme.png")
        assert isinstance(t, Template)
        assert t.image_url == "https://example.com/meme.png"

    def test_missing_file_path_raises(self):
        with pytest.raises(FileNotFoundError):
            _resolve_template("./does_not_exist.png")

    @responses.activate
    def test_resolves_memegen_id(self):
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/",
            json=[
                {
                    "id": "buzz",
                    "name": "Buzz",
                    "lines": 2,
                    "blank": f"{API_BASE}/images/buzz.png",
                    "keywords": [],
                    "example": {"text": []},
                }
            ],
            status=200,
        )

        t = _resolve_template("buzz")
        assert t.id == "buzz"


class TestSessionReuse:
    def test_same_session_is_reused(self):
        from memeplotlib._template import _get_session

        assert _get_session() is _get_session()

    def test_retry_config_change_rebuilds_session(self, monkeypatch):
        from memeplotlib import config
        from memeplotlib._template import _get_session

        first = _get_session()
        monkeypatch.setitem(config, "max_retries", config["max_retries"] + 1)
        second = _get_session()
        assert second is not first
        assert second.get_adapter("https://x").max_retries.total == config["max_retries"]

    def test_threads_get_their_own_session(self):
        import threading

        from memeplotlib._template import _get_session

        main = _get_session()
        seen = []
        t = threading.Thread(target=lambda: seen.append(_get_session()))
        t.start()
        t.join()
        assert seen[0] is not main


class TestStylesFilter:
    def test_config_artifacts_are_dropped(self):
        tmpl = Template._from_api_data(
            {
                "id": "buzz",
                "name": "Buzz",
                "lines": 2,
                "styles": ["default", "config.528cef87abc", "animated", 3],
            },
            "https://api.memegen.link",
        )
        assert tmpl.styles == ["default", "animated"]


class TestTemplateNotFoundErrorApi:
    def test_public_exports(self):
        import memeplotlib
        from memeplotlib._template import TemplateNotFoundError as Private
        from memeplotlib._template import TextPosition as PrivateTP

        assert memeplotlib.TemplateNotFoundError is Private
        assert memeplotlib.TextPosition is PrivateTP
        assert {"TemplateNotFoundError", "TextPosition"} <= set(memeplotlib.__all__)

    def test_is_lookup_error(self):
        import memeplotlib

        assert issubclass(memeplotlib.TemplateNotFoundError, LookupError)

    @responses.activate
    def test_message_says_how_to_search(self):
        import memeplotlib

        responses.add(responses.GET, "https://api.memegen.link/templates/buz", status=404)
        with pytest.raises(memeplotlib.TemplateNotFoundError) as excinfo:
            memeplotlib.Template.from_memegen("buz")
        message = str(excinfo.value)
        assert "'buz' not found" in message
        assert "TemplateRegistry().search('buz')" in message
        assert "memeplotlib search buz" in message


class TestVendoredGeometry:
    def test_known_template_uses_upstream_boxes(self):
        t = Template._from_api_data({"id": "gru", "lines": 4}, API_BASE)
        # Gru's plan: four whiteboards in a 2x2 grid, not four full-width bands.
        assert [(p.anchor_x, p.anchor_y) for p in t.text_positions] == [
            (0.275, 0.2),
            (0.78, 0.2),
            (0.28, 0.7),
            (0.78, 0.7),
        ]

    def test_line_count_mismatch_falls_back_to_guess(self):
        # If upstream changes a template's line count, the stale snapshot
        # must not be used.
        t = Template._from_api_data({"id": "gru", "lines": 3}, API_BASE)
        assert t.text_positions == _default_text_positions(3)

    def test_unknown_template_uses_guess(self):
        t = Template._from_api_data({"id": "buzz", "lines": 2}, API_BASE)
        assert t.text_positions == list(DEFAULT_TEXT_POSITIONS)

    def test_guess_uses_equal_bands_for_many_lines(self):
        bands = _default_text_positions(4)
        assert [p.anchor_y for p in bands] == [0.0, 0.25, 0.5, 0.75]
        assert all(p.scale_x == 1.0 and p.scale_y == 0.25 for p in bands)

    def test_snapshot_is_well_formed(self):
        from memeplotlib._geometry import TEMPLATE_GEOMETRY

        assert "gru" in TEMPLATE_GEOMETRY
        for template_id, boxes in TEMPLATE_GEOMETRY.items():
            assert boxes, template_id
            assert boxes != tuple(_default_text_positions(len(boxes))), template_id
            for box in boxes:
                # Upstream nudges some rotated boxes slightly past the edge
                # (handshake), so check that each box's center is on the image.
                assert 0.0 <= box.anchor_x + box.scale_x / 2 <= 1.0, template_id
                assert 0.0 <= box.anchor_y + box.scale_y / 2 <= 1.0, template_id
                assert 0.0 < box.scale_x <= 1.0, template_id
                assert 0.0 < box.scale_y <= 1.0, template_id
                assert box.align in {"left", "center", "right"}, template_id


class TestForgivingSearch:
    CATALOG = [
        {"id": "db", "name": "Distracted Boyfriend", "keywords": ["cheating"]},
        {"id": "ds", "name": "Daily Struggle", "keywords": ["two buttons"]},
        {"id": "buff-doge", "name": "Buff Doge vs. Cheems"},
        {"id": "doge", "name": "Doge"},
        {"id": "x", "name": "Button Two"},
    ]

    @pytest.fixture
    def registry(self, monkeypatch):
        reg = TemplateRegistry()
        reg._catalog = self.CATALOG

        def missing(template_id, api_base=None):
            raise TemplateNotFoundError

        monkeypatch.setattr(Template, "from_memegen", missing)
        return reg

    @pytest.mark.parametrize(
        ("query", "ids"),
        [
            ("two buttons", ["ds"]),
            ("buttons, TWO!", ["ds"]),
            ("button two", ["x", "ds"]),  # as written first
            ("distracted boyfreind", ["db"]),
            ("buff-doge", ["buff-doge"]),
            ("nothing like this", []),
            ("?!", []),
            ("", ["db", "ds", "buff-doge", "doge", "x"]),
        ],
    )
    def test_search(self, registry, query, ids):
        assert [item["id"] for item in registry.search(query)] == ids

    @pytest.mark.parametrize(
        ("wrong", "hint"),
        [
            ("distracted boyfriend", r"Did you mean 'db' \(Distracted Boyfriend\)\?"),
            ("Dogge", r"Did you mean 'doge' \(Doge\) or 'buff-doge' \(Buff Doge vs. Cheems\)\?"),
            ("my_photo", "Search with"),
            ("", "Search with"),
        ],
    )
    def test_error_suggests_the_closest(self, registry, wrong, hint):
        with pytest.raises(TemplateNotFoundError, match=hint):
            registry.get(wrong)
