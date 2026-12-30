User Guide
==========

This guide covers memeplotlib's main features. Expert topics have their own
:doc:`advanced guides <advanced/index>`. If you get an error message, see
:doc:`common_errors`.

.. contents:: On this page
   :local:
   :depth: 2

Functional API
--------------

The :func:`~memeplotlib.meme` function is the quickest way to create a meme.
It returns a ``(Figure, Axes)`` tuple so you can continue to modify the plot:

.. code-block:: python

   import memeplotlib as memes

   fig, ax = memes.meme("db", "new framework", "me", "my project")
   fig.savefig("distracted.png", dpi=200)

.. image:: _static/examples/ug_functional_distracted.png
   :alt: Distracted Boyfriend meme: the boyfriend, "me", looks back at a woman in red, "new framework", while his girlfriend, "my project", glares at him
   :width: 400px

All text styling parameters are available as keyword arguments:

.. code-block:: python

   memes.meme("drake", "writing tests", "shipping to prod",
              font="impact", color="yellow", outline_color="blue",
              outline_width=3.0, style="none")

.. image:: _static/examples/ug_functional_drake_styled.png
   :alt: Drake meme in yellow, blue-outlined, mixed-case text: "writing tests" / "shipping to prod"
   :width: 400px

Object-Oriented API
--------------------

The :class:`~memeplotlib.Meme` class builds a meme one step at a time. See
:doc:`advanced/meme_class`.

Memifying Existing Figures
---------------------------

The :func:`~memeplotlib.memify` function overlays meme-style text on any
existing matplotlib figure:

.. code-block:: python

   import matplotlib.pyplot as plt
   import memeplotlib as memes

   fig, ax = plt.subplots()
   ax.plot([1, 2, 3], [1, 4, 9])
   ax.set_title("Quadratic growth")
   fig.subplots_adjust(top=0.75)  # leave room for the caption
   memes.memify(fig, "stonks")

.. image:: _static/examples/ug_memify_basic.png
   :alt: Line chart titled "Quadratic growth" with the meme caption "STONKS" above the title
   :width: 400px

The ``position`` parameter controls text layout:

- ``"top-bottom"`` (default) -- text at the top and bottom.
- ``"top"`` -- text at the top only.
- ``"bottom"`` -- text at the bottom only.
- ``"center"`` -- text centered vertically.

.. code-block:: python

   fig, ax = plt.subplots()
   ax.bar(["A", "B", "C"], [3, 7, 5])
   memes.memify(fig, "not stonks", position="bottom")

.. image:: _static/examples/ug_memify_bottom.png
   :alt: Bar chart with "NOT STONKS" at the bottom
   :width: 400px

Accessibility: Alt Text
------------------------

A meme is text inside a picture, so screen-reader users need a text
alternative. Every render records one, generated from the template name
and the captions *as you typed them* (many screen readers spell out
ALL-CAPS words letter by letter, so the upper-cased image text is not
reused):

.. code-block:: python

   fig, ax = memes.meme("buzz", "memes", "memes everywhere")
   memes.get_alt_text(fig)
   # 'Meme using the "Buzz Lightyear" template. Top text: "memes".
   #  Bottom text: "memes everywhere".'

Pass ``alt_text=`` to :func:`~memeplotlib.meme`,
:func:`~memeplotlib.memify`, or :class:`~memeplotlib.Meme` (or call
:meth:`Meme.with_alt_text <memeplotlib.Meme.with_alt_text>`) to write your
own. When memeplotlib saves the file (``savefig=`` or ``Meme.save``), the
description is embedded as PNG/SVG ``Description`` or PDF ``Subject``
metadata. The CLI accepts ``--alt-text`` and prints the description after
saving, and the MCP ``meme`` tool returns it as ``alt_text``.

Global Configuration
---------------------

The :data:`~memeplotlib.config` mapping holds the default font, colors and
other settings, and :func:`~memeplotlib.rc_context` changes them for a few
lines of code. See :doc:`advanced/configuration` for every setting.

Rendering Backends
-------------------

memeplotlib can draw captions in three ways and normally chooses for you.
See :doc:`advanced/backends`.

Template Discovery
-------------------

The :class:`~memeplotlib.TemplateRegistry` class searches the available
templates, and :class:`~memeplotlib.Template` describes one. See
:doc:`advanced/templates`.

Caching
--------

memeplotlib keeps downloaded images and the list of templates on your
computer. See :doc:`advanced/caching`.

memegen API Key
----------------

memegen adds a small "Memegen.link" watermark to images. An API key can
remove it. See :doc:`advanced/api_key`.

Rendering onto Existing Axes
-----------------------------

Both the functional and OO APIs support rendering onto an existing matplotlib
axes, which is useful for creating subplot layouts:

.. code-block:: python

   import matplotlib.pyplot as plt
   import memeplotlib as memes

   fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

   memes.meme("buzz", "memes", "memes everywhere", ax=ax1)
   memes.meme("doge", "such code", "very bug", ax=ax2)

   plt.tight_layout()
   plt.show()

memeplotlib leaves the figure's margins and layout alone when you pass
``ax=``, so other plots in the figure are unaffected.

.. image:: _static/examples/ug_subplots.png
   :alt: Two memes side by side: Buzz Lightyear "memes" / "memes everywhere" and Doge "such code" / "very bug"
   :width: 600px
