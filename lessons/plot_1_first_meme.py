"""
Make your first meme
====================

In this lesson you will put your own words on a well-known picture.

.. image:: /lessons/images/thumb/sphx_glr_plot_1_first_meme_thumb.png
   :alt: Buzz Lightyear shows Woody the view. The captions say 'homework' and 'homework everywhere'.
"""

# %%
# What you need
# -------------
#
# You need Python 3.11 or later, an internet connection, and memeplotlib. The
# notebook version of this lesson installs memeplotlib in its first cell. To
# install it in a terminal instead, run:
#
# .. code-block:: bash
#
#    pip install memeplotlib

# %%
# Make a meme
# -----------
#
# A *template* is a picture that people reuse with new words. A *caption* is a
# piece of text on that picture. The ``meme()`` function takes the name of a
# template, followed by the text for each caption.

import memeplotlib as memes

fig, ax = memes.meme("buzz", "memes", "memes everywhere")

# %%
# The first caption is at the top of the picture, and the second is at the
# bottom. The names ``fig`` and ``ax`` hold the finished picture.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig, ax = memes.meme("buzz", "memes", "memes everywhere", show=True)

# %%
# The complete code
# -----------------
#
# This block makes a meme about homework and saves it in a file.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

fig, ax = memes.meme(
    "buzz",
    "homework",
    "homework everywhere",
    savefig="my_meme.png",
)

# %%
# If something went wrong
# -----------------------
#
# Check that your computer is connected to the internet. memeplotlib downloads
# each template the first time you use it.
#
# Next
# ----
#
# Read the `user guide <https://brianckeegan.github.io/memeplotlib/user_guide.html>`_
# to see what else memeplotlib can do.
