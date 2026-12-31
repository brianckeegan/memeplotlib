"""Sphinx configuration for memeplotlib documentation."""

from __future__ import annotations

import os
import sys

# Make sure the source directory is importable for autodoc
sys.path.insert(0, os.path.abspath("../src"))
sys.path.insert(0, os.path.abspath("tools"))  # for gallery_tools

import memeplotlib

# -- Project information -----------------------------------------------------

project = "memeplotlib"
copyright = "2025, Brian Keegan"
author = "Brian Keegan"
html_title = "memeplotlib"
html_logo = "_static/logo.png"
release = memeplotlib.__version__

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "gallery_tools",
]

# numpydoc handles NumPy-format docstrings and renders typed signatures;
# we don't combine it with napoleon or sphinx-autodoc-typehints.
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
numpydoc_xref_param_type = True

# Autodoc settings
autodoc_member_order = "bysource"
autodoc_typehints = "none"  # numpydoc renders types from the docstring
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
}

# -- Sphinx-Gallery configuration -------------------------------------------

# gallery/examples/ is for developers; gallery/tutorial/ holds the beginner tutorial.
# The pages made from them go into auto_examples/ and tutorial/, which git ignores.
# "Writing a part of the tutorial" in conventions.rst explains the format.
#
# Every example and every part of the tutorial runs against the live memegen service. If one fails
# for any reason, a memegen outage included, the build fails, so a page never
# goes online with an error message where its picture should be. memeplotlib
# already retries short interruptions. In a longer outage the published site
# stays as it was; re-run the failed "Deploy Docs" or "Release tests" job when
# https://api.memegen.link is back. Don't turn on `only_warn_on_example_error`
# or suppress sphinx-gallery's warnings to get past it.
sphinx_gallery_conf = {
    "examples_dirs": ["gallery/tutorial", "gallery/examples"],
    "gallery_dirs": ["tutorial", "auto_examples"],
    "filename_pattern": r"/plot_",
    "within_subsection_order": "gallery_tools.GallerySortKey",
    "image_scrapers": ("gallery_tools.scrape_figures",),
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

exclude_patterns = ["_build", "gallery", "Thumbs.db", ".DS_Store"]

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
