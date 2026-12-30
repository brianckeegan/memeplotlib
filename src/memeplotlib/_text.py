"""Text encoding and wrapping utilities for memeplotlib."""

from __future__ import annotations

import textwrap
from collections.abc import Iterable

# memegen URL encoding table
_ENCODE_MAP = [
    ("_", "__"),
    ("-", "--"),
    ("?", "~q"),
    ("&", "~a"),
    ("%", "~p"),
    ("#", "~h"),
    ("/", "~s"),
    ("\\", "~b"),
    ("<", "~l"),
    (">", "~g"),
    ('"', "''"),
    ("\n", "~n"),
    (" ", "_"),
]


def encode_text_for_url(text: str) -> str:
    """Encode text for use in memegen API URLs.

    Transforms special characters according to the memegen URL encoding
    scheme. Spaces become underscores, and other special characters use
    tilde-escapes.

    Parameters
    ----------
    text : str
        The plain text to encode.

    Returns
    -------
    str
        URL-encoded text suitable for memegen API URLs.

    Examples
    --------
    >>> encode_text_for_url("hello world")
    'hello_world'
    >>> encode_text_for_url("one_two")
    'one__two'
    """
    result = text
    for char, replacement in _ENCODE_MAP:
        result = result.replace(char, replacement)
    # An underscore followed by a space would encode to "___", which memegen
    # decodes as " _". Upstream emits "__-" for that case so the original
    # "_ " round-trips (memegen app/utils/text.py, `has_trailing_under`).
    if "_ " in text:
        result = result.replace("___", "__-")
    return result


def check_captions(lines: Iterable[object]) -> None:
    """Raise a helpful error for captions that are not text.

    Parameters
    ----------
    lines : iterable of object
        The captions as passed by the caller. ``None`` counts as empty.

    Raises
    ------
    TypeError
        If a caption is neither a string nor ``None``.
    """
    for line in lines:
        if line is None or isinstance(line, str):
            continue
        if isinstance(line, (list, tuple)):
            raise TypeError(
                f"Each caption must be its own argument, but one is a {type(line).__name__}. "
                f'Write "first", "second" without brackets, or put a star before the '
                f"{type(line).__name__}'s name: *captions."
            )
        raise TypeError(
            f"Each caption must be text, but one is {line!r} ({type(line).__name__}). "
            f"Put it in quotation marks or use str()."
        )


_SENTINEL = "\x00"

# Tilde-escape decode pairs (no ambiguity, safe to apply directly)
_TILDE_DECODE_MAP = [
    ("?", "~q"),
    ("&", "~a"),
    ("%", "~p"),
    ("#", "~h"),
    ("/", "~s"),
    ("\\", "~b"),
    ("<", "~l"),
    (">", "~g"),
    ("\n", "~n"),
]


def decode_text_from_url(text: str) -> str:
    """Decode text from memegen API URL format back to plain text.

    Reverses the encoding applied by :func:`encode_text_for_url`.

    Parameters
    ----------
    text : str
        The URL-encoded text to decode.

    Returns
    -------
    str
        Plain text with special characters restored.

    Examples
    --------
    >>> decode_text_from_url("hello_world")
    'hello world'
    >>> decode_text_from_url("one__two")
    'one_two'
    """
    result = text

    # First pass: protect doubled sequences with sentinels
    result = result.replace("__", _SENTINEL + "UNDERSCORE")
    result = result.replace("--", _SENTINEL + "DASH")
    result = result.replace("''", _SENTINEL + "QUOTE")

    # Decode single-char mappings
    result = result.replace("_", " ")

    # Decode tilde escapes
    for char, replacement in _TILDE_DECODE_MAP:
        result = result.replace(replacement, char)

    # Restore sentinels to their original characters
    result = result.replace(_SENTINEL + "UNDERSCORE", "_")
    result = result.replace(_SENTINEL + "DASH", "-")
    result = result.replace(_SENTINEL + "QUOTE", '"')

    return result


def wrap_text(text: str, max_chars_per_line: int = 30) -> str:
    """Word-wrap text to fit within a bounding box.

    Tries to balance line lengths for a visually appealing result.
    Returns text with newlines inserted at wrap points.

    Parameters
    ----------
    text : str
        The text to wrap.
    max_chars_per_line : int, optional
        Maximum characters per line (default: 30).

    Returns
    -------
    str
        Wrapped text with ``\\n`` at break points.
    """
    if len(text) <= max_chars_per_line:
        return text

    lines = textwrap.wrap(text, width=max_chars_per_line)
    return "\n".join(lines)


_VALID_STYLES = {"upper", "lower", "none"}


def apply_style(text: str, style: str) -> str:
    """Apply text style transformation.

    Parameters
    ----------
    text : str
        The raw text.
    style : str
        One of ``"upper"``, ``"lower"``, or ``"none"``.

    Returns
    -------
    str
        Transformed text.

    Raises
    ------
    ValueError
        If *style* is not one of the valid options.

    Examples
    --------
    >>> apply_style("hello", "upper")
    'HELLO'
    >>> apply_style("HELLO", "lower")
    'hello'
    >>> apply_style("Hello", "none")
    'Hello'
    """
    if style not in _VALID_STYLES:
        raise ValueError(
            f"Invalid style {style!r}. Must be one of: " f"{', '.join(sorted(_VALID_STYLES))}"
        )
    if style == "upper":
        return text.upper()
    elif style == "lower":
        return text.lower()
    return text
