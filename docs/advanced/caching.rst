Caching and Offline Use
=======================

memeplotlib caches downloaded images (blank templates and memes drawn by
the memegen service) and the template catalog to disk so that subsequent
runs do not download them again. The cache uses a two-level strategy:

1. **In-memory LRU** -- up to 50 images kept in RAM for the current session.
2. **On-disk file cache** -- images stored as files in an ``images``
   folder, catalog as JSON with a 24-hour TTL.

Without a network connection, you can make memes from your own image files
at any time. For memegen templates it depends on what is in the cache:

- The catalog must have been downloaded within the last 24 hours. Once it
  expires, every memegen template ID needs the network again.
- Repeating a meme you already made works.
- New captions work with ``backend="pillow"`` or ``backend="matplotlib"``
  if the blank template image is cached, which happens the first time one
  of those backends draws that template. The memegen backend needs the
  network for every new caption.

The cache directory is ``config["cache_dir"]`` when set, otherwise the
platform default from :mod:`platformdirs` (typically
``~/.cache/memeplotlib`` on Linux, ``~/Library/Caches/memeplotlib`` on macOS).
Changing ``config["cache_dir"]`` takes effect immediately:

.. code-block:: python

   memes.config["cache_dir"] = "/tmp/meme-cache"

If memeplotlib can't write to that directory, it warns once and keeps images in
memory only.

To clear the cache, in memory and on disk:

.. code-block:: python

   from memeplotlib._cache import default_cache
   default_cache().clear()

.. warning::

   ``memeplotlib._cache`` is a private module, as the leading underscore
   shows. It may change or disappear in any release. There is no public
   function for clearing the cache yet; code that must keep working should
   set ``config["cache_dir"]`` to a folder of its own and delete that
   folder.

Only files memeplotlib wrote are deleted. A catalog that is already loaded
stays in use until Python restarts. Cached images are shared between
templates, so ``Template.get_image()`` returns a read-only array; call
``.copy()`` on it before editing.

To disable caching entirely:

.. code-block:: python

   import memeplotlib as memes
   memes.config["cache_enabled"] = False
