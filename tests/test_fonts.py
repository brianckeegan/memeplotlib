"""Tests for the font lookup shared by the Pillow and matplotlib backends."""

from __future__ import annotations

import shutil

import matplotlib.pyplot as plt
import pytest
from matplotlib.font_manager import fontManager

from memeplotlib import _fonts, memify
from memeplotlib._fonts import resolve_font
from tests.conftest import user_warnings


def test_impact_falls_back_to_anton_silently(recwarn):
    family, path = resolve_font("impact")
    assert family in ("Impact", "Anton")
    assert path.is_file()
    assert not user_warnings(recwarn)


# matplotlib bundles the DejaVu fonts, so these are found on every platform.
@pytest.mark.parametrize(
    ("font", "family", "stem"),
    [
        ("DejaVu Serif", "DejaVu Serif", "DejaVuSerif"),
        ("DejaVuSansMono", "DejaVu Sans Mono", "DejaVuSansMono"),
    ],
)
def test_installed_fonts_are_found_without_a_warning(font, family, stem, recwarn):
    resolved_family, path = resolve_font(font)
    assert (resolved_family, path.stem) == (family, stem)
    assert not user_warnings(recwarn)


def test_font_manager_fonts_reach_the_pillow_backend(tmp_path, monkeypatch):
    # Whatever matplotlib can find, wherever it is installed, Pillow can use.
    nested = tmp_path / "truetype" / "vendor" / "Renamed-Font.ttf"
    nested.parent.mkdir(parents=True)
    shutil.copy(_fonts._FONTS_DIR / "Anton-Regular.ttf", nested)
    monkeypatch.setattr(fontManager, "ttflist", list(fontManager.ttflist))
    fontManager.addfont(str(nested))
    assert resolve_font("renamed-font")[1] == nested


@pytest.mark.parametrize("backend", ["pillow", "matplotlib"])
def test_missing_font_warns_at_the_callers_line(backend, sample_image_file):
    from memeplotlib import meme

    with pytest.warns(UserWarning, match="'No Such Font' not found") as record:
        meme(sample_image_file, "hi", font="No Such Font", backend=backend)
    assert user_warnings(record)[0].filename == __file__


def test_missing_bundled_font_is_a_clear_error(monkeypatch):
    monkeypatch.setattr(_fonts, "_lookup", lambda font: None)
    with pytest.raises(FileNotFoundError, match="installation of memeplotlib is incomplete"):
        resolve_font("impact")


def test_bold_is_requested_only_where_it_exists(caplog):
    assert _fonts.caption_weight("DejaVu Sans") == "bold"
    resolve_font("Anton")
    assert _fonts.caption_weight("Anton") == "normal"

    fig = plt.figure()
    memify(fig, "hello", font="Anton")
    fig.canvas.draw()
    assert "findfont" not in caplog.text
