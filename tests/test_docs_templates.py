"""Check that the template IDs used in the documentation exist in memegen.

The known IDs are a snapshot of the memegen catalog, so no network is
needed. Refresh it with ``python scripts/update_template_geometry.py``.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest
import responses

from memeplotlib import TemplateNotFoundError
from memeplotlib._config import IMAGE_EXTENSIONS, config

ROOT = Path(__file__).resolve().parent.parent
KNOWN_IDS = frozenset(
    (Path(__file__).parent / "memegen_template_ids.txt").read_text(encoding="utf-8").split()
)

# Build output and internal notes, not documentation sources.
GENERATED = {"_build", "auto_examples", "tutorial"}

# Real memegen IDs that work with one function only: ``custom`` is not in the
# catalog, so meme() can't look it up, but memegen renders URLs that use it.
SPECIAL = {("build_memegen_url", "custom")}

# (file, ID) pairs for pages that show an unknown ID on purpose.
WRONG_ON_PURPOSE: set[tuple[str, str]] = set()

# A call whose first argument is a literal string naming a template.
PYTHON_CALL = re.compile(
    r"""
    \b(?P<call>meme|Meme|build_memegen_url|from_memegen|_get_template
        |(?:reg|registry|TemplateRegistry\(\))\.get)
    \(\s*(?:template(?:_id)?\s*=\s*)?
    (?P<quote>["'])(?P<id>[^"'\n]+)(?P=quote)
    """,
    re.VERBOSE,
)

# ``memeplotlib meme buzz "hello"`` or ``memeplotlib info buzz`` as a command.
SHELL_CALL = re.compile(
    r"""
    ^[ \t]*(?:\$[ ])?(?:python[ ]-m[ ])?
    memeplotlib[ ](?P<call>meme(?=[ ]\S+[ ]["'-])|info(?=[ ]\S+[ \t]*(?:\#|$)))
    [ ]["']?(?P<id>[^\s"'-][^\s"']*)
    """,
    re.VERBOSE | re.MULTILINE,
)


def find_template_ids(text: str) -> list[tuple[int, str, str]]:
    """Return ``(line number, function, template ID)`` for each use in *text*."""
    found = []
    for pattern in (PYTHON_CALL, SHELL_CALL):
        for match in pattern.finditer(text):
            template = match["id"]
            # Files and URLs, told apart the way memeplotlib does it.
            is_file = Path(template).suffix.lower() in IMAGE_EXTENSIONS
            if "/" in template or "\\" in template or is_file:
                continue
            line = text.count("\n", 0, match.start("id")) + 1
            found.append((line, match["call"], template))
    return sorted(found)


def documentation_files() -> list[Path]:
    """Return every file that shows readers how to use templates."""
    pages = [
        page
        for page in (ROOT / "docs").rglob("*.rst")
        if page.relative_to(ROOT / "docs").parts[0] not in GENERATED
    ]
    return [
        ROOT / "README.md",
        ROOT / "docs" / "tools" / "generate_examples.py",
        *pages,
        *(ROOT / "docs" / "gallery" / "examples").glob("*.py"),
        *(ROOT / "docs" / "gallery" / "tutorial").glob("*.py"),
    ]


def test_documented_template_ids_exist():
    unknown = []
    used = set()
    for path in documentation_files():
        name = path.relative_to(ROOT).as_posix()
        for line, call, template in find_template_ids(path.read_text(encoding="utf-8")):
            used.add(template)
            if template in KNOWN_IDS or (call, template) in SPECIAL:
                continue
            if (name, template) not in WRONG_ON_PURPOSE:
                unknown.append(f"{name}:{line}: {template!r}")

    assert not unknown, "Not in the memegen catalog:\n" + "\n".join(unknown)
    # Guard against a search that silently stops finding anything.
    assert {"buzz", "db", "doge", "drake", "gb", "mordor"} <= used


# A meme in a call, in a list for grid() or in a command. Prose doesn't count.
MEME_IN_A_LIST = re.compile(r"""[(\[]"(?P<id>[\w-]+)",\s+["f]""")


def templates_by_page() -> dict[str, set[str]]:
    """Map each template to the pages that make a meme with it."""
    pages: dict[str, set[str]] = {}
    for path in documentation_files():
        if path.name == "generate_examples.py":  # draws the pictures of the other pages
            continue
        text = path.read_text(encoding="utf-8")
        found = {template for _, _, template in find_template_ids(text)}
        found |= {match["id"] for match in MEME_IN_A_LIST.finditer(text)} & KNOWN_IDS
        for template in found:
            pages.setdefault(template, set()).add(path.relative_to(ROOT).as_posix())
    return pages


def test_the_docs_use_many_different_memes():
    """See "Choosing memes for the docs" in docs/conventions.rst."""
    pages = templates_by_page()
    assert pages.pop("buzz") == {
        "README.md",
        "docs/index.rst",
        "docs/gallery/tutorial/plot_1_first_meme.py",
        "docs/common_errors.rst",  # quotes an error message that mentions it
    }
    assert "yodawg" in pages  # found in lists only
    overused = {template: sorted(found) for template, found in pages.items() if len(found) > 4}
    assert not overused


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('memes.meme("buzz", "a", "b")', "buzz"),
        ("meme('drake', 'a')", "drake"),
        ('memes.meme(\n    "db",\n    "a",\n)', "db"),
        ('memes.meme(template="gb")', "gb"),
        ('Meme("doge").top("a")', "doge"),
        ('Template.from_memegen("buzz")', "buzz"),
        ('reg.get("doge")', "doge"),
        ('TemplateRegistry().get("doge")', "doge"),
        ('build_memegen_url("custom", ["a"])', "custom"),
        ('   memeplotlib meme buzz "a" "b" -o a.png', "buzz"),
        ("   memeplotlib info buzz              # caption slots", "buzz"),
    ],
)
def test_finds_template_ids(text, expected):
    assert [template for _, _, template in find_template_ids(text)] == [expected]


@pytest.mark.parametrize(
    "text",
    [
        'memes.meme("/path/to/image.jpg", "top text")',
        'memes.meme("my_photo.JPG", "top text")',
        'memes.meme("photos\\\\cat", "top text")',
        'memes.meme("https://example.com/image", "hello")',
        'Template.from_image("my_photo.jpg", name="Custom")',
        "memes.meme(photo, 'top text')",
        'memes.memify(fig, "stonks")',
        'config.get("font")',
        "The ``memeplotlib meme`` command takes a template.",
        "memeplotlib meme captions can be long",
        "memeplotlib meme --help",
    ],
)
def test_ignores_everything_else(text):
    assert find_template_ids(text) == []


def test_example_image_script_rejects_unknown_ids():
    """The script once drew a placeholder, which hid two broken examples."""
    spec = importlib.util.spec_from_file_location(
        "generate_examples", ROOT / "docs" / "tools" / "generate_examples.py"
    )
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)

    with responses.RequestsMock() as mocked:
        api = f"{config['api_base']}/templates"
        mocked.get(f"{api}/", json=[{"id": "buzz", "name": "Buzz", "lines": 2}])
        mocked.get(f"{api}/distracted", status=404)
        with pytest.raises(TemplateNotFoundError, match="distracted"):
            script._get_template("distracted")
