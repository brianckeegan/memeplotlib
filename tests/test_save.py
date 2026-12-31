"""Tests for output paths, savefig keyword arguments and embedded alt text."""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pytest
from PIL import Image

from memeplotlib import Meme, grid, meme, memify
from memeplotlib._save import output_path


class TestOutputPath:
    def test_suffix_is_kept(self, tmp_path):
        assert output_path(tmp_path / "a.PDF") == tmp_path / "a.PDF"

    @pytest.mark.parametrize("name", ["out", "out."])
    def test_missing_suffix_matches_what_matplotlib_writes(self, name, tmp_path, monkeypatch):
        import matplotlib.pyplot as plt

        monkeypatch.setitem(mpl.rcParams, "savefig.format", "svg")
        expected = output_path(tmp_path / name)
        plt.figure().savefig(str(tmp_path / name))
        assert [expected] == list(tmp_path.glob("out*"))

    def test_home_is_expanded(self):
        assert output_path("~/a.png") == Path.home() / "a.png"


class TestMemeSave:
    def test_savefig_defaults_can_be_overridden(self, sample_image_file, tmp_path, mocker):
        m = Meme(sample_image_file, "hi")
        fig, _ = m.render()
        spy = mocker.spy(fig, "savefig")
        m.save(tmp_path / "a.png", bbox_inches=None, pad_inches=0.5)
        assert spy.call_args.kwargs["bbox_inches"] is None
        assert spy.call_args.kwargs["pad_inches"] == 0.5

    def test_metadata_none_keeps_the_alt_text(self, sample_image_file, tmp_path):
        Meme(sample_image_file, "hi", alt_text="A cat").save(tmp_path / "a.png", metadata=None)
        with Image.open(tmp_path / "a.png") as img:
            assert img.info["Description"] == "A cat"

    def test_explicit_format_decides_the_metadata(self, sample_image_file, tmp_path):
        m = Meme(sample_image_file, "hi", alt_text="A cat")
        m.save(tmp_path / "raw", format="png")
        with Image.open(tmp_path / "raw") as img:
            assert img.info["Description"] == "A cat"


def test_alt_text_is_embedded_without_a_suffix(sample_image_file, tmp_path):
    meme(sample_image_file, "hi", alt_text="A cat", savefig=tmp_path / "out")
    with Image.open(tmp_path / "out.png") as img:
        assert img.info["Description"] == "A cat"


def test_empty_alt_text_means_decorative_everywhere(sample_image_file):
    import matplotlib.pyplot as plt

    from memeplotlib import get_alt_text

    assert get_alt_text(meme(sample_image_file, "hi", alt_text="")[1]) == ""
    assert get_alt_text(Meme(sample_image_file, "hi", alt_text="").render()[1]) == ""
    assert get_alt_text(memify(plt.figure(), "hi", alt_text="")) == ""


class TestOpenFile:
    """``savefig`` accepts an open file, as matplotlib's does."""

    @pytest.mark.parametrize(
        "save",
        [
            lambda file, picture: meme(picture, "a", savefig=file, alt_text="A cat"),
            lambda file, picture: Meme(picture, "a", alt_text="A cat").save(file),
            lambda file, picture: memify(plt.figure(), "a", savefig=file, alt_text="A cat"),
            lambda file, picture: grid([Meme(picture, "a", alt_text="A cat")], savefig=file),
        ],
        ids=["meme", "Meme", "memify", "grid"],
    )
    def test_gets_a_png_with_alt_text(self, save, sample_image_file):
        file = io.BytesIO()
        save(file, sample_image_file)
        with Image.open(file) as image:
            assert (image.format, image.info["Description"]) == ("PNG", "A cat")

    def test_other_format(self, sample_image_file):
        file = io.BytesIO()
        Meme(sample_image_file, "a").save(file, format="svg", metadata={"Title": "Mine"})
        assert b"Mine" in file.getvalue() and b"Top text" in file.getvalue()


def test_any_path_object(tmp_path, sample_image_file):
    class MyPath:
        def __fspath__(self):
            return str(tmp_path / "a.pdf")

    meme(sample_image_file, "a", savefig=MyPath())
    assert (tmp_path / "a.pdf").read_bytes().startswith(b"%PDF")
    assert b"/Subject" in (tmp_path / "a.pdf").read_bytes()
