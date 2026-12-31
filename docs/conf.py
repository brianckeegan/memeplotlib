"""Sphinx configuration for memeplotlib documentation."""

from __future__ import annotations

import os
import sys

# Make sure the source directory is importable for autodoc
sys.path.insert(0, os.path.abspath("../src"))
sys.path.insert(0, os.path.abspath("tools"))  # for gallery_tools and sample_photo

from sample_photo import download_sample_photo

import memeplotlib

# The tutorial and the user guide put captions on this picture.
download_sample_photo()

# -- Project information -----------------------------------------------------

project = "memeplotlib"
copyright = "2023-%Y, Brian Keegan"
author = "Brian Keegan"
html_title = "memeplotlib"
html_favicon = "_static/favicon.png"
# Where https://brianckeegan.github.io/memeplotlib/ forwards to. Search engines list
# pages under this address.
html_baseurl = "https://www.brianckeegan.com/memeplotlib/"
release = memeplotlib.__version__

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "sphinxext.opengraph",
    "notfound.extension",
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
    # Leave out "Total running time of the script" and the page of running times.
    "min_reported_time": 3600,
    "write_computation_times": False,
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
    "logo": {
        "image_light": "_static/logo.png",
        "image_dark": "_static/logo_dark.png",
        "alt_text": "memeplotlib - Home",
    },
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/brianckeegan/memeplotlib",
            "icon": "fa-brands fa-github",
        },
    ],
    "show_nav_level": 2,
    "show_toc_level": 2,
    "header_links_before_dropdown": 5,
}
html_static_path = ["_static"]
html_css_files = ["custom.css"]

# These pages belong to no section, so the left sidebar would be empty.
html_sidebars = {
    page: []
    for page in (
        "404",
        "api",
        "choosing",
        "common_errors",
        "faq",
        "genindex",
        "install",
        "search",
        "user_guide",
        "whats_new",
    )
}

# -- Descriptions for search engines and link previews -----------------------

ogp_site_url = html_baseurl
ogp_site_name = "memeplotlib"
ogp_image = "_static/examples/plots_everywhere.png"
ogp_image_alt = 'Buzz Lightyear and Woody, with the caption "plots, plots everywhere"'
ogp_social_cards = {"enable": False}
ogp_description_length = 140  # about the first paragraph

# The page for wrong addresses (404.rst) can appear at any address, so its links
# must start at the top of the site.
notfound_urls_prefix = "/memeplotlib/"
