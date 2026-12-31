"""The connection to the memegen service: retries, timeouts and the API key."""

from __future__ import annotations

import os
import threading
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from memeplotlib._config import config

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


def get_session() -> requests.Session:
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


def api_key() -> str | None:
    """The memegen API key from ``config["api_key"]`` or ``MEMEPLOTLIB_API_KEY``."""
    return config["api_key"] or os.environ.get("MEMEPLOTLIB_API_KEY") or None


def normalize_base(api_base: str | None) -> str:
    """*api_base* (default ``config["api_base"]``) without a trailing slash."""
    return str(api_base or config["api_base"]).rstrip("/")


def auth_headers(url: str, api_base: str | None = None) -> dict[str, str]:
    """``X-API-KEY`` header for requests to the memegen API, else nothing.

    The key is only ever sent to *api_base* (default ``config["api_base"]``),
    never to arbitrary template or background image hosts.
    """
    key = api_key()
    if key and url.startswith(normalize_base(api_base) + "/"):
        return {_API_KEY_HEADER: key}
    return {}
