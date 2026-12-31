"""Check the sample photo that the tutorial and the user guide use."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import responses

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "sample_photo", ROOT / "docs" / "tools" / "sample_photo.py"
)
assert _spec is not None and _spec.loader is not None
sample_photo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sample_photo)


def test_pages_link_to_the_photo_that_the_build_uses():
    for page in ("docs/gallery/tutorial/plot_3_your_photo.py", "docs/user_guide.rst", "README.md"):
        assert sample_photo.URL in (ROOT / page).read_text(encoding="utf-8"), page


def test_the_photo_is_downloaded_once(tmp_path, monkeypatch):
    monkeypatch.setattr(sample_photo, "PATH", tmp_path / "my_photo.jpg")
    with responses.RequestsMock() as mock:
        mock.get(sample_photo.URL, body=b"a picture")
        first = sample_photo.download_sample_photo()
        assert sample_photo.download_sample_photo() == first
        assert len(mock.calls) == 1
    assert first.read_bytes() == b"a picture"
