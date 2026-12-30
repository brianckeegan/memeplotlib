#!/usr/bin/env python3
"""Generate static example images for the README and documentation.

This script produces PNG images for the code examples in the README,
tutorial, and user guide.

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

# Ensure the local source tree is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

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
    print("User guide images")

    # Functional API – distracted
    tmpl = _get_template("db")
    fig, _ = render_meme(tmpl, ["new framework", "me", "my project"])
    _save(fig, "ug_functional_distracted")

    # Functional API – drake styled
    tmpl = _get_template("drake")
    fig, _ = render_meme(
        tmpl,
        ["writing tests", "shipping to prod"],
        font="impact",
        color="yellow",
        outline_color="blue",
        outline_width=3.0,
        style="none",
    )
    _save(fig, "ug_functional_drake_styled")

    # OO API – doge chained
    tmpl = _get_template("doge")
    fig, _ = render_meme(tmpl, ["such code", "very bug"])
    _save(fig, "ug_oo_doge")

    # OO API – buzz step-by-step
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "ug_oo_buzz")

    # OO API – galaxy brain
    tmpl = _get_template("gb")
    fig, _ = render_meme(
        tmpl,
        ["using print()", "using logging", "using a debugger", "reading the source"],
    )
    _save(fig, "ug_oo_expanding_brain")

    # OO API – buzz constructor shorthand
    tmpl = _get_template("buzz")
    fig, _ = render_meme(tmpl, ["memes", "memes everywhere"])
    _save(fig, "ug_oo_buzz_constructor")

    # Memify – basic
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [1, 4, 9])
    ax.set_title("Quadratic growth")
    fig.subplots_adjust(top=0.75)
    render_memify(fig, ["stonks"])
    _save(fig, "ug_memify_basic")

    # Memify – bottom
    fig, ax = plt.subplots()
    ax.bar(["A", "B", "C"], [3, 7, 5])
    render_memify(fig, ["not stonks"], position="bottom")
    _save(fig, "ug_memify_bottom")

    # Global Configuration
    tmpl = _get_template("buzz")
    fig, _ = render_meme(
        tmpl,
        ["custom defaults", "applied everywhere"],
        font="comic",
        color="yellow",
        style="none",
    )
    _save(fig, "ug_config")

    # Rendering onto existing axes
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    tmpl_buzz = _get_template("buzz")
    render_meme(tmpl_buzz, ["memes", "memes everywhere"], ax=ax1)
    tmpl_doge = _get_template("doge")
    render_meme(tmpl_doge, ["such code", "very bug"], ax=ax2)
    fig.subplots_adjust(wspace=0.05)
    _save(fig, "ug_subplots")


# --------------------------------------------------------------------------- #
#  Main
# --------------------------------------------------------------------------- #


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Writing images to {OUTPUT_DIR}\n")

    generate_readme_images()
    generate_tutorial_images()
    generate_user_guide_images()

    print("\nDone.")


if __name__ == "__main__":
    main()
