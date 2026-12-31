Command Line
============

"I'm in," says every movie hacker who opens a terminal. Now it is your turn: the
``memeplotlib`` command makes memes and looks up templates from a terminal or a shell
script, without writing Python.

Commands
--------

It has these subcommands. ``python -m memeplotlib`` does the same:

.. code-block:: bash

   memeplotlib list                   # every memegen template ID and name
   memeplotlib search dog             # templates matching a keyword
   memeplotlib info drake             # caption slots, styles, keywords
   memeplotlib gallery dog            # templates as pictures, in gallery.png
   memeplotlib preview gru            # where each caption goes, in preview.png
   memeplotlib meme ackbar "rm -rf" "it's a trap" -o trap.png

``meme`` accepts the template (a memegen ID, an image path, or a URL)
followed by one argument per caption slot. Your own image takes any number of
captions. Put each caption in quotation marks, and write ``""`` to leave a slot
empty. Useful options:

``-o / --out PATH``
    Output file (default ``meme.png``; PNG if there is no suffix).
``--font``, ``--color``, ``--style {upper,lower,none}``, ``--fontsize``
    Caption styling.
``--outline-color``, ``--outline-width``
    The line around the letters.
``--backend {auto,memegen,pillow,matplotlib}``
    Force a rendering backend.
``--layout top``
    Put the text in a white bar above the picture.
``--ext``, ``--width``, ``--height``, ``--background``, ``--template-style``
    Options forwarded to the memegen service. ``--ext gif -o meme.gif`` saves an
    animation.
``--dpi``
    Resolution of the saved file.
``--alt-text``
    Description for screen-reader users. The command prints the description after it
    saves the file.

``gallery`` takes ``--limit`` (12 templates unless you say otherwise) and
``--columns``. Without a search term, it shows the first templates of the full
list. Both ``gallery`` and ``preview`` accept ``-o``.

Run ``memeplotlib meme --help`` for the full list. Listings print as plain
aligned text columns, which read cleanly in screen readers and pipe well
into ``grep``/``awk``.

MCP server
----------

The server lets an assistant such as Claude look up templates and make memes. See
:doc:`/advanced/mcp`.
