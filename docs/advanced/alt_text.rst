Alt Text and Saved Files
========================

What do we want? Alt text! When do we want it? In every file! Every render records a
text alternative for screen-reader users. This page covers where it is stored;
:ref:`accessibility-alt-text` in the user guide covers writing a good one.

By default the description is generated from the template name and the captions
*as you typed them*. Many screen readers spell out ALL-CAPS words letter by
letter, so the upper-cased image text is not reused:

.. code-block:: python

   fig, ax = memes.meme("scc", "the chart had a title", "all along")
   memes.get_alt_text(fig)
   # 'Meme using the "Sudden Clarity Clarence" template. Top text: "the chart had a title".
   #  Bottom text: "all along".'

To write your own, pass ``alt_text=`` to :func:`~memeplotlib.meme`,
:func:`~memeplotlib.memify` or :class:`~memeplotlib.Meme`, or call
:meth:`Meme.with_alt_text <memeplotlib.Meme.with_alt_text>`. An empty string
marks the image as decorative. :func:`~memeplotlib.memify` adds its generated
description to any alt text the figure already has.

:func:`~memeplotlib.grid` joins the descriptions of its memes. It has no
``alt_text`` option, so give each :class:`~memeplotlib.Meme` its own.
:func:`~memeplotlib.gallery` lists the templates it shows, and
:func:`~memeplotlib.preview` lists the numbers and the example's captions.

A generated description never says what the picture shows, because memeplotlib
doesn't know. For your own photos and charts, write one.

When memeplotlib writes the file (``savefig=`` or
:meth:`Meme.save <memeplotlib.Meme.save>`), it embeds the description:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Format
     - Metadata field
   * - PNG, SVG
     - ``Description``
   * - PDF
     - ``Subject``
   * - Others, such as JPEG and animated GIF or WebP
     - None

matplotlib's own ``fig.savefig()`` does not embed it. Pass it yourself:

.. code-block:: python

   fig.savefig("meme.png", metadata={"Description": memes.get_alt_text(fig)})

The command line accepts ``--alt-text`` and prints the description after saving,
and the MCP ``meme`` tool returns it as ``alt_text``. See :doc:`/cli` and :doc:`mcp`.
