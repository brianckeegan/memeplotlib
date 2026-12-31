"""
Caption your own photo
======================

In this lesson you will put captions on a photo from your own computer. You will
learn how Python finds a file, which is the part that most often goes wrong, and
see what else you can write on a photo.

.. image:: /lessons/images/thumb/sphx_glr_plot_3_your_photo_thumb.png
   :alt: A tabby cat stares to one side with wide eyes. The captions say 'when the group chat' and 'goes quiet before the deadline'.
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
# Put a photo next to your code
# -----------------------------
#
# The code in this lesson uses this sample photo of a cat named Chelsea.
#
# .. image:: /gallery/lessons/my_photo.jpg
#    :alt: Close-up of a tabby cat with green eyes, looking to one side.
#
# Open the `sample photo <https://brianckeegan.github.io/memeplotlib/_images/my_photo.jpg>`_
# in your browser, right-click on it, and choose the option to save the image.
# Name the file ``my_photo.jpg``, and save it in the same folder as your notebook
# or script.
#
# An online notebook, such as Google Colab, runs on another computer, so it
# can't see your files. Upload the photo first. In Colab, click the folder icon on
# the left, wait for the list of files to appear, and drag the photo into it.
# Colab deletes uploaded files when your session ends, so keep your own copy.

# %%
# Add your captions
# -----------------
#
# Give ``meme()`` the name of the photo, followed by the text for the top and the
# text for the bottom.

# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. The captions say 'did you say' and 'exam tomorrow'."
import memeplotlib as memes

fig, ax = memes.meme("my_photo.jpg", "did you say", "exam tomorrow")

# %%
# The ending ``.jpg`` matters. It tells memeplotlib that this is a file, and not
# the name of a template.
#
# To use a photo of your own, save it in the same folder and write its name in
# place of ``my_photo.jpg``.
#
# .. note::
#
#    **In a script:** a script does not show the picture by itself. Add
#    ``show=True`` to open it in a window:
#
#    .. code-block:: python
#
#       fig, ax = memes.meme(
#           "my_photo.jpg", "did you say", "exam tomorrow", show=True
#       )

# %%
# See where Python looks
# ----------------------
#
# A *file path* says where a file is. The path ``my_photo.jpg`` is only a file
# name, so Python looks for the photo in one folder, called the *working folder*.
# This code shows which folder that is:

from pathlib import Path

print(Path.cwd())

# %%
# Your result will be different, because it is a folder on your own computer. The
# letters ``cwd`` stand for "current working directory", and *directory* is
# another word for folder.
#
# For a notebook, the working folder is normally the folder that the notebook is
# in.
#
# .. note::
#
#    **In a script:** the working folder is the folder you run the script *from*.
#    That can be different from the folder the script is in.
#
# You can also ask whether Python sees the photo there:

print(Path("my_photo.jpg").exists())

# %%
# ``True`` means that the photo is in the right place. ``False`` means that it is
# in another folder, or that its name is spelled differently.

# %%
# Use a photo in another folder
# -----------------------------
#
# You don't have to move a photo to use it. A *full path* lists every folder on
# the way to the file, so it works from any working folder. The examples below
# belong to a student named Sam. Use the path of your own photo instead.
#
# **On Windows**, right-click the photo in File Explorer and choose *Copy as
# path*. In your code, type the letter ``r`` and paste the path right after it. The
# path already has quotation marks around it.
#
# .. code-block:: python
#
#    photo = r"C:\Users\Sam\Pictures\my_photo.jpg"
#    fig, ax = memes.meme(photo, "did you say", "exam tomorrow")
#
# Python normally gives the backslash, ``\``, a special meaning. The ``r`` turns
# that off. You can also leave out the ``r`` and write forward slashes:
# ``"C:/Users/Sam/Pictures/my_photo.jpg"``.
#
# **On a Mac**, right-click the photo in Finder and hold down the Option key. Then
# choose *Copy "my_photo.jpg" as Pathname*. Paste the path between quotation
# marks.
#
# .. code-block:: python
#
#    photo = "/Users/sam/Pictures/my_photo.jpg"
#    fig, ax = memes.meme(photo, "did you say", "exam tomorrow")

# %%
# Use a picture from the web
# --------------------------
#
# ``meme()`` can take the web address of a picture, also called its *URL*. The
# one below leads to a photo of a cup of coffee.

# sphinx_gallery_alt_text = "A small cup of coffee on a red saucer. The captions say 'one coffee' and 'five chapters to read'."
url = "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/coffee.png"

fig, ax = memes.meme(url, "one coffee", "five chapters to read")

# %%
# Use the address of the picture itself, not of the page it appears on. In most
# browsers you can right-click a picture and choose *Copy Image Address* or *Copy
# Image Link*. Some websites don't let programs download their pictures. If you
# get an error, save the picture next to your code instead.

# %%
# Add more captions
# -----------------
#
# A template has a fixed number of captions, but your own photo takes as many as
# you like. Three or more are spread evenly from top to bottom.

# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. The captions say 'Monday', 'Tuesday', 'Wednesday' and 'still Wednesday', spread from top to bottom."
fig, ax = memes.meme("my_photo.jpg", "Monday", "Tuesday", "Wednesday", "still Wednesday")

# %%
# The captions cover more of the photo now. Long captions also become smaller,
# because each one has less space.

# %%
# Add an emoji
# ------------
#
# A caption can hold emoji. Type or paste them inside the quotation marks, like any
# other letter.

# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. The captions say 'two days left', with a laughing emoji, and 'zero pages read'."
fig, ax = memes.meme("my_photo.jpg", "two days left 😂", "zero pages read")

# %%
# The emoji come from a font on the computer that runs your code, so yours can look
# different. Without a color emoji font, they have only one color, and a few may be
# empty boxes.
#
# Letters of other alphabets work in the same way, as in ``"привет"`` or
# ``"こんにちは"``.

# %%
# Write above the photo
# ---------------------
#
# A whole sentence is hard to read on top of a photo. Add ``layout="top"`` to write
# it in a white bar above the photo instead. The bar grows to fit your text.

# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. In a white bar above it, black text says 'When the professor says the exam is easy and everyone else in the room laughs'."
fig, ax = memes.meme(
    "my_photo.jpg",
    "When the professor says the exam is easy and everyone else in the room laughs",
    layout="top",
)

# %%
# Text in the bar is black, and it keeps your own capital letters. It covers no
# part of the photo.

# %%
# Before you share
# ----------------
#
# If your photo shows other people, ask for their permission before you share the
# meme. Most pictures on the web are protected by copyright, even when the page
# doesn't say so, and adding captions doesn't change that. The two photos in this
# lesson, by Stefan van der Walt and Rachel Michetti, are free for anyone to use
# because the photographers released them under a license called CC0.

# %%
# The complete code
# -----------------
#
# This block makes a meme from the sample photo and saves it in a new file. The
# photo itself doesn't change.

# sphinx_gallery_thumbnail_number = -1
# sphinx_gallery_alt_text = "A tabby cat stares to one side with wide eyes. The captions say 'when the group chat' and 'goes quiet before the deadline'."
import memeplotlib as memes

fig, ax = memes.meme(
    "my_photo.jpg",
    "when the group chat",
    "goes quiet before the deadline",
    savefig="my_photo_meme.png",
)

# %%
# If something went wrong
# -----------------------
#
# Look at the last line of the error message.
#
# * **Template image file not found: my_photo.jpg** means that the photo is not in
#   the working folder, or that its name is different. Compare capital letters too:
#   in Colab, ``my_photo.JPG`` and ``my_photo.jpg`` are two different files.
# * **Template 'my_photo' not found** means that the ending of the file name is
#   missing. Write ``my_photo.jpg``.
# * **is not a picture that memeplotlib can read** often means that the photo is in
#   the HEIC format that many iPhones use. Open the photo in a photo app and export
#   a copy as JPEG. Version 1.0.0 says **cannot identify image file** or
#   **Template 'my_photo.HEIC' not found** instead.
# * **SyntaxError: (unicode error)** means that a Windows path is missing the ``r``
#   in front of it.
# * **Only two of your captions appear**, or **an emoji is an empty box**: your
#   memeplotlib may be too old for this lesson. Run
#   ``pip install --upgrade memeplotlib``. In a notebook, write ``%`` in front of
#   that line and restart the notebook afterward.
#
# The page `Fixing Common Errors <https://brianckeegan.github.io/memeplotlib/common_errors.html>`_
# explains the first three under "Templates and photos", along with other messages.
#
# Next
# ----
#
# The next lesson puts captions on a chart that you draw with Python:
# `Add a caption to your own chart <https://brianckeegan.github.io/memeplotlib/lessons/plot_4_your_chart.html>`_
