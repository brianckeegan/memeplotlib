"""
Put your own picture into a template
====================================

Is this a butterfly? Not for long. In this part you will put another picture in its
place, move a picture around, and use other versions of a template.

.. image:: /tutorial/images/thumb/sphx_glr_plot_8_picture_in_template_thumb.png
   :alt: The Is This a Pigeon meme with Doge, a dog, in place of the butterfly.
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
# Start with the template
# -----------------------
#
# In the template ``"pigeon"``, a man points at a butterfly and asks a wrong
# question about it. Its captions are for the man, the butterfly and the question.

import memeplotlib as memes

fig, ax = memes.meme("pigeon", "my model", "a dog", "is this a cat?")

# %%
# A *model* is a program that learns from examples, and this one needs more of them. The
# caption says dog, but the picture still shows a butterfly.

# %%
# Add a picture
# -------------
#
# A picture on top of another picture is called an *overlay*. It has to be on the
# web, because the memegen website draws this meme, and it can't see the files on
# your computer. Write the address of the picture as the ``"style"`` of the overlay. This
# is the address of *Doge*, a dog that is a meme of its own.

dog = "https://api.memegen.link/images/doge.jpg"

# sphinx_gallery_alt_text = "Is This a Pigeon meme: a man labeled 'my model' points at Doge, a dog, which has taken the place of the butterfly, and asks 'is this a cat?'"
fig, ax = memes.meme(
    "pigeon",
    "my model",
    "a dog",
    "is this a cat?",
    overlays=[{"style": dog}],
)

# %%
# The square brackets make a list, because a template can have several overlays.
# The curly brackets make a *dictionary*, which gives each value a name. Here, the
# name is ``"style"`` and the value is the address.
#
# The template decides where the picture goes: on top of the butterfly.
#
# To find the address of a picture, right-click on it in your browser and choose
# *Copy Image Address* or *Copy Image Link*. Only use pictures that you are allowed
# to share.

# %%
# Move the picture and change its size
# ------------------------------------
#
# Add ``"center"`` to choose the place, and ``"scale"`` to choose the size. The two
# numbers of ``"center"`` say how far the middle of the picture is from the left side
# and from the top, from 0 to 1.
#
# In this template, a dog drinks coffee in a burning room. This gives it some company.

# sphinx_gallery_alt_text = "This Is Fine meme: a dog sits in a burning room. Doge sits across the table. The caption says 'our model is fine'."
fig, ax = memes.meme(
    "fine",
    "",
    "our model is fine",
    overlays=[{"style": dog, "center": (0.8, 0.5), "scale": 0.25}],
)

# %%
# With a ``"scale"`` of 0.5, the picture would be twice as wide and twice as tall.

# %%
# Use another version of a template
# ---------------------------------
#
# Some templates come in several versions, called *styles*. This prints the styles
# of the template ``"doge"``.

template = memes.TemplateRegistry().get("doge")

print(template.styles)

# %%
# Choose one with ``template_style=``.

# sphinx_gallery_alt_text = "Doge, seen from farther away: the dog lies on a sofa. The captions say 'such array' and 'very broadcast'."
fig, ax = memes.meme("doge", "such array", "very broadcast", template_style="full")

# %%
# This version shows the whole dog. In NumPy, *broadcasting* is how arrays of different
# shapes work together.
#
# Use either an overlay or another style: a meme can't have both.

# %%
# The complete code
# -----------------
#
# This block makes the meme with the dog and saves it with a description.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

dog = "https://api.memegen.link/images/doge.jpg"

fig, ax = memes.meme(
    "pigeon",
    "my model",
    "a dog",
    "is this a cat?",
    overlays=[{"style": dog}],
    savefig="my_model.png",
    alt_text="A man labeled 'my model' points at a dog and asks 'is this a cat?'",
)

# %%
# If something went wrong
# -----------------------
#
# * ``An overlay has no key``: the name in the curly brackets must be ``"style"``. Older
#   versions of memeplotlib don't show this error, and the picture is missing.
# * **There is a warning that memegen rejected the request.** memegen could not load
#   the picture. Open its address in your browser. You should see only the picture,
#   and not a page around it.
# * **The picture covers a caption.** Change ``"center"`` or make ``"scale"`` smaller.
# * **The font looks different, and there is a warning about**
#   ``template_style``: this template has no style with that name. Print its styles, as
#   above.
#
# Next
# ----
#
# The next part makes a meme that moves:
# `Make a meme that moves <https://brianckeegan.github.io/memeplotlib/tutorial/plot_9_moving_meme.html>`_
