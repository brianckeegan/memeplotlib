"""
Rendering onto Existing Axes
=============================

Render memes side-by-side using matplotlib's subplot system.

For matplotlib users who want a meme inside a larger figure.
"""

# %%
# Side-by-Side Memes
# --------------------
#
# Pass an existing ``Axes`` via the ``ax`` parameter to embed a meme in a
# subplot layout.

import matplotlib.pyplot as plt

import memeplotlib as memes

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

memes.meme(
    "yodawg",
    "yo dawg I heard you like plots",
    "so I put a meme in your subplot",
    ax=ax1,
)
memes.meme("handshake", "matplotlib", "memes", "ax=ax2", ax=ax2)

plt.tight_layout()
