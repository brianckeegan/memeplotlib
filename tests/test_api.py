"""Tests for the functions ``meme`` and ``memify``: showing, saving and returning."""

from __future__ import annotations

import inspect

import matplotlib.pyplot as plt
import pytest
from PIL import Image

from memeplotlib import Meme, meme, memify


@pytest.fixture
def shown(monkeypatch):
    """Count the calls of plt.show()."""
    calls = []
    monkeypatch.setattr(plt, "show", lambda: calls.append(True))
    return calls


class TestMeme:
    def test_returns_figure_and_axes(self, sample_template):
        fig, ax = meme(sample_template, "top", "bottom")
        assert ax in fig.axes

    def test_draws_on_your_axes(self, sample_template):
        fig, ax = plt.subplots()
        assert meme(sample_template, "text", ax=ax) == (fig, ax)

    def test_figsize(self, sample_template):
        fig, _ = meme(sample_template, "hello", figsize=(4, 3))
        assert tuple(fig.get_size_inches()) == (4, 3)

    def test_shows_only_when_asked(self, sample_template, shown):
        meme(sample_template, "hello")
        assert not shown
        meme(sample_template, "hello", show=True)
        assert shown == [True]


class TestMemify:
    def test_returns_the_figure(self):
        fig, _ = plt.subplots()
        assert memify(fig, "stonks") is fig

    def test_shows_only_when_asked(self, shown):
        memify(plt.figure(), "hello")
        assert not shown
        memify(plt.figure(), "hello", show=True)
        assert shown == [True]


@pytest.mark.parametrize("dpi", [50, 100, None])
def test_saved_files_have_the_dpi_you_ask_for(sample_template, tmp_path, dpi):
    """The default figure is 8 inches wide; the default dpi is 150."""
    out = tmp_path / "out.png"
    fig = plt.figure(figsize=(8, 4))
    for save in (
        lambda: meme(sample_template, "hello", dpi=dpi, savefig=out),
        lambda: Meme(sample_template, "hello").save(out, **({"dpi": dpi} if dpi else {})),
        lambda: memify(fig, "hello", savefig=out) if dpi is None else None,
    ):
        save()
        with Image.open(out) as img:
            assert img.width == 8 * (dpi or 150)


def test_memify_dpi(tmp_path):
    fig = plt.figure(figsize=(2, 1))
    memify(fig, "a", savefig=tmp_path / "a.png", dpi=50)
    with Image.open(tmp_path / "a.png") as image:
        assert image.size == (100, 50)


def test_memify_dpi_needs_a_file():
    with pytest.warns(UserWarning, match="dpi has no effect without savefig"):
        memify(plt.figure(), "a", dpi=50)
    with pytest.raises(ValueError, match="dpi must be more than 0"):
        memify(plt.figure(), "a", dpi=0)


def test_help_shows_readable_defaults():
    """The API reference and ``help(meme)`` print the signature."""
    signature = str(inspect.signature(meme))
    assert "font: 'str | None' = <default>" in signature
    assert "object at 0x" not in signature
