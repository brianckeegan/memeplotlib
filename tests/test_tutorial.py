"""Check the sample photo that ``docs/gallery/tutorial/plot_3_your_photo.py`` offers for download."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

TUTORIAL = Path(__file__).resolve().parent.parent / "docs" / "gallery" / "tutorial"


def test_sample_photo_is_published_under_the_linked_name():
    """The page shows the photo, so Sphinx copies it to ``_images/``, where the link points."""
    page = (TUTORIAL / "plot_3_your_photo.py").read_text(encoding="utf-8")
    assert ".. image:: /gallery/tutorial/my_photo.jpg\n" in page
    assert "<https://brianckeegan.github.io/memeplotlib/_images/my_photo.jpg>`_" in page


def test_sample_photo_is_small_and_licensed():
    photo = TUTORIAL / "my_photo.jpg"
    assert photo.stat().st_size < 300_000
    with Image.open(photo) as image:
        assert image.format == "JPEG"
    assert "CC0 1.0" in (TUTORIAL / "my_photo.jpg.license").read_text(encoding="utf-8")
