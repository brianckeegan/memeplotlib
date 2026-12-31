"""
Put each caption where you want it
==================================

In this part you will give every caption its own color, size and place, and label
the things in a photo.

.. image:: /tutorial/images/thumb/sphx_glr_plot_6_place_captions_thumb.png
   :alt: A tabby cat labeled 'me' looks past the yellow words 'my homework' toward the light blue words 'my phone'.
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
#
# This part uses the photo of a cat from
# `Caption your own photo <https://brianckeegan.github.io/memeplotlib/tutorial/plot_3_your_photo.html>`_.
# Save the `sample photo <https://brianckeegan.github.io/memeplotlib/_images/my_photo.jpg>`_
# as ``my_photo.jpg`` in the same folder as your notebook or script.

# %%
# Build a meme in steps
# ---------------------
#
# The ``meme()`` function gives all captions the same look. To treat them
# separately, use ``memes.Meme``, with a capital *M*. It makes a meme without
# captions, and you add them one at a time.

import memeplotlib as memes

my_meme = memes.Meme("buzz")
my_meme.top("homework")
my_meme.bottom("homework everywhere")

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

my_meme = memes.Meme("buzz")
my_meme.line(0, "homework", fontsize=40)
my_meme.line(1, "homework everywhere", color="yellow", fontsize=90)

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

# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. The caption 'me' is in the lower left quarter of the photo."
lower_left = memes.TextPosition(anchor_x=0, anchor_y=0.5, scale_x=0.5, scale_y=0.5)

my_meme = memes.Meme("my_photo.jpg")
my_meme.line(0, "me", position=lower_left)

fig, ax = my_meme.render()

# %%
# This box starts at the left side, halfway down. It is half as wide and half as
# tall as the photo, so it fills the lower left quarter.

# %%
# Label a photo
# -------------
#
# Many memes put a label on each thing in a picture. Make one box for each label.
# To find good numbers, guess, look at the result, and change them a little.

# sphinx_gallery_alt_text = "A tabby cat with the label 'me' on its forehead looks to the right. On the left is 'my homework' and on the right is 'my phone'."
forehead = memes.TextPosition(anchor_x=0.3, anchor_y=0.05, scale_x=0.4, scale_y=0.2)
left = memes.TextPosition(anchor_x=0.02, anchor_y=0.75, scale_x=0.4, scale_y=0.2)
right = memes.TextPosition(anchor_x=0.65, anchor_y=0.75, scale_x=0.33, scale_y=0.2)

my_meme = memes.Meme("my_photo.jpg")
my_meme.line(0, "me", position=forehead)
my_meme.line(1, "my homework", position=left)
my_meme.line(2, "my phone", position=right)

fig, ax = my_meme.render()

# %%
# A label that is too long for its box gets smaller or goes on a second line. For
# bigger letters, make the box wider or taller.

# %%
# The complete code
# -----------------
#
# This block labels the photo, gives two labels their own colors, and saves the
# meme. The description says what the picture shows, because memeplotlib doesn't
# know what is in your photo.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

forehead = memes.TextPosition(anchor_x=0.3, anchor_y=0.05, scale_x=0.4, scale_y=0.2)
left = memes.TextPosition(anchor_x=0.02, anchor_y=0.75, scale_x=0.4, scale_y=0.2)
right = memes.TextPosition(anchor_x=0.65, anchor_y=0.75, scale_x=0.33, scale_y=0.2)

my_meme = memes.Meme(
    "my_photo.jpg",
    alt_text="A cat labeled 'me' ignores 'my homework' and looks at 'my phone'.",
)
my_meme.line(0, "me", position=forehead)
my_meme.line(1, "my homework", position=left, color="yellow")
my_meme.line(2, "my phone", position=right, color="lightblue")

fig, ax = my_meme.render()
my_meme.save("my_labels.png")

# %%
# If something went wrong
# -----------------------
#
# * **Two labels overlap.** Their boxes overlap. Change ``anchor_x`` or
#   ``anchor_y`` of one of them.
# * **A label is cut off or missing.** Its box is partly outside the picture. The
#   place and the size together must not be more than 1: with ``anchor_x=0.65``,
#   ``scale_x`` can be up to 0.35.
# * ``scale_x and scale_y must be more than 0``: a box needs a width and a height.
# * **Template image file not found: my_photo.jpg**: the photo is not in the folder
#   where your code runs. See
#   `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_.
#
# Next
# ----
#
# The next part makes a whole set of memes at once:
# `Make many memes with a loop <https://brianckeegan.github.io/memeplotlib/tutorial/plot_7_many_memes.html>`_
