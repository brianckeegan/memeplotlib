"""
Make a meme that moves
======================

Some memes stand still. Others shake a bundle of money at you. In this part you will save a
meme as an animation, the kind of short, silent video that people send in a chat.

.. image:: /_static/examples/moving_meme.gif
   :alt: Fry from Futurama holds out a bundle of money and shakes it. The captions say 'a chart with readable labels?' and 'take my money'.
   :width: 360px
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
# Find templates that move
# ------------------------
#
# Some templates have an animated version. This loop goes through the list of all
# templates and prints the ID of each one that has it.

import memeplotlib as memes

for template in memes.TemplateRegistry().list_all():
    if "animated" in template["styles"]:
        print(template["id"], "-", template["name"])

# %%
# The ID is the first word in each line.

# %%
# Save an animation
# -----------------
#
# A *GIF* is a file that holds several pictures and shows them one after another.
# Two things turn a meme into a GIF: ``extension="gif"`` asks for the animated
# version, and the file name ends with ``.gif``.

fig, ax = memes.meme(
    "money",
    "a chart with readable labels?",
    "take my money",
    extension="gif",
    savefig="my_moving_meme.gif",
)

# %%
# The picture here doesn't move, because it shows only one moment of the animation.
# Open the file ``my_moving_meme.gif`` in your browser to see it move. The picture
# at the top of this page is a small copy of it.
#
# .. note::
#
#    **In a script:** ``show=True`` also shows only one moment. Open the file
#    instead.

# %%
# Make the file smaller
# ---------------------
#
# An animation is many pictures in one, so the file is large. Some chats and
# websites don't accept large files. This prints the size in kilobytes:

from pathlib import Path

print(round(Path("my_moving_meme.gif").stat().st_size / 1000), "kilobytes")

# %%
# Add ``width=`` to ask for a narrower picture. The number is the width in *pixels*,
# the dots that make up a picture.

fig, ax = memes.meme(
    "money",
    "a chart with readable labels?",
    "take my money",
    extension="gif",
    width=300,
    savefig="my_small_meme.gif",
)

print(round(Path("my_small_meme.gif").stat().st_size / 1000), "kilobytes")

# %%
# *WebP* is a newer type of file with better colors: a GIF has at most 256 of them.
# Most websites and chats show it. Write ``extension="webp"`` and end the name with ``.webp``.

# %%
# Think of your readers
# ---------------------
#
# An animation that repeats next to a text makes the text hard to read, and
# flashing pictures can make some people ill. Use one at a time, and choose a
# template that moves gently for a page or a presentation.

# %%
# The complete code
# -----------------
#
# This block saves a moving meme that is small enough for most chats.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

fig, ax = memes.meme(
    "money",
    "a chart with readable labels?",
    "take my money",
    extension="gif",
    width=400,
    savefig="my_moving_meme.gif",
)

# %%
# If something went wrong
# -----------------------
#
# * **The file doesn't move.** Check that you wrote both ``extension="gif"`` and a
#   file name that ends with ``.gif``. Some programs show only the first picture, so
#   open the file in your browser.
# * **Only the captions move.** The template has no animated version. Choose one from
#   the list above.
# * **The options for the outline or the size of the letters don't work.** The memegen
#   website draws the animations, and it doesn't have these options. You can
#   change ``color=`` and ``font=``.
# * **Your own photo doesn't move.** memeplotlib can only animate templates.
#
# Next
# ----
#
# This is the last part. Read the
# `user guide <https://brianckeegan.github.io/memeplotlib/user_guide.html>`_
# to see what else memeplotlib can do.
