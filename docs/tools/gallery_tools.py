"""sphinx-gallery helpers for ``gallery/tutorial/`` and ``gallery/examples/``.

``docs/conf.py`` refers to these by name. See "Writing a part of the tutorial" in
``docs/conventions.rst`` for how authors use them.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from sphinx.errors import ExtensionError
from sphinx_gallery.py_source_parser import extract_file_config
from sphinx_gallery.scrapers import matplotlib_scraper
from sphinx_gallery.sorting import NumberOfCodeLinesSortKey

import memeplotlib as memes

SITE = "https://brianckeegan.github.io/memeplotlib/"
_SITE_LINK = re.compile(rf"`([^`<]+?)\s*<{re.escape(SITE)}([\w/]+)\.html>`_")

# sphinx-gallery puts this at the top of each page, and has no setting for it.
_DOWNLOAD_NOTE = re.compile(
    r"\.\. only:: html\n\n"
    r" +\.\. note::\n +:class: sphx-glr-download-link-note\n\n"
    r"(?: +\S.*\n)+"
)


# Pages that have moved, by their old names. PyPI and older downloads link to them.
MOVED = {
    "tutorial": "tutorial/index",
    "lessons/index": "tutorial/index",
    **{
        f"lessons/{name}": f"tutorial/{name}"
        for name in (
            "plot_1_first_meme",
            "plot_2_templates",
            "plot_3_your_photo",
            "plot_4_your_chart",
            "plot_5_several_memes",
        )
    },
}
_MOVED_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
</head>
<body><p>This page has moved. <a href="{url}">Go to the new page</a>.</p></body>
</html>
"""


def _is_tutorial(directory: Path) -> bool:
    return directory.name == "tutorial"


class GallerySortKey(NumberOfCodeLinesSortKey):
    """Sort the tutorial by file name, and examples from shortest to longest."""

    def __call__(self, filename: str) -> Any:
        """Return the sort key of one file."""
        if _is_tutorial(Path(self.src_dir)):
            return str(filename)
        return super().__call__(filename)


def scrape_figures(block: Any, block_vars: dict[str, Any], gallery_conf: Any) -> str:
    """Save a block's figures, with alt text.

    sphinx-gallery's own scraper uses the figure titles, or else the file name.
    Use the block's ``# sphinx_gallery_alt_text = "..."`` comment, or else the
    description that memeplotlib attached. In the tutorial, having neither is
    an error.
    """
    _, code, line = block
    override = extract_file_config(code).get("alt_text")
    alts = [override or memes.get_alt_text(plt.figure(n)) for n in plt.get_fignums()]

    # After an error in the tutorial, sphinx-gallery scrapes once more while
    # handling it. Don't hide that error behind this one.
    handling_error = sys.exc_info()[0] is not None
    src_file = Path(block_vars["src_file"])
    if None in alts and _is_tutorial(src_file.parent) and not handling_error:
        plt.close("all")
        raise ExtensionError(
            f"{src_file.name}: the code block at line {line} draws a figure "
            'without alt text. Add a comment to it: # sphinx_gallery_alt_text = "..."'
        )

    remaining = iter(alts)

    def set_alt(match: re.Match[str]) -> str:
        alt = next(remaining, None)
        # sphinx-gallery writes alt="..." without escaping double quotes.
        return match[1] + " ".join(alt.replace('"', "'").split()) if alt else match[0]

    rst = matplotlib_scraper(block, block_vars, gallery_conf)
    return re.sub(r"(:alt: ).*", set_alt, rst)


def link_within_site(app: Any, docname: str, source: list[str]) -> None:
    """Turn the tutorial's full links to this site into checked internal links.

    The tutorial uses full web addresses because notebooks can't resolve ``:doc:``.
    """
    if docname.startswith("tutorial/"):
        source[0] = _SITE_LINK.sub(r":doc:`\1 </\2>`", source[0])


def remove_download_note(app: Any, docname: str, source: list[str]) -> None:
    """Remove "Go to the end to download the full example code".

    The download buttons at the end of the page stay.
    """
    if docname.startswith(("tutorial/", "auto_examples/")):
        source[0] = _DOWNLOAD_NOTE.sub("", source[0])


def forward_moved_pages(app: Any, exception: Exception | None) -> None:
    """Send visitors from the old address of each moved page to the new one."""
    if exception or app.builder.name != "html":
        return
    for old, new in MOVED.items():
        if new not in app.env.found_docs:
            raise ExtensionError(f"MOVED in gallery_tools.py names a missing page: {new}")
        page = Path(app.outdir, f"{old}.html")
        page.parent.mkdir(exist_ok=True)
        url = "../" * old.count("/") + f"{new}.html"
        page.write_text(_MOVED_PAGE.format(url=url), encoding="utf-8")


def setup(app: Any) -> dict[str, Any]:
    """Register the page handlers with Sphinx."""
    app.connect("source-read", link_within_site)
    app.connect("source-read", remove_download_note)
    app.connect("build-finished", forward_moved_pages)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
