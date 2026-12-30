"""Focused tests for template resolution edge-cases."""

from __future__ import annotations

from pathlib import Path

import pytest

from memeplotlib._template import Template, TemplateNotFoundError, _resolve_template


def test_resolve_template_treats_http_url_as_url_not_path():
    template = _resolve_template("https://example.com/template.png")

    assert isinstance(template, Template)
    assert template.image_url == "https://example.com/template.png"
    assert template.id == "template"


def test_resolve_template_treats_https_url_without_suffix_as_url():
    template = _resolve_template("https://example.com/templates/buzz")

    assert isinstance(template, Template)
    assert template.image_url == "https://example.com/templates/buzz"
    assert template.id == "buzz"


def test_home_directory_paths_are_expanded(sample_image_file, monkeypatch):
    home = Path(sample_image_file).parent
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))  # Windows
    template = _resolve_template(f"~/{Path(sample_image_file).name}")
    assert Path(template.image_url) == Path(sample_image_file).resolve()


def test_path_objects_are_files_even_without_an_extension(sample_image_file, tmp_path):
    photo = tmp_path / "buzz"  # also a memegen ID
    photo.write_bytes(Path(sample_image_file).read_bytes())
    template = _resolve_template(photo)
    assert not template.is_memegen
    assert Path(template.image_url) == photo.resolve()
    with pytest.raises(FileNotFoundError, match="Template image file not found"):
        _resolve_template(tmp_path / "missing")


@pytest.mark.parametrize(
    ("url", "name"),
    [
        ("https://example.com/my%20cat.jpg?token=eyJ.abc.def", "my cat"),
        ("https://example.com/cat.png#top.half", "cat"),
        ("https://example.com/?id=3", "example.com"),
    ],
)
def test_url_names_leave_out_the_query(url, name):
    template = Template.from_image(url)
    assert template.name == name
    assert template.image_url == url


@pytest.mark.parametrize("lines", [1, 2, 3])
def test_guessed_boxes_match_the_line_count(lines):
    data = {"id": "not-in-the-geometry-table", "lines": lines}
    template = Template._from_api_data(data, "https://api.memegen.link")
    assert len(template.text_positions) == lines


@pytest.mark.parametrize("name", ["scan.tif", "photo.AVIF", "photo.HEIC"])
def test_image_file_names_are_not_taken_for_ids(name):
    with pytest.raises(FileNotFoundError, match="Template image file not found"):
        _resolve_template(name)


@pytest.mark.parametrize("template_id", ["", ".", ".."])
def test_ids_that_lead_to_other_pages_are_not_found(template_id):
    with pytest.raises(TemplateNotFoundError):
        Template.from_memegen(template_id)


def test_template_objects_pass_through(sample_template):
    assert _resolve_template(sample_template) is sample_template
