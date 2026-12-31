"""
Put each caption where you want it
==================================

If you could put each caption in the right place, that would be great. In this part you
will give every caption its own color, size and place, and label the things in a photo.

.. image:: /tutorial/images/thumb/sphx_glr_plot_6_place_captions_thumb.png
   :alt: A girl labeled 'tight_layout()' in yellow smiles at the camera while the house behind her, labeled 'my figure' in light blue, burns.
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
# Build a meme in steps
# ---------------------
#
# The ``meme()`` function gives all captions the same look. To treat them
# separately, use ``memes.Meme``, with a capital *M*. It makes a meme without
# captions, and you add them one at a time.

import memeplotlib as memes

my_meme = memes.Meme("officespace")
my_meme.top("if you could label your axes")
my_meme.bottom("that would be great")

fig, ax = my_meme.render()

# %%
# ``top()`` and ``bottom()`` each add one caption. ``render()`` draws the meme.
#
# .. note::
#
#    **In a script:** write ``my_meme.show()`` to open the meme in a window.

# %%
# Give one caption its own look
# -----------------------------
#
# ``line()`` adds a caption as well, and it accepts options for that caption
# alone. It needs the number of the caption first. Python counts from 0, so 0 is
# the first caption and 1 is the second.

my_meme = memes.Meme("officespace")
my_meme.line(0, "if you could label your axes", fontsize=30)
my_meme.line(1, "that would be great", color="yellow", fontsize=70)

fig, ax = my_meme.render()

# %%
# The second caption is yellow and more than twice as tall. ``line()`` accepts
# ``color=``, ``font=``, ``fontsize=``, ``outline_color=``, ``outline_width=`` and
# ``style=``.

# %%
# Choose the place of a caption
# -----------------------------
#
# ``memes.TextPosition`` describes a box on the picture, and the caption goes in
# the middle of it. Four numbers set the box:
#
# * ``anchor_x``: how far the box is from the left side
# * ``anchor_y``: how far the box is from the top
# * ``scale_x``: how wide the box is
# * ``scale_y``: how tall the box is
#
# Each number is a part of the whole picture, from 0 to 1. So 0.5 is half of the
# width or half of the height.

# sphinx_gallery_alt_text = "Disaster Girl smiles at the camera while a house burns behind her. The caption 'my figure' is in the upper left quarter of the photo, above the fire."
upper_left = memes.TextPosition(anchor_x=0, anchor_y=0, scale_x=0.5, scale_y=0.5)

my_meme = memes.Meme("disastergirl")
my_meme.line(0, "my figure", position=upper_left)

fig, ax = my_meme.render()

# %%
# This box starts in the top left corner. It is half as wide and half as tall as the
# photo, so it fills the upper left quarter.
#
# The girl in this meme looks as if she started the fire.

# %%
# Label a photo
# -------------
#
# Many memes put a label on each thing in a picture. Make one box for each label.
# To find good numbers, guess, look at the result, and change them a little.
#
# In matplotlib, ``tight_layout()`` moves the parts of a figure closer together. Most of
# the time, that helps.

# sphinx_gallery_alt_text = "Disaster Girl smiles at the camera while a house burns behind her. The fire has the label 'my figure', and the girl has the label 'tight_layout()'."
fire = memes.TextPosition(anchor_x=0.05, anchor_y=0.05, scale_x=0.5, scale_y=0.2)
girl = memes.TextPosition(anchor_x=0.55, anchor_y=0.75, scale_x=0.43, scale_y=0.2)

my_meme = memes.Meme("disastergirl")
my_meme.line(0, "my figure", position=fire)
my_meme.line(1, "tight_layout()", position=girl)

fig, ax = my_meme.render()

# %%
# A label that is too long for its box gets smaller or goes on a second line. For
# bigger letters, make the box wider or taller.
#
# This works on a photo of your own too. Write its file name in place of
# ``"disastergirl"``. On your own photo you can use as many labels as you like.

# %%
# The complete code
# -----------------
#
# This block labels the photo, gives each label its own color, and saves the meme. The
# description says what the picture shows, because memeplotlib doesn't know.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

fire = memes.TextPosition(anchor_x=0.05, anchor_y=0.05, scale_x=0.5, scale_y=0.2)
girl = memes.TextPosition(anchor_x=0.55, anchor_y=0.75, scale_x=0.43, scale_y=0.2)

my_meme = memes.Meme(
    "disastergirl",
    alt_text="A girl labeled 'tight_layout()' smiles while 'my figure' burns behind her.",
)
my_meme.line(0, "my figure", position=fire, color="lightblue")
my_meme.line(1, "tight_layout()", position=girl, color="yellow")

fig, ax = my_meme.render()
my_meme.save("my_labels.png")

# %%
# If something went wrong
# -----------------------
#
# * **Two labels overlap.** Their boxes overlap. Change ``anchor_x`` or
#   ``anchor_y`` of one of them.
# * **A label is cut off or missing.** Its box is partly outside the picture. The
#   place and the size together must not be more than 1: with ``anchor_x=0.55``,
#   ``scale_x`` can be up to 0.45.
# * ``scale_x and scale_y must be more than 0``: a box needs a width and a height.
# * **A label is left out**, and there is a warning about ``ignoring extra text``: a
#   template has a fixed number of captions, and this one has two.
#
# Next
# ----
#
# The next part makes a whole set of memes at once:
# `Make many memes with a loop <https://brianckeegan.github.io/memeplotlib/tutorial/plot_7_many_memes.html>`_
