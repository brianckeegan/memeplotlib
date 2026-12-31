"""Tests for browsing templates as pictures."""

from __future__ import annotations

import io

import matplotlib.pyplot as plt
import pytest
import responses
from PIL import Image

from memeplotlib import Meme, TemplateNotFoundError, gallery, get_alt_text, grid, preview

pytestmark = pytest.mark.uses_default_backend

API_BASE = "https://api.memegen.link"


@pytest.fixture(autouse=True)
def memegen():
    """A stand-in for the memegen service with a few templates."""
    buffer = io.BytesIO()
    Image.new("RGB", (40, 30), "navy").save(buffer, format="PNG")
    catalog = [
        {"id": f"t{i}", "name": f"Template ${i}$", "blank": f"{API_BASE}/images/t{i}.png"}
        for i in range(6)
    ] + [{"id": "dog", "name": "Dog", "blank": f"{API_BASE}/images/dog.png"}]
    example = {"text": ["one", "", "three", "too many"]}
    catalog.append(
        {
            "id": "ex",
            "name": "With example",
            "lines": 3,
            "example": example,
            "blank": f"{API_BASE}/images/ex.png",
        }
    )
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


class TestGrid:
    def test_memes_are_not_stretched(self, sample_image_file, tmp_path):
        tall = Image.new("RGB", (30, 90), "red")
        fig, axes = grid(
            [(sample_image_file, "a"), Meme(tall, "b", color="yellow"), [tall]],
            columns=2,
            savefig=tmp_path / "grid.png",
        )
        fig.canvas.draw()
        assert len(axes) == 3
        for ax in axes:
            height, width = ax.images[0].get_array().shape[:2]
            box = ax.get_window_extent()
            assert box.height / box.width == pytest.approx(height / width, rel=0.02)
        alt = get_alt_text(fig)
        assert alt.index('"a"') < alt.index('"b"') < alt.index("no caption")
        with Image.open(tmp_path / "grid.png") as img:
            assert img.info["Description"] == alt

    def test_only_the_grid_stays_open(self, sample_image_file):
        entry = Meme(sample_image_file, "a", backend="matplotlib")
        own, (ax, _) = plt.subplots(1, 2)
        entry.render(ax=ax)
        fig, axes = grid([entry])
        assert plt.get_fignums() == [own.number, fig.number]
        assert entry._fig is own
        assert axes[0].images[0].get_array().shape[1] > 400  # drawn at full size

    def test_mistakes(self, sample_image_file):
        for wrong in ("buzz", 3, ()):
            with pytest.raises(TypeError, match="Each meme must be"):
                grid([wrong])
        with pytest.raises(ValueError, match="no memes"):
            grid([])
        with pytest.raises(ValueError, match="columns"):
            grid([(sample_image_file,)], columns=0)


class TestPreview:
    def test_numbers_and_example(self, memegen, tmp_path):
        png = io.BytesIO()
        Image.new("RGB", (40, 30), "navy").save(png, format="PNG")
        memegen.get(f"{API_BASE}/images/ex/1/2/3.png", body=png.getvalue())
        memegen.get(f"{API_BASE}/images/ex/ONE/_/THREE.png", body=png.getvalue())
        fig, axes = preview("ex", savefig=tmp_path / "ex.png")
        assert [ax.get_title() for ax in axes] == ["3 captions, in this order", "Example"]
        assert fig.get_suptitle() == '"ex": With example'
        assert 'Example: Meme using the "With example" template.' in get_alt_text(fig)
        assert (tmp_path / "ex.png").exists()

    def test_without_an_example(self, memegen):
        png = io.BytesIO()
        Image.new("RGB", (40, 30), "navy").save(png, format="PNG")
        memegen.get(f"{API_BASE}/images/dog/1/2.png", body=png.getvalue())
        _, axes = preview("dog")
        assert len(axes) == 1

    def test_unknown_template(self, memegen):
        memegen.get(f"{API_BASE}/templates/dogg", status=404)
        with pytest.raises(TemplateNotFoundError, match="Did you mean 'dog'"):
            preview("dogg")
