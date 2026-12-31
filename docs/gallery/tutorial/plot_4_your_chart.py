"""
Add a caption to your own chart
===============================

Stonks only go up, and so do the errors in this chart. In this part you will draw a
chart, make room around it, and add meme captions that leave every number readable.

.. image:: /tutorial/images/thumb/sphx_glr_plot_4_your_chart_thumb.png
   :alt: Bar chart of errors rising from 1 on Monday to 7 on Friday. The captions say 'it worked yesterday' and 'I changed nothing'.
"""

# %%
# What you need
# -------------
#
# You need Python 3.11 or later and memeplotlib. The notebook version of this
# part installs memeplotlib in its first cell. To install it in a terminal
# instead, run:
#
# .. code-block:: bash
#
#    pip install memeplotlib
#
# This also installs *matplotlib*, the library that draws the chart. You do not
# need to have used it before.

# %%
# Draw a chart
# ------------
#
# Start with a small bar chart. It shows how many errors a program had on
# each day of a week. The numbers are made up, but the feeling is not.

import matplotlib.pyplot as plt

import memeplotlib as memes

days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
errors = [1, 1, 2, 4, 7]

# sphinx_gallery_alt_text = "Bar chart titled 'Errors in my code this week'. Errors per day: Monday 1, Tuesday 1, Wednesday 2, Thursday 4, Friday 7."
fig, ax = plt.subplots()
ax.set_title("Errors in my code this week")
ax.set_ylabel("Errors")
bars = ax.bar(days, errors)

# %%
# The line ``fig, ax = plt.subplots()`` makes an empty picture and gives you two
# names for it:
#
# - ``fig`` is the *figure*: the whole picture, including the white space around
#   the edges.
# - ``ax`` is the *axes*: the chart inside the figure, with its bars, title and
#   numbers.
#
# To change the chart, use ``ax``, as the last three lines of the block do. To
# change the picture as a whole, use ``fig``.
#
# The name ``bars`` is not used again. It only keeps a notebook from printing an
# extra line of text under the cell.

# %%
# Add a caption
# -------------
#
# The ``memify()`` function writes a caption on a picture that you already have.
# Give it ``fig``, because the caption goes on the picture as a whole.

# sphinx_gallery_alt_text = "The error bar chart with the caption 'I only changed one line' at the top. The caption covers the chart's title."
fig, ax = plt.subplots()
ax.set_title("Errors in my code this week")
ax.set_ylabel("Errors")
ax.bar(days, errors)

fig = memes.memify(fig, "I only changed one line")

# %%
# The caption is there, but it covers the title of the chart. The next section
# fixes that.
#
# Two habits help in a notebook:
#
# - **Begin the line with** ``fig =``. If you write only ``memes.memify(...)`` as
#   the last line of a cell, the notebook shows the chart twice.
# - **Draw the chart and add the caption in the same cell.** A notebook closes
#   each picture when its cell ends, and it does not show that picture again by
#   itself. If you add the caption in a later cell, write ``fig`` on a line of its
#   own at the end of that cell to see the result. ``plt.show()`` closes the
#   picture too, so if your own code has that line, remove it.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig = memes.memify(fig, "I only changed one line", show=True)

# %%
# Make room for the caption
# -------------------------
#
# Add ``make_room=True``. ``memify()`` then makes the figure taller and writes the
# caption in the new space. The chart keeps its size.

# sphinx_gallery_alt_text = "The error bar chart in a taller picture. The caption 'I only changed one line' sits in the white space above the title and covers nothing."
fig, ax = plt.subplots()
ax.set_title("Errors in my code this week")
ax.set_ylabel("Errors")
ax.bar(days, errors)

fig = memes.memify(fig, "I only changed one line", make_room=True)

# %%
# Now you can read both the title and the caption.
#
# This section draws the chart again instead of using the one from the last
# section. ``memify()`` writes on the picture itself and cannot erase, so an old
# caption stays. To change a caption, change the words and run the whole cell
# again.

# %%
# Add a second caption
# --------------------
#
# Give ``memify()`` two captions, and it puts the first at the top and the second
# at the bottom. With ``make_room=True``, each caption gets its own space.

# sphinx_gallery_alt_text = "The error bar chart with room above and below it. The caption at the top says 'it worked yesterday' and the caption at the bottom says 'I changed nothing'."
fig, ax = plt.subplots()
ax.set_title("Errors in my code this week")
ax.set_ylabel("Errors")
ax.bar(days, errors)

fig = memes.memify(fig, "it worked yesterday", "I changed nothing", make_room=True)

# %%
# For a single caption at the bottom, add ``position="bottom"``:
#
# .. code-block:: python
#
#    fig = memes.memify(fig, "I only changed one line", position="bottom", make_room=True)

# %%
# If your code has no fig
# -----------------------
#
# Many charts are drawn with ``plt.bar(...)`` or ``plt.plot(...)``, without
# ``plt.subplots()``. There is still a figure, but it has no name yet. The
# ``plt.gcf()`` function gets it for you. The letters stand for *get current
# figure*.

# sphinx_gallery_alt_text = "The same error bar chart, drawn with plt.bar. The caption 'I only changed one line' sits above the title and covers nothing."
plt.figure()
plt.bar(days, errors)
plt.title("Errors in my code this week")
plt.ylabel("Errors")

fig = plt.gcf()
fig = memes.memify(fig, "I only changed one line", make_room=True)

# %%
# The first line, ``plt.figure()``, starts a new picture. In a script, the bars
# would otherwise be drawn over the picture before it.
#
# Charts made with the *pandas* library work the same way. If ``df`` is a table
# with the columns ``day`` and ``errors``, write:
#
# .. code-block:: python
#
#    df.plot(x="day", y="errors", kind="bar", rot=0)
#
#    fig = plt.gcf()
#    fig = memes.memify(fig, "I only changed one line", make_room=True)
#
# Here ``rot=0`` keeps the names of the days level instead of turning them
# sideways.
#
# Call ``plt.gcf()`` in the same cell that draws the chart. In a later cell it
# gives you a new, empty figure.

# %%
# Describe your chart
# -------------------
#
# Some people use a *screen reader*, a program that reads a page aloud. It cannot
# read a picture, so it reads a written description called *alt text* instead.
# memeplotlib writes alt text for every picture. This is what it wrote for the
# last one:

print(memes.get_alt_text(fig))

# %%
# memeplotlib knows the caption, but it does not know what the chart shows. For a
# chart, write the alt text yourself. Say what kind of chart it is, what it
# measures, what the numbers do, and what the captions say:

description = (
    "Bar chart of errors in my code per day, "
    "rising from 1 on Monday to 7 on Friday. "
    "The captions say: it worked yesterday, I changed nothing."
)

# %%
# To use it, add ``alt_text=description`` when you call ``memify()``, as the
# complete code does.

# %%
# The complete code
# -----------------
#
# This block draws the chart, adds both captions and the alt text, and saves the
# picture in a file named ``my_chart.png``.

# sphinx_gallery_thumbnail_number = -1
import matplotlib.pyplot as plt

import memeplotlib as memes

days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
errors = [1, 1, 2, 4, 7]

fig, ax = plt.subplots()
ax.set_title("Errors in my code this week")
ax.set_ylabel("Errors")
ax.bar(days, errors)

description = (
    "Bar chart of errors in my code per day, "
    "rising from 1 on Monday to 7 on Friday. "
    "The captions say: it worked yesterday, I changed nothing."
)

fig = memes.memify(
    fig,
    "it worked yesterday",
    "I changed nothing",
    make_room=True,
    alt_text=description,
    savefig="my_chart.png",
)

# %%
# The file also holds the alt text, but many programs do not look for it there.
# When you put the picture on a website or in a document, copy your description
# into the box for alt text.

# %%
# If something went wrong
# -----------------------
#
# - ``'Text' object has no property 'make_room'``: your memeplotlib is too old for
#   this tutorial. Run ``pip install --upgrade memeplotlib``. In a notebook, write
#   ``%`` in front of that line and restart the notebook afterward.
# - ``Pass the figure (fig), not one of its charts (ax)``: write ``fig``, not
#   ``ax``, inside ``memify()``.
# - **No picture appears:** the chart was drawn in an earlier cell. Write ``fig``
#   on a line of its own at the end of the cell.
# - **The caption is on an empty picture:** ``plt.gcf()`` ran in a different cell
#   from the chart. Put both in one cell.
# - **The caption covers part of the chart:** check that you wrote
#   ``make_room=True``. If your code calls ``plt.tight_layout()``, put it before
#   ``memify()``.
#
# If your script shows nothing, look at
# `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_,
# under the heading *The script runs but shows no picture*.
#
# Next
# ----
#
# The next part tells a story with four memes in one picture:
# `Put several memes in one picture <https://brianckeegan.github.io/memeplotlib/tutorial/plot_5_several_memes.html>`_
