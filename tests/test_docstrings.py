"""Run the examples in the docstrings, with a stand-in for the memegen service."""

from __future__ import annotations

import doctest
import importlib
import pkgutil
import re

import matplotlib.pyplot as plt
import pytest
from PIL import Image

import memeplotlib
from tests.conftest import API_BASE, memegen_rendered_pattern, template_json

EXAMPLES = [
    example
    for module in pkgutil.walk_packages(memeplotlib.__path__, "memeplotlib.")
    if module.name not in ("memeplotlib.__main__", "memeplotlib._mcp")
    for example in doctest.DocTestFinder().find(importlib.import_module(module.name))
    if example.examples
]


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda example: example.name)
def test_example(example, memegen, png_bytes, tmp_path, monkeypatch):
    names = {
        "gru": "Gru's Plan",
        "scc": "Sudden Clarity Clarence",
        "db": "Dog and Bone",
        **{name: name.title() for name in ("ackbar", "drake", "gandalf", "keanu", "oprah")},
        **{name: name.title() for name in ("sparta", "spiderman", "xy", "yodawg")},
    }
    catalog = [template_json(template_id, name=name) for template_id, name in names.items()]
    memegen.upsert("GET", f"{API_BASE}/templates/", json=catalog)
    memegen.upsert("GET", f"{API_BASE}/templates/gru", json=catalog[0])
    memegen.get(re.compile(rf"{API_BASE}/images/\w+\.png"), body=png_bytes)
    memegen.get(memegen_rendered_pattern(), body=png_bytes)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plt, "show", lambda: None)
    Image.new("RGB", (80, 60)).save("photo.jpg")

    report: list[str] = []
    with memeplotlib.rc_context():
        doctest.DocTestRunner(optionflags=doctest.ELLIPSIS).run(example, out=report.append)
    assert not report, "".join(report)


def test_public_names_have_examples():
    """Every public function and class shows how to use it."""
    shown = {part for example in EXAMPLES for part in example.name.split(".")}
    settings = {"config", "__version__"}
    simple = {"OverlaySpec", "TemplateNotFoundError", "TextPosition"}
    assert set(memeplotlib.__all__) - settings - simple <= shown
