"""Run the Python code on the docs pages, with a stand-in for the memegen service."""

from __future__ import annotations

import asyncio
import inspect
import io
import json
import re
import shutil
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pytest
from PIL import Image

import memeplotlib
from tests.conftest import API_BASE, RENDERED_BUZZ, memegen_rendered_pattern, template_json

DOCS = Path(__file__).resolve().parents[1] / "docs"
THREE_CAPTIONS = {"db", "pigeon"}
PAGES = ["install", "user_guide", "faq", "whats_new", "advanced/charts", "advanced/apps"]
CODE = re.compile(r"^\.\. code-block:: python\n\n((?:   .*\n|\n)+)", re.MULTILINE)


@pytest.fixture
def sandbox(memegen, png_bytes, tmp_path, monkeypatch):
    """Stand in for memegen, in a folder that has the files the pages use."""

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
    (tmp_path / "captions.csv").write_text("template,top,bottom\nbuzz,a,b\n", encoding="utf-8")
    monkeypatch.setitem(plt.rcParams, "figure.max_open_warning", 0)


@pytest.mark.usefixtures("sandbox")
@pytest.mark.parametrize("page", PAGES)
def test_code_runs(page):
    names: dict[str, object] = {}
    blocks = list(CODE.finditer((DOCS / f"{page}.rst").read_text(encoding="utf-8")))
    assert blocks
    for block in blocks:
        exec(textwrap.dedent(block[1]), names)


@pytest.mark.usefixtures("sandbox")
def test_code_in_the_flow_chart_runs():
    """The boxes hold single calls, or options for one."""
    text = (DOCS / "choosing.rst").read_text(encoding="utf-8").split("Everything has this line")[0]
    snippets = re.findall(r"^ +``(.+)``$", text, re.MULTILINE)
    assert len(snippets) == 16
    shutil.copy("my_photo.jpg", "cat.jpg")
    names: dict[str, object] = {
        "memes": memeplotlib,
        "my_meme": memeplotlib.Meme("doge"),
        "place": memeplotlib.TextPosition(anchor_x=0.5),
    }
    for snippet in snippets:
        names["fig"], names["ax"] = plt.subplots()
        if snippet.startswith(("memes.", "my_meme.")):
            exec(snippet, names)
        elif not snippet.startswith("for "):
            exec(f'memes.meme("doge", "wow", {snippet})', names)


def test_every_public_name_is_in_the_table():
    text = (DOCS / "choosing.rst").read_text(encoding="utf-8")
    listed = set(re.findall(r"^   \* - :\w+:`~memeplotlib\.(\w+)`", text, re.MULTILINE))
    # Not things to choose: types that other names use, and the version.
    other = {"MemeplotlibConfig", "OverlaySpec", "TemplateNotFoundError", "__version__"}
    assert listed == set(memeplotlib.__all__) - other


@pytest.mark.allow_network  # asyncio on Windows; see TestWireFormat in test_mcp.py
@pytest.mark.allow_hosts(["127.0.0.1", "::1"])
def test_the_guide_for_assistants_matches_the_server():
    pytest.importorskip("mcp")
    from memeplotlib import _mcp

    text = (DOCS / "advanced" / "mcp.rst").read_text(encoding="utf-8")
    tools = set(re.findall(r"^``(\w+)``$", text, re.MULTILINE))
    assert tools == {tool.name for tool in asyncio.run(_mcp.server.list_tools())}

    options = text[text.index("``meme``\n") : text.index("``search_templates``\n")]
    missing = set(inspect.signature(_mcp.render_meme_tool).parameters) - set(
        re.findall(r"``(\w+)``", options)
    )
    assert missing <= {"overwrite"}  # described under "Privacy and safety"

    examples = re.findall(r"code-block:: json\n\n((?: +.*\n)+)", text)
    assert len(examples) == 2
    for example in examples:
        command = json.loads(example)["mcpServers"]["memeplotlib"]["command"]
        assert command.endswith("memeplotlib-mcp")
