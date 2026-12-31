What's New
==========

New features: not over 9000 yet, but getting there. This page shows the main ones. The
`changelog <https://github.com/brianckeegan/memeplotlib/blob/main/CHANGELOG.md>`_ lists
every change, bug fixes included. If something here does not work for you, :doc:`update
memeplotlib <install>` first.

Every example needs this line first:

.. code-block:: python

   import memeplotlib as memes

Version 1.1.2
-------------

**More memes.** The examples in this documentation use about 40 well-known memes, with
jokes about Python, matplotlib and data. The functions work the same as in 1.1.1.

Version 1.1.1
-------------

**Clear errors for pictures on templates.** A mistake in ``overlays``, such as writing
``url`` in place of ``style``, was ignored, and the picture was missing. It is now an
error that says what to write. See :doc:`tutorial/plot_8_picture_in_template`.

**More help.** The :doc:`flow chart <choosing>` leads you to the right function. The
:doc:`tutorial <tutorial/index>` has four new parts, and there is a guide for
:doc:`making memes with an AI assistant <advanced/mcp>`.

Version 1.1.0
-------------

A new :doc:`tutorial <tutorial/index>` teaches memeplotlib step by step.

**See the templates.** ``gallery`` shows the templates that match a word. ``preview``
shows one template and numbers the places for captions:

.. code-block:: python

   fig, axes = memes.gallery("dog")
   fig, axes = memes.preview("gru")

**Put several memes in one picture:**

.. code-block:: python

   fig, axes = memes.grid([
       ["spiderman", "plt.plot()", "ax.plot()"],
       ["inigo", "you keep using that axis", "I do not think it means what you think it means"],
   ])

**Keep a chart readable.** ``make_room=True`` makes the figure taller, so that the
caption covers nothing:

.. code-block:: python

   import matplotlib.pyplot as plt

   fig, ax = plt.subplots()
   ax.bar(["Mon", "Tue", "Wed"], [1, 2, 4])
   ax.set_title("Errors")
   fig = memes.memify(fig, "send help", make_room=True)

**Write above the picture.** ``layout="top"`` puts the words in a white bar. It works
with templates, your own photos and charts:

.. code-block:: python

   fig, ax = memes.meme("gandalf", "When you open your code from last semester",
                        layout="top")

**Use emoji and any alphabet,** as long as a font on your computer has the letters:

.. code-block:: python

   fig, ax = memes.meme("success", "первый график", "🎉")

**Start again with fresh downloads.** ``clear_cache`` deletes the pictures and the
list of templates that memeplotlib keeps on your computer:

.. code-block:: python

   memes.clear_cache()

**See templates from a terminal.** ``memeplotlib gallery dog`` and ``memeplotlib
preview gru`` save the pictures as files.

**Use more kinds of pictures.** Besides a file name, ``meme`` accepts a Pillow image,
a NumPy array or another figure. Your own picture can hold any number of captions.

Version 1.0.0
-------------

- memeplotlib needs Python 3.11 or later.
- A figure that you draw a meme into with ``ax=`` keeps its margins.
- The MCP server does not replace existing files unless it is told to.
