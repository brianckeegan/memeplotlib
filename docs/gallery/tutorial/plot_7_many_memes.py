"""
Make many memes with a loop
===========================

Brace yourself: many memes are coming. In this part you will let Python make one meme for
each item in a list, and save every meme in its own file.

.. image:: /tutorial/images/thumb/sphx_glr_plot_7_many_memes_thumb.png
   :alt: Six memes in two rows with yellow captions, all about drawing charts.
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
# Put a word into a caption
# -------------------------
#
# An ``f`` before the quotation marks lets you put the value of a variable into a
# text. Python replaces ``{day}`` with the value of ``day``. This is called an
# *f-string*.

import memeplotlib as memes

day = "Monday"

fig, ax = memes.meme("winter", "brace yourself", f"{day} is coming")

# %%
# Change ``day``, and the caption changes with it.

# %%
# Make one meme for each day
# --------------------------
#
# A ``for`` loop runs the same lines once for each item in a list. This loop makes
# five memes. The name of each file is an f-string too, because five memes need
# five different names.

import matplotlib.pyplot as plt

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

for day in days:
    file_name = f"{day}.png"
    fig, ax = memes.meme("winter", "brace yourself", f"{day} is coming", savefig=file_name)
    plt.close(fig)
    print("Saved", file_name)

# %%
# The files are in the same folder as your notebook. In a script, they are in the
# folder where you ran it.
#
# ``plt.close(fig)`` removes a meme from the memory of the computer once it is
# saved. Without it, a notebook also shows every meme under the cell, and matplotlib
# warns you after 20 of them. ``plt`` is the usual short name for this part of
# matplotlib, the library that memeplotlib is built on.

# %%
# Look at all of them together
# ----------------------------
#
# To check your memes without opening each file, collect them in a list and give
# the list to ``grid()``. The loop starts with an empty list, and ``append()`` adds
# one meme at a time.

week = []
for day in days:
    week.append(("winter", "brace yourself", f"{day} is coming"))

fig, axes = memes.grid(week, columns=5)

# %%
# This is quick, because memeplotlib keeps a copy of every meme it has made.

# %%
# Use a different template each time
# ----------------------------------
#
# Each item in the list can hold more than one thing. Here every item has a
# template and two captions, and the loop gives each of them a name.

charts = [
    ("yuno", "matplotlib", "y u no fit my labels"),
    ("keanu", "what if the outliers", "are the real data"),
    ("facepalm", "plt.show()", "before plt.savefig()"),
]

for template, first, second in charts:
    fig, ax = memes.meme(template, first, second, savefig=f"chart_{template}.png")
    plt.close(fig)
    print(template, "is done")

# %%
# The name of the template is part of the file name now. If you use a template
# twice, the second file replaces the first, so number your files in that case.

# %%
# Give all of them the same look
# ------------------------------
#
# To avoid writing ``color="yellow"`` in every line, set it once in
# ``memes.config``. Every meme after this line uses it.

memes.config["color"] = "yellow"

fig, axes = memes.grid(charts, columns=3)

# %%
# ``memes.config.reset()`` brings the normal look back.

# %%
# The complete code
# -----------------
#
# This block saves six numbered memes in the same style and shows them together.
# ``enumerate()`` counts the items for you. ``start=1`` makes it begin at 1 instead
# of 0.

# sphinx_gallery_thumbnail_number = -1
import matplotlib.pyplot as plt

import memeplotlib as memes

memes.config["color"] = "yellow"

charts = [
    ("yuno", "matplotlib", "y u no fit my labels"),
    ("keanu", "what if the outliers", "are the real data"),
    ("facepalm", "plt.show()", "before plt.savefig()"),
    ("grumpycat", "a pie chart in 3D", "no"),
    ("wonka", "so you use every color", "tell me more"),
    ("ski", "if you forget the random seed", "you're gonna have a bad time"),
]

for number, (template, first, second) in enumerate(charts, start=1):
    fig, ax = memes.meme(template, first, second, savefig=f"chart_{number}.png")
    plt.close(fig)

fig, axes = memes.grid(charts, columns=3, savefig="chart_all.png")

memes.config.reset()

# %%
# memegen, the website that draws these memes, is free for everyone. A few dozen
# memes are fine, but please don't ask it for thousands.

# %%
# If something went wrong
# -----------------------
#
# * **There is only one file.** All memes had the same file name, so each one
#   replaced the one before. Put the item or a number into the name, as in
#   ``f"{day}.png"``.
# * **The caption says {day}.** The ``f`` before the quotation marks is missing.
# * ``expected an indented block``: the lines inside the loop must start with four
#   spaces.
# * ``not enough values to unpack``: an item in the list has fewer parts than the
#   loop has names. Write ``""`` for a caption that you want to leave empty.
# * ``No such file or directory``: the item contains a slash, as in ``"and/or"``.
#   Files can't have a slash in their name.
#
# Next
# ----
#
# The next part puts a picture of your choice into a template:
# `Put your own picture into a template <https://brianckeegan.github.io/memeplotlib/tutorial/plot_8_picture_in_template.html>`_
