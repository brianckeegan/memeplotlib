#!/usr/bin/env python3
"""Generate static example images for the README and documentation.

This script produces PNG images for the code examples in the README, home
page, user guide, and advanced guides. The build draws the tutorial's images.

It needs the memegen API (``api.memegen.link``) and stops with an error if a
template ID does not exist or the API cannot be reached. The release workflow
then commits nothing, so the published images stay as they were; run it again
from the Actions tab once the cause is fixed.

Usage
-----
Run from the repository root::

    python docs/tools/generate_examples.py

Images are written to ``docs/_static/examples/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

# Ensure the local source tree is importable
DOCS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOCS.parent / "src"))

import memeplotlib as memes  # noqa: E402
from memeplotlib._rendering import render_meme  # noqa: E402
from memeplotlib._template import Template, _resolve_template  # noqa: E402

OUTPUT_DIR = DOCS / "_static" / "examples"
# A free photo that the tutorial uses too (CC0, by Rachel Michetti)
COFFEE = (
    "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/coffee.png"
)

# --------------------------------------------------------------------------- #
#  Template helpers
# --------------------------------------------------------------------------- #


def _get_template(template_id: str) -> Template:
    """Fetch a memegen template, or fail.

    There is no substitute image on purpose: a placeholder would hide an
    example that does not work for readers either.
    """
    return _resolve_template(template_id)


def _save(fig: plt.Figure, name: str, dpi: int = 150) -> None:
    path = OUTPUT_DIR / f"{name}.png"
    fig.savefig(str(path), dpi=dpi, bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    print(f"  saved {path.relative_to(OUTPUT_DIR.parent.parent)}")


# --------------------------------------------------------------------------- #
#  Home page and README image
# --------------------------------------------------------------------------- #


def generate_first_meme_image() -> None:
    """Run the first example in docs/index.rst and the README.

    The README also shows ``ug_own_picture`` and ``ug_chart_top``, by full web
    address. Keep all three file names, or PyPI pages lose their pictures.
    """
    print("Home page and README image")

    fig, _ = memes.meme("buzz", "homework", "homework everywhere")
    _save(fig, "first_meme")


# --------------------------------------------------------------------------- #
#  User guide images
# --------------------------------------------------------------------------- #


def generate_user_guide_images() -> None:
    """Run the examples in docs/user_guide.rst. Keep the code there and here the same."""
    print("User guide images")

    # Choose a template
    fig, _ = memes.meme("db", "a new hobby", "me", "my homework")
    _save(fig, "ug_template")

    fig, _ = memes.gallery("cat", savefig=OUTPUT_DIR / "ug_gallery.png")
    plt.close(fig)

    # Write the captions
    memes.preview("gb", savefig=OUTPUT_DIR / "ug_preview.png")

    fig, _ = memes.meme("fine", "", "exam week")
    _save(fig, "ug_skip_caption")

    fig, _ = memes.meme(
        "fry", "Not sure if the class is easy", "Or if I missed something", style="none"
    )
    _save(fig, "ug_own_capitals")

    my_photo = DOCS / "gallery" / "tutorial" / "my_photo.jpg"
    fig, _ = memes.meme(
        str(my_photo),
        "When the professor says the exam is easy and everyone else in the room laughs",
        layout="top",
    )
    _save(fig, "ug_bar")

    fig, _ = memes.meme(str(my_photo), "exam week 😂", "удачи ♥")
    _save(fig, "ug_emoji")

    # Change the font, color, outline and size
    captions = ["thought it was due today", "it is due next week"]
    fig, _ = memes.meme("success", *captions, color="yellow", font="comic")
    _save(fig, "ug_color_font")

    fig, _ = memes.meme(
        "success",
        *captions,
        color="yellow",
        outline_color="blue",
        outline_width=4,
        fontsize=40,
    )
    _save(fig, "ug_outline_size")

    # Use your own picture: the sample photo of the tutorial (CC0)
    fig, _ = memes.meme(str(my_photo), "did you say", "exam tomorrow")
    _save(fig, "ug_own_picture")

    fig, _ = memes.meme(str(my_photo), "Monday", "Tuesday", "Wednesday", "Thursday")
    _save(fig, "ug_four_captions")

    fig, _ = memes.meme(Image.open(my_photo).rotate(180), "my sleep schedule")
    _save(fig, "ug_pillow")

    # Change the picture of a template
    fig, _ = memes.meme("pigeon", "me", "coffee", "is this sleep?", overlays=[{"style": COFFEE}])
    _save(fig, "ug_overlay")

    fig, _ = memes.meme("doge", "such study", "very tired", template_style="full")
    _save(fig, "ug_template_style")

    # Choose the place of a caption
    left = memes.TextPosition(anchor_x=0.02, anchor_y=0.75, scale_x=0.4, scale_y=0.2)
    right = memes.TextPosition(anchor_x=0.65, anchor_y=0.75, scale_x=0.33, scale_y=0.2)
    labels = memes.Meme(str(my_photo)).line(0, "my homework", position=left)
    labels.line(1, "my phone", position=right, color="yellow")
    _save(labels.render()[0], "ug_place")

    # The moving picture at the top of the tutorial's last part
    memes.meme(
        "money",
        "one more day for the essay",
        "take my money",
        extension="gif",
        width=360,
        savefig=OUTPUT_DIR / "moving_meme.gif",
    )
    plt.close("all")

    # Caption a chart
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    cups = [1, 2, 2, 4, 7]

    fig, ax = plt.subplots()
    ax.bar(days, cups)
    ax.set_title("Cups of coffee this week")
    memes.memify(fig, "exam week", make_room=True)
    _save(fig, "ug_chart_top")

    fig, ax = plt.subplots()
    ax.bar(days, cups)
    ax.set_title("Cups of coffee this week")
    memes.memify(fig, "exam week", position="bottom", make_room=True)
    _save(fig, "ug_chart_bottom")

    fig, ax = plt.subplots()
    ax.bar(days, cups)
    ax.set_title("Cups of coffee this week")
    memes.memify(fig, "Nobody talk to me until I finish cup number seven", layout="top")
    _save(fig, "ug_chart_bar")

    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    left.plot(days, [8, 7, 6, 4, 2])
    left.set_title("Hours of sleep")
    right.plot(days, cups)
    right.set_title("Cups of coffee")
    memes.memify(right, "this is fine")
    _save(fig, "ug_one_chart")

    # Put several memes side by side
    memes.grid(
        [("buzz", "homework", "homework everywhere"), ("doge", "such study", "very tired")],
        savefig=OUTPUT_DIR / "ug_side_by_side.png",
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    left.bar(days, cups)
    left.set_title("Cups of coffee this week")
    memes.meme("doge", "such study", "very tired", ax=right)
    right.set_aspect("equal")
    fig.tight_layout()
    _save(fig, "ug_meme_and_chart")

    # Use the same style for every meme
    with memes.rc_context({"color": "yellow"}):
        fig, _ = memes.meme("morpheus", "what if I told you", "the answer is in the syllabus")
    _save(fig, "ug_same_style")

    # Build a meme one step at a time
    my_meme = memes.Meme("buzz")
    my_meme.top("homework")
    my_meme.line(1, "homework everywhere", color="yellow")
    fig, _ = my_meme.render()
    _save(fig, "ug_step_by_step")

    # Save and share
    fig, _ = memes.meme("doge", "such study", "very tired")
    _save(fig, "ug_saved")

    # Write a good description
    fig, _ = memes.meme("grumpycat", "surprise group project", "no")
    _save(fig, "ug_alt_text")


# --------------------------------------------------------------------------- #
#  Advanced guide images
# --------------------------------------------------------------------------- #


def generate_advanced_images() -> None:
    print("Advanced guide images")

    # meme_class.rst: doge chained
    tmpl = _get_template("doge")
    fig, _ = render_meme(tmpl, ["such code", "very bug"])
    _save(fig, "ug_oo_doge")

    # meme_class.rst: buzz step-by-step
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "ug_oo_buzz")

    # meme_class.rst: galaxy brain
    tmpl = _get_template("gb")
    fig, _ = render_meme(
        tmpl,
        ["using print()", "using logging", "using a debugger", "reading the source"],
    )
    _save(fig, "ug_oo_expanding_brain")

    # meme_class.rst: buzz constructor shorthand
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "ug_oo_buzz_constructor")

    # configuration.rst
    tmpl = _get_template("buzz")
    fig, _ = render_meme(
        tmpl,
        ["custom defaults", "applied everywhere"],
        font="DejaVu Sans",
        color="yellow",
        outline_color="blue",
        outline_width=3.0,
        style="none",
    )
    _save(fig, "ug_config")

    # mcp.rst
    fig, _ = memes.meme("fine", "", "the group project is due at midnight")
    _save(fig, "mcp_fine")


# --------------------------------------------------------------------------- #
#  Main
# --------------------------------------------------------------------------- #


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Writing images to {OUTPUT_DIR}\n")

    generate_first_meme_image()
    generate_user_guide_images()
    generate_advanced_images()

    print("\nDone.")


if __name__ == "__main__":
    main()
