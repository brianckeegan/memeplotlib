"""
Make your first meme
====================

There are memes, memes everywhere, and you are about to add one more. In this part you
will put your own words on a well-known picture, change how they look, and save the
result as a picture file.

.. image:: /tutorial/images/thumb/sphx_glr_plot_1_first_meme_thumb.png
   :alt: Buzz Lightyear shows a worried Woody the view. Yellow captions say 'Plots' and 'Plots everywhere'.
"""

# %%
# What you need
# -------------
#
# You need Python 3.11 or later, a place to run Python code, and an internet
# connection, because memeplotlib downloads each template the first time you use
# it.
#
# You can run code in a notebook, such as Jupyter or Google Colab. You can also run
# it in a script, which is a file of code that you start from a terminal.
#
# These two lines show your version of Python, in a notebook or in a script:
#
# .. code-block:: python
#
#    import sys
#    print(sys.version)
#
# If the number at the start is lower than 3.11, install a newer Python from
# `python.org <https://www.python.org/downloads/>`_ first.

# %%
# Install memeplotlib
# -------------------
#
# In a notebook, run this in a cell. If you downloaded this part as a notebook,
# its first cell already does this.
#
# .. code-block:: none
#
#    %pip install memeplotlib
#
# The cell ends with a note about restarting the kernel. You can normally ignore
# it.
#
# .. note::
#
#    **In a script:** type this in a terminal instead, not in the script itself:
#
#    .. code-block:: bash
#
#       pip install memeplotlib
#
# You only need to install memeplotlib once on each computer. An online notebook
# may need it again each time you start a new session.

# %%
# Make a meme
# -----------
#
# A *template* is a picture that people reuse with new words. A *caption* is a
# piece of text on that picture. The ``meme()`` function takes the name of a
# template, followed by the text for each caption.

import memeplotlib as memes

fig, ax = memes.meme("buzz", "plots", "plots everywhere")

# %%
# The first line loads memeplotlib and gives it the shorter name ``memes``. You
# need that line only once in a notebook or script.
#
# The next line makes the meme. The values inside the parentheses are called
# *arguments*. Here there are three, with commas between them and quotation marks
# around each one:
#
# * ``"buzz"`` is the name of the template.
# * ``"plots"`` is the first caption, at the top.
# * ``"plots everywhere"`` is the second caption, at the bottom.
#
# The names ``fig`` and ``ax`` hold the finished picture. You will use ``fig`` at
# the end of this part. Keep ``fig, ax =`` at the start of the line, because
# without it a notebook also prints a line of text above the picture.
#
# A notebook shows the meme under the cell.
#
# .. note::
#
#    **In a script:** a script does not show the meme by itself. Add
#    ``show=True`` to open it in a window. The script continues when you close the
#    window.
#
#    .. code-block:: python
#
#       fig, ax = memes.meme(
#           "buzz",
#           "plots",
#           "plots everywhere",
#           show=True,
#       )

# %%
# Change the words and the template
# ---------------------------------
#
# To change the words, replace the text inside the quotation marks.

fig, ax = memes.meme("buzz", "bugs", "bugs everywhere")

# %%
# To change the picture, replace the name of the template. The template
# ``"mordor"`` is Boromir from *The Lord of the Rings*, who explains that some things are
# harder than they look.

fig, ax = memes.meme("mordor", "one does not simply", "learn Python in a day")

# %%
# The template ``"drake"`` shows the singer Drake twice. The first caption is the
# thing he turns down, and the second is the thing he likes.

fig, ax = memes.meme("drake", "reading the error message", "running it again")

# %%
# Change the color and the capitals
# ---------------------------------
#
# Captions are white in most templates. To choose another color, add ``color=`` and
# the name of a color, after the captions. A long line of code is easier to read
# when each argument has its own line, and Python runs it the same way.

fig, ax = memes.meme(
    "buzz",
    "plots",
    "plots everywhere",
    color="yellow",
)

# %%
# So far every caption has been in capital letters, however you typed it. Add
# ``style="none"`` to keep your own capitals and small letters.

fig, ax = memes.meme(
    "buzz",
    "Plots",
    "Plots everywhere",
    style="none",
)

# %%
# The shapes of the letters may also change a little. That is normal.

# %%
# Save your meme
# --------------
#
# Add ``savefig=`` and a file name to save the meme as a picture. End the name
# with ``.png``, which is a common type of picture file.

fig, ax = memes.meme(
    "buzz",
    "plots",
    "plots everywhere",
    savefig="my_meme.png",
)

# %%
# This does not print a message. The file ``my_meme.png`` is now on your computer,
# normally in the same folder as your notebook. In an online notebook, look for it
# in the list of files beside the notebook, and download it from there.
#
# If you save another meme under the same name, it replaces the first one.
#
# .. note::
#
#    **In a script:** look for ``my_meme.png`` in the folder where you ran the
#    script.

# %%
# Describe your meme
# ------------------
#
# Some people cannot see your picture. They use a *screen reader*, a program that
# reads the screen aloud, and it needs a description in words. That description is
# called *alt text*. memeplotlib writes one for every meme and stores it in the
# file you save. The ``get_alt_text()`` function shows it to you.

print(memes.get_alt_text(fig))

# %%
# This description gives the name of the template and the captions, but it does
# not say what is in the picture. Add ``alt_text=`` to write a better one.

fig, ax = memes.meme(
    "buzz",
    "plots",
    "plots everywhere",
    savefig="my_meme.png",
    alt_text="Buzz shows a worried Woody that plots are everywhere.",
)

# %%
# The picture looks the same, and the file now holds your description. Many
# websites do not read the description in the file. When you post your meme, type
# the description in the box for alt text, if there is one.

# %%
# The complete code
# -----------------
#
# This block uses everything from this part. You can copy it and run it on its
# own.

# sphinx_gallery_thumbnail_number = -1
import memeplotlib as memes

fig, ax = memes.meme(
    "buzz",
    "Plots",
    "Plots everywhere",
    color="yellow",
    style="none",
    savefig="my_meme.png",
    alt_text="Buzz shows a worried Woody that plots are everywhere.",
)

# %%
# If something went wrong
# -----------------------
#
# These are the most likely problems. Look for the same words on the page
# `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_,
# which explains how to fix each one.
#
# * **No module named 'memeplotlib'**: memeplotlib is not installed in the Python
#   that runs your code.
# * **Max retries exceeded**: memeplotlib could not reach the website that supplies
#   the templates. Check your internet connection.
# * **Template ... not found**: the name of the template is misspelled. Write it
#   in small letters, as in ``"drake"``.
# * **meme() has no option ...**: the name before an equals sign is misspelled, such
#   as ``colour=`` for ``color=``. The message often suggests the right name.
# * **name 'memes' is not defined**: run the line ``import memeplotlib as memes``
#   first.
# * **The script runs but shows no picture**: add ``show=True``, or save the meme
#   and open the file.
#
# Next
# ----
#
# You used three templates in this part. The next part shows how to search for
# others, and how to find out where each caption goes:
# `Find a template and fill in every caption <https://brianckeegan.github.io/memeplotlib/tutorial/plot_2_templates.html>`_
