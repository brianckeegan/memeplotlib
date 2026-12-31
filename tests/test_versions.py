"""The version is written in several files. They must agree."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from memeplotlib import __version__

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("file", "pattern"),
    [
        ("pyproject.toml", r'^version = "(.+)"$'),
        ("CITATION.cff", r"^version: (.+)$"),
        ("packaging/conda/meta.yaml", r'^{% set version = "(.+)" %}$'),
    ],
)
def test_same_version_everywhere(file, pattern):
    path = ROOT / file
    if not path.exists():
        pytest.skip(f"{file} is not in the source package")
    assert re.findall(pattern, path.read_text(encoding="utf-8"), re.MULTILINE) == [__version__]
