Memes in Apps and Scripts
=========================

Automate all the things! This page is for programs that make memes without a person
watching: web apps, chat bots, scheduled reports and tests.

Keep the picture in memory
--------------------------

``savefig`` accepts an open file, so nothing has to be written to disk. Close the figure
afterward, or a program that keeps running fills up its memory:

.. code-block:: python

   import io

   import matplotlib.pyplot as plt

   import memeplotlib as memes

   def meme_png(template, *captions):
       """Return a meme as the contents of a PNG file."""
       file = io.BytesIO()
       fig, ax = memes.meme(template, *captions, savefig=file)
       plt.close(fig)
       return file.getvalue()

   data = meme_png("officespace", "if you could close your figures", "that would be great")

A web framework can send ``data`` with the type ``image/png``. With ``extension="gif"``, the
open file gets the animation, and the type is ``image/gif``.

On a server without a screen, matplotlib chooses a backend that needs none. To make sure of
it, set the environment variable ``MPLBACKEND=Agg``.

Several requests at once
------------------------

:mod:`matplotlib.pyplot`, which creates the figures, isn't made for several threads. Let one
meme finish before the next starts:

.. code-block:: python

   import threading

   lock = threading.Lock()

   def meme_png_safely(template, *captions):
       with lock:
           return meme_png(template, *captions)

Programs that use several processes don't need this.

Templates chosen by other people
--------------------------------

The first argument of :func:`~memeplotlib.meme` can also be a file name or a web address. If
strangers choose it, they could read pictures from your server or make it open any address.
Accept only IDs of templates. :meth:`TemplateRegistry.get <memeplotlib.TemplateRegistry.get>`
knows nothing else:

.. code-block:: python

   def meme_from_a_stranger(template_id, *captions):
       template = memes.TemplateRegistry().get(template_id)
       return meme_png_safely(template, *captions)

An unknown ID raises :class:`~memeplotlib.TemplateNotFoundError`. Don't pass on ``overlays``
or ``background`` either, and limit the length of captions.

Captions on templates are sent to memegen, a public website. Draw private text with
``backend="pillow"``, which downloads only the empty template. See :doc:`backends`.

When something fails
--------------------

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Error
     - Reason
   * - :class:`~memeplotlib.TemplateNotFoundError`
     - There is no template with this ID.
   * - ``requests.ConnectionError``, ``requests.Timeout``
     - memegen can't be reached. memeplotlib has already tried several times.
   * - ``requests.HTTPError``
     - memegen answered with an error.
   * - :class:`FileNotFoundError`
     - There is no picture with this name.
   * - :class:`TypeError`, :class:`ValueError`
     - An option or its value is wrong.

Smaller problems, such as a missing font or a caption without a place, are a
:class:`UserWarning`, and the meme is still made. To stop instead, for example in a test,
turn warnings into errors:

.. code-block:: python

   import warnings

   with warnings.catch_warnings():
       warnings.simplefilter("error", UserWarning)
       data = meme_png("officespace", "if you could close your figures", "that would be great")

Fewer downloads
---------------

A meme that was made before comes from the cache, without a request. For many different
captions on the same template, ``backend="pillow"`` downloads the template once and draws all
of them on your computer. :doc:`caching` describes how to choose the folder and what works
offline.

If you only need a link, for example for a chat message,
:func:`~memeplotlib.build_memegen_url` returns the web address of a meme without drawing it.
See :doc:`/url_construction`.
