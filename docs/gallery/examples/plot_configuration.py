"""
Global Configuration
====================

Set project-wide defaults via the :data:`~memeplotlib.config` mapping so
every meme inherits the same look. The mapping behaves like
:data:`matplotlib.rcParams` -- treat it as a validated key-value store.

For anyone who wants every meme in a project to look the same.
"""

# %%
# Changing Defaults
# ------------------
#
# ``config`` is a :class:`~memeplotlib.MemeplotlibConfig` mapping. Set keys
# to override defaults for all subsequent :func:`~memeplotlib.meme` and
# :class:`~memeplotlib.Meme` calls.

import memeplotlib as memes

memes.config["font"] = "DejaVu Sans"  # comes with matplotlib
memes.config["color"] = "yellow"
memes.config["outline_color"] = "blue"
memes.config["outline_width"] = 3.0
memes.config["style"] = "none"

fig, ax = memes.meme("morpheus", "what if I told you", "config works like rcParams")

# %%
# Reset back to the original defaults.

memes.config.reset()

# %%
# Scoped overrides with ``rc_context``
# -------------------------------------
#
# Use :func:`~memeplotlib.rc_context` to apply config changes only inside a
# ``with`` block, mirroring :func:`matplotlib.rc_context`.

with memes.rc_context({"color": "yellow", "font": "comic"}):
    memes.meme("ski", "if you change config in a loop", "you're gonna have a bad time")

# Outside the block, defaults are unchanged.
assert memes.config["color"] == "white"
