The ``Meme`` Class in Depth
===========================

The :class:`~memeplotlib.Meme` class provides a fluent, chainable interface:

.. code-block:: python

   from memeplotlib import Meme

   Meme("doge").top("such code").bottom("very bug").show()

.. image:: ../_static/examples/ug_oo_doge.png
   :alt: Doge meme: "such code" / "very bug"
   :width: 400px

You can also build a meme step-by-step:

.. code-block:: python

   m = Meme("buzz")
   m.top("memes")
   m.bottom("memes everywhere")
   fig, ax = m.render()
   m.save("output.png")

.. image:: ../_static/examples/ug_oo_buzz.png
   :alt: Buzz Lightyear meme: "memes" / "memes everywhere"
   :width: 400px

The :meth:`~memeplotlib.Meme.text` method sets text at an arbitrary index,
which is useful for templates with more than two text positions:

.. code-block:: python

   m = Meme("gb")
   m.text(0, "using print()")
   m.text(1, "using logging")
   m.text(2, "using a debugger")
   m.text(3, "reading the source")
   m.show()

.. image:: ../_static/examples/ug_oo_expanding_brain.png
   :alt: Galaxy Brain meme, four panels with an ever brighter brain: "using print()", "using logging", "using a debugger", "reading the source"
   :width: 400px

In a notebook, a ``Meme`` on the last line of a cell shows the picture, so you can
leave out ``show()``.

You can also pass initial text lines directly to the constructor:

.. code-block:: python

   m = Meme("buzz", "memes", "memes everywhere")
   m.show()

.. image:: ../_static/examples/ug_oo_buzz_constructor.png
   :alt: Buzz Lightyear meme: "memes" / "memes everywhere"
   :width: 400px

Rendering onto existing axes
----------------------------

:meth:`~memeplotlib.Meme.render` accepts ``ax=``, as :func:`~memeplotlib.meme`
does:

.. code-block:: python

   import matplotlib.pyplot as plt

   fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
   Meme("buzz", "memes", "memes everywhere").render(ax=ax1)

memeplotlib leaves the figure's margins and layout alone when you pass
``ax=``, so other plots in the figure are unaffected. The image is stretched to
fill the axes. Call ``ax1.set_aspect("equal")`` afterward to give it back its own
shape.

Several memes in one figure
---------------------------

:func:`~memeplotlib.grid` makes the figure for you and doesn't stretch the memes. It
takes tuples for plain memes, and ``Meme`` objects for memes with options of their
own:

.. code-block:: python

   import memeplotlib as memes

   fig, axes = memes.grid(
       [
           ("buzz", "homework", "homework everywhere"),
           Meme("doge", "such study", color="yellow").line(1, "very tired", fontsize=60),
           Meme("my_photo.jpg", "A caption in a bar above the photo", layout="top"),
       ],
       columns=3,
       savefig="memes.png",
   )

``axes`` holds one axes per meme, in the same order.

Styling a single line
---------------------

Options such as ``color`` in the constructor apply to every caption.
:meth:`~memeplotlib.Meme.line` sets one caption, like ``text()``, and can
also style that caption alone:

.. code-block:: python

   m = Meme("buzz")
   m.top("memes")
   m.line(1, "memes everywhere", color="yellow", fontsize=72)
   m.save("output.png")

It accepts ``font``, ``color``, ``outline_color``, ``outline_width``,
``fontsize``, ``style`` and ``position``.

.. _moving-a-caption:

Moving a caption
----------------

``position`` moves one caption. A :class:`~memeplotlib.TextPosition` gives the left
edge, top edge, width and height of its text box as fractions of the image,
measured from the top-left corner:

.. code-block:: python

   from memeplotlib import Meme, TextPosition

   left_middle = TextPosition(anchor_x=0.0, anchor_y=0.4,
                              scale_x=0.5, scale_y=0.2, align="left")
   Meme("buzz", "memes").line(1, "memes everywhere",
                              position=left_middle).show()

This works on templates and on your own pictures. To set all the boxes of a picture
at once, see :doc:`templates`.

Things to know
--------------

- Only the Pillow backend can style a single line, so any of these options
  selects it under ``backend="auto"``. If you force another backend, the
  caption is still drawn, but its styling is ignored with a
  ``UserWarning``. See :doc:`backends`.
- Without a styling option, ``line()`` does the same as ``text()``.
- Calling ``line()`` again for the same caption with styling options
  replaces all of its earlier ones. Changing only the words, with ``text()``
  or ``line()``, keeps them.
