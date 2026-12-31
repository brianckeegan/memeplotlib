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
sys.path[:0] = [str(DOCS.parent / "src"), str(DOCS / "tools")]

from sample_photo import download_sample_photo  # noqa: E402

import memeplotlib as memes  # noqa: E402
from memeplotlib._rendering import render_meme  # noqa: E402
from memeplotlib._template import Template, _resolve_template  # noqa: E402

OUTPUT_DIR = DOCS / "_static" / "examples"
DOG = "https://api.memegen.link/images/doge.jpg"  # the tutorial uses it too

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

    The README also shows ``ug_own_dog`` and ``ug_chart_room``, by full web address,
    and PyPI keeps the README of every release. When an example in the README changes,
    give its picture a new file name and keep the old file. That is why
    ``first_meme``, ``ug_own_picture`` and ``ug_chart_top`` are still here: they are on
    the pages of 1.1.1 and older versions, and this script no longer draws them.
    """
    print("Home page and README image")

    fig, _ = memes.meme("buzz", "plots", "plots everywhere")
    _save(fig, "plots_everywhere")


# --------------------------------------------------------------------------- #
#  User guide images
# --------------------------------------------------------------------------- #


def generate_user_guide_images() -> None:
    """Run the examples in docs/user_guide.rst. Keep the code there and here the same."""
    print("User guide images")

    # Choose a template
    fig, _ = memes.meme("db", "a new library", "me", "matplotlib")
    _save(fig, "ug_template")

    fig, _ = memes.gallery("office", savefig=OUTPUT_DIR / "ug_gallery.png")
    plt.close(fig)

    # Write the captions
    memes.preview("gb", savefig=OUTPUT_DIR / "ug_preview.png")

    fig, _ = memes.meme("fine", "", "all my axis labels overlap")
    _save(fig, "ug_skip_caption")

    fig, _ = memes.meme("fry", "Not sure if fig", "Or ax", style="none")
    _save(fig, "ug_own_capitals")

    fig, _ = memes.meme(
        "harold",
        "When you restart the kernel and the notebook no longer runs",
        layout="top",
    )
    _save(fig, "ug_bar")

    fig, _ = memes.meme("leo", "my first plot 😎", "красота ♥")
    _save(fig, "ug_emoji")

    # Change the font, color, outline and size
    captions = ["all the labels fit", "on the first try"]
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

    # Use your own picture: the sample photo of the tutorial
    my_photo = download_sample_photo()
    fig, _ = memes.meme(str(my_photo), "I have no idea", "what axis=1 does")
    _save(fig, "ug_own_dog")

    fig, _ = memes.meme(
        str(my_photo), "import numpy", "import pandas", "import matplotlib", "import everything"
    )
    _save(fig, "ug_four_captions")

    fig, _ = memes.meme(Image.open(my_photo).rotate(180), "I swapped x and y")
    _save(fig, "ug_pillow")

    # Change the picture of a template
    fig, _ = memes.meme("pigeon", "my model", "a dog", "is this a cat?", overlays=[{"style": DOG}])
    _save(fig, "ug_overlay")

    fig, _ = memes.meme("doge", "such array", "very broadcast", template_style="full")
    _save(fig, "ug_template_style")

    # Choose the place of a caption
    fire = memes.TextPosition(anchor_x=0.05, anchor_y=0.05, scale_x=0.5, scale_y=0.2)
    girl = memes.TextPosition(anchor_x=0.55, anchor_y=0.75, scale_x=0.43, scale_y=0.2)
    labels = memes.Meme("disastergirl").line(0, "my figure", position=fire)
    labels.line(1, "tight_layout()", position=girl, color="yellow")
    _save(labels.render()[0], "ug_place")

    # The moving picture at the top of the tutorial's last part
    memes.meme(
        "money",
        "a chart with readable labels?",
        "take my money",
        extension="gif",
        width=360,
        savefig=OUTPUT_DIR / "moving_meme.gif",
    )
    plt.close("all")

    # Caption a chart
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    errors = [1, 2, 2, 4, 7]

    fig, ax = plt.subplots()
    ax.bar(days, errors)
    ax.set_title("Errors this week")
    memes.memify(fig, "I only changed one line", make_room=True)
    _save(fig, "ug_chart_room")

    fig, ax = plt.subplots()
    ax.bar(days, errors)
    ax.set_title("Errors this week")
    memes.memify(fig, "I only changed one line", position="bottom", make_room=True)
    _save(fig, "ug_chart_bottom")

    fig, ax = plt.subplots()
    ax.bar(days, errors)
    ax.set_title("Errors this week")
    memes.memify(fig, "Nobody touch anything, it worked five minutes ago", layout="top")
    _save(fig, "ug_chart_bar")

    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    left.plot(days, [8, 7, 6, 4, 2])
    left.set_title("Hours of sleep")
    right.plot(days, errors)
    right.set_title("Errors")
    memes.memify(right, "this is fine")
    _save(fig, "ug_one_chart")

    # Put several memes side by side
    memes.grid(
        [
            ("yodawg", "yo dawg I heard you like plots", "so I put subplots in your plot"),
            ("oprah", "you get a subplot", "everybody gets a subplot"),
        ],
        savefig=OUTPUT_DIR / "ug_side_by_side.png",
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    left.bar(days, errors)
    left.set_title("Errors this week")
    memes.meme("stonks", "", "stonks", ax=right)
    right.set_aspect("equal")
    fig.tight_layout()
    _save(fig, "ug_meme_and_chart")

    # Use the same style for every meme
    with memes.rc_context({"color": "yellow"}):
        fig, _ = memes.meme("morpheus", "what if I told you", "plt and ax are not the same")
    _save(fig, "ug_same_style")

    # Build a meme one step at a time
    my_meme = memes.Meme("officespace")
    my_meme.top("if you could label your axes")
    my_meme.line(1, "that would be great", color="yellow")
    fig, _ = my_meme.render()
    _save(fig, "ug_step_by_step")

    # Save and share
    fig, _ = memes.meme("philosoraptor", "if a figure has no axes", "is it still a plot")
    _save(fig, "ug_saved")

    # Write a good description
    fig, _ = memes.meme("grumpycat", "your bar chart is in 3D", "no")
    _save(fig, "ug_alt_text")


# --------------------------------------------------------------------------- #
#  Advanced guide images
# --------------------------------------------------------------------------- #


def generate_advanced_images() -> None:
    print("Advanced guide images")

    # meme_class.rst: doge chained
    tmpl = _get_template("doge")
    fig, _ = render_meme(tmpl, ["such array", "very broadcast"])
    _save(fig, "ug_oo_doge")

    # meme_class.rst: step by step
    tmpl = _get_template("xy")
    fig, _ = render_meme(tmpl, ["label", "all the axes"])
    _save(fig, "ug_oo_steps")

    # meme_class.rst: galaxy brain
    tmpl = _get_template("gb")
    fig, _ = render_meme(
        tmpl,
        ["plt.plot()", "ax.plot()", "plt.subplot_mosaic()", "memes.memify()"],
    )
    _save(fig, "ug_oo_expanding_brain")

    # meme_class.rst: constructor shorthand
    tmpl = _get_template("blb")
    fig, _ = render_meme(tmpl, ["gets 100% accuracy", "on the training data"])
    _save(fig, "ug_oo_constructor")

    # configuration.rst
    tmpl = _get_template("oprah")
    fig, _ = render_meme(
        tmpl,
        ["you get a default", "everybody gets a default"],
        font="DejaVu Sans",
        color="yellow",
        outline_color="blue",
        outline_width=3.0,
        style="none",
    )
    _save(fig, "ug_config")

    # mcp.rst
    fig, _ = memes.meme("fine", "", "the legend has 40 entries")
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
