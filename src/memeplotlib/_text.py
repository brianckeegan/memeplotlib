"""Caption checks, text styles and memegen URL encoding."""

from __future__ import annotations

import inspect
import math
import re
from collections.abc import Callable, Iterable
from difflib import get_close_matches
from numbers import Real
from typing import Any

from matplotlib.text import Text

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
    # memegen can't express two spaces in a row ("__" is an underscore), and it
    # fails on carriage returns.
    text = re.sub(" {2,}", " ", text.replace("\r\n", "\n").replace("\r", "\n"))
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


# Windows line endings, and rarer characters that also start a new line.
_LINE_BREAKS = re.compile("\r\n?|[\v\f\x85\u2028\u2029]")
_CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0e-\x1f\x7f-\x9f]")


def clean_caption(text: str) -> str:
    """Return *text* without characters that can't be drawn or saved.

    Text that was read from a file may hold them. Every kind of line break becomes
    a plain one, a tab becomes a space, and other control characters go.

    Parameters
    ----------
    text : str
        A caption or a description.

    Returns
    -------
    str
        The same text, with only visible characters, spaces and line breaks.

    Examples
    --------
    >>> clean_caption("one\\r\\ntwo\\tthree")
    'one\\ntwo three'
    """
    text = _LINE_BREAKS.sub("\n", text).replace("\t", " ")
    text = _CONTROL_CHARACTERS.sub("", text)
    # Half of a character, left over from cutting or decoding text the wrong way.
    return text.encode("utf-16", "surrogatepass").decode("utf-16", "replace")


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


def check_sizes(**options: object) -> None:
    """Raise ``ValueError`` for sizes that no picture or caption can have.

    Parameters
    ----------
    **options : object
        The values of ``fontsize``, ``outline_width``, ``dpi``, ``width`` and
        ``height``. Anything but a number is left to the code that uses it.
    """
    for name, value in options.items():
        if not isinstance(value, Real):
            continue
        smallest = "0 or more" if name == "outline_width" else "more than 0"
        if not math.isfinite(value) or value < 0 or (value == 0 and name != "outline_width"):
            raise ValueError(f"{name} must be {smallest}, not {value}.")
        if name in ("width", "height") and value % 1:
            raise ValueError(f"{name} must be a whole number of pixels, not {value}.")


def check_options(function: Callable[..., Any], options: Iterable[str]) -> None:
    """Raise ``TypeError`` for extra options that captions don't have.

    Parameters
    ----------
    function : callable
        The function that was given *options* as ``**text_kwargs``.
    options : iterable of str
        Their names.
    """
    known = list(inspect.signature(function).parameters)
    for option in options:
        if hasattr(Text, f"set_{option}") and option != "text":
            continue
        name = function.__name__
        if option in ("top", "bottom", "text", "lines", "captions"):
            hint = "Write each caption after the first argument, without a name."
        elif similar := get_close_matches(option, known, n=1):
            hint = f"Did you mean {similar[0]!r}?"
        else:
            hint = f"See help(memeplotlib.{name}) for the options."
        raise TypeError(f"{name}() has no option {option!r}. {hint}")
