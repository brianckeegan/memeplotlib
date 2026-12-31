Questions and Answers
=====================

Not sure if these are asked often, or were only asked once. Here are the answers anyway.

For an error message, see :doc:`common_errors`. To look up how to do something, see
the :doc:`user_guide`.

.. contents:: On this page
   :local:
   :depth: 1
   :backlinks: none

Can other people see my captions?
---------------------------------

The memegen website draws most memes that use a template. memeplotlib sends it your
captions, so do not put anything private in them.

To keep your captions on your computer, add ``backend="pillow"``. memeplotlib then
downloads the empty template and writes the words itself:

.. code-block:: python

   import memeplotlib as memes

   fig, ax = memes.meme("kermit", "I read your captions", "but that's none of my business",
                        backend="pillow")

Your own photos and charts never leave your computer.

Do I need the internet?
-----------------------

You need it for templates. You do not need it to caption your own photos and charts.
memeplotlib keeps a copy of each meme it makes, so repeating one can also work
without the internet. ``memes.clear_cache()`` deletes the copies.
:doc:`advanced/caching` gives the details.

Is it free?
-----------

Yes. memeplotlib is free, and so is the memegen website that it uses. You do not need
an account.

May I use a meme in class, in a paper or on a website?
------------------------------------------------------

The license of memeplotlib covers the code, not the pictures. Many templates are
photos or scenes from films, which belong to someone else. The rules for using them
depend on your country and on what the meme is for. If you are not sure, ask your
instructor, librarian or publisher, or use a photo that you took yourself.

How do I put a meme in a report or on a slide?
----------------------------------------------

Save it as a file, and then insert the file like any other picture:

.. code-block:: python

   import memeplotlib as memes

   fig, ax = memes.meme("remembers", "remember overhead projectors", "this meme does",
                        savefig="my_meme.png")

For LaTeX, use ``savefig="my_meme.pdf"``. In a notebook or a Quarto document, a
meme that you make in a code cell appears under it.

Can I use it in R, or without writing code?
-------------------------------------------

memeplotlib is a Python library, but you can also type commands in a terminal. See
:doc:`cli`.

How do I cite memeplotlib?
--------------------------

Open `memeplotlib on GitHub <https://github.com/brianckeegan/memeplotlib>`_ and choose
*Cite this repository*. It gives you the reference in APA style and for BibTeX.

Where can I ask a question or report a problem?
-----------------------------------------------

Open an `issue on GitHub <https://github.com/brianckeegan/memeplotlib/issues>`_.
Include your code, the last line of the error message, and your version of
memeplotlib.
