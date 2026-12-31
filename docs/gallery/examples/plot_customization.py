"""
Text Customization
==================

Control font, color, outline, and case style for meme text.

For anyone who can already make a meme and wants to change how the captions
look.
"""

# %%
# Font and Color
# ---------------
#
# Use ``font``, ``color``, and ``style`` to customize the text appearance.

import memeplotlib as memes

fig, ax = memes.meme(
    "drake",
    "rainbow colormap",
    "viridis",
    font="impact",
    color="yellow",
    style="upper",
)

# %%
# Font Size
# ----------
#
# Use ``fontsize`` to set the text size in pixels of the template image. A
# caption that does not fit its space is drawn smaller.

fig, ax = memes.meme(
    "sparta",
    "this is",
    "matplotlib",
    fontsize=120,
)

# %%
# Outline Control
# ----------------
#
# Adjust ``outline_color`` and ``outline_width`` for the classic meme look.

fig, ax = memes.meme(
    "scc",
    "without the black outline",
    "nobody can read the caption",
    color="white",
    outline_color="black",
    outline_width=3.0,
)
