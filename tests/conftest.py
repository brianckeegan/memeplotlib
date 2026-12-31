"""Shared fixtures for memeplotlib tests."""

from __future__ import annotations

import re
import warnings

import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")  # Non-interactive backend for testing
import matplotlib.pyplot as plt  # noqa: E402

from memeplotlib._template import DEFAULT_TEXT_POSITIONS, Template  # noqa: E402


# Tests that pre-date the v0.5.0 backend split assume the old blank-image-
# fetch + matplotlib draw flow. Force ``backend="matplotlib"`` for those
# legacy tests via a config snapshot fixture; new tests for the memegen
# and pillow backends opt in explicitly with ``backend=...``.
@pytest.fixture(autouse=True)
def _legacy_matplotlib_backend(request):
    """Default tests to the legacy matplotlib backend.

    Tests opt out by adding ``@pytest.mark.uses_default_backend``; in that
    case ``config["backend"]`` is left at its default (``"auto"``) so the
    test exercises the new dispatcher.
    """
    from memeplotlib import config

    if request.node.get_closest_marker("uses_default_backend"):
        yield
        return

    original = config["backend"]
    config["backend"] = "matplotlib"
    try:
        yield
    finally:
        config["backend"] = original


def memegen_rendered_pattern(template_id: str = ".+") -> re.Pattern[str]:
    """Regex matching any memegen rendered URL for *template_id*.

    Useful with ``responses.add(..., url=memegen_rendered_pattern("buzz"))``
    when a test exercises the memegen backend and the exact URL depends on
    the caption text or query parameters.
    """
    return re.compile(
        rf"https://api\.memegen\.link/images/{template_id}/[^?]+\.(png|jpg|gif|webp)(\?.*)?"
    )


def user_warnings(record) -> list[warnings.WarningMessage]:
    """The plain ``UserWarning``s in *record*, which is all memeplotlib emits.

    Older matplotlib releases also trigger pyparsing's own subclass of it.
    """
    return [w for w in record if w.category is UserWarning]


@pytest.fixture
def sample_image() -> np.ndarray:
    """A small 200x300 RGBA test image."""
    rng = np.random.default_rng(seed=0)
    return rng.integers(0, 255, (200, 300, 4), dtype=np.uint8)


@pytest.fixture
def sample_image_file(tmp_path, sample_image) -> str:
    """Write a sample image to a temp file and return its path."""
    from PIL import Image

    img = Image.fromarray(sample_image)
    path = tmp_path / "test_image.png"
    img.save(str(path))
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
    from memeplotlib._cache import default_cache

    default_cache()._memory.clear()
    yield
    default_cache()._memory.clear()


@pytest.fixture(autouse=True)
def _isolated_cache_dir(tmp_path, monkeypatch):
    """Point the implicit on-disk cache at a per-test directory.

    Keeps tests from reading or writing the user's real cache when
    ``config["cache_enabled"]`` is left on.
    """
    from memeplotlib import config

    monkeypatch.setitem(config, "cache_dir", str(tmp_path / "memeplotlib-cache"))


@pytest.fixture(autouse=True)
def _fresh_registry(monkeypatch):
    """Forget the template list that an earlier test may have loaded."""
    from memeplotlib import _template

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
    pytest_socket = pytest.importorskip("pytest_socket")
    pytest_socket.disable_socket(allow_unix_socket=True)
    try:
        yield
    finally:
        pytest_socket.enable_socket()
