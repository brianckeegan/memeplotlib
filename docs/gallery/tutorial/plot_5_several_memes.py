"""
Put several memes in one picture
================================

Yo dawg, I heard you like memes, so here is a picture with memes in it. In this part you
will tell a short story with four memes, arrange them in rows, and save them all as one
picture.

.. image:: /tutorial/images/thumb/sphx_glr_plot_5_several_memes_thumb.png
   :alt: Four memes about making a chart in two rows: a proud toddler, a drawing of someone shouting, an older man who smiles although he looks unhappy, and Leonardo DiCaprio strutting, with yellow captions.
"""

# %%
# What you need
# -------------
#
# You need Python 3.11 or later, an internet connection, and memeplotlib. The
# notebook version of this part installs memeplotlib in its first cell. To
# install it in a terminal instead, run:
#
# .. code-block:: bash
#
#    pip install memeplotlib

# %%
# Put two memes side by side
# --------------------------
#
# The ``grid()`` function draws several memes in one picture. It needs a list of
# memes. Write each meme in its own parentheses: first the ID of the template, then
# the captions. Then put square brackets around all of them.

import memeplotlib as memes

story = [
    ("success", "drew a chart", "in one line of code"),
    ("xy", "label", "all the axes"),
]

fig, axes = memes.grid(story)

# %%
# The list has the name ``story``, and each item in it is one meme. The values in
# parentheses are called a *tuple*. A tuple is like a list that you don't change. Put
# a comma after each closing parenthesis.
#
# The names ``fig`` and ``axes`` hold the finished picture and the places in it.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig, axes = memes.grid(story, show=True)

# %%
# Add another row
# ---------------
#
# To add a meme, add an item to the list. ``grid()`` puts two memes in each row and
# starts a new row when it needs one.

story = [
    ("success", "drew a chart", "in one line of code"),
    ("xy", "label", "all the axes"),
    ("harold", "", "the labels cover the chart"),
    ("leo", "the figure is done", "and it is readable"),
]

fig, axes = memes.grid(story)

# %%
# The memes go in the order you would read them: from left to right, and then down.
#
# The meme with the dog in the burning room has ``""`` as its first caption. That
# is a text with nothing in it, so the place at the top stays empty.

# %%
# Choose how many go in a row
# ---------------------------
#
# Add ``columns=`` and a number. With ``columns=4``, the same four memes share one
# row.

fig, axes = memes.grid(story, columns=4)

# %%
# A wide row suits the top of a web page. Two in a row are easier to read on a
# phone.

# %%
# Change the look of one meme
# ---------------------------
#
# The parentheses can hold only a template and its captions. To give one meme its
# own color, use ``memes.Meme``, with a capital *M*. It makes a meme that you can
# put in the list.

story = [
    ("harold", "", "the labels cover the chart"),
    memes.Meme("leo", "the figure is done", "and it is readable", color="yellow"),
]

fig, axes = memes.grid(story)

# %%
# Only the captions of the second meme are yellow. ``memes.Meme`` takes the same
# options as ``meme()``, such as ``font=`` and ``style=``.

# %%
# Describe your picture
# ---------------------
#
# People who can't see your picture need a description in words, called *alt text*.
# memeplotlib joins the descriptions of the memes:

print(memes.get_alt_text(fig))

# %%
# This gives the templates and the captions, but not what the pictures show. When
# you post your picture, write a better description in the box for alt text. For
# four memes, one sentence each is enough.

# %%
# The complete code
# -----------------
#
# This block makes the whole story, with yellow captions on the last meme, and
# saves it as one picture.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

story = [
    ("success", "drew a chart", "in one line of code"),
    ("xy", "label", "all the axes"),
    ("harold", "", "the labels cover the chart"),
    memes.Meme("leo", "the figure is done", "and it is readable", color="yellow"),
]

fig, axes = memes.grid(story, savefig="my_chart_story.png")

# %%
# You can use your own photo as well. Write its file name where the ID goes, as in
# ``("my_photo.jpg", "I have no idea", "what axis=1 does")``.

# %%
# If something went wrong
# -----------------------
#
# * ``module 'memeplotlib' has no attribute 'grid'``: your memeplotlib is too old
#   for this tutorial. Run ``pip install --upgrade memeplotlib``. In a notebook, write
#   ``%`` in front of that line and restart the notebook afterward.
# * ``Each meme must be a Meme or a tuple``: the parentheses around one of the memes
#   are missing.
# * ``'tuple' object is not callable``: a comma is missing between two memes.
#
# The page `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_
# explains the last two under "Several memes in one picture".
#
# Next
# ----
#
# The next part gives every caption its own look and place:
# `Put each caption where you want it <https://brianckeegan.github.io/memeplotlib/tutorial/plot_6_place_captions.html>`_
