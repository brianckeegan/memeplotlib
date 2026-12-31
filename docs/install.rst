Installing memeplotlib
======================

Python, y u no import memeplotlib? Because you have to install it first.

You need Python 3.11 or later. This shows which version you have:

.. code-block:: python

   import sys
   print(sys.version)

If the number at the start is lower than 3.11, install a newer Python from
`python.org <https://www.python.org/downloads/>`_ first.

In a notebook
-------------

Run this in a cell. It works in Jupyter and in Google Colab:

.. code-block:: none

   %pip install memeplotlib

An online notebook may need it again each time you start a new session.

For a script
------------

Type this in a terminal, not in the script itself:

.. code-block:: bash

   python -m pip install memeplotlib

Use the same word here that you use to run your scripts. If that is ``python3`` or
``py``, write it in place of ``python``.

With conda
----------

If you installed Python with Anaconda or Miniconda, you can use conda instead:

.. code-block:: bash

   conda install -c brianckeegan -c conda-forge memeplotlib

Check that it works
-------------------

.. code-block:: python

   import memeplotlib as memes

   print(memes.__version__)

This prints the version number, such as ``1.1.1``. If you get an error message
instead, see :doc:`common_errors`. If not, make
:doc:`your first meme <tutorial/plot_1_first_meme>`.

Update to the newest version
----------------------------

In a notebook, run this in a cell, and then restart the notebook:

.. code-block:: none

   %pip install --upgrade memeplotlib

For a script, type this in a terminal:

.. code-block:: bash

   python -m pip install --upgrade memeplotlib

:doc:`whats_new` lists what you get.

For AI assistants
-----------------

Assistants such as Claude can make memes with memeplotlib through its MCP server. It
needs an extra package:

.. code-block:: bash

   python -m pip install "memeplotlib[mcp]"

:doc:`advanced/mcp` explains how to connect it.
