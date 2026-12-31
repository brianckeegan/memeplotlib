Command Line and MCP
====================

memeplotlib ships two entry points besides the Python API: a command-line
tool for scripts and shells, and a `Model Context Protocol
<https://modelcontextprotocol.io>`_ (MCP) server for AI assistants.

Command line
------------

The ``memeplotlib`` command (also ``python -m memeplotlib``) has these
subcommands:

.. code-block:: bash

   memeplotlib list                   # every memegen template ID and name
   memeplotlib search dog             # templates matching a keyword
   memeplotlib info buzz              # caption slots, styles, keywords
   memeplotlib gallery dog            # templates as pictures, in gallery.png
   memeplotlib preview db             # where each caption goes, in preview.png
   memeplotlib meme buzz "hello" "world" -o hello.png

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

Install the optional extra and start the server over stdio:

.. code-block:: bash

   pip install "memeplotlib[mcp]"
   memeplotlib-mcp

Register it with any MCP client that supports the stdio transport. For
example, Claude Code:

.. code-block:: bash

   claude mcp add memeplotlib -- memeplotlib-mcp

The server exposes three tools:

``meme``
    Render a meme and return it as MCP image content, so clients show it
    inline. A text block and the structured result carry ``path`` (the
    saved file) and ``alt_text``. If ``out_path`` names a format that isn't
    a web image, such as PDF, the image returned is a PNG preview. An
    existing file at ``out_path`` is only replaced with ``overwrite``. Takes the
    template, ``top`` / ``bottom`` (or ``lines``) captions, and the same styling
    options as :func:`~memeplotlib.meme`. ``lines`` holds the captions of a template
    with three or more slots, or any number of captions for an image.
``search_templates``
    Search the memegen catalog by ID, name, or keyword.
``list_templates``
    Return every template's ID and name.
