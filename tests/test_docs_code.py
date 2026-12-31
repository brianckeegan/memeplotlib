"""Run the Python code on the docs pages, with a stand-in for the memegen service."""

from __future__ import annotations

import io
import re
import shutil
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pytest
from PIL import Image

from tests.conftest import API_BASE, RENDERED_BUZZ, memegen_rendered_pattern, template_json

DOCS = Path(__file__).resolve().parents[1] / "docs"
THREE_CAPTIONS = {"db"}
PAGES = ["install", "user_guide", "faq", "whats_new"]
CODE = re.compile(r"^\.\. code-block:: python\n\n((?:   .*\n|\n)+)", re.MULTILINE)


@pytest.mark.parametrize("page", PAGES)
def test_code_runs(page, memegen, png_bytes, tmp_path, monkeypatch):
    def finished_meme(request):
        frames = [Image.new("L", (40, 30), shade) for shade in (0, 255)]
        file = io.BytesIO()
        frames[0].save(file, "GIF", save_all=True, append_images=frames[1:])
        return 200, {}, file.getvalue() if ".gif" in request.url else png_bytes

    known = (DOCS.parent / "tests" / "memegen_template_ids.txt").read_text(encoding="utf-8")
    catalog = [
        template_json(name, lines=3 if name in THREE_CAPTIONS else 2) for name in known.split()
    ]
    memegen.upsert("GET", f"{API_BASE}/templates/", json=catalog)
    memegen.get(re.compile(rf"{API_BASE}/templates/[\w-]+"), json=template_json())
    memegen.get(re.compile(rf"{API_BASE}/images/[\w-]+\.png"), body=png_bytes)
    memegen.remove("GET", RENDERED_BUZZ)
    memegen.add_callback("GET", memegen_rendered_pattern(), callback=finished_meme)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plt, "show", lambda *args, **kwargs: None)
    shutil.copy(DOCS / "gallery" / "tutorial" / "my_photo.jpg", tmp_path)
    monkeypatch.setitem(plt.rcParams, "figure.max_open_warning", 0)

    names: dict[str, object] = {}
    blocks = list(CODE.finditer((DOCS / f"{page}.rst").read_text(encoding="utf-8")))
    assert blocks
    for block in blocks:
        exec(textwrap.dedent(block[1]), names)
