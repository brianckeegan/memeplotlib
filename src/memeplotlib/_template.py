"""Template system: data classes, registry, and memegen API client."""

from __future__ import annotations

import io
import math
import os
import re
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path, PurePosixPath
from typing import Any, TypeAlias
from urllib.parse import quote, unquote, urlsplit

import numpy as np
import requests
from matplotlib.figure import Figure
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from memeplotlib._cache import TemplateCache, decode_image, default_cache
from memeplotlib._config import IMAGE_EXTENSIONS, config

_session_local = threading.local()

_API_KEY_HEADER = "X-API-KEY"


class _Session(requests.Session):
    """Session that never forwards the memegen API key to another host.

    On a redirect, requests drops ``Authorization`` when the host changes
    (or https becomes http) but keeps custom headers such as ours.
    """

    def rebuild_auth(
        self, prepared_request: requests.PreparedRequest, response: requests.Response
    ) -> None:
        parent: Any = super()  # types-requests leaves these methods untyped
        parent.rebuild_auth(prepared_request, response)
        if parent.should_strip_auth(response.request.url, prepared_request.url):
            prepared_request.headers.pop(_API_KEY_HEADER, None)


def _get_session() -> requests.Session:
    """Return this thread's requests session, with retry logic from config.

    Sessions are reused so consecutive requests share pooled connections
    (no fresh TCP + TLS handshake per request). One session is kept per
    thread because ``requests.Session`` is not documented as thread-safe,
    and it is rebuilt whenever the retry settings in ``config`` change.
    """
    key = (config["max_retries"], config["retry_backoff"])
    cached: tuple[tuple[int, float], requests.Session] | None = getattr(
        _session_local, "entry", None
    )
    if cached is not None and cached[0] == key:
        return cached[1]
    if cached is not None:
        cached[1].close()

    session = _Session()
    retry = Retry(
        total=config["max_retries"],
        backoff_factor=config["retry_backoff"],
        status_forcelist=[429, 500, 502, 503, 504],
        # After the last retry, return the error response so callers get the
        # usual HTTPError from raise_for_status() instead of a RetryError.
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    _session_local.entry = (key, session)
    return session


def _api_key() -> str | None:
    """The memegen API key from ``config["api_key"]`` or ``MEMEPLOTLIB_API_KEY``."""
    return config["api_key"] or os.environ.get("MEMEPLOTLIB_API_KEY") or None


def _normalize_base(api_base: str | None) -> str:
    """*api_base* (default ``config["api_base"]``) without a trailing slash."""
    return str(api_base or config["api_base"]).rstrip("/")


def _auth_headers(url: str, api_base: str | None = None) -> dict[str, str]:
    """``X-API-KEY`` header for requests to the memegen API, else nothing.

    The key is only ever sent to *api_base* (default ``config["api_base"]``),
    never to arbitrary template or background image hosts.
    """
    key = _api_key()
    if key and url.startswith(_normalize_base(api_base) + "/"):
        return {_API_KEY_HEADER: key}
    return {}


class TemplateNotFoundError(LookupError):
    """Raised when a template ID is not found in the memegen API.

    Subclasses :class:`LookupError`, so generic "not found" handling (and
    any existing ``except Exception``) catches it.
    """


# What Template.from_image() accepts.
ImageSource: TypeAlias = "str | Path | Image.Image | np.ndarray | Figure"


def _words(text: str) -> list[str]:
    """Split *text* into lowercase words, without punctuation."""
    return re.findall(r"[^\W_]+", text.lower())


# Failures caused by the request rather than by a bug: a bad template ID or
# option, a missing or unreadable file, network trouble. The CLI and the MCP
# server report these as a short message.
EXPECTED_ERRORS: tuple[type[Exception], ...] = (
    TemplateNotFoundError,
    OSError,  # includes requests' errors and images Pillow can't identify
    ValueError,
    Image.DecompressionBombError,
)


def _not_found(template_id: str, similar: Sequence[dict[str, Any]] = ()) -> TemplateNotFoundError:
    if similar:
        names = [f"{item['id']!r} ({item.get('name', item['id'])})" for item in similar]
        return TemplateNotFoundError(
            f"Template {template_id!r} not found. Did you mean {' or '.join(names)}?"
        )
    return TemplateNotFoundError(
        f"Template {template_id!r} not found. Search with "
        f"memeplotlib.TemplateRegistry().search({template_id!r}) or "
        f"`memeplotlib search {template_id}`."
    )


@dataclass(frozen=True)
class TextPosition:
    """Defines where and how a text line is rendered on a template.

    All coordinates are fractional (0.0 to 1.0) relative to the image
    dimensions. ``(0, 0)`` is the top-left corner.

    Parameters
    ----------
    anchor_x : float, optional
        Left edge of the text box (0.0 to 1.0).
    anchor_y : float, optional
        Top edge of the text box (0.0 to 1.0).
    scale_x : float, optional
        Width of the text box as a fraction of image width.
    scale_y : float, optional
        Height of the text box as a fraction of image height.
    align : str, optional
        Horizontal text alignment (``"center"``, ``"left"``, ``"right"``).
    style : str, optional
        Reserved: default text style for this position (``"upper"``,
        ``"lower"``, ``"none"``). Not currently applied by any renderer;
        use the ``style`` argument instead.
    angle : float, optional
        Reserved: text rotation angle in degrees. Not currently applied
        by any renderer.
    """

    anchor_x: float = 0.0
    anchor_y: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 0.2
    align: str = "center"
    style: str = "upper"
    angle: float = 0.0

    def __post_init__(self) -> None:
        if not all(map(math.isfinite, (self.anchor_x, self.anchor_y))):
            raise ValueError("anchor_x and anchor_y must be ordinary numbers.")
        if not all(math.isfinite(size) and size > 0 for size in (self.scale_x, self.scale_y)):
            raise ValueError("scale_x and scale_y must be more than 0.")
        if self.align not in ("left", "center", "right"):
            raise ValueError(f"align must be 'left', 'center' or 'right', not {self.align!r}.")


# Classic top/bottom meme layout
DEFAULT_TEXT_POSITIONS = [
    TextPosition(anchor_x=0.0, anchor_y=0.0, scale_x=1.0, scale_y=0.2),
    TextPosition(anchor_x=0.0, anchor_y=0.8, scale_x=1.0, scale_y=0.2),
]


def _default_text_positions(lines_count: int) -> list[TextPosition]:
    """Guess caption boxes: top, then bottom, for up to two lines, else equal bands."""
    if lines_count <= 2:
        return DEFAULT_TEXT_POSITIONS[:lines_count]
    slot_height = 1.0 / lines_count
    return [
        TextPosition(anchor_x=0.0, anchor_y=i * slot_height, scale_x=1.0, scale_y=slot_height)
        for i in range(lines_count)
    ]


@dataclass
class Template:
    """A meme template with a background image and text position metadata.

    Parameters
    ----------
    id : str
        Template identifier (e.g., ``"buzz"``, ``"drake"``).
    name : str
        Human-readable display name.
    image_url : str
        URL or local file path to the background image.
    text_positions : list of TextPosition, optional
        Regions where text lines are rendered. Defaults to a classic
        top/bottom layout.
    keywords : list of str, optional
        Search keywords associated with the template.
    example : list of str, optional
        Example text lines for the template.
    lines_count : int, optional
        Maximum number of caption slots the template supports (mirrors
        the memegen ``lines`` field). Defaults to ``2``.
    overlays_count : int, optional
        Number of template-defined overlay slots (mirrors the memegen
        ``overlays`` field). Defaults to ``0``.
    styles : list of str, optional
        Template-specific style names (mirrors the memegen ``styles``
        field). Defaults to ``[]``.
    is_memegen : bool, optional
        ``True`` if this template was constructed from memegen API
        metadata; ``False`` for custom local files / arbitrary URLs.
        Used by the rendering dispatcher to decide whether the memegen
        backend is even reachable.
    api_base : str or None, optional
        The memegen server this template came from, which also renders it.
        ``None`` means ``config["api_base"]``.
    """

    id: str
    name: str
    image_url: str
    text_positions: list[TextPosition] = field(
        default_factory=lambda: list(DEFAULT_TEXT_POSITIONS)
    )
    keywords: list[str] = field(default_factory=list)
    example: list[str] = field(default_factory=list)
    lines_count: int = 2
    overlays_count: int = 0
    styles: list[str] = field(default_factory=list)
    is_memegen: bool = False
    api_base: str | None = None

    def __post_init__(self) -> None:
        # Lazy-loaded image cache; not a public dataclass field.
        self._image_array: np.ndarray | None = None

    @classmethod
    def from_memegen(
        cls,
        template_id: str,
        api_base: str | None = None,
    ) -> Template:
        """Fetch template metadata and blank image from the memegen API.

        Parameters
        ----------
        template_id : str
            The memegen template ID (e.g., ``"buzz"``, ``"drake"``).
        api_base : str or None, optional
            Override the API base URL.

        Returns
        -------
        Template
            A Template instance with metadata populated from the API.

        Raises
        ------
        TemplateNotFoundError
            If the template ID doesn't exist in the memegen API.

        Examples
        --------
        >>> t = Template.from_memegen("buzz")  # doctest: +SKIP
        >>> t.name  # doctest: +SKIP
        'X, X Everywhere'
        """
        if not template_id.strip("."):
            raise _not_found(template_id)  # "/templates/.." is another page
        base = _normalize_base(api_base)
        url = f"{base}/templates/{quote(template_id, safe='')}"
        resp = _get_session().get(
            url, timeout=config["api_timeout"], headers=_auth_headers(url, base)
        )

        if resp.status_code == 404:
            raise _not_found(template_id)
        resp.raise_for_status()

        data = resp.json()
        return cls._from_api_data(data, base)

    @classmethod
    def _from_api_data(cls, data: dict[str, Any], api_base: str) -> Template:
        """Build a Template from a memegen API response dict."""
        template_id = data.get("id", "")
        name = data.get("name", template_id)
        blank_url = data.get("blank", f"{api_base}/images/{template_id}.png")
        keywords = data.get("keywords", [])
        example_lines = data.get("example", {}).get("text", [])

        # Parse text positions from API data if available, otherwise use defaults
        try:
            lines_count = max(1, int(data.get("lines", 2)))
        except (TypeError, ValueError):
            lines_count = 2
        try:
            overlays_count = max(0, int(data.get("overlays", 0)))
        except (TypeError, ValueError):
            overlays_count = 0
        styles_raw = data.get("styles", []) or []
        # memegen's catalog sometimes leaks cache artifacts named
        # "config.<hash>" into `styles`; they are not usable style names.
        styles = [s for s in styles_raw if isinstance(s, str) and not s.startswith("config.")]

        # The API doesn't expose caption boxes; use the vendored upstream
        # snapshot when it matches the line count, else guess.
        from memeplotlib._geometry import TEMPLATE_GEOMETRY  # avoids an import cycle

        known = TEMPLATE_GEOMETRY.get(template_id)
        if known is not None and len(known) == lines_count:
            text_positions = list(known)
        else:
            text_positions = _default_text_positions(lines_count)

        return cls(
            id=template_id,
            name=name,
            image_url=blank_url,
            text_positions=text_positions,
            keywords=keywords,
            example=example_lines,
            lines_count=lines_count,
            overlays_count=overlays_count,
            styles=styles,
            is_memegen=True,
            api_base=api_base,
        )

    @classmethod
    def from_image(
        cls,
        path_or_url: ImageSource,
        lines: int = 2,
        name: str = "",
    ) -> Template:
        """Create a template from a picture.

        Parameters
        ----------
        path_or_url : str, Path, PIL.Image.Image, numpy.ndarray or Figure
            Path to a local image file, an HTTP(S) URL, or a picture that is
            already in Python. An array has the shape ``(height, width)``,
            ``(height, width, 3)`` or ``(height, width, 4)``, with whole numbers
            from 0 to 255 or fractions from 0 to 1; a small one is enlarged.
            Changing the picture later doesn't change the template.
        lines : int, optional
            Number of text lines, which determines the number of text
            positions (default: 2).
        name : str, optional
            Display name for the template. Defaults to the file stem, if there
            is a file.

        Returns
        -------
        Template
            A Template instance backed by the given image.

        Raises
        ------
        ValueError
            If *lines* is less than 1, or an array doesn't hold a picture.

        Examples
        --------
        >>> t = Template.from_image("photo.jpg")  # doctest: +SKIP
        >>> t = Template.from_image("https://example.com/img.png", lines=3)  # doctest: +SKIP
        """
        if lines < 1:
            raise ValueError("lines must be >= 1")

        if not isinstance(path_or_url, str | Path):
            template = cls(
                id="image",
                name=name,
                image_url="",
                text_positions=_default_text_positions(lines),
                lines_count=lines,
            )
            template._image_array = _picture_array(path_or_url)
            return template

        path_or_url = str(path_or_url)
        if path_or_url.startswith(("http://", "https://")):
            image_url = path_or_url
            # Only the path names the image. The query may hold access tokens,
            # and this name ends up in alt text and saved files' metadata.
            parts = urlsplit(path_or_url)
            template_id = PurePosixPath(unquote(parts.path)).stem or parts.hostname or ""
        else:
            path = Path(path_or_url).expanduser().resolve()
            image_url = str(path)
            template_id = path.stem

        return cls(
            id=template_id,
            name=name or template_id,
            image_url=image_url,
            text_positions=_default_text_positions(lines),
            lines_count=lines,
            is_memegen=False,
        )

    def get_image(self, cache: TemplateCache | None = None) -> np.ndarray:
        """Return the template background image as a NumPy RGBA array.

        Downloads from the image URL if not already loaded or cached.

        Parameters
        ----------
        cache : TemplateCache or None, optional
            Cache instance for storing/retrieving downloaded images.

        Returns
        -------
        numpy.ndarray
            RGBA image array with shape ``(height, width, 4)``, upright
            according to the file's EXIF orientation. The array is
            read-only because the cache shares it between templates;
            ``.copy()`` it before editing.
        """
        if self._image_array is not None:
            return self._image_array

        cache_enabled = bool(config["cache_enabled"])

        # Check cache
        if cache is not None and cache_enabled:
            cached = cache.get_image(self.image_url)
            if cached is not None:
                self._image_array = cached
                return cached

        # Load from local file or URL
        if self.image_url.startswith(("http://", "https://")):
            resp = _get_session().get(
                self.image_url,
                timeout=config["image_timeout"],
                headers=_auth_headers(self.image_url, self.api_base),
            )
            resp.raise_for_status()
            image_bytes = resp.content

            # Cache the download; set_image hands back the decoded array.
            decoded = None
            if cache is not None and cache_enabled:
                decoded = cache.set_image(self.image_url, image_bytes)
            if decoded is None:
                decoded = decode_image(image_bytes)
            self._image_array = decoded
        else:
            self._image_array = decode_image(self.image_url)

        return self._image_array

    def _with_room_for(
        self, lines: Sequence[str], overrides: Mapping[int, Mapping[str, object]] | None = None
    ) -> Template:
        """Return this template, or one with more caption boxes if *lines* need them.

        Only pictures without a layout of their own get more boxes. Captions in
        *overrides* that have a position don't need one.
        """
        own = {i for i, options in (overrides or {}).items() if "position" in options}
        used = [i for i, line in enumerate(lines) if line]
        needed = max((i + 1 for i in used if i not in own), default=0)
        total = max((i + 1 for i in used), default=0)
        boxes = self.text_positions
        if self.is_memegen or total <= len(boxes) or boxes != _default_text_positions(len(boxes)):
            return self
        if needed > len(boxes):
            boxes = _default_text_positions(needed)
        # The rest have their own position, which replaces these.
        boxes = [*boxes, *[TextPosition()] * (total - len(boxes))]
        roomy = replace(self, text_positions=boxes, lines_count=total)
        roomy._image_array = self._image_array
        return roomy


_MIN_ARRAY_PIXELS = 600


def _picture_array(picture: Image.Image | np.ndarray | Figure) -> np.ndarray:
    """Convert a picture that is already in Python to a read-only RGBA array."""
    if isinstance(picture, Figure):
        buffer = io.BytesIO()
        picture.savefig(buffer, format="png", dpi=picture.dpi)
        return decode_image(buffer.getvalue())
    if isinstance(picture, Image.Image):
        return decode_image(picture)
    if not isinstance(picture, np.ndarray):
        raise TypeError(
            f"The first argument must be a template ID, a file name, a web address or a "
            f"picture, not {type(picture).__name__}."
        )
    is_picture = picture.size and (
        picture.ndim == 2 or (picture.ndim == 3 and picture.shape[2] in (3, 4))
    )
    if not is_picture:
        raise ValueError(
            f"An array of shape {picture.shape} is not a picture. The shape must be "
            f"(height, width), (height, width, 3) or (height, width, 4)."
        )
    if picture.dtype.kind not in "biuf":
        raise TypeError(f"A picture array must hold numbers, not {picture.dtype}.")
    is_whole = picture.dtype.kind in "iu"
    if not is_whole:
        # Rounding first forgives values such as 1.0000001, from earlier calculations.
        picture = np.round(picture.astype(float) * 255)
    if not (picture.min() >= 0 and picture.max() <= 255):
        kind = "Whole numbers" if is_whole else "Fractions"
        highest = 255 if is_whole else 1
        raise ValueError(f"{kind} in a picture array must be from 0 to {highest}.")
    # Captions need more pixels than a small array has.
    factor = max(1, _MIN_ARRAY_PIXELS // max(picture.shape[:2]))
    picture = picture.repeat(factor, axis=0).repeat(factor, axis=1)
    return decode_image(Image.fromarray(picture.astype(np.uint8)))


class TemplateRegistry:
    """Registry that discovers and caches templates from the memegen API.

    Parameters
    ----------
    api_base : str or None, optional
        Base URL for the memegen API. Uses ``config["api_base"]`` if ``None``.
    cache : TemplateCache or None, optional
        Cache instance for storing template metadata. Defaults to the
        process-wide shared cache.

    Examples
    --------
    >>> reg = TemplateRegistry()  # doctest: +SKIP
    >>> results = reg.search("dog")  # doctest: +SKIP
    >>> all_templates = reg.list_all()  # doctest: +SKIP
    """

    def __init__(
        self,
        api_base: str | None = None,
        cache: TemplateCache | None = None,
    ):
        self._api_base = _normalize_base(api_base)
        self._cache = cache or default_cache()
        self._catalog: list[dict[str, Any]] | None = None

    def _fetch_catalog(self) -> list[dict[str, Any]]:
        """Fetch or return cached template catalog."""
        if self._catalog is not None:
            return self._catalog

        # Try disk cache
        if config["cache_enabled"]:
            cached = self._cache.get_catalog(api_base=self._api_base)
            if cached is not None:
                self._catalog = cached
                return cached

        return self._download_catalog()

    def _download_catalog(self) -> list[dict[str, Any]]:
        """Fetch the catalog from the API and cache it."""
        url = f"{self._api_base}/templates/"
        resp = _get_session().get(
            url, timeout=config["api_timeout"], headers=_auth_headers(url, self._api_base)
        )
        resp.raise_for_status()
        catalog: list[dict[str, Any]] = resp.json()
        self._catalog = catalog

        if config["cache_enabled"]:
            self._cache.set_catalog(catalog, api_base=self._api_base)

        return catalog

    def get(self, template_id: str) -> Template:
        """Get a template by ID, fetching from the API if needed.

        Parameters
        ----------
        template_id : str
            The memegen template ID.

        Returns
        -------
        Template
            The resolved template.

        Raises
        ------
        TemplateNotFoundError
            If the template ID is not found.
        """
        catalog = self._fetch_catalog()

        for item in catalog:
            if item.get("id") == template_id:
                return Template._from_api_data(item, self._api_base)

        # Not in catalog — try direct fetch (might be a valid ID not in listing)
        try:
            return Template.from_memegen(template_id, api_base=self._api_base)
        except TemplateNotFoundError:
            similar = self.search(template_id) if _words(template_id) else []

            def closeness(item: dict[str, Any]) -> float:
                names = (item["id"], item.get("name", ""))
                return max(
                    SequenceMatcher(None, template_id.lower(), name.lower()).ratio()
                    for name in names
                )

            similar.sort(key=closeness, reverse=True)
            raise _not_found(template_id, similar[:3]) from None

    def search(self, query: str) -> list[dict[str, Any]]:
        """Search templates by keyword, name, or ID.

        A template matches if its ID, name and keywords contain every word of
        the query, in any order. If none does, words with small spelling
        mistakes match too.

        Parameters
        ----------
        query : str
            Words to look for. Capital letters and punctuation don't matter.
            An empty query matches every template.

        Returns
        -------
        list of dict
            Matching template metadata dicts, those that contain the query
            as written first.
        """
        catalog = self._fetch_catalog()
        wanted = _words(query)
        if query.strip() and not wanted:
            return []

        entries = [
            (item, _words(" ".join([item["id"], item.get("name", ""), *item.get("keywords", [])])))
            for item in catalog
            if item.get("id")
        ]
        found = [
            (" ".join(wanted) not in " ".join(words), item)
            for item, words in entries
            if all(word in " ".join(words) for word in wanted)
        ]
        if found:
            return [item for _, item in sorted(found, key=lambda match: match[0])]
        return [
            item
            for item, words in entries
            if all(get_close_matches(word, words, n=1, cutoff=0.8) for word in wanted)
        ]

    def list_all(self) -> list[dict[str, Any]]:
        """List all available templates.

        Returns
        -------
        list of dict
            Full template catalog from the memegen API.
        """
        return self._fetch_catalog()

    def refresh(self) -> None:
        """Force re-fetch of the template catalog from the API."""
        self._download_catalog()


def _resolve_template(
    template: ImageSource | Template,
    registry: TemplateRegistry | None = None,
) -> Template:
    """Resolve a template string to a Template object.

    Resolution order:

    1. URL (starts with ``http://`` or ``https://``)
    2. Local file path (a :class:`~pathlib.Path`, or a string that contains
       ``/`` or ``\\`` or ends with an image extension)
    3. memegen template ID

    Parameters
    ----------
    template : str, Path, picture, or Template
        Template identifier -- file path, URL, or memegen ID -- or a picture
        that :meth:`Template.from_image` accepts. A ``Template`` is returned as
        it is.
    registry : TemplateRegistry or None, optional
        Registry to use for memegen ID lookups.

    Returns
    -------
    Template
        The resolved template.
    """
    if isinstance(template, Template):
        return template
    if not isinstance(template, str | Path):
        return Template.from_image(template)

    is_path = isinstance(template, Path)
    template = str(template)

    # Check if it's a URL
    if template.startswith(("http://", "https://")):
        return Template.from_image(template)

    # Check if it's a file path
    p = Path(template)
    if is_path or "/" in template or "\\" in template or p.suffix.lower() in IMAGE_EXTENSIONS:
        if p.expanduser().exists():
            return Template.from_image(template)
        raise FileNotFoundError(f"Template image file not found: {template}")

    # Treat as memegen template ID
    reg = registry or _default_registry()
    return reg.get(template)


# Module-level singleton
_registry: TemplateRegistry | None = None
_registry_lock = threading.Lock()


def _default_registry() -> TemplateRegistry:
    """Shared registry, rebuilt when ``config["api_base"]`` changes."""
    global _registry
    with _registry_lock:
        if _registry is None or _registry._api_base != _normalize_base(None):
            _registry = TemplateRegistry()
        return _registry
