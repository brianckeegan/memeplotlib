Getting Started
===============

This tutorial walks you through installing memeplotlib and creating your
first memes.

Installation
------------

Install memeplotlib from PyPI:

.. code-block:: bash

   pip install memeplotlib

To build the documentation locally, also install Sphinx and its dependencies:

.. code-block:: bash

   pip install memeplotlib[docs]

Your First Meme
----------------

The simplest way to create a meme is with the :func:`~memeplotlib.meme`
function:

.. code-block:: python

   import memeplotlib as memes

   memes.meme("buzz", "memes", "memes everywhere", show=True)

.. image:: _static/examples/tutorial_first_meme.png
   :alt: Buzz Lightyear "memes / memes everywhere"
   :width: 400px

This fetches the "Buzz Lightyear" template from the `memegen API
<https://api.memegen.link>`_, renders "MEMES" at the top and
"MEMES EVERYWHERE" at the bottom, and ``show=True`` displays the result with
``matplotlib.pyplot.show()``.

By default (``show=False``), a script creates the meme without opening a
window; most notebooks display it either way. The examples below leave
``show`` out, so in a script, add ``show=True`` or save the meme to a file.

The first positional argument is the template identifier, and subsequent
positional arguments are text lines placed at the template's text positions
(typically top and bottom).

Saving to a File
-----------------

Pass ``savefig`` to write the meme to disk:

.. code-block:: python

   memes.meme("doge", "such code", "very bug", savefig="meme.png")

.. image:: _static/examples/tutorial_save_to_file.png
   :alt: Doge "such code / very bug"
   :width: 400px

The output file format is determined by the file extension (PNG, JPEG, PDF,
SVG, etc.), following matplotlib's conventions.

Customizing Text
-----------------

Control font, color, and style:

.. code-block:: python

   memes.meme("drake", "writing tests", "shipping to prod",
              font="impact", color="yellow", style="upper")

.. image:: _static/examples/tutorial_custom_text.png
   :alt: Drake "writing tests / shipping to prod" with yellow text
   :width: 400px

Available ``style`` values:

- ``"upper"`` (default) -- converts text to UPPERCASE.
- ``"lower"`` -- converts text to lowercase.
- ``"none"`` -- preserves original casing.

Available ``font`` shortcuts: ``"impact"``, ``"arial"``, ``"comic"``,
``"times"``, ``"courier"``. You can also pass any font family name installed
on your system.

Font Size
~~~~~~~~~~

When you leave out ``fontsize``, the caption size is chosen for you. Use
``fontsize`` to set it yourself, in pixels of the template image (the "buzz"
image is 600 pixels tall). A caption that does not fit its space is drawn
smaller than the size you ask for:

.. code-block:: python

   memes.meme("buzz", "big text", fontsize=120)

With ``backend="matplotlib"``, ``fontsize`` is in points instead.

Controlling Outline
~~~~~~~~~~~~~~~~~~~~

The classic meme look uses white text with a black outline. You can customize
both:

.. code-block:: python

   memes.meme("buzz", "white on black", "the classic",
              color="white", outline_color="black", outline_width=3.0)

.. image:: _static/examples/tutorial_outline.png
   :alt: Buzz Lightyear meme, white text with a black outline: "white on black" / "the classic"
   :width: 400px

Using Local Images
-------------------

You can pass a file path instead of a memegen template ID:

.. code-block:: python

   memes.meme("/path/to/image.jpg", "top text", "bottom text")

HTTP/HTTPS URLs also work:

.. code-block:: python

   memes.meme("https://example.com/image.png", "hello", "world")

Getting the Figure Back
------------------------

:func:`~memeplotlib.meme` returns a ``(Figure, Axes)`` tuple, so you can
continue to modify the plot before saving or showing:

.. code-block:: python

   fig, ax = memes.meme("buzz", "memes", "memes everywhere")
   fig.savefig("custom_meme.png", dpi=300)

.. image:: _static/examples/tutorial_figure_back.png
   :alt: Buzz Lightyear meme: "memes" / "memes everywhere"
   :width: 400px

Next Steps
----------

- See the :doc:`user_guide` for the memify workflow, alt text, and subplots.
- See :doc:`common_errors` when you get an error message.
- See the :doc:`advanced/index` for the ``Meme`` class, global configuration,
  and template discovery.
- See the :doc:`api` for the complete API reference.
- Browse the :doc:`auto_examples/index` for runnable examples with output.
