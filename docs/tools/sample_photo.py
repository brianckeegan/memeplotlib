"""The picture that the docs use as "your own photo".

It is the empty picture of a well-known meme. The repository doesn't hold a copy,
because it isn't ours to license, so the docs build downloads it.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from memeplotlib._client import get_session  # noqa: E402

# "I Have No Idea What I'm Doing", a dog at a computer. The tutorial, the user guide
# and the README link to this address.
URL = "https://api.memegen.link/images/noidea.jpg"
PATH = Path(__file__).resolve().parents[1] / "gallery" / "tutorial" / "my_photo.jpg"


def download_sample_photo() -> Path:
    """Save the picture next to the tutorial, unless it is there, and return its path."""
    if not PATH.exists():
        response = get_session().get(URL, timeout=30)
        response.raise_for_status()
        PATH.write_bytes(response.content)
    return PATH
