Fixing Common Errors
====================

This is fine. Everyone gets errors, and every error on this page has a fix. These are
the problems students meet most often with memeplotlib. Each entry shows the message,
explains what it means, and gives a fix.

A Python error can fill the whole screen, but you only need a small part of
it. Start at the last line: it names the kind of error and says what went
wrong. Then look further up for a line of your own code, which shows where it
happened.

In a script, the last line may begin with a longer name, such as
``memeplotlib._template.TemplateNotFoundError``. It is the same error as
``TemplateNotFoundError``.

A *warning* is milder than an error. Python prints it and keeps going, so you
still get your meme, but it may not look the way you expected.

The examples on this page expect this line at the top of your code:

.. code-block:: python

   import memeplotlib as memes

In the messages below, ``...`` stands for text that differs from one computer
to the next, or that is too long to show here.

.. contents:: Find your message
   :local:
   :depth: 2
   :backlinks: none

Installing and importing
------------------------

.. _err-module-not-found:

No module named 'memeplotlib'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ModuleNotFoundError: No module named 'memeplotlib'

The Python that is running your code does not have memeplotlib. A computer
often has more than one Python, so you may have installed memeplotlib into a
different one.

In a notebook, run this in a cell. It installs memeplotlib into the Python
that the notebook uses:

.. code-block:: none

   %pip install memeplotlib

For a script, use the same ``python`` command to install memeplotlib and to
run your file:

.. code-block:: bash

   python -m pip install memeplotlib
   python my_meme.py

If you type ``python3`` or ``py`` to run your scripts, use that word in both
commands.

.. _err-python-too-old:

Requires a different Python version
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ERROR: Ignored the following versions that require a different python version: ...
   ERROR: No matching distribution found for memeplotlib

memeplotlib 1.0 needs Python 3.11 or newer. On an older Python you may see
the lines above, or no error at all: ``pip`` on Python 3.10 quietly installs
an older memeplotlib instead.

This shows which Python is running your code:

.. code-block:: python

   import sys

   print(sys.version)

If the number is lower than 3.11, install a newer Python from
`python.org <https://www.python.org/downloads/>`_. Then install memeplotlib
again with the new Python.

.. _err-file-named-memeplotlib:

Module 'memeplotlib' has no attribute 'meme'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The message depends on your version of Python. It looks like one of these:

.. code-block:: text

   AttributeError: module 'memeplotlib' has no attribute 'meme' ...
   AttributeError: partially initialized module 'memeplotlib' has no attribute 'meme' ...

One of your own files is probably named ``memeplotlib.py``. When you write
``import memeplotlib``, Python finds your file first and never reaches the
real library.

Give your file another name, such as ``my_meme.py``. If you are using a
notebook, restart it afterward, because it remembers the file it imported. In
Jupyter, choose *Restart* in the *Kernel* menu.

.. _err-old-version:

Module 'memeplotlib' has no attribute 'grid'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   AttributeError: module 'memeplotlib' has no attribute 'grid'

The message may name ``gallery`` or ``preview`` instead. Your memeplotlib is older
than these functions. An old version may also say that an option does not exist,
such as ``make_room``.

Install the newest version. In a notebook, run this in a cell, and then restart the
notebook:

.. code-block:: none

   %pip install --upgrade memeplotlib

For a script, run this in a terminal:

.. code-block:: bash

   python -m pip install --upgrade memeplotlib

This shows which version you have:

.. code-block:: python

   print(memes.__version__)

.. _err-name-not-defined:

Name 'memes' is not defined
~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   NameError: name 'memes' is not defined

Python has not run the line that loads memeplotlib. Put it at the top of your
script, or run it in a cell of your notebook. You need to run it again each time
you restart the notebook:

.. code-block:: python

   import memeplotlib as memes

If the message names a template or a word from your caption, such as ``doge``, the
quotation marks around that word are missing. Write ``"doge"``.

.. _err-no-internet:

Max retries exceeded
~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ConnectionError: HTTPSConnectionPool(host='api.memegen.link', port=443): Max retries exceeded with url: ...

memeplotlib could not reach the website that supplies the meme templates.
Usually the computer is not connected to the internet. A school or office
network may also block the site.

Check that you can open https://api.memegen.link in a web browser, then run
your code again. If the page does not open, try another network.

Two things work without the internet: putting captions on your own photo, and
putting them on your own chart.

Nothing appears
---------------

.. _err-nothing-appears:

The script runs but shows no picture
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

There is no message, because nothing went wrong. A notebook shows the meme
under the cell by itself. A script makes the meme but does not show it until
you ask.

To open the meme in a window, add ``show=True``:

.. code-block:: python

   import memeplotlib as memes

   memes.meme("scc", "scripts are not notebooks", "I forgot show=True", show=True)

The script waits until you close the window.

To save the meme as a picture file, add ``savefig=`` and a file name:

.. code-block:: python

   memes.meme("scc", "scripts are not notebooks", "I forgot savefig",
              savefig="my_meme.png")

This does not print anything either. Look for ``my_meme.png`` in the folder
where you ran the script.

.. _err-nothing-in-notebook:

A chart from an earlier cell does not appear
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

There is no message here either. A notebook shows a chart once, under the cell
that draws it. If you add the caption in a later cell, the notebook does not
show the chart again by itself.

Write the name of the figure on a line of its own at the end of the later cell:

.. code-block:: python

   fig = memes.memify(fig, "errors this week")
   fig

If the picture appears but the chart is missing, the figure probably came from
``plt.gcf()``. That starts a new, empty figure when the chart is in an earlier
cell. Put ``plt.gcf()`` in the same cell as the chart.

Templates and photos
--------------------

.. _err-template-not-found:

Template 'distracted boyfriend' not found
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TemplateNotFoundError: Template 'distracted boyfriend' not found. Did you mean 'db' (Distracted Boyfriend)?

A *template* is the picture a meme is built on. Each one has a short name
called an ID, and that is what :func:`~memeplotlib.meme` needs. The ID is
often not the name people use for the meme.

If the message suggests a template, use the ID it gives. Otherwise, search for a
word from the name to find the ID:

.. code-block:: python

   import memeplotlib as memes

   for template in memes.TemplateRegistry().search("boyfriend"):
       print(template["id"], "-", template["name"])

This prints ``db - Distracted Boyfriend``, so the ID is ``db``:

.. code-block:: python

   memes.meme("db", "a new library", "me", "matplotlib")

Capital letters matter too: ``"doge"`` works and ``"Doge"`` does not.

.. _err-photo-not-found:

Template image file not found
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   FileNotFoundError: Template image file not found: my_photo.jpg

Python looked for your photo and did not find it. When you give only a file
name, Python looks in one place, called the *working folder*. For a notebook,
that is normally the folder the notebook is in. For a script, it is the
folder you ran the script from.

This shows the working folder and the files in it:

.. code-block:: python

   import os

   print(os.getcwd())
   print(os.listdir())

If your photo is not in the list, move it into that folder. You can also
write out where the photo is:

.. code-block:: python

   memes.meme("photos/my_photo.jpg", "I have no idea", "where my file is")

If the photo is in the list, compare the spelling, including capital letters
and the ending. On Windows, write folder names with ``/`` rather than ``\``.

.. _err-photo-no-extension:

Template 'my_photo' not found
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TemplateNotFoundError: Template 'my_photo' not found. Search with memeplotlib.TemplateRegistry().search('my_photo') or `memeplotlib search my_photo`.

The ending of the file name is missing. Without an ending such as ``.jpg``
or ``.png``, memeplotlib takes the name for a template ID.

Write the whole file name:

.. code-block:: python

   memes.meme("my_photo.jpg", "I have no idea", "where my file is")

Your computer may hide the endings of file names. ``print(os.listdir())``,
shown in the entry above, prints them in full.

.. _err-photo-heic:

Not a picture that memeplotlib can read
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   UnidentifiedImageError: 'my_photo.HEIC' is not a picture that memeplotlib can read. Save it as a PNG or JPEG file, and use that file.
   UnidentifiedImageError: 'my_photo.jpg' is not a picture that memeplotlib can read. Save it as a PNG or JPEG file, and use that file.

memeplotlib 1.0.0 says ``cannot identify image file`` or ``Template 'my_photo.HEIC'
not found`` instead.

Most often the file is a HEIC photo, a format that many phones use.
Changing the ending of the file name to ``.jpg`` does not help, because the
photo inside the file is still HEIC.

Open the photo in a photo app and save or export a copy as JPEG. Then use the
copy:

.. code-block:: python

   memes.meme("my_photo.jpg", "I have no idea", "where my file is")

Captions
--------

.. _err-caption-list:

Each caption must be its own argument
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: Each caption must be its own argument, but one is a list. Write "first", "second" without brackets, or put a star before the list's name: *captions.

memeplotlib 1.0.0 says ``'list' object has no attribute 'upper'`` instead.

The captions were given as a list, as in
``memes.meme("fry", ["not sure if fig", "or ax"])``. memeplotlib needs each
caption on its own, with commas between them and no square brackets:

.. code-block:: python

   memes.meme("fry", "not sure if fig", "or ax")

If your captions are already in a list, put a star in front of its name. The
star hands over the items one by one:

.. code-block:: python

   captions = ["not sure if fig", "or ax"]
   memes.meme("fry", *captions)

.. _err-caption-number:

Each caption must be text
~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: Each caption must be text, but one is 5 (int). Put it in quotation marks or use str().

memeplotlib 1.0.0 says ``'int' object has no attribute 'upper'`` instead.

One caption is a number, and memeplotlib expects text. The message shows the
number. ``int`` means a whole number, and ``float`` means a number with a
decimal point.

Put quotation marks around the number, or turn it into text with ``str()``:

.. code-block:: python

   memes.meme("days-without", "5", "0", "a colorbar in the wrong place")

   record = 5
   memes.meme("days-without", str(record), "0", "a colorbar in the wrong place")

.. _err-too-many-captions:

Ignoring extra text
~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   UserWarning: Template 'winter' has 2 caption slot(s); ignoring extra text: 'and more legends'

This is a warning. The meme was made, but the template has fewer places for
text than the number of captions you wrote. The captions named at the end of
the message were left out.

Remove the extra captions, or choose a template with more places. This shows
how many places a template has:

.. code-block:: python

   print(memes.TemplateRegistry().get("winter").lines_count)

Your own photo takes any number of captions. If you see this warning for a photo,
your memeplotlib is too old. See :ref:`err-old-version`.

.. _err-missing-character:

None of your fonts has a character
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   UserWarning: None of your fonts has '🥹'; a box appears instead. Install a font that has it.

This is a warning. The meme was made, but no font on your computer can draw the
character that the message names. It is usually an emoji, or a letter of another
alphabet.

Use another character, or install a font that has it. The free `Noto fonts
<https://fonts.google.com/noto>`_ cover almost every alphabet. Restart your notebook
after you install a font.

If you see boxes but no warning, your memeplotlib is too old. See
:ref:`err-old-version`.

Colors, fonts and other options
-------------------------------

.. _err-unknown-color:

Unknown color specifier
~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ValueError: unknown color specifier: 'yelow'

memeplotlib does not know a color with this name. Usually the name is
misspelled:

.. code-block:: python

   memes.meme("yoda", "misspell the colors", "you must not", color="yellow")

You may also see a warning higher up. It has the same cause, so correcting
the color removes both:

.. code-block:: text

   UserWarning: memegen rejected the request ...

On a chart, the message for the same mistake is worded differently:

.. code-block:: text

   ValueError: 'yelow' is not a valid value for color...

matplotlib has a `list of color names
<https://matplotlib.org/stable/gallery/color/named_colors.html>`_ to choose
from.

.. _err-unknown-option:

meme() has no option 'colour'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: meme() has no option 'colour'. Did you mean 'color'?

The option in the message does not exist. Here the option is spelled ``color``,
without a *u*:

.. code-block:: python

   memes.meme("philosoraptor", "if color has no u", "who took it", color="red")

The description of :func:`~memeplotlib.meme` lists the options it accepts.

Version 1.0.0 says ``'Text' object has no property 'colour'`` instead. If that
message names an option from this site, such as ``make_room``, your memeplotlib is
too old. See :ref:`err-old-version`.

.. _err-unknown-style:

Invalid style
~~~~~~~~~~~~~

.. code-block:: text

   ValueError: Invalid style 'uppercase'. Must be one of: lower, none, upper

The ``style`` option decides whether captions are changed to capital letters.
It accepts only the three words in the message: ``"upper"`` for capitals,
``"lower"`` for small letters, and ``"none"`` to leave your text alone.

.. code-block:: python

   memes.meme("wonka", "so you like capitals", "tell me more", style="lower")

.. _err-font-not-found:

Font not found
~~~~~~~~~~~~~~

.. code-block:: text

   UserWarning: Font 'Papyrus' not found. Using the bundled Mona Sans Condensed Black font instead. Install 'Papyrus' for best results.

This is a warning. The font is not installed on your computer, so memeplotlib
used Mona Sans, a font that comes with it. The meme was made and is safe to use.

If you are happy with Mona Sans, there is nothing to fix. Otherwise, choose a
font from the ones on your computer. This prints their names:

.. code-block:: python

   from matplotlib import font_manager

   print(sorted(font_manager.get_font_names()))

Saving
------

.. _err-save-folder:

No such file or directory
~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   FileNotFoundError: [Errno 2] No such file or directory: ...

The message ends with the file you asked for, such as ``memes/my_meme.png``.
The folder in that name does not exist, and memeplotlib does not create
folders for you.

Create the folder first, then save:

.. code-block:: python

   from pathlib import Path

   Path("memes").mkdir(exist_ok=True)
   memes.meme("yuno", "folder", "y u no exist", savefig="memes/my_meme.png")

You can also leave out the folder and write ``savefig="my_meme.png"``.

.. _err-replace-picture:

Would replace your own picture
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ValueError: Saving as 'my_photo.jpg' would replace your own picture. Choose another file name.

The name after ``savefig=`` is the name of the photo that you put captions on.
Saving there would erase the photo without captions, so memeplotlib stops. Choose
another name:

.. code-block:: python

   memes.meme("my_photo.jpg", "I have no idea", "where my file is",
              savefig="my_photo_meme.jpg")

.. _err-save-format:

Format 'docx' is not supported
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ValueError: Format 'docx' is not supported (supported formats: ...

The ending of the file name decides what kind of file is written, and a meme
can only be saved as a picture. ``.png`` is a good choice:

.. code-block:: python

   memes.meme("ackbar", "a chart in a docx file", "it's a trap", savefig="my_meme.png")

To use the meme in a document or a slide, save it as a PNG file and insert
that picture.

Several memes in one picture
----------------------------

.. _err-grid-brackets:

grid() takes 1 positional argument
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: grid() takes 1 positional argument but 2 were given

:func:`~memeplotlib.grid` needs one list with all the memes in it. Put square
brackets around them:

.. code-block:: python

   memes.grid([
       ("yodawg", "yo dawg I heard you like plots", "so I put subplots in your plot"),
       ("oprah", "you get a subplot", "everybody gets a subplot"),
   ])

.. _err-grid-tuple:

Each meme must be a Meme or a tuple
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: Each meme must be a Meme or a tuple such as ("buzz", "top", "bottom"), not 'buzz'.

The list holds a piece of text where a meme should be. Put parentheses around each
meme, with its template and its captions inside, as in the example above. The
square brackets go around all of them.

.. _err-grid-comma:

'tuple' object is not callable
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: 'tuple' object is not callable

A comma is missing between two memes in the list. Every closing parenthesis inside
the square brackets needs a comma after it, as in the example above.

Charts
------

.. _err-needs-a-figure:

The first argument must be a figure (fig)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   TypeError: The first argument must be a figure (fig), but it is the text 'so many errors'. Write the captions after it.
   TypeError: The first argument must be a figure (fig), not matplotlib.pyplot. Write fig = plt.gcf() to get the figure.

:func:`~memeplotlib.memify` writes on a figure that you already have, so it needs the
figure first and the captions after it:

.. code-block:: python

   import matplotlib.pyplot as plt

   plt.bar(["Mon", "Tue", "Wed"], [1, 2, 4])
   fig = plt.gcf()
   fig = memes.memify(fig, "so many errors", make_room=True)

``plt.gcf()`` gets the figure of the chart you just drew. Run it in the same cell as
the chart. If you made the chart with ``fig, ax = plt.subplots()``, you have ``fig``
already.

.. _err-pass-the-figure:

Pass the figure (fig), not one of its charts (ax)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   ValueError: make_room and layout='top' change the whole figure. Pass the figure (fig), not one of its charts (ax).

You gave :func:`~memeplotlib.memify` the chart, ``ax``, together with
``make_room=True`` or ``layout="top"``. These options need the whole picture, so
write ``fig`` instead:

.. code-block:: python

   import matplotlib.pyplot as plt

   fig, ax = plt.subplots()
   ax.plot([8, 7, 6, 4, 2])
   fig = memes.memify(fig, "my patience", make_room=True)

To write on just one chart of several, keep ``ax`` and leave out the option.

.. _err-closed-figure:

'FigureCanvasBase' object has no attribute 'get_renderer'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   AttributeError: 'FigureCanvasBase' object has no attribute 'get_renderer'

Your memeplotlib is version 1.0.0. That version cannot add a caption to a chart
that you drew in an earlier notebook cell, or to one you have already shown
with ``plt.show()``.

Draw the chart and add the caption in the same cell, before any
``plt.show()``.

Newer versions do not have this problem. See :ref:`err-old-version`.
