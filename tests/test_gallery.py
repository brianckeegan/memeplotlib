"""Tests for browsing templates as pictures."""

from __future__ import annotations

import io

import matplotlib.pyplot as plt
import pytest
import responses
from PIL import Image

from memeplotlib import TemplateNotFoundError, gallery, get_alt_text

API_BASE = "https://api.memegen.link"


@pytest.fixture(autouse=True)
def memegen():
    """A stand-in for the memegen service with seven templates."""
    buffer = io.BytesIO()
    Image.new("RGB", (40, 30), "navy").save(buffer, format="PNG")
    catalog = [
        {"id": f"t{i}", "name": f"Template ${i}$", "blank": f"{API_BASE}/images/t{i}.png"}
        for i in range(6)
    ] + [{"id": "dog", "name": "Dog", "blank": f"{API_BASE}/images/dog.png"}]
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(f"{API_BASE}/templates/", json=catalog)
        for item in catalog:
            mock.get(item["blank"], body=buffer.getvalue())
        yield mock


def test_shows_matches_with_their_ids(memegen):
    fig, axes = gallery("dog")
    assert [ax.get_title() for ax in axes] == ['"dog"\nDog']
    assert get_alt_text(fig) == "Meme templates: dog (Dog)."
    assert len(memegen.calls) == 2  # the list and one picture


def test_grid_and_limit():
    fig, axes = gallery("template", limit=5, columns=3)
    fig.canvas.draw()  # the dollar signs in the names are not math
    assert len(axes) == 5
    assert len(fig.axes) == 6  # two rows of three, the last one empty
    assert not fig.axes[-1].images
    assert "Showing 5 of 6 templates" in fig.get_supxlabel()
    assert "Showing 5 of 6 templates" in get_alt_text(fig)


def test_save_and_show(tmp_path, monkeypatch):
    shown = []
    monkeypatch.setattr(plt, "show", lambda: shown.append(True))
    gallery("dog", savefig=tmp_path / "dogs.png")
    assert not shown
    gallery("dog", show=True)
    assert shown
    with Image.open(tmp_path / "dogs.png") as img:
        assert "dog (Dog)" in img.info["Description"]


def test_mistakes():
    with pytest.raises(TemplateNotFoundError, match="No templates match 'cat'"):
        gallery("cat")
    for options in ({"limit": 0}, {"columns": 0}):
        with pytest.raises(ValueError, match="must be >= 1"):
            gallery(**options)
