"""sphinx-gallery helpers for ``gallery/lessons/`` and ``gallery/examples/``.

``docs/conf.py`` refers to these by name. See "Writing a lesson" in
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


def _is_lesson(directory: Path) -> bool:
    return directory.name == "lessons"


class GallerySortKey(NumberOfCodeLinesSortKey):
    """Sort lessons by file name, and examples from shortest to longest."""

    def __call__(self, filename: str) -> Any:
        """Return the sort key of one file."""
        if _is_lesson(Path(self.src_dir)):
            return str(filename)
        return super().__call__(filename)


def scrape_figures(block: Any, block_vars: dict[str, Any], gallery_conf: Any) -> str:
    """Save a block's figures, with alt text.

    sphinx-gallery's own scraper uses the figure titles, or else the file name.
    Use the block's ``# sphinx_gallery_alt_text = "..."`` comment, or else the
    description that memeplotlib attached. In a lesson, having neither is an
    error.
    """
    _, code, line = block
    override = extract_file_config(code).get("alt_text")
    alts = [override or memes.get_alt_text(plt.figure(n)) for n in plt.get_fignums()]

    # After an error in the lesson, sphinx-gallery scrapes once more while
    # handling it. Don't hide that error behind this one.
    handling_error = sys.exc_info()[0] is not None
    src_file = Path(block_vars["src_file"])
    if None in alts and _is_lesson(src_file.parent) and not handling_error:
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
    """Turn a lesson's full links to this site into checked internal links.

    Lessons use full web addresses because notebooks can't resolve ``:doc:``.
    """
    if docname.startswith("lessons/"):
        source[0] = _SITE_LINK.sub(r":doc:`\1 </\2>`", source[0])


def remove_download_note(app: Any, docname: str, source: list[str]) -> None:
    """Remove "Go to the end to download the full example code".

    The download buttons at the end of the page stay.
    """
    if docname.startswith(("lessons/", "auto_examples/")):
        source[0] = _DOWNLOAD_NOTE.sub("", source[0])


def setup(app: Any) -> dict[str, Any]:
    """Register the page handlers with Sphinx."""
    app.connect("source-read", link_within_site)
    app.connect("source-read", remove_download_note)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
