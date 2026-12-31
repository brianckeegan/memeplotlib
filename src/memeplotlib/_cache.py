"""Image decoding, plus disk and memory caching for images and metadata."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import tempfile
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any, cast

import numpy as np
import platformdirs
from PIL import Image, ImageOps

from memeplotlib._config import config
from memeplotlib._warn import warn_user


def _default_cache_dir() -> Path:
    return Path(platformdirs.user_cache_dir("memeplotlib"))


def decode_image(source: bytes | str | Path | Image.Image) -> np.ndarray:
    """Decode an image (path, raw bytes or Pillow image) into a read-only RGBA array.

    Applies the EXIF orientation tag, which phone cameras use instead of
    rotating the pixels. The array is read-only because the cache hands the
    same one to every caller.
    """
    if isinstance(source, bytes):
        source = io.BytesIO(source)  # type: ignore[assignment]
    with (
        contextlib.nullcontext(source) if isinstance(source, Image.Image) else Image.open(source)
    ) as img:
        # Pillow opens 16-bit grayscale as "I;16", or as "I" from a PNG in older
        # versions, and would clip it to white instead of scaling it to 8 bits.
        is_16_bit = img.mode.startswith("I;16") or (img.mode == "I" and img.format == "PNG")
        upright = ImageOps.exif_transpose(img)
        if is_16_bit:
            upright = Image.fromarray((np.asarray(upright) // 257).astype(np.uint8))
        arr = np.array(upright.convert("RGBA"))
    arr.setflags(write=False)
    return arr


def _hash_key(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _write_atomic(path: Path, data: bytes) -> None:
    """Write *data* so that readers see the old file or the new one, never half."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=_TMP_PREFIX)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


# Names of files this module writes; `clear()` must not touch anything else.
_TMP_PREFIX = ".memeplotlib-tmp-"
_KEY_GLOB = "[0-9a-f]" * 16


class TemplateCache:
    """Two-level cache: in-memory LRU + on-disk file cache.

    Caches template catalog metadata and downloaded template images so that
    the memegen API is only hit once per template.

    Parameters
    ----------
    cache_dir : Path or None, optional
        Directory for on-disk cache files. If ``None``, the directory is
        resolved on every access from ``config["cache_dir"]``, falling back
        to the platform default (via :mod:`platformdirs`), so changing the
        config takes effect without rebuilding the cache.
    max_memory : int, optional
        Maximum number of images to keep in the in-memory LRU cache
        (default: 50).
    """

    def __init__(
        self,
        cache_dir: Path | None = None,
        max_memory: int = 50,
    ):
        self._explicit_dir = Path(cache_dir) if cache_dir is not None else None
        self._memory: OrderedDict[str, np.ndarray] = OrderedDict()
        self._max_memory = max_memory
        # One cache is shared process-wide, so guard the LRU across threads.
        self._lock = threading.RLock()
        self._unwritable: set[Path] = set()  # folders that a warning named

    @property
    def _cache_dir(self) -> Path:
        if self._explicit_dir is not None:
            return self._explicit_dir
        configured = config["cache_dir"]
        if configured:
            return Path(configured).expanduser()
        return _default_cache_dir()

    @property
    def _images_dir(self) -> Path:
        return self._cache_dir / "images"

    def _write(self, path: Path, data: bytes) -> None:
        """Write a cache file. If that fails, warn once and go on without it."""
        try:
            self._images_dir.mkdir(parents=True, exist_ok=True)
            _write_atomic(path, data)
        except OSError as e:
            with self._lock:
                is_new = self._cache_dir not in self._unwritable
                self._unwritable.add(self._cache_dir)
            if is_new:
                warn_user(
                    f"Can't save downloads in the folder '{self._cache_dir}' ({e}), so they "
                    f"are downloaded again in every session. Set config['cache_dir'] to a "
                    f"folder that you can write to, or config['cache_enabled'] to False."
                )

    # --- Catalog (template list) ---

    def _catalog_path(self, api_base: str | None) -> Path:
        # One file per server, so a self-hosted memegen's catalog is never
        # confused with the public one.
        name = "catalog.json" if api_base is None else f"catalog-{_hash_key(api_base)}.json"
        return self._cache_dir / name

    def get_catalog(
        self, ttl: int = 86400, api_base: str | None = None
    ) -> list[dict[str, Any]] | None:
        """Get cached template catalog if it exists and hasn't expired.

        Parameters
        ----------
        ttl : int, optional
            Time-to-live in seconds (default: 86400, i.e. 24 hours).
        api_base : str or None, optional
            The memegen server whose catalog to look up.

        Returns
        -------
        list of dict or None
            List of template metadata dicts, or ``None`` on cache miss,
            expiry, or an unreadable file.
        """
        try:
            data = json.loads(self._catalog_path(api_base).read_text(encoding="utf-8"))
        except (OSError, ValueError):  # missing, unreadable, or not JSON
            return None
        if not isinstance(data, dict):
            return None
        timestamp, templates = data.get("timestamp"), data.get("templates")
        if not isinstance(timestamp, (int, float)) or not isinstance(templates, list):
            return None
        if time.time() - timestamp > ttl:
            return None
        return cast("list[dict[str, Any]]", templates)

    def set_catalog(self, templates: list[dict[str, Any]], api_base: str | None = None) -> None:
        """Cache template catalog to disk with current timestamp.

        Parameters
        ----------
        templates : list of dict
            Template metadata dicts to cache.
        api_base : str or None, optional
            The memegen server the catalog came from.
        """
        data = {"timestamp": time.time(), "templates": templates}
        self._write(self._catalog_path(api_base), json.dumps(data).encode())

    # --- Images ---

    def _image_key(self, url: str) -> str:
        return _hash_key(url)

    def get_image(self, url: str) -> np.ndarray | None:
        """Get cached template image as a NumPy array.

        Checks the in-memory LRU cache first, then falls back to the
        on-disk file cache.

        Parameters
        ----------
        url : str
            The image URL used as the cache key.

        Returns
        -------
        numpy.ndarray or None
            Read-only RGBA image array, or ``None`` on cache miss.
        """
        key = self._image_key(url)

        # Check memory
        with self._lock:
            if key in self._memory:
                self._memory.move_to_end(key)
                return self._memory[key]

        # Check disk
        disk_path = self._images_dir / f"{key}.png"
        try:
            if not disk_path.exists():
                return None
            img = decode_image(disk_path)
        except (OSError, Image.DecompressionBombError):  # not readable
            return None
        self._memory_put(key, img)
        return img

    def set_image(self, url: str, image_bytes: bytes) -> np.ndarray | None:
        """Cache template image to disk and memory.

        Parameters
        ----------
        url : str
            The image URL used as the cache key.
        image_bytes : bytes
            Raw image file bytes to store.

        Returns
        -------
        numpy.ndarray or None
            The decoded read-only RGBA array (decoded once, from memory), or
            ``None``, caching nothing, if the bytes are not a readable image. Callers should use it
            rather than decoding *image_bytes* a second time.
        """
        # Decode from the bytes already in memory, not by re-reading the file.
        try:
            img = decode_image(image_bytes)
        except (OSError, Image.DecompressionBombError):
            return None
        key = self._image_key(url)
        self._write(self._images_dir / f"{key}.png", image_bytes)
        self._memory_put(key, img)
        return img

    def _memory_put(self, key: str, value: np.ndarray) -> None:
        """Add to in-memory LRU cache, evicting oldest if at capacity."""
        with self._lock:
            self._memory[key] = value
            self._memory.move_to_end(key)
            while len(self._memory) > self._max_memory:
                self._memory.popitem(last=False)

    def clear(self) -> None:
        """Clear all caches (memory and disk).

        Deletes only files this class wrote, then the cache directories if
        that leaves them empty, so pointing ``config["cache_dir"]`` at a
        directory with other content is safe.
        """
        with self._lock:
            self._memory.clear()
        for directory, patterns in (
            (self._images_dir, (f"{_KEY_GLOB}.png", f"{_TMP_PREFIX}*")),
            (self._cache_dir, ("catalog.json", f"catalog-{_KEY_GLOB}.json", f"{_TMP_PREFIX}*")),
        ):
            for pattern in patterns:
                for path in directory.glob(pattern):
                    path.unlink(missing_ok=True)
            with contextlib.suppress(OSError):  # missing, or holds other files
                directory.rmdir()


_default_cache: TemplateCache | None = None
_default_cache_lock = threading.Lock()


def default_cache() -> TemplateCache:
    """Return the process-wide cache shared by ``meme()``, ``Meme``, and registries.

    Sharing one instance means the in-memory LRU actually serves repeat
    renders (e.g. a loop of ``Meme("buzz", ...)`` calls) instead of each
    object re-reading and re-decoding images from disk.
    """
    global _default_cache
    if _default_cache is None:
        with _default_cache_lock:
            if _default_cache is None:
                _default_cache = TemplateCache()
    return _default_cache
