"""Image-comparison tests using pytest-mpl.

Run ``pytest --mpl`` to compare against committed baselines, or
``pytest --mpl-generate-path=tests/baseline`` to regenerate them.

All tests pass ``font="Anton"`` explicitly. Anton is the bundled font
that ships with the package, so every platform — macOS dev (which has
Impact installed) and Linux/Windows CI (which don't) — renders with the
same glyph shapes. Without this, baselines generated on macOS with
Impact diverge from CI's Anton renderings by ~36-48 RMS, far past any
reasonable tolerance.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

from memeplotlib import meme, memify  # noqa: E402

# Text rasterization varies slightly between platforms. A missing caption, or one
# in the wrong color, differs by more than this.
_TOLERANCE = 8
_BUNDLED_FONT = "Anton"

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
