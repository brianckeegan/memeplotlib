"""
Add a caption to your own chart
===============================

In this lesson you will draw a chart, make room around it, and add meme captions
that leave every number readable.

.. image:: /lessons/images/thumb/sphx_glr_plot_4_your_chart_thumb.png
   :alt: Bar chart of cups of coffee rising from 1 on Monday to 7 on Friday. The captions say 'just one cup a day' and 'starting tomorrow'.
"""

# %%
# What you need
# -------------
#
# You need Python 3.11 or later and memeplotlib. The notebook version of this
# lesson installs memeplotlib in its first cell. To install it in a terminal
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
# Start with a small bar chart. It shows how many cups of coffee a student drank
# on each day of exam week. The numbers are made up.

import matplotlib.pyplot as plt

import memeplotlib as memes

days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
cups = [1, 1, 2, 4, 7]

# sphinx_gallery_alt_text = "Bar chart titled 'My coffee during exam week'. Cups per day: Monday 1, Tuesday 1, Wednesday 2, Thursday 4, Friday 7."
fig, ax = plt.subplots()
ax.set_title("My coffee during exam week")
ax.set_ylabel("Cups of coffee")
bars = ax.bar(days, cups)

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
# The caption goes on the picture as a whole, so ``memify()`` needs ``fig``, not
# ``ax``.

# sphinx_gallery_alt_text = "The coffee bar chart with the caption 'I can stop anytime' at the top. The caption covers the chart's title."
fig, ax = plt.subplots()
ax.set_title("My coffee during exam week")
ax.set_ylabel("Cups of coffee")
ax.bar(days, cups)

fig = memes.memify(fig, "I can stop anytime")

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
# matplotlib may print this message once or twice when you add captions:
#
# .. code-block:: text
#
#    findfont: Failed to find font weight bold for Anton, now using 400.
#
# It is harmless, and your picture is fine. Anton is the font of the captions, and
# it comes in only one thickness.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig = memes.memify(fig, "I can stop anytime", show=True)

# %%
# Make room for the caption
# -------------------------
#
# A caption at the top uses the top fifth of the figure. ``memify()`` does not
# move the chart out of the way, so you need to do that first.
#
# The ``fig.subplots_adjust()`` function sets where the chart begins and ends
# inside the figure. Heights are numbers from 0, the bottom edge of the figure,
# to 1, the top edge. With ``top=0.75``, the bars stop three quarters of the way
# up. The space above them holds the title, and then the caption.

# sphinx_gallery_alt_text = "The coffee bar chart, now shorter. The caption 'I can stop anytime' sits in the white space above the title and covers nothing."
fig, ax = plt.subplots()
ax.set_title("My coffee during exam week")
ax.set_ylabel("Cups of coffee")
ax.bar(days, cups)

fig.subplots_adjust(top=0.75)
fig = memes.memify(fig, "I can stop anytime")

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
# at the bottom. The bottom caption needs room as well, or it would cover the
# names of the days. With ``bottom=0.25``, the bars start a quarter of the way
# up.

# sphinx_gallery_alt_text = "The coffee bar chart with room above and below it. The caption at the top says 'just one cup a day' and the caption at the bottom says 'starting tomorrow'."
fig, ax = plt.subplots()
ax.set_title("My coffee during exam week")
ax.set_ylabel("Cups of coffee")
ax.bar(days, cups)

fig.subplots_adjust(top=0.75, bottom=0.25)
fig = memes.memify(fig, "just one cup a day", "starting tomorrow")

# %%
# For a single caption at the bottom, leave the top alone and add
# ``position="bottom"``:
#
# .. code-block:: python
#
#    fig.subplots_adjust(bottom=0.25)
#    fig = memes.memify(fig, "I can stop anytime", position="bottom")

# %%
# If your code has no fig
# -----------------------
#
# Many charts are drawn with ``plt.bar(...)`` or ``plt.plot(...)``, without
# ``plt.subplots()``. There is still a figure, but it has no name yet. The
# ``plt.gcf()`` function gets it for you. The letters stand for *get current
# figure*.

# sphinx_gallery_alt_text = "The same coffee bar chart, drawn with plt.bar. The caption 'I can stop anytime' sits above the title and covers nothing."
plt.figure()
plt.bar(days, cups)
plt.title("My coffee during exam week")
plt.ylabel("Cups of coffee")

fig = plt.gcf()
fig.subplots_adjust(top=0.75)
fig = memes.memify(fig, "I can stop anytime")

# %%
# The first line, ``plt.figure()``, starts a new picture. In a script, the bars
# would otherwise be drawn over the picture before it.
#
# Charts made with the *pandas* library work the same way. If ``df`` is a table
# with the columns ``day`` and ``cups``, write:
#
# .. code-block:: python
#
#    df.plot(x="day", y="cups", kind="bar", rot=0)
#
#    fig = plt.gcf()
#    fig.subplots_adjust(top=0.75)
#    fig = memes.memify(fig, "I can stop anytime")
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
    "Bar chart of cups of coffee per day during exam week, "
    "rising from 1 on Monday to 7 on Friday. "
    "The captions say: just one cup a day, starting tomorrow."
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
cups = [1, 1, 2, 4, 7]

fig, ax = plt.subplots()
ax.set_title("My coffee during exam week")
ax.set_ylabel("Cups of coffee")
ax.bar(days, cups)

description = (
    "Bar chart of cups of coffee per day during exam week, "
    "rising from 1 on Monday to 7 on Friday. "
    "The captions say: just one cup a day, starting tomorrow."
)

fig.subplots_adjust(top=0.75, bottom=0.25)
fig = memes.memify(
    fig,
    "just one cup a day",
    "starting tomorrow",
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
# - ``memify needs the figure, but it was given the axes``: write ``fig``, not
#   ``ax``, inside ``memify()``. Version 1.0.0 says ``'Axes' object has no
#   attribute 'add_axes'`` instead.
# - ``'FigureCanvasBase' object has no attribute 'get_renderer'``: your memeplotlib
#   is version 1.0.0, which cannot add a caption to a picture from an earlier
#   cell. Install a newer version with ``%pip install --upgrade memeplotlib`` and
#   restart the notebook.
# - **No picture appears:** the chart was drawn in an earlier cell. Write ``fig``
#   on a line of its own at the end of the cell.
# - **The caption is on an empty picture:** ``plt.gcf()`` ran in a different cell
#   from the chart. Put both in one cell.
# - **The caption still covers part of the chart:** make the ``top`` number
#   smaller, or the ``bottom`` number larger. If your code calls
#   ``plt.tight_layout()``, put ``fig.subplots_adjust()`` after it.
#
# `Fixing common errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_
# explains the first message in more detail, under the heading *memify needs the
# figure*. If your script shows nothing, look there for *The script runs but shows
# no picture*.
#
# Next
# ----
#
# This is the last lesson. Read the
# `user guide <https://brianckeegan.github.io/memeplotlib/user_guide.html>`_
# to see what else memeplotlib can do.
