"""memeplotlib -- Memes with Python's matplotlib + memegen.

Render image-macro memes by either letting the memegen API compose them
server-side (the default) or falling back to a local Pillow renderer for
custom images and per-line styling that the API can't express.

Quick start::

    import memeplotlib as memes

    fig, ax = memes.meme("mordor", "one does not simply", "label the axes")

    # Force the local Pillow renderer for fine-grained control:
    fig, ax = memes.meme(
        "mordor", "one does not simply", "label the axes",
        fontsize=48, outline_width=4,
    )
"""

from memeplotlib._alt import get_alt_text
from memeplotlib._api import meme, memify
from memeplotlib._config import MemeplotlibConfig, config, rc_context
from memeplotlib._gallery import gallery, grid, preview
from memeplotlib._meme import Meme
from memeplotlib._template import (
    Template,
    TemplateNotFoundError,
    TemplateRegistry,
    TextPosition,
    clear_cache,
)
from memeplotlib._url import OverlaySpec, build_memegen_url

__version__ = "1.1.1"

__all__ = [
    "Meme",
    "MemeplotlibConfig",
    "OverlaySpec",
    "Template",
    "TemplateNotFoundError",
    "TemplateRegistry",
    "TextPosition",
    "__version__",
    "build_memegen_url",
    "clear_cache",
    "config",
    "gallery",
    "get_alt_text",
    "grid",
    "meme",
    "memify",
    "preview",
    "rc_context",
]
