Captions on Charts in Depth
===========================

A chart or a meme? Why not both? :func:`~memeplotlib.memify` writes on figures that you
made with matplotlib. If you are new to it, start with :ref:`memifying-existing-figures`
in the user guide.

The examples on this page need these lines first:

.. code-block:: python

   import matplotlib.pyplot as plt

   import memeplotlib as memes

A figure or one of its charts
-----------------------------

The first argument decides what gets the caption:

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - ``memify(fig, ...)``
     - ``memify(ax, ...)``
   * - Captions go on
     - the whole figure
     - one chart
   * - ``make_room``, ``layout="top"``
     - work
     - are an error, because they change the whole figure
   * - Returns
     - ``fig``
     - ``ax``

``memify`` changes the figure that you pass. It doesn't make a copy, and a second call
adds more captions.

Libraries that draw with matplotlib, such as pandas and seaborn, often return only the
axes. ``ax.figure`` is the figure around it: ``memes.memify(ax.figure, "stonks",
make_room=True)``.

Three ways to place the captions
--------------------------------

.. code-block:: python

   fig, ax = plt.subplots()
   ax.plot([1, 2, 3], [1, 4, 9])
   ax.set_title("Returns")
   fig.tight_layout()

   memes.memify(fig, "stonks", make_room=True)

- Without an option, the captions lie on top of the figure. Two captions go to the top and
  the bottom. ``position="top"``, ``"bottom"`` or ``"center"`` takes a single caption.
- ``make_room=True`` makes the figure taller at the top, the bottom, or both, so that
  captions cover nothing.
- ``layout="top"`` adds a white bar above the figure, as tall as the text needs. It takes
  any number of captions, and each starts a new line.

The last two make the figure taller but keep every chart at its size. Arrange the charts
before the call, because ``fig.tight_layout()`` afterward would spread them over the new
space.

Where the look comes from
-------------------------

Captions on a figure start with the font, color, outline and style in ``memes.config``, and
options in the call replace them. Text in a bar is different: it is black, without an
outline, and keeps its capitals, whatever ``config`` says. Only options in the call
change it.

Further options go to :meth:`matplotlib.axes.Axes.text`, for example ``alpha`` or
``rotation``:

.. code-block:: python

   fig, ax = plt.subplots()
   ax.plot([1, 2, 3], [1, 4, 9])
   memes.memify(fig, "draft", position="center", rotation=30, alpha=0.5)

``fontsize`` is in points here, as everywhere in matplotlib, and not in pixels as on
pictures.

Dollar signs are ordinary characters in a caption. To write a formula between dollar signs,
as matplotlib does, pass ``parse_math=True``.

Saving
------

``savefig=`` and ``dpi=`` save the figure in the same call. The size of the figure in
inches times ``dpi`` is the size of the file in pixels. Add ``alt_text=`` to describe
the chart, because memeplotlib knows only the captions:

.. code-block:: python

   fig, ax = plt.subplots(figsize=(6, 4))
   ax.bar(["Mon", "Tue", "Wed"], [1, 2, 5])
   memes.memify(
       fig,
       "send help",
       make_room=True,
       savefig="errors.png",
       dpi=200,
       alt_text="Bar chart of errors, rising from 1 to 5. The caption says 'send help'.",
   )

If the figure already has a description, a generated one is added to it, and your own
replaces it. See :doc:`alt_text`.
