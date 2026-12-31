Configuration Reference
=======================

One ``config`` to rule them all: the :data:`~memeplotlib.config` mapping (a
:class:`~memeplotlib.MemeplotlibConfig`) holds defaults that apply to every meme
creation call unless overridden by keyword arguments. It behaves like
:data:`matplotlib.rcParams` — a validated key-value store:

.. code-block:: python

   import memeplotlib as memes

   memes.config["font"] = "DejaVu Sans"  # comes with matplotlib
   memes.config["color"] = "yellow"
   memes.config["outline_color"] = "blue"
   memes.config["outline_width"] = 3.0
   memes.config["style"] = "none"

   memes.meme("oprah", "you get a default", "everybody gets a default")

.. image:: ../_static/examples/ug_config.png
   :alt: Oprah Winfrey spreads her arms. Yellow, mixed-case captions with a blue outline say "you get a default" and "everybody gets a default"
   :width: 400px

``memes.config.reset()`` restores every key to its default. For scoped
overrides that auto-restore on block exit, use
:func:`~memeplotlib.rc_context`:

.. code-block:: python

   memes.config.reset()
   with memes.rc_context({"color": "yellow", "font": "comic"}):
       memes.meme("gandalf", "I have no memory", "of these settings")
   # config is back to its prior values here

All configuration keys (setting an unknown key raises ``KeyError``; a
wrongly typed value raises ``ValueError``):

.. list-table::
   :header-rows: 1
   :widths: 20 15 65

   * - Key
     - Default
     - Description
   * - ``font``
     - ``"impact"``
     - Font name: a friendly name (``"comic"``), any font family
       matplotlib can find, or a font file name without its extension. A
       missing font falls back to the bundled Mona Sans Condensed Black
       with a warning. For Impact there is no warning, because Mona Sans is
       its stand-in. Anton, the stand-in before version 1.1, is bundled too:
       use ``"Anton"``.
       memegen templates keep the font they were designed with unless you
       set another value than the default.
   * - ``color``
     - ``"white"``
     - Text fill color: any matplotlib color written as a string.
       memegen templates keep their own colors, usually white, unless you
       set another value than the default.
   * - ``outline_color``
     - ``"black"``
     - Text outline/stroke color. A value other than the default selects
       the Pillow backend under ``"auto"``.
   * - ``outline_width``
     - ``2.0``
     - Outline stroke width. A value other than the default selects the
       Pillow backend under ``"auto"``.
   * - ``fontsize``
     - ``72.0``
     - Base font size in points for auto-sizing text drawn with matplotlib
       (:func:`~memeplotlib.memify` and the ``"matplotlib"`` backend). The
       other backends don't use it. Explicit ``fontsize`` keyword arguments
       override this.
   * - ``dpi``
     - ``150``
     - Dots per inch for figure rendering.
   * - ``style``
     - ``"upper"``
     - Text transform -- ``"upper"``, ``"lower"``, or ``"none"``.
   * - ``cache_enabled``
     - ``True``
     - Whether downloads are cached, in memory and on disk. See
       :doc:`caching`.
   * - ``cache_dir``
     - ``None``
     - Custom cache directory, as a string (platform default if ``None``).
   * - ``api_base``
     - ``"https://api.memegen.link"``
     - Base URL for the memegen API. A template keeps rendering on the
       server it was loaded from.
   * - ``api_timeout``
     - ``10``
     - Seconds to wait for memegen metadata requests, as a whole number.
   * - ``image_timeout``
     - ``15``
     - Seconds to wait for image downloads, as a whole number.
   * - ``max_retries``
     - ``2``
     - Retries for failed HTTP requests (connection failures and 429, 500,
       502, 503 or 504 responses).
   * - ``retry_backoff``
     - ``0.5``
     - Exponential backoff factor between retries, in seconds.
   * - ``backend``
     - ``"auto"``
     - Default rendering backend: ``"auto"``, ``"memegen"``,
       ``"pillow"``, or ``"matplotlib"``. See :doc:`backends`.
   * - ``extension``
     - ``"png"``
     - Image format requested from memegen: ``"png"``, ``"jpg"``,
       ``"jpeg"``, ``"gif"``, or ``"webp"``.
   * - ``width``
     - ``None``
     - Output width in pixels for memegen renders.
   * - ``height``
     - ``None``
     - Output height in pixels for memegen renders.
   * - ``layout``
     - ``None``
     - ``"top"`` puts the captions of memes in a white bar above the picture.
       :func:`~memeplotlib.memify` doesn't use this setting.
   * - ``background``
     - ``None``
     - Custom background image URL forwarded to memegen.
   * - ``api_key``
     - ``None``
     - memegen API key, which removes the watermark from memegen renders.
       Falls back to the ``MEMEPLOTLIB_API_KEY`` environment variable. See
       :doc:`api_key`.
