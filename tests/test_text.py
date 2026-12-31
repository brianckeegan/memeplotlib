"""Tests for text encoding and wrapping utilities."""

import pytest

from memeplotlib._text import apply_style, encode_text_for_url


class TestEncodeTextForUrl:
    def test_empty_string(self):
        assert encode_text_for_url("") == ""

    def test_repeated_spaces_become_one(self):
        # "__" is memegen's code for an underscore.
        assert encode_text_for_url("hello   world") == "hello_world"
        assert encode_text_for_url("a_  b") == "a__-b"

    def test_windows_newlines(self):
        assert encode_text_for_url("a\r\nb\rc") == "a~nb~nc"


class TestApplyStyle:
    def test_upper(self):
        assert apply_style("hello world", "upper") == "HELLO WORLD"

    def test_lower(self):
        assert apply_style("HELLO WORLD", "lower") == "hello world"

    def test_none(self):
        assert apply_style("Hello World", "none") == "Hello World"

    def test_invalid_style_raises(self):
        with pytest.raises(ValueError, match="Invalid style"):
            apply_style("hello", "capitalize")


# Encoding vectors copied from upstream memegen's own test suite
# (app/tests/test_utils_text.py::LINES_SLUG, single-line cases) so drift
# between memeplotlib and the service fails CI.
_UPSTREAM_VECTORS = [
    ("hello world", "hello_world"),
    ("?%#/&\\<>", "~q~p~h~s~a~b~l~g"),
    ("a/b", "a~sb"),
    ("variable_name", "variable__name"),
    ("variable-name", "variable--name"),
    ("foo\nbar", "foo~nbar"),
    ("def data() -> Dict", "def_data()_--~g_Dict"),
    ("finish <- start", "finish_~l--_start"),
    ('That\'s not how "this" works', "That's_not_how_''this''_works"),
    ("git commit --no-verify", "git_commit_----no--verify"),
    ("_username likes _charname", "__username_likes___charname"),
    ("underscore_ dash-", "underscore__-dash--"),
    ("kill -9", "kill_--9"),
]


@pytest.mark.parametrize(("text", "slug"), _UPSTREAM_VECTORS)
def test_encode_matches_upstream_memegen(text, slug):
    assert encode_text_for_url(text) == slug
