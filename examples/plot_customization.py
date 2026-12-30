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
# Use ``font``, ``color``, and ``style`` to customise the text appearance.

import memeplotlib as memes

memes.meme(
    "drake",
    "writing tests",
    "shipping to prod",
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

memes.meme(
    "buzz",
    "big text",
    "big memes",
    fontsize=120,
)

# %%
# Outline Control
# ----------------
#
# Adjust ``outline_color`` and ``outline_width`` for the classic meme look.

memes.meme(
    "buzz",
    "white on black",
    "the classic",
    color="white",
    outline_color="black",
    outline_width=3.0,
)
