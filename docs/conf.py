"""Sphinx configuration for memeplotlib documentation."""

from __future__ import annotations

import json
import os
import sys

# Make sure the source directory is importable for autodoc
sys.path.insert(0, os.path.abspath("../src"))
sys.path.insert(0, os.path.abspath("."))  # for lesson_tools

# -- Project information -----------------------------------------------------

project = "memeplotlib"
copyright = "2025, Brian Keegan"
author = "Brian Keegan"
html_title = "memeplotlib"
html_logo = "_static/logo.png"


def _get_release() -> str:
    """Resolve the docs release string from GitHub release metadata when available."""
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if event_path and os.path.exists(event_path):
        with open(event_path, encoding="utf-8") as event_file:
            event_payload = json.load(event_file)

        release_tag = event_payload.get("release", {}).get("tag_name")
        if release_tag:
            return release_tag

    return os.environ.get("GITHUB_REF_NAME", "0.2.0")


release = _get_release()

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "lesson_tools",
]

# numpydoc handles NumPy-format docstrings and renders typed signatures;
# we don't combine it with napoleon or sphinx-autodoc-typehints.
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
numpydoc_xref_param_type = True

# Autodoc + autosummary settings
autodoc_member_order = "bysource"
autodoc_typehints = "none"  # numpydoc renders types from the docstring
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
}
autosummary_generate = True
autosummary_imported_members = False

# -- Sphinx-Gallery configuration -------------------------------------------

# examples/ is a gallery for developers; lessons/ holds the beginner lessons.
# "Writing a lesson" in conventions.rst explains the format.
#
# Every example and lesson runs against the live memegen service. If one fails
# for any reason, a memegen outage included, the build fails, so a page never
# goes online with an error message where its picture should be. memeplotlib
# already retries short interruptions. In a longer outage the published site
# stays as it was; re-run the failed "Deploy Docs" or "Release tests" job when
# https://api.memegen.link is back. Don't turn on `only_warn_on_example_error`
# or suppress sphinx-gallery's warnings to get past it.
sphinx_gallery_conf = {
    "examples_dirs": ["../lessons", "../examples"],
    "gallery_dirs": ["lessons", "auto_examples"],
    "filename_pattern": r"/plot_",
    "within_subsection_order": "lesson_tools.GallerySortKey",
    "matplotlib_animations": True,
    "image_scrapers": ("lesson_tools.scrape_figures",),
    "remove_config_comments": True,
    "plot_gallery": "True",
    "only_warn_on_example_error": False,
    # Notebooks: install memeplotlib first, and embed pictures from the text.
    "first_notebook_cell": (
        "# Install memeplotlib. You only need to run this cell once.\n%pip install memeplotlib"
    ),
    "notebook_images": True,
}

# Intersphinx links to external projects
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "matplotlib": ("https://matplotlib.org/stable/", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "PIL": ("https://pillow.readthedocs.io/en/stable/", None),
}

templates_path = ["_templates"]
exclude_patterns = ["_build", "_internal", "Thumbs.db", ".DS_Store"]

# -- Options for HTML output -------------------------------------------------

html_theme = "pydata_sphinx_theme"
html_theme_options = {
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/brianckeegan/memeplotlib",
            "icon": "fa-brands fa-github",
        },
    ],
    "show_nav_level": 2,
    "show_toc_level": 2,
}
html_static_path = ["_static"]
