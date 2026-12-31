"""Keep ``docs/common_errors.rst`` in step with the messages students really see.

Each case below makes the mistake described under one label of the page, then
compares every resulting warning and error with the messages printed there.
"""

from __future__ import annotations

import io
import re
import socket
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pytest
import responses
from PIL import Image

import memeplotlib as memes
from memeplotlib import _fallback, _fonts, _pillow, _template, config
from tests.conftest import memegen_rendered_pattern, user_warnings

pytestmark = pytest.mark.uses_default_backend

PAGE = Path(__file__).parents[1] / "docs" / "common_errors.rst"
API_BASE = "https://api.memegen.link"
BUZZ = {
    "id": "buzz",
    "name": "Buzz Lightyear",
    "lines": 2,
    "overlays": 0,
    "styles": [],
    "blank": f"{API_BASE}/images/buzz.png",
    "keywords": [],
    "example": {"text": []},
}

# Printed by Python, pip or an older memeplotlib, so there is nothing to trigger.
NOT_TRIGGERED = {
    "err-closed-figure",
    "err-module-not-found",
    "err-python-too-old",
    "err-file-named-memeplotlib",
    "err-name-not-defined",
    "err-old-version",
}


def _documented_messages() -> dict[str, list[str]]:
    """Map each ``err-...`` label to the lines of its ``text`` code blocks."""
    parts = re.split(r"^\.\. _(err-[\w-]+):$", PAGE.read_text(encoding="utf-8"), flags=re.M)
    messages = {}
    for label, section in zip(parts[1::2], parts[2::2], strict=True):
        blocks = re.findall(r"^\.\. code-block:: text\n\n((?:   .+\n)+)", section, flags=re.M)
        messages[label] = [line.strip() for block in blocks for line in block.splitlines()]
    return messages


DOCUMENTED = _documented_messages()


def _matches(documented: str, actual: str) -> bool:
    """Compare in full, or up to a trailing ``...`` in the documented message."""
    if documented.endswith("..."):
        return actual.startswith(documented.removesuffix("..."))
    return actual == documented


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (160, 80), "navy").save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(autouse=True)
def _workspace(tmp_path, monkeypatch):
    """An empty working folder, and no template catalog left from other tests."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(config, "cache_enabled", False)
    monkeypatch.setitem(config, "max_retries", 0)
    monkeypatch.setattr(_template, "_registry", None)


@pytest.fixture
def memegen():
    """A stand-in for the memegen service that knows only the buzz template."""
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(
            f"{API_BASE}/templates/", json=[BUZZ, {"id": "db", "name": "Distracted Boyfriend"}]
        )
        mock.get(re.compile(rf"{API_BASE}/templates/.+"), status=404)
        mock.get(BUZZ["blank"], body=_png())
        mock.get(re.compile(r".*\?color=yelow$"), status=422, body=_png())
        mock.get(memegen_rendered_pattern("buzz"), body=_png())
        yield mock


def _heic_photo(name: str) -> None:
    # The first bytes of a HEIC file, which is all Pillow looks at to identify it.
    Path(name).write_bytes(b"\x00\x00\x00\x18ftypheic\x00\x00\x00\x00mif1heic")
    memes.meme(name, "hello")


def _rare_character() -> None:
    Path("my_photo.png").write_bytes(_png())
    memes.meme("my_photo.png", "hello 🥹")


def _save_over_the_photo() -> None:
    Image.new("RGB", (160, 80), "navy").save("my_photo.jpg")
    memes.meme("my_photo.jpg", "hello", savefig="my_photo.jpg")


def _grid_without_a_comma() -> None:
    first, second = ("buzz", "hello"), ("buzz", "hello")
    memes.grid([first(second)])


def _memify(**kwargs) -> None:
    fig, _ = plt.subplots()
    memes.memify(fig, "hello", **kwargs)


CASES = [
    ("err-template-not-found", lambda: memes.meme("distracted boyfriend", "hello")),
    ("err-photo-not-found", lambda: memes.meme("my_photo.jpg", "hello")),
    ("err-photo-no-extension", lambda: memes.meme("my_photo", "hello")),
    ("err-photo-heic", lambda: _heic_photo("my_photo.HEIC")),
    ("err-photo-heic", lambda: _heic_photo("my_photo.jpg")),
    ("err-caption-list", lambda: memes.meme("buzz", ["memes", "memes everywhere"])),
    ("err-caption-number", lambda: memes.meme("buzz", 5, "deadlines everywhere")),
    (
        "err-too-many-captions",
        lambda: memes.meme("buzz", "memes", "memes everywhere", "and more memes"),
    ),
    ("err-missing-character", _rare_character),
    ("err-unknown-color", lambda: memes.meme("buzz", "hello", color="yelow")),
    ("err-unknown-color", lambda: _memify(color="yelow")),
    ("err-unknown-option", lambda: memes.meme("buzz", "hello", colour="red")),
    ("err-unknown-style", lambda: memes.meme("buzz", "hello", style="uppercase")),
    ("err-font-not-found", lambda: memes.meme("buzz", "hello", font="Papyrus")),
    ("err-save-folder", lambda: memes.meme("buzz", "hello", savefig="memes/my_meme.png")),
    ("err-save-format", lambda: memes.meme("buzz", "hello", savefig="my_meme.docx")),
    ("err-grid-brackets", lambda: memes.grid(("buzz", "hello"), ("buzz", "hello"))),
    ("err-grid-tuple", lambda: memes.grid(["buzz", "hello"])),
    ("err-grid-comma", _grid_without_a_comma),
    ("err-needs-a-figure", lambda: memes.memify("exam week")),
    ("err-needs-a-figure", lambda: memes.memify(plt, "exam week")),
    ("err-replace-picture", _save_over_the_photo),
    ("err-pass-the-figure", lambda: memes.memify(plt.subplots()[1], "hello", make_room=True)),
]


def _messages_from(mistake) -> list[str]:
    """Run *mistake* and return its warnings and error as Python prints them."""
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        try:
            mistake()
            errors = []
        except Exception as exc:
            errors = [f"{type(exc).__name__}: {exc}"]
    return [f"UserWarning: {w.message}" for w in user_warnings(record)] + errors


@pytest.mark.parametrize("label", dict.fromkeys(label for label, _ in CASES))
def test_page_shows_the_real_messages(label, memegen, monkeypatch):
    # Some machines (macOS, for one) do have Papyrus.
    lookup = _fonts._lookup
    monkeypatch.setattr(
        _fonts, "_lookup", lambda font: None if font == "Papyrus" else lookup(font)
    )
    # Some have an emoji font.
    monkeypatch.setattr(_fallback, "_best_font", lambda characters: None)
    monkeypatch.setattr(_pillow, "_load_emoji_font", lambda: None)

    actual = [
        message
        for case_label, mistake in CASES
        if case_label == label
        for message in _messages_from(mistake)
    ]

    assert actual, "the mistake no longer causes a message"
    for message in actual:
        assert any(_matches(line, message) for line in DOCUMENTED[label]), message
    for line in DOCUMENTED[label]:
        assert any(_matches(line, message) for message in actual), line


def test_page_shows_the_message_without_internet(monkeypatch):
    def no_dns(*args, **kwargs):
        raise socket.gaierror(-3, "Temporary failure in name resolution")

    monkeypatch.setattr(socket, "getaddrinfo", no_dns)

    (message,) = _messages_from(lambda: memes.meme("buzz", "hello"))

    (documented,) = DOCUMENTED["err-no-internet"]
    assert _matches(documented, message), message


def test_nothing_appears_until_asked(memegen, monkeypatch):
    shown = []
    monkeypatch.setattr(plt, "show", lambda *args, **kwargs: shown.append(True))

    assert DOCUMENTED["err-nothing-appears"] == []
    assert _messages_from(lambda: memes.meme("buzz", "hello")) == []
    assert not shown

    memes.meme("buzz", "hello", show=True)
    assert shown

    memes.meme("buzz", "hello", savefig="my_meme.png")
    assert Path("my_meme.png").exists()


def test_chart_from_an_earlier_cell_keeps_its_caption():
    fig, _ = plt.subplots()
    plt.close(fig)  # as a notebook does at the end of each cell

    assert DOCUMENTED["err-nothing-in-notebook"] == []
    assert memes.memify(fig, "coffee this week") is fig
    assert plt.get_fignums() == []


def test_every_entry_is_checked():
    checked = {label for label, _ in CASES} | {
        "err-no-internet",
        "err-nothing-appears",
        "err-nothing-in-notebook",
    }

    assert set(DOCUMENTED) == checked | NOT_TRIGGERED
    assert all(DOCUMENTED[label] for label in NOT_TRIGGERED)
