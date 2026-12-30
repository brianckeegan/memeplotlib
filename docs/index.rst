memeplotlib
===========

**Memes with Python's matplotlib.**

Create image macro memes using matplotlib for rendering and the
`memegen <https://github.com/jacebrowning/memegen>`_ API for template discovery.

.. code-block:: python

   import memeplotlib as memes

   fig, ax = memes.meme("buzz", "memes", "memes everywhere")

.. image:: _static/examples/tutorial_first_meme.png
   :alt: Buzz Lightyear "memes / memes everywhere"
   :width: 400px

Getting Started
---------------

Install from PyPI:

.. code-block:: bash

   pip install memeplotlib

Then head to the :doc:`tutorial` for a hands-on introduction.

Contents
--------

.. toctree::
   :maxdepth: 2
   :caption: Contents

   tutorial
   lessons/index
   user_guide
   cli
   url_construction
   conventions
   api
   auto_examples/index

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
