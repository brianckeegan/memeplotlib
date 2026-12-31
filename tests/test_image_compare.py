"""Image-comparison tests using pytest-mpl.

Run ``pytest --mpl`` to compare against committed baselines, or
``pytest --mpl-generate-path=tests/baseline`` to regenerate them.

All tests ask for the bundled Mona Sans font by name. The default font is
Impact where it is installed (macOS and Windows), so without this the
pictures would differ between platforms.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from PIL import Image, ImageFont  # noqa: E402

from memeplotlib import Meme, grid, meme, memify  # noqa: E402
from memeplotlib._pillow import load_font  # noqa: E402

# Text rasterization varies slightly between platforms. A missing caption, or one
# in the wrong color, differs by more than this.
_TOLERANCE = 8
_BUNDLED_FONT = "Mona Sans Condensed Black"

# matplotlib 3.11 measures text extents differently, so auto-fit captions
# come out slightly smaller than on earlier releases -- beyond _TOLERANCE.
# The release matrix also tests the oldest supported matplotlib, so keep one
# baseline set per behavior. Regenerate the legacy set under matplotlib < 3.11 with
# ``pytest --mpl-generate-path=tests/baseline/mpl-pre-3.11``.
_BASELINE_DIR = "baseline" if matplotlib.__version_info__ >= (3, 11) else "baseline/mpl-pre-3.11"


@pytest.fixture
def local_template(tmp_path):
    """Write a plain 300x200 PNG to disk for use as a template."""
    path = tmp_path / "template.png"
    Image.new("RGB", (300, 200), "steelblue").save(path)
    return str(path)


@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_meme_local_template(local_template):
    fig, _ = meme(local_template, "TOP CAPTION", "BOTTOM CAPTION", font=_BUNDLED_FONT)
    return fig


@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_meme_custom_color(local_template):
    fig, _ = meme(local_template, "yellow", color="yellow", font=_BUNDLED_FONT)
    return fig


@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_memify_overlay():
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot([0, 1, 2, 3], [0, 1, 4, 9], lw=3)
    ax.set_facecolor("white")
    memify(fig, "STONKS", "STILL GOING UP", font=_BUNDLED_FONT)
    return fig


# The tests above draw captions with matplotlib, and the ones below with Pillow,
# which draws everything on people's own pictures.


@pytest.fixture
def basic_layout(monkeypatch):
    """Place letters the same way on every computer.

    Pillow moves some of them closer together if it finds the raqm library, which
    not every computer has.
    """
    monkeypatch.setattr(ImageFont.core, "HAVE_RAQM", False)
    load_font.cache_clear()
    yield
    load_font.cache_clear()


@pytest.mark.usefixtures("basic_layout")
@pytest.mark.uses_default_backend
@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_photo_captions(local_template):
    fig, _ = meme(
        local_template,
        "top",
        "a much longer one that does not fit on one line",
        font=_BUNDLED_FONT,
    )
    return fig


@pytest.mark.usefixtures("basic_layout")
@pytest.mark.uses_default_backend
@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_photo_three_styled_captions(local_template):
    styled = Meme(local_template, "one", "two", "three", font=_BUNDLED_FONT, outline_width=4)
    return styled.line(1, "Two", color="yellow", style="none", fontsize=20).render()[0]


@pytest.mark.usefixtures("basic_layout")
@pytest.mark.uses_default_backend
@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=20)
def test_photo_caption_bar(local_template):
    # The bar is one pixel taller with older versions of Pillow.
    text = "A sentence in a bar that needs more than one line"
    fig, _ = meme(local_template, text, layout="top", font=_BUNDLED_FONT, figsize=(6, 6))
    return fig


@pytest.mark.usefixtures("basic_layout")
@pytest.mark.uses_default_backend
@pytest.mark.mpl_image_compare(baseline_dir=_BASELINE_DIR, tolerance=_TOLERANCE)
def test_grid(local_template):
    fig, _ = grid([Meme(local_template, text, font=_BUNDLED_FONT) for text in ("a", "b", "c")])
    return fig
