"""Tests for the memeplotlib CLI (`python -m memeplotlib`)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pytest
import requests
import responses
from PIL import Image

from memeplotlib import _api
from memeplotlib.__main__ import _build_parser, main
from tests.conftest import API_BASE, template_json


@pytest.fixture
def fake_catalog():
    return [
        template_json("buzz", keywords=["buzz", "memes"]),
        template_json("drake", name="Drake Hotline Bling", keywords=["drake"]),
    ]


class TestNoCommand:
    def test_no_args_prints_help(self, capsys):
        rc = main([])
        assert rc == 0
        out = capsys.readouterr().out
        assert "memeplotlib" in out


class TestList:
    @responses.activate
    def test_list_prints_catalog(self, fake_catalog, capsys):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=fake_catalog)
        rc = main(["list"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "buzz" in out
        assert "drake" in out
        assert "2 templates available" in out


class TestSearch:
    @responses.activate
    def test_search_finds_match(self, fake_catalog, capsys):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=fake_catalog)
        rc = main(["search", "drake"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "drake" in out
        assert "buzz" not in out

    @responses.activate
    def test_search_no_results(self, fake_catalog, capsys):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=fake_catalog)
        rc = main(["search", "nonexistent-template-xyz"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "No templates found" in out


class TestInfo:
    @responses.activate
    def test_info_prints_metadata(self, capsys):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=[])
        responses.add(
            responses.GET,
            f"{API_BASE}/templates/buzz",
            json=template_json(keywords=["buzz", "memes"]),
        )
        rc = main(["info", "buzz"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "Buzz Lightyear" in out
        assert "buzz, memes" in out

    @responses.activate
    def test_info_unknown_returns_1(self, capsys):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=[])
        responses.add(responses.GET, f"{API_BASE}/templates/zzz", status=404)
        rc = main(["info", "zzz"])
        assert rc == 1
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err.startswith("memeplotlib: error:")
        assert "not found" in captured.err

    @responses.activate
    def test_info_uses_cached_catalog(self, fake_catalog, capsys):
        # Only the catalog is mocked: info must not need a per-template call.
        responses.add(responses.GET, f"{API_BASE}/templates/", json=fake_catalog)
        assert main(["info", "drake"]) == 0
        assert "Drake Hotline Bling" in capsys.readouterr().out


class TestMemeRender:
    @pytest.mark.parametrize("command", ["meme", "create"])  # "create" is the old name
    def test_saves_png(self, memegen, tmp_path, capsys, command):
        out_path = tmp_path / "out.png"
        assert main([command, "buzz", "hello", "world", "--out", str(out_path)]) == 0
        assert out_path.exists()
        out = capsys.readouterr().out
        assert f"Saved to {out_path}" in out
        assert 'Alt text: Meme using the "Buzz Lightyear" template. Top text: "hello".' in out

    def test_alt_text_flag(self, memegen, tmp_path, capsys):
        out_path = tmp_path / "out.png"
        assert main(["meme", "buzz", "hi", "--alt-text", "My words", "-o", str(out_path)]) == 0
        assert "Alt text: My words" in capsys.readouterr().out
        with Image.open(out_path) as img:
            assert img.info["Description"] == "My words"

    def test_every_option_reaches_meme(self, monkeypatch, tmp_path):
        """No option may get lost on the way: the parser defines them, meme() gets them."""
        received = {}

        def fake_meme(template, *lines, **kwargs):
            received.update(kwargs, template=template, lines=lines)
            return plt.subplots()

        monkeypatch.setattr(_api, "meme", fake_meme)
        commands = _build_parser()._subparsers._group_actions[0].choices
        flags, expected = [], {}
        for action in commands["meme"]._actions:
            if not action.option_strings or action.dest in ("help", "out"):
                continue
            value = action.choices[-1] if action.choices else "7"
            flags += [action.option_strings[-1], value]
            expected[action.dest] = (action.type or str)(value)
        assert {"font", "style", "fontsize"} <= set(expected)

        out = tmp_path / "x.png"
        assert main(["meme", "buzz", "a", "b", "-o", str(out), *flags]) == 0
        assert received == {
            "template": "buzz",
            "lines": ("a", "b"),
            "savefig": out,
            **expected,
        }


class TestVersionFlag:
    def test_version_prints(self, capsys):
        from memeplotlib import __version__

        with pytest.raises(SystemExit) as excinfo:
            main(["--version"])
        assert excinfo.value.code == 0
        out = capsys.readouterr().out
        assert __version__ in out


class TestErrors:
    """Expected failures exit 1 with one line on stderr, never a traceback."""

    @responses.activate
    def test_unknown_template_for_meme(self, capsys, tmp_path):
        responses.add(responses.GET, f"{API_BASE}/templates/", json=[])
        responses.add(responses.GET, f"{API_BASE}/templates/nope", status=404)
        rc = main(["meme", "nope", "hi", "-o", str(tmp_path / "x.png")])
        assert rc == 1
        captured = capsys.readouterr()
        assert captured.out == ""
        assert "Traceback" not in captured.err
        assert captured.err.count("\n") == 1

    def test_missing_image_file(self, capsys, tmp_path):
        rc = main(["meme", str(tmp_path / "missing.png"), "hi", "-o", str(tmp_path / "x.png")])
        assert rc == 1
        assert "not found" in capsys.readouterr().err

    @responses.activate
    def test_network_error_on_list(self, capsys):
        responses.add(
            responses.GET, f"{API_BASE}/templates/", body=requests.ConnectionError("offline")
        )
        rc = main(["list"])
        assert rc == 1
        assert "offline" in capsys.readouterr().err


class TestOutputAndErrors:
    def test_reports_the_file_actually_written(self, sample_image_file, tmp_path, capsys):
        assert main(["meme", sample_image_file, "hi", "-o", str(tmp_path / "out")]) == 0
        assert f"Saved to {tmp_path / 'out.png'}" in capsys.readouterr().out
        assert (tmp_path / "out.png").exists()

    def test_not_an_image(self, tmp_path, capsys):
        notes = tmp_path / "notes.txt"
        notes.write_text("hello")
        assert main(["meme", str(notes), "hi"]) == 1
        err = capsys.readouterr().err
        assert err.startswith("memeplotlib: error: ") and err.count("\n") == 1

    def test_output_is_a_directory(self, sample_image_file, tmp_path, capsys):
        (tmp_path / "dir.png").mkdir()
        assert main(["meme", sample_image_file, "hi", "-o", str(tmp_path / "dir.png")]) == 1
        assert "memeplotlib: error: " in capsys.readouterr().err


class TestPictures:
    """``gallery`` and ``preview``."""

    @pytest.fixture(autouse=True)
    def service(self, memegen, fake_catalog, png_bytes, tmp_path, monkeypatch):
        memegen.upsert("GET", f"{API_BASE}/templates/", json=fake_catalog)
        memegen.get(f"{API_BASE}/images/drake.png", body=png_bytes)
        monkeypatch.chdir(tmp_path)

    def test_gallery(self, tmp_path, capsys):
        assert main(["gallery"]) == 0
        out = capsys.readouterr().out
        assert "Saved to gallery.png" in out and "buzz" in out and "drake" in out
        assert (tmp_path / "gallery.png").is_file()

    def test_gallery_options(self, monkeypatch, capsys):
        assert main(["gallery", "drake", "--limit", "1", "--columns", "1", "-o", "d.pdf"]) == 0
        out = capsys.readouterr().out
        assert "Saved to d.pdf" in out and "drake" in out and "buzz" not in out

    def test_preview(self, tmp_path, capsys):
        assert main(["preview", "buzz"]) == 0
        assert "2 captions, in this order" in capsys.readouterr().out
        assert (tmp_path / "preview.png").is_file()

    @pytest.mark.parametrize("args", [["gallery", "nothing"], ["gallery", "--limit", "0"]])
    def test_errors_are_one_line(self, args, capsys):
        assert main(args) == 1
        assert capsys.readouterr().err.startswith("memeplotlib: error: ")
