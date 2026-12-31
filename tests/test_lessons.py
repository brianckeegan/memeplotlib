"""Check the sample photo that ``docs/gallery/lessons/plot_3_your_photo.py`` offers for download."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

LESSONS = Path(__file__).resolve().parent.parent / "docs" / "gallery" / "lessons"


def test_sample_photo_is_published_under_the_linked_name():
    """The page shows the photo, so Sphinx copies it to ``_images/``, where the link points."""
    lesson = (LESSONS / "plot_3_your_photo.py").read_text(encoding="utf-8")
    assert ".. image:: /gallery/lessons/my_photo.jpg\n" in lesson
    assert "<https://brianckeegan.github.io/memeplotlib/_images/my_photo.jpg>`_" in lesson


def test_sample_photo_is_small_and_licensed():
    photo = LESSONS / "my_photo.jpg"
    assert photo.stat().st_size < 300_000
    with Image.open(photo) as image:
        assert image.format == "JPEG"
    assert "CC0 1.0" in (LESSONS / "my_photo.jpg.license").read_text(encoding="utf-8")
