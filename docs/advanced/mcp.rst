Memes with an AI Assistant (MCP)
================================

Neo learned kung fu from a cable, and your AI assistant can learn memes from a server.
memeplotlib comes with one that lets an AI assistant, such as Claude, look up templates
and make memes for you. You describe the meme, and the picture appears in the
conversation:

    **You:** Make a "This is fine" meme about my chart, which has a legend with 40 entries.

.. image:: /_static/examples/mcp_fine.png
   :alt: A dog drinks coffee at a table in a burning room. The caption says "the legend has 40 entries"
   :width: 400px

The server uses the `Model Context Protocol <https://modelcontextprotocol.io>`_ (MCP), which
many assistants understand. It runs on your computer, and the assistant starts it when it
needs it.

Install the server
------------------

The server needs the ``mcp`` extra:

.. code-block:: bash

   python -m pip install "memeplotlib[mcp]"

This adds the command ``memeplotlib-mcp``. Assistants often can't find it by its name alone,
because it is inside a Python environment. Print its full path, and use that path wherever
this page says ``memeplotlib-mcp``:

.. code-block:: bash

   which memeplotlib-mcp     # macOS and Linux
   where memeplotlib-mcp     # Windows

If you have `uv <https://docs.astral.sh/uv/>`_, you can skip the installation. This command
downloads the server and starts it:

.. code-block:: bash

   uvx --from "memeplotlib[mcp]" memeplotlib-mcp

Connect your assistant
----------------------

Claude Code
~~~~~~~~~~~

.. code-block:: bash

   claude mcp add memeplotlib -- memeplotlib-mcp

Or with uv:

.. code-block:: bash

   claude mcp add memeplotlib -- uvx --from "memeplotlib[mcp]" memeplotlib-mcp

This connects the server in the current project only. Add ``--scope user`` before
``memeplotlib`` to have it in all of your projects. ``claude mcp list`` shows whether it is
connected.

Claude Desktop
~~~~~~~~~~~~~~

1. Open *Settings*, then *Developer*, and click *Edit Config*. This shows the file
   ``claude_desktop_config.json``.
2. Add the server to it:

   .. code-block:: json

      {
        "mcpServers": {
          "memeplotlib": {
            "command": "/full/path/to/memeplotlib-mcp"
          }
        }
      }

   On Windows, write every backslash twice, as in
   ``"C:\\Users\\me\\venv\\Scripts\\memeplotlib-mcp.exe"``. If the file already lists other
   servers, add ``memeplotlib`` next to them.
3. Save the file, quit Claude Desktop completely and start it again.

The `MCP documentation <https://modelcontextprotocol.io/docs/develop/connect-local-servers>`_
shows these steps with pictures.

Other assistants
~~~~~~~~~~~~~~~~

Any assistant that can start a server on your computer works. MCP calls this a *local* or
*stdio* server. Many assistants read the same ``mcpServers`` entry as above, from a file of
their own, so look up the place of that file in their documentation, for example `for VS Code
<https://code.visualstudio.com/docs/copilot/reference/mcp-configuration>`__. The command is
``memeplotlib-mcp``, without arguments.

Assistants that run only on a website can't start a server on your computer.

Ask for a meme
--------------

You don't need to know the names of templates or options. The assistant looks them up:

* "Which templates have a dog in them?"
* "Make a Drake meme: no to a pie chart with 12 slices, yes to a bar chart."
* "The same meme with yellow letters."
* "Put a caption in a white bar above ``/Users/me/Pictures/team.jpg``."
* "Save it as ``/Users/me/Pictures/charts.gif``, animated."

Give the full path of a file, as in the last two. The server may run in a different folder
than you expect. If you don't name a file, the meme goes into your computer's folder for
temporary files, and the assistant can tell you where.

What the assistant can do
-------------------------

The server has three tools:

``meme``
    Makes a meme and returns the picture, the path of the saved file (``path``) and a
    description for people who use a screen reader (``alt_text``). It takes a ``template``,
    the captions as ``top`` and ``bottom`` or as a list of ``lines``, and an ``out_path`` for
    the file. The options are ``font``, ``color``, ``outline_color``, ``outline_width``,
    ``fontsize``, ``style``, ``layout``, ``template_style``, ``background``, ``extension``,
    ``width``, ``height``, ``dpi``, ``backend`` and ``alt_text``, with the same meaning as in
    :func:`~memeplotlib.meme`. For a file that isn't a web picture, such as a PDF, the picture
    in the conversation is a PNG preview.
``search_templates``
    Finds templates by ID, name or keyword.
``list_templates``
    Returns the ID and name of every template.

There is no tool for captions on charts, overlays or several memes in one picture. An
assistant that can run Python can use the library itself for these: point it to
:doc:`/choosing`.

Privacy and safety
------------------

* **Captions on templates go to memegen**, a public website. For private text, ask the
  assistant to use the ``pillow`` backend, which draws the words on your computer. The
  company behind your assistant still receives the conversation, and the picture is part
  of it.
* **The server has the same access to files as you.** It can open pictures and save
  new files. Look at the path before you allow the ``meme`` tool to run, above all when the
  assistant is working with web pages or messages written by other people.
* **Existing files are safe by default.** The tool refuses to replace a file unless
  the assistant sends ``overwrite=true``. It can do that without asking you, so your approval of
  the tool is what protects your files.

Use an API key
--------------

Memes work without a key. If you have one for memegen, put it in the environment variable
``MEMEPLOTLIB_API_KEY`` in the settings of the assistant, because many assistants don't pass on
the variables of your terminal:

.. code-block:: json

   {
     "mcpServers": {
       "memeplotlib": {
         "command": "/full/path/to/memeplotlib-mcp",
         "env": {"MEMEPLOTLIB_API_KEY": "your-key"}
       }
     }
   }

Don't share or commit a file that contains your key. See :doc:`api_key`.

If something went wrong
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - What you see
     - What to do
   * - ``command not found``, ``spawn memeplotlib-mcp ENOENT`` or "failed to connect"
     - The assistant can't find the command. Use its full path.
   * - ``memeplotlib-mcp requires the [mcp] extra``
     - Install ``"memeplotlib[mcp]"``, with the quotation marks, in the same environment.
   * - Nothing happens after ``memeplotlib-mcp`` in a terminal
     - That is correct. It prints its version and waits for an assistant. Press Ctrl+C to stop
       it.
   * - ``already exists. Choose another out_path``
     - There is a file with this name. Ask for another name, or say that the assistant may
       replace it.
   * - ``Template ... not found``
     - The assistant guessed the ID. Ask it to search for the template first.
   * - The file can't be saved
     - Give the full path of a folder that exists.

To try the tools without an assistant, use the
`MCP Inspector <https://modelcontextprotocol.io/docs/tools/inspector>`_, which needs Node.js:

.. code-block:: bash

   npx @modelcontextprotocol/inspector memeplotlib-mcp
