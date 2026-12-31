"""
Scoped Overrides with rc_context
================================

:func:`~memeplotlib.rc_context` mirrors :func:`matplotlib.rc_context` —
apply config changes only inside a ``with`` block, then auto-restore the
prior values on exit.

For library authors and anyone else who should not change the settings for the
rest of a program.
"""

import memeplotlib as memes

# %%
# Scoping a custom palette
# ------------------------
#
# Inside the block, any meme call uses the temporarily-overridden config.

memes.config["color"] = "white"  # global default

with memes.rc_context({"color": "yellow", "font": "comic"}):
    memes.meme("yuno", "global settings", "y u no stay the same")

# Outside the block, the original "white" default is restored.
assert memes.config["color"] == "white"

# %%
# Setting individual keys
# -----------------------
#
# ``config`` itself is a :class:`~memeplotlib.MemeplotlibConfig` mapping —
# treat it like ``matplotlib.rcParams``.

memes.config["outline_width"] = 4.0
memes.config["style"] = "lower"
memes.meme("gandalf", "I Have No Memory", "Of The Capital Letters")

# Reset back to the shipped defaults at the end of the example.
memes.config.reset()
