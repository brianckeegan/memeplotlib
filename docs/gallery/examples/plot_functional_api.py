"""
Functional API
==============

Create memes using the :func:`~memeplotlib.meme` function with text styling
options and figure access.

For matplotlib users who want to keep working with the figure that
:func:`~memeplotlib.meme` returns.
"""

# %%
# Customizing Text
# -----------------
#
# Pass ``font``, ``color``, and ``style`` keyword arguments to control text
# appearance.

import memeplotlib as memes

fig, ax = memes.meme(
    "drake",
    "writing tests",
    "shipping to prod",
    font="impact",
    color="yellow",
)

# %%
# Getting the Figure Back
# ------------------------
#
# :func:`~memeplotlib.meme` returns a ``(Figure, Axes)`` tuple, so you can
# continue to modify the plot — the matplotlib convention.

fig, ax = memes.meme(
    "buzz",
    "every API call",
    "every API call everywhere",
)
# fig and ax are real matplotlib objects — annotate, savefig, etc.
title = ax.set_title("functional API output", fontsize=14)
