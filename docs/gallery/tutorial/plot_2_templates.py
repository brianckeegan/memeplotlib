"""
Find a template and fill in every caption
=========================================

What if I told you that every famous meme has a short code name? In this part you will
search for a template, find out where each of its captions goes, and fill them all in.

.. image:: /tutorial/images/thumb/sphx_glr_plot_2_templates_thumb.png
   :alt: Four brains, each glowing more than the last. The captions beside them say 'print the data', 'plot the data', 'label the axes' and 'make it a meme'.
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
# Search for a template
# ---------------------
#
# A *template* is a picture that people reuse with new words. You can search
# for one by a word in its name. This code looks for the meme in which a man
# turns to look at another woman while his girlfriend watches.

import memeplotlib as memes

registry = memes.TemplateRegistry()

for template in registry.search("boyfriend"):
    print(template["id"], "-", template["name"])

# %%
# ``TemplateRegistry()`` gives you the collection of templates, and its
# ``search()`` method returns a list of matches. Each match is a *dictionary*,
# which stores values under names. The loop prints two of those values.
#
# The first value is the template's *ID*, a short name that belongs to that
# template alone. The ID of Distracted Boyfriend is ``db``. Always give
# ``meme()`` the ID. The full name does not work.

# %%
# Count the captions
# ------------------
#
# A *caption* is a piece of text on the picture. Some templates have one
# caption, and others have several. The ``get()`` method takes an ID and
# returns that template. Its ``lines_count`` is the number of captions.

template = registry.get("db")
print(template.lines_count)

# %%
# Distracted Boyfriend has a caption for each of the three people.

# %%
# See where each caption goes
# ---------------------------
#
# The count does not tell you which caption belongs to which person. To find
# out, make a test meme that uses numbers as captions.

# sphinx_gallery_alt_text = "Distracted Boyfriend with 1 on the woman in red, 2 on the boyfriend and 3 on the girlfriend."
fig, ax = memes.meme("db", "1", "2", "3")

# %%
# The numbers show the order. The first caption goes on the woman in red, the
# second on the boyfriend, and the third on the girlfriend.
#
# The numbers are in quotation marks because a caption must be text.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig, ax = memes.meme("db", "1", "2", "3", show=True)

# %%
# Replace the numbers with words
# ------------------------------
#
# Now write a caption for each person, in the same order. The woman in red is
# the temptation, and the girlfriend is what the boyfriend should be paying
# attention to.

fig, ax = memes.meme("db", "a new library", "me", "matplotlib")

# %%
# Each caption is on the right person. Short captions work best here, because
# long ones are drawn in smaller letters to make them fit.

# %%
# Repeat the steps with another template
# --------------------------------------
#
# The same steps work for any template. Galaxy Brain shows ideas that become
# grander, or sillier, from one picture to the next. First, search for its ID.

for template in registry.search("galaxy"):
    print(template["id"], "-", template["name"])

# %%
# The ID is ``gb``. Next, count its captions.

template = registry.get("gb")
print(template.lines_count)

# %%
# You could make a test meme again, but there is a shorter way. The ``preview()``
# function makes one for you and shows a finished example next to it.

# sphinx_gallery_alt_text = "Galaxy Brain twice. On the left, the numbers 1 to 4 go from top to bottom, one beside each brain. On the right, an example says who, whom, whom'st and whomst'd."
fig, axes = memes.preview("gb")

# %%
# The captions go from top to bottom, one beside each brain. You will write your
# own words there in the complete code below.

# %%
# Browse the templates with pictures
# ----------------------------------
#
# When you do not have a template in mind, the ``gallery()`` function shows you
# pictures. Give it a word, and it draws every template that matches, up to 12. This
# finds scenes from *Office Space* and *The Office*.

fig, axes = memes.gallery("office")

# %%
# The ID is above each picture, in quotation marks. Without a word,
# ``memes.gallery()`` shows the first 12 of all the templates. To see more, add a
# number, as in ``memes.gallery(limit=40)``.
#
# You can also look through the
# `memegen examples page <https://api.memegen.link/examples>`_. Memegen is the
# service that supplies the templates. The page shows a finished meme for each
# one. It is not written for classrooms, and a few of the jokes are for adults.
#
# Click a picture to open it in an online meme editor. The address of the
# editor page contains the word ``images``, and the ID comes right after it.
# In this address, the ID is ``db``:
#
# .. code-block:: text
#
#    https://memecomplete.com/edit/images/db/...

# %%
# The complete code
# -----------------
#
# This block searches for Galaxy Brain, counts its captions, fills in all four,
# and saves the meme in a file.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

registry = memes.TemplateRegistry()

for template in registry.search("galaxy"):
    print(template["id"], "-", template["name"])

template = registry.get("gb")
print(template.lines_count)

fig, ax = memes.meme(
    "gb",
    "print the data",
    "plot the data",
    "label the axes",
    "make it a meme",
    savefig="my_brain_meme.png",
)

# %%
# If something went wrong
# -----------------------
#
# * **The search prints nothing.** No template matches all of your words. Try only
#   one of them, or another word from the name.
# * **The error says** ``module 'memeplotlib' has no attribute 'preview'`` **or**
#   ``'gallery'``. Your memeplotlib is too old for this tutorial. Run
#   ``pip install --upgrade memeplotlib``. In a notebook, write ``%`` in front of
#   that line and restart the notebook afterward.
# * **The last line of the error says** ``TemplateNotFoundError``. Check that you
#   gave ``meme()`` the ID, such as ``"db"``, and not the full name. The error may
#   suggest the right one. IDs are written in small letters.
# * **A warning says** ``ignoring extra text``. You wrote more captions than the
#   template has, and the last ones were left out.
# * **The error says** ``Each caption must be text``. Put quotation marks around
#   each number, as in ``"1"``. Version 1.0.0 says ``'int' object has no attribute
#   'upper'`` instead.
#
# The page `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_
# explains the last three under "Template 'distracted boyfriend' not found",
# "Ignoring extra text" and "Each caption must be text".
#
# Next
# ----
#
# The next part puts captions on a picture of your own:
# `Caption your own photo <https://brianckeegan.github.io/memeplotlib/tutorial/plot_3_your_photo.html>`_
