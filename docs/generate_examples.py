#!/usr/bin/env python3
"""Generate static example images for the README and documentation.

This script produces PNG images for the code examples in the README,
tutorial, user guide and advanced guides.

It needs the memegen API (``api.memegen.link``) and stops with an error if a
template ID does not exist or the API cannot be reached. The release workflow
then commits nothing, so the published images stay as they were; run it again
from the Actions tab once the cause is fixed.

Usage
-----
Run from the repository root::

    python docs/generate_examples.py

Images are written to ``docs/_static/examples/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import cbook  # noqa: E402

# Ensure the local source tree is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import memeplotlib as memes  # noqa: E402
from memeplotlib._rendering import render_meme, render_memify  # noqa: E402
from memeplotlib._template import Template, _resolve_template  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "_static" / "examples"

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
#  README images
# --------------------------------------------------------------------------- #


def generate_readme_images() -> None:
    print("README images")

    # Quick Start – buzz
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "readme_buzz_basic")

    # Functional API – drake
    tmpl = _get_template("drake")
    fig, _ = render_meme(
        tmpl,
        ["writing tests", "shipping to prod"],
        font="impact",
        color="yellow",
    )
    _save(fig, "readme_drake_functional")

    # OO API – buzz chained
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["python", "python everywhere"])
    _save(fig, "readme_buzz_oo_chained")

    # Global Configuration
    tmpl = _get_template("buzz")
    fig, _ = render_meme(
        tmpl,
        ["custom defaults", "applied everywhere"],
        font="comic",
        color="yellow",
        style="none",
    )
    _save(fig, "readme_config")

    # Memify existing plot
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [1, 4, 9])
    render_memify(fig, ["stonks"])
    _save(fig, "readme_memify_stonks")


# --------------------------------------------------------------------------- #
#  Tutorial images
# --------------------------------------------------------------------------- #


def generate_tutorial_images() -> None:
    print("Tutorial images")

    # Your First Meme
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "tutorial_first_meme")

    # Saving to a File
    tmpl = _get_template("doge")
    fig, _ = render_meme(tmpl, ["such code", "very bug"])
    _save(fig, "tutorial_save_to_file")

    # Customizing Text
    tmpl = _get_template("drake")
    fig, _ = render_meme(
        tmpl,
        ["writing tests", "shipping to prod"],
        font="impact",
        color="yellow",
        style="upper",
    )
    _save(fig, "tutorial_custom_text")

    # Controlling Outline
    tmpl = _get_template("buzz")
    fig, _ = render_meme(
        tmpl,
        ["white on black", "the classic"],
        color="white",
        outline_color="black",
        outline_width=3.0,
    )
    _save(fig, "tutorial_outline")

    # Getting the Figure Back
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "tutorial_figure_back")


# --------------------------------------------------------------------------- #
#  User guide images
# --------------------------------------------------------------------------- #


def generate_user_guide_images() -> None:
    """Run the examples in docs/user_guide.rst. Keep the code there and here the same."""
    print("User guide images")

    # Choose a template
    fig, _ = memes.meme("db", "a new hobby", "me", "my homework")
    _save(fig, "ug_template")

    # Write the captions
    fig, _ = memes.meme("fine", "", "exam week")
    _save(fig, "ug_skip_caption")

    fig, _ = memes.meme(
        "fry", "Not sure if the class is easy", "Or if I missed something", style="none"
    )
    _save(fig, "ug_own_capitals")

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

    # Use your own picture: the U.S. Navy portrait of Grace Hopper (public
    # domain) that comes with matplotlib stands in for "my_photo.jpg".
    with cbook.get_sample_data("grace_hopper.jpg") as photo:
        my_photo = photo.name
    fig, _ = memes.meme(my_photo, "first day of class", "already read chapter one")
    _save(fig, "ug_own_picture")

    # Caption a chart
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    cups = [1, 2, 2, 4, 7]

    fig, ax = plt.subplots()
    ax.bar(days, cups)
    ax.set_title("Cups of coffee this week")
    fig.subplots_adjust(top=0.75)
    memes.memify(fig, "exam week")
    _save(fig, "ug_chart_top")

    fig, ax = plt.subplots()
    ax.bar(days, cups)
    ax.set_title("Cups of coffee this week")
    fig.subplots_adjust(bottom=0.25)
    memes.memify(fig, "exam week", position="bottom")
    _save(fig, "ug_chart_bottom")

    # Put several memes side by side
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    memes.meme("buzz", "homework", "homework everywhere", ax=left)
    memes.meme("doge", "such study", "very tired", ax=right)
    fig.tight_layout()
    _save(fig, "ug_side_by_side")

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


# --------------------------------------------------------------------------- #
#  Main
# --------------------------------------------------------------------------- #


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Writing images to {OUTPUT_DIR}\n")

    generate_readme_images()
    generate_tutorial_images()
    generate_user_guide_images()
    generate_advanced_images()

    print("\nDone.")


if __name__ == "__main__":
    main()
