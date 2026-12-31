"""Memegen API URL construction.

Builds rendering URLs for the memegen API following the path/query rules
described in the public docs and unified by jacebrowning/memegen #993.

The URL shape is::

    {api_base}/images/{template_id}/{line_1}/{line_2}/.../{line_n}.{ext}?...

Each line segment is encoded via :func:`memeplotlib._text.encode_text_for_url`,
with the special case that an empty line is rendered as a single underscore
(``_``) so memegen preserves slot ordering for non-trailing empty slots.

Query parameters cover:

- ``style`` — template style name (e.g. ``"padding"`` for ``drake``), or one or
  more overlay image URLs joined with commas (memegen reads only the first
  ``style=`` value, so repeated parameters are ignored upstream)
- ``font`` — memegen-side font alias (e.g. ``"impact"``, ``"thick"``,
  ``"comic"``); see :data:`MEMEGEN_FONT_ALIASES`
- ``color`` — one text color per caption line, comma-separated
  (``"white"`` or ``"white,red"``; HTML name or hex). memegen always draws
  a black outline; there is no outline color parameter.
- ``width`` / ``height`` — output dimensions in pixels
- ``layout`` — alternate layout (e.g. ``"top"``)
- ``background`` — custom background image URL (only honored by memegen's
  ``custom`` template)
"""

from __future__ import annotations

from difflib import get_close_matches
from typing import TYPE_CHECKING, Any, TypedDict
from urllib.parse import quote

from memeplotlib._fallback import is_emoji, split_symbols
from memeplotlib._text import encode_text_for_url
from memeplotlib._warn import warn_user

if TYPE_CHECKING:
    from collections.abc import Sequence


# memegen-side font names. Distinct from the matplotlib/Pillow font map in
# `_fonts._FONT_MAP` because memegen accepts a specific set served by the
# upstream `/fonts/` endpoint: each font's ID plus its short alias. Keys are
# the user-facing names accepted by memeplotlib; values are the strings sent
# in the `font=` query. "default" maps to "" -- send no `font=` at all, so
# each template keeps the fonts it was designed with.
MEMEGEN_FONT_ALIASES: dict[str, str] = {
    "default": "",
    "impact": "impact",
    "thick": "thick",
    "titilliumweb": "titilliumweb",
    "thin": "thin",
    "titilliumweb-thin": "titilliumweb-thin",
    "tiny": "tiny",
    "segoe": "segoe",
    "comic": "comic",
    "kalam": "kalam",
    "notosans": "notosans",
    "jp": "jp",
    "hgminchob": "hgminchob",
    "he": "he",
    "notosanshebrew": "notosanshebrew",
    "ar": "ar",
    "lalezar": "lalezar",
}


class OverlaySpec(TypedDict, total=False):
    """An ad-hoc overlay placement passed alongside a memegen render.

    memegen accepts several overlay images but positions only the first:
    ``center`` and ``scale`` on later overlays are ignored (with a warning).
    """

    style: str
    """Overlay image URL."""
    center: tuple[float, float]
    """Overlay anchor as ``(x, y)`` fractions in the range ``[0, 1]`` (first overlay only)."""
    scale: float
    """Overlay scale factor (first overlay only)."""


def check_web_pictures(overlays: Any, background: Any) -> None:
    """Raise an error for an overlay or a background that memegen can't use.

    Parameters
    ----------
    overlays : object
        What the caller passed as ``overlays``.
    background : object
        What the caller passed as ``background``.
    """
    example = 'overlays=[{"style": "https://example.com/picture.png"}]'
    if background:
        _check_address(
            background,
            "background",
            "To write on a file of your own, use it in place of the template: "
            "meme('my_photo.jpg', ...).",
        )
    if overlays is None:
        return
    if isinstance(overlays, str | dict) or any(not isinstance(ov, dict) for ov in overlays):
        raise TypeError(f"overlays must be a list of dictionaries, such as {example}.")
    known = list(OverlaySpec.__annotations__)
    for overlay in overlays:
        for key in overlay:
            if key not in known:
                similar = get_close_matches(str(key), known, n=1)
                hint = (
                    f"Did you mean {similar[0]!r}?"
                    if similar
                    else f"Write the address of the picture as in {example}."
                )
                raise TypeError(f"An overlay has no key {key!r}. {hint}")
        if overlay.get("style") is not None:
            _check_address(overlay["style"], "The 'style' of an overlay", "")


def _check_address(value: object, what: str, hint: str) -> None:
    if not str(value).lower().startswith(("https://", "http://")):
        raise ValueError(
            f"{what} must be the web address of a picture (https://...), not {value!r}. "
            f"memegen can't see files on your computer. {hint}".rstrip()
        )


_VALID_EXTENSIONS = frozenset({"png", "jpg", "jpeg", "gif", "webp"})


def memegen_font_for(font: str) -> str | None:
    """Return the memegen font alias for *font*, or ``None`` if unsupported.

    Parameters
    ----------
    font : str
        User-facing font name (case-insensitive).

    Returns
    -------
    str or None
        The memegen-side name; ``""`` for ``"default"`` (send no ``font=``
        and let the template choose); or ``None`` if the font has no
        memegen equivalent (in which case the caller should fall back to
        the Pillow renderer).

    Examples
    --------
    >>> memegen_font_for("impact")
    'impact'
    >>> memegen_font_for("Comic")
    'comic'
    >>> memegen_font_for("default")
    ''
    >>> memegen_font_for("arial") is None
    True
    """
    return MEMEGEN_FONT_ALIASES.get(font.lower())


# Beyond Latin letters, what memegen's usual font has. It also draws color emoji.
_MEMEGEN_SYMBOLS = frozenset("ȘșȚț‘’“”…—†‰€™≈≠≤≥∞√∑")
# These memegen fonts are for other alphabets.
_MEMEGEN_ALPHABET_FONTS = frozenset(
    {"notosans", "jp", "hgminchob", "he", "notosanshebrew", "ar", "lalezar"}
)


def memegen_drops(lines: Sequence[str], font: str = "default") -> list[str]:
    """Return the characters of *lines* that memegen would leave out.

    memegen says nothing about them: a caption in Greek is just not there.

    Parameters
    ----------
    lines : sequence of str
        The captions.
    font : str, optional
        The font to ask memegen for.

    Returns
    -------
    list of str
        Characters, or combined emoji, that would be missing.

    Examples
    --------
    >>> memegen_drops(["naïve 😂", "2 ♥"])
    ['♥']
    """
    if memegen_font_for(font) in _MEMEGEN_ALPHABET_FONTS:
        return []
    return [
        symbol
        for symbol in dict.fromkeys(split_symbols("".join(lines)))
        if not (is_emoji(symbol) or all(c < "\u0180" or c in _MEMEGEN_SYMBOLS for c in symbol))
    ]


def _encode_segment(line: str) -> str:
    """Encode a single line for a memegen URL path.

    Empty strings become ``_`` so memegen still allocates the slot. Non-empty
    strings are passed through :func:`encode_text_for_url`.
    """
    if not line:
        return "_"
    encoded = encode_text_for_url(line)
    # A bare "." or ".." is a dot segment, which HTTP clients resolve away;
    # a trailing space ("_") keeps the slot without changing the look.
    return f"{encoded}_" if encoded in (".", "..") else encoded


def _format_query_value(value: object) -> str:
    """Format a query-parameter value preserving memegen's tilde escapes.

    memegen's URL escape table uses ``~q`` / ``~a`` / etc. We must NOT
    percent-encode the tilde, so this helper quotes everything except the
    safe set ``~,/:`` (the comma is significant for ``color=fg,bg``).
    """
    return quote(str(value), safe="~,/:")


def build_memegen_url(
    template_id: str,
    lines: Sequence[str],
    *,
    api_base: str,
    extension: str = "png",
    template_style: str | None = None,
    font: str | None = None,
    color: str | None = None,
    width: int | None = None,
    height: int | None = None,
    layout: str | None = None,
    background: str | None = None,
    overlays: Sequence[OverlaySpec] | None = None,
    watermark: str | None = None,
) -> str:
    """Construct a memegen rendering URL.

    Parameters
    ----------
    template_id : str
        Template identifier (e.g. ``"drake"``, ``"doge"``).
    lines : sequence of str
        Caption lines in slot order. Empty strings become ``_`` to preserve
        the slot.
    api_base : str
        Base URL of the memegen API (e.g. ``"https://api.memegen.link"``).
    extension : str, optional
        Output format. One of ``"png"``, ``"jpg"``, ``"jpeg"``, ``"gif"``,
        ``"webp"``. Default ``"png"``.
    template_style : str or None, optional
        Template-specific style (e.g. ``"padding"``). May also be an arbitrary
        image URL for ad-hoc overlays.
    font : str or None, optional
        One of memegen's font names. The ``font=`` entry under "Query
        parameters" in :doc:`/url_construction` lists them.
    color : str or None, optional
        Text colors, one per caption line, comma-separated (e.g.
        ``"white"`` or ``"white,red"``; HTML names or hex). memegen applies
        a single value to line 1 only; lines without a value keep the
        template's color (the ``meme()`` dispatcher repeats a single
        ``color`` for every line before calling this).
    width : int or None, optional
        Output width in pixels.
    height : int or None, optional
        Output height in pixels.
    layout : str or None, optional
        Alternate layout (e.g. ``"top"``).
    background : str or None, optional
        Custom background image URL. memegen only honors it when
        *template_id* is ``"custom"``; a ``UserWarning`` is emitted
        otherwise.
    overlays : sequence of OverlaySpec or None, optional
        Ad-hoc overlay placements.
    watermark : str or None, optional
        ``"none"`` asks memegen to omit its "Memegen.link" watermark. It is
        honored only for requests carrying an API key with image access
        (``config["api_key"]``).

    Returns
    -------
    str
        Fully-formed memegen rendering URL.

    Raises
    ------
    TypeError
        If *overlays* isn't a list of dictionaries with the keys of
        :class:`OverlaySpec`.
    ValueError
        If *extension* is unsupported, or if *background* or an overlay isn't a
        web address.

    Examples
    --------
    >>> build_memegen_url(
    ...     "stonks", ["", "my line goes up"],
    ...     api_base="https://api.memegen.link",
    ... )
    'https://api.memegen.link/images/stonks/_/my_line_goes_up.png'

    >>> build_memegen_url(
    ...     "drake", ["a", "b"],
    ...     api_base="https://api.memegen.link",
    ...     template_style="padding",
    ...     font="comic",
    ...     color="white,black",
    ...     width=600,
    ... )
    'https://api.memegen.link/images/drake/a/b.png?style=padding&font=comic&...'
    """
    ext = extension.lower().lstrip(".")
    if ext not in _VALID_EXTENSIONS:
        raise ValueError(
            f"Unsupported extension {extension!r}. " f"Must be one of: {sorted(_VALID_EXTENSIONS)}"
        )

    check_web_pictures(overlays, background)
    if background is not None and template_id != "custom":
        warn_user(
            f"memegen ignores background= except on the 'custom' template; "
            f"it will have no effect on {template_id!r}.",
        )

    base = api_base.rstrip("/")
    encoded = [_encode_segment(line) for line in lines]
    path = "/".join(encoded) if encoded else "_"

    url = f"{base}/images/{quote(template_id, safe='')}/{path}.{ext}"

    # Build query string preserving insertion order (style, font, color first
    # to match the docs' usual presentation; remaining params follow).
    params: list[tuple[str, str]] = []

    # memegen reads a single `style=` value: a template style name, or a
    # comma-separated list of overlay URLs. It cannot mix the two, and it
    # applies `center`/`scale` to the first overlay only.
    overlay_urls = [ov["style"] for ov in overlays or [] if ov.get("style") is not None]
    if template_style is not None and overlay_urls:
        warn_user(
            "memegen cannot combine template_style with overlay images; "
            f"using template_style={template_style!r} and ignoring the overlay URLs.",
        )
        overlay_urls = []
    if template_style is not None:
        params.append(("style", template_style))
    elif overlay_urls:
        params.append(("style", ",".join(overlay_urls)))
    if font is not None:
        params.append(("font", font))
    if color is not None:
        params.append(("color", color))
    if width is not None:
        params.append(("width", str(int(width))))
    if height is not None:
        params.append(("height", str(int(height))))
    if layout is not None:
        params.append(("layout", layout))
    if background is not None:
        params.append(("background", background))
    if watermark is not None:
        params.append(("watermark", watermark))

    if overlays:
        # center/scale also position a template's built-in overlay slot, so
        # they are sent even when no overlay URL is given.
        first, *rest = overlays
        ov_center = first.get("center")
        if ov_center is not None:
            params.append(("center", f"{ov_center[0]},{ov_center[1]}"))
        ov_scale = first.get("scale")
        if ov_scale is not None:
            params.append(("scale", str(ov_scale)))
        if any(ov.get("center") is not None or ov.get("scale") is not None for ov in rest):
            warn_user(
                "memegen applies center/scale to the first overlay only; "
                "ignoring them on later overlays.",
            )

    if params:
        query = "&".join(f"{k}={_format_query_value(v)}" for k, v in params)
        url = f"{url}?{query}"

    return url
