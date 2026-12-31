"""Shared fixtures for memeplotlib tests."""

from __future__ import annotations

import io
import re
import warnings

import matplotlib
import numpy as np
import pytest
import pytest_socket
import responses
from PIL import Image

matplotlib.use("Agg")  # Non-interactive backend for testing
import matplotlib.pyplot as plt  # noqa: E402

from memeplotlib import _cache, _template, config  # noqa: E402
from memeplotlib._cache import default_cache  # noqa: E402
from memeplotlib._template import DEFAULT_TEXT_POSITIONS, Template  # noqa: E402

API_BASE = "https://api.memegen.link"


@pytest.fixture
def matplotlib_backend(monkeypatch):
    """Draw captions with matplotlib. Without this, tests get what users get."""
    monkeypatch.setitem(config, "backend", "matplotlib")


def memegen_rendered_pattern(template_id: str = ".+") -> re.Pattern[str]:
    """Regex matching any memegen rendered URL for *template_id*.

    Useful with ``responses.add(..., url=memegen_rendered_pattern("buzz"))``
    when a test exercises the memegen backend and the exact URL depends on
    the caption text or query parameters.
    """
    return re.compile(
        rf"https://api\.memegen\.link/images/{template_id}/[^?]+\.(png|jpg|gif|webp)(\?.*)?"
    )


RENDERED_BUZZ = memegen_rendered_pattern("buzz")


def template_json(template_id: str = "buzz", **changes: object) -> dict[str, object]:
    """What memegen says about a template."""
    return {
        "id": template_id,
        "name": "Buzz Lightyear" if template_id == "buzz" else template_id.title(),
        "lines": 2,
        "overlays": 0,
        "styles": [],
        "blank": f"{API_BASE}/images/{template_id}.png",
        "keywords": [],
        "example": {"text": []},
        **changes,
    }


def user_warnings(record) -> list[warnings.WarningMessage]:
    """The plain ``UserWarning``s in *record*, which is all memeplotlib emits.

    Older matplotlib releases also trigger pyparsing's own subclass of it.
    """
    return [w for w in record if w.category is UserWarning]


@pytest.fixture
def png_bytes() -> bytes:
    """A small PNG file."""
    rng = np.random.default_rng(seed=7)
    buffer = io.BytesIO()
    pixels = rng.integers(0, 255, (80, 160, 3), dtype=np.uint8)
    Image.fromarray(pixels).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def memegen(png_bytes):
    """A stand-in for the memegen service that knows only the buzz template.

    ``memegen.calls`` holds the requests. Use ``memegen.upsert`` to change an answer.
    """
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(f"{API_BASE}/templates/", json=[])
        mock.get(f"{API_BASE}/templates/buzz", json=template_json())
        mock.get(f"{API_BASE}/images/buzz.png", body=png_bytes)
        mock.get(RENDERED_BUZZ, body=png_bytes)
        yield mock


def requested(mock) -> list[str]:
    """The addresses that were asked for, in order."""
    return [str(call.request.url) for call in mock.calls]


@pytest.fixture
def sample_image() -> np.ndarray:
    """A small 200x300 RGBA test image."""
    rng = np.random.default_rng(seed=0)
    return rng.integers(0, 255, (200, 300, 4), dtype=np.uint8)


@pytest.fixture
def sample_image_file(tmp_path, sample_image) -> str:
    """Write a sample image to a temp file and return its path."""
    path = tmp_path / "test_image.png"
    Image.fromarray(sample_image).save(path)
    return str(path)


@pytest.fixture
def sample_template(sample_image) -> Template:
    """A Template with a test image and default text positions."""
    t = Template(
        id="test",
        name="Test Template",
        image_url="https://example.com/test.png",
        text_positions=list(DEFAULT_TEXT_POSITIONS),
    )
    t._image_array = sample_image
    return t


@pytest.fixture(autouse=True)
def _fresh_shared_cache_memory():
    """Empty the shared in-memory image LRU so tests can't see each other's images."""
    default_cache()._memory.clear()
    yield
    default_cache()._memory.clear()


@pytest.fixture(autouse=True)
def _isolated_cache_dir(tmp_path, monkeypatch):
    """Point the implicit on-disk cache at a per-test directory.

    Keeps tests from reading or writing the user's real cache when
    ``config["cache_enabled"]`` is left on. The default directory changes too,
    because ``config.reset()``, in a test or in a docs example, clears the setting.
    """
    folder = tmp_path / "memeplotlib-cache"
    monkeypatch.setitem(config, "cache_dir", str(folder))
    monkeypatch.setattr(_cache, "_default_cache_dir", lambda: folder)


@pytest.fixture(autouse=True)
def _fresh_registry(monkeypatch):
    """Forget the template list that an earlier test may have loaded."""
    monkeypatch.setattr(_template, "_registry", None)


@pytest.fixture(autouse=True)
def _close_figures():
    """Close all matplotlib figures after each test to prevent memory leaks."""
    yield
    plt.close("all")


@pytest.fixture(autouse=True)
def _no_system_proxy_lookup(monkeypatch):
    """Keep requests from consulting the OS proxy configuration.

    On macOS, ``urllib.request.proxy_bypass`` falls back to the system
    proxy settings, whose exception list makes it call
    ``socket.gethostbyname`` -- before ``responses`` intercepts the request,
    so the socket block below rejects it. Any proxy-related environment
    variable sends urllib down the environment path instead, and
    ``NO_PROXY=*`` also guarantees no proxy is used for mocked requests.
    """
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("no_proxy", "*")


@pytest.fixture(autouse=True)
def _block_real_network(request):
    """Block any real socket use to keep the suite offline-only.

    Tests that legitimately need a TCP socket (pytest-httpserver) opt out
    via ``@pytest.mark.allow_network``. The ``responses`` library installs
    an HTTP transport adapter that does not open real sockets, so existing
    HTTP-mocked tests are unaffected.
    """
    if request.node.get_closest_marker("allow_network"):
        yield
        return
    # Unix sockets too: asyncio opens one on Linux and macOS, but a TCP socket on
    # Windows. This way a missing mark fails everywhere, not only on Windows.
    pytest_socket.disable_socket()
    try:
        yield
    finally:
        pytest_socket.enable_socket()
