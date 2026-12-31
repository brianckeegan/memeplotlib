User Guide
==========

Use this guide to look up how to do one thing. Each section is short, and you
can read them in any order. If you are new to memeplotlib, start with the first
part of the tutorial, :doc:`tutorial/plot_1_first_meme`. If you get an error message, see
:doc:`common_errors`.

This guide describes the newest version of memeplotlib. If a function or an option
does not work for you, update yours first. See :ref:`err-old-version`.

.. contents:: On this page
   :local:
   :depth: 1
   :backlinks: none

.. _functional-api:

Before you start
----------------

Every example on this page needs this line first. Run it once in a notebook,
or put it at the top of a script:

.. code-block:: python

   import memeplotlib as memes

Most memes are then one line. You call the :func:`~memeplotlib.meme` function
and give it a picture, followed by the words to write on it:

.. code-block:: python

   fig, ax = memes.meme("buzz", "homework", "homework everywhere")

``fig`` and ``ax`` hold the finished meme. You can ignore them until a section
below uses them.

In a notebook, the meme appears under the cell. A script shows nothing until
you ask. Add ``show=True`` to open the meme in a window:

.. code-block:: python

   fig, ax = memes.meme("buzz", "homework", "homework everywhere", show=True)

.. _template-discovery:

Choose a template
-----------------

A *template* is the picture a meme is built on. Each one has a short name,
called its *ID*, and you write the ID first when you make a meme.

To find an ID, search for a word:

.. code-block:: python

   for template in memes.TemplateRegistry().search("boyfriend"):
       print(template["id"], "-", template["name"])

This prints ``db - Distracted Boyfriend``, so the ID is ``db``. Small spelling
mistakes in the word are fine:

.. code-block:: python

   fig, ax = memes.meme("db", "a new hobby", "me", "my homework")

.. image:: _static/examples/ug_template.png
   :alt: Distracted Boyfriend meme: a man labeled "me" turns to look at a woman labeled "a new hobby", while his girlfriend, labeled "my homework", stares at him
   :width: 400px

To see pictures of the templates instead, use :func:`~memeplotlib.gallery`. The
ID is above each picture:

.. code-block:: python

   fig, axes = memes.gallery("cat")

.. image:: _static/examples/ug_gallery.png
   :alt: Six pictures of cats in two rows. Above each one is its ID and its name, such as "grumpycat" and Grumpy Cat
   :width: 600px

It shows up to 12 templates. Add ``limit=40`` to see more, and leave out the word
to see templates of every kind.

You can also open the `memegen example page
<https://api.memegen.link/examples>`_. memegen is the free website that
supplies them. In the address of each picture, the ID comes right after
``/images/``. The page is not written for classrooms, and a few of the jokes are
for adults.

If Python says that a template was not found, see
:ref:`err-template-not-found`. For more ways to search, see
:doc:`advanced/templates`.

Write the captions
------------------

A *caption* is a piece of text on the meme. Write each caption in quotation
marks after the ID, with commas between them.

Templates differ in how many captions they take and where each one goes. This
prints ``3``, the number for ``db``:

.. code-block:: python

   print(memes.TemplateRegistry().get("db").lines_count)

If you are not sure which caption goes where, use
:func:`~memeplotlib.preview`. It shows the template with numbers in place of the
captions, next to a finished example:

.. code-block:: python

   fig, axes = memes.preview("gb")

.. image:: _static/examples/ug_preview.png
   :alt: Galaxy Brain twice, four brains that glow brighter from top to bottom. On the left, the numbers 1 to 4 are beside the brains. On the right, an example says "who", "whom", "whom'st" and "whomst'd"
   :width: 600px

The examples come from memegen, and a few are not written for classrooms.

If you write more captions than the template has places, the extra ones are left
out and you see a warning. Your own pictures take any number of captions.

Skip a caption
~~~~~~~~~~~~~~

To leave a place empty, write ``""``, two quotation marks with nothing between
them. This template has a place at the top and a place at the bottom, and only
the bottom one is used:

.. code-block:: python

   fig, ax = memes.meme("fine", "", "exam week")

.. image:: _static/examples/ug_skip_caption.png
   :alt: This Is Fine meme: a dog sits calmly in a burning room. The only caption, at the bottom, says "exam week"
   :width: 300px

Keep your own capital letters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Captions are changed to capital letters. To keep them as you typed them, add
``style="none"``:

.. code-block:: python

   fig, ax = memes.meme("fry", "Not sure if the class is easy",
                        "Or if I missed something", style="none")

.. image:: _static/examples/ug_own_capitals.png
   :alt: Fry from Futurama squints with suspicion. The captions keep their lowercase letters: "Not sure if the class is easy" and "Or if I missed something"
   :width: 400px

``style="lower"`` changes everything to lowercase.

Use emoji and other alphabets
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Captions can hold emoji and letters of other alphabets:

.. code-block:: python

   fig, ax = memes.meme("my_photo.jpg", "exam week 😂", "удачи ♥")

.. image:: _static/examples/ug_emoji.png
   :alt: A tabby cat stares to one side with wide eyes. The captions say "exam week", with a laughing emoji, and "удачи", Russian for good luck, with a heart
   :width: 300px

If the font of the caption does not have a character, memeplotlib borrows it from
another font on your computer. If no font has it, a box appears in its place and
memeplotlib shows a warning. See :ref:`err-missing-character`.

On your own pictures, emoji are in color if your computer has a color emoji font.
On charts, they always have one color.

Write above the picture
~~~~~~~~~~~~~~~~~~~~~~~

Add ``layout="top"`` to put the captions in a white bar above the picture. They
cover nothing there, and the bar grows to fit them, so this suits longer
sentences:

.. code-block:: python

   fig, ax = memes.meme("my_photo.jpg",
                        "When the professor says the exam is easy "
                        "and everyone else in the room laughs",
                        layout="top")

.. image:: _static/examples/ug_bar.png
   :alt: A tabby cat stares to one side with wide eyes. In a white bar above it, black text says "When the professor says the exam is easy and everyone else in the room laughs"
   :width: 300px

Captions in a bar are black and keep your own capital letters. The options in
the next section can change both.

Change the font, color, outline and size
----------------------------------------

Add options after the captions. Each option has a name, an equals sign and a
value:

.. code-block:: python

   fig, ax = memes.meme("success", "thought it was due today",
                        "it is due next week",
                        color="yellow", font="comic")

.. image:: _static/examples/ug_color_font.png
   :alt: Success Kid meme with yellow, handwritten-looking captions: "thought it was due today" and "it is due next week"
   :width: 300px

You can use as many of these options as you like:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - What it changes
   * - ``color="yellow"``
     - The color of the letters, by name or by code, as in ``"#ff8800"``. matplotlib, the library memeplotlib is built
       on, has a `list of color names
       <https://matplotlib.org/stable/gallery/color/named_colors.html>`_.
   * - ``font="comic"``
     - The shape of the letters. Other names to try are ``"arial"``,
       ``"times"`` and ``"courier"``.
   * - ``outline_color="blue"``
     - The color of the line around each letter.
   * - ``outline_width=4``
     - The thickness of that line. It is normally 2.
   * - ``fontsize=40``
     - The height of the letters in *pixels*, the dots that make up a picture.
       Most templates are at least 600 pixels wide and 600 tall. A caption that
       does not fit is made smaller.

This meme uses four of them:

.. code-block:: python

   fig, ax = memes.meme("success", "thought it was due today",
                        "it is due next week",
                        color="yellow", outline_color="blue",
                        outline_width=4, fontsize=40)

.. image:: _static/examples/ug_outline_size.png
   :alt: The same Success Kid meme with smaller yellow captions, a thick blue outline and a narrower, bolder font
   :width: 300px

The letters in the two pictures have different shapes. When you change the
outline, the size or the capital letters, memeplotlib draws the captions in a
different way, and the font can change too.
:ref:`Why captions can look different <rendering-backends>` explains this.

Most fonts must be installed on your computer. If memeplotlib cannot find the
one you asked for, it shows a warning and uses its own font, Mona Sans. The
meme is still made. See :ref:`err-font-not-found`.

Use your own picture
--------------------

Write the name of a picture file in place of the template ID. Put the file in
the same folder as your notebook or script first:

.. code-block:: python

   fig, ax = memes.meme("my_photo.jpg", "did you say", "exam tomorrow")

.. image:: _static/examples/ug_own_picture.png
   :alt: A tabby cat stares to one side with wide eyes. The captions say "did you say" and "exam tomorrow"
   :width: 300px

Here, ``my_photo.jpg`` is a photo of a cat named Chelsea. Use the full name of
your own file, including the ending, such as ``.jpg`` or ``.png``.

If the picture is on a website, write its address instead, starting with
``https://``.

Two captions go at the top and at the bottom. If you write three or more, they
are spread evenly from top to bottom:

.. code-block:: python

   fig, ax = memes.meme("my_photo.jpg", "Monday", "Tuesday", "Wednesday", "Thursday")

.. image:: _static/examples/ug_four_captions.png
   :alt: A tabby cat stares to one side with wide eyes. The captions "Monday", "Tuesday", "Wednesday" and "Thursday" are spread from top to bottom
   :width: 300px

To choose the place of each caption yourself, see :ref:`moving-a-caption`.

The picture can also be something you already have in Python: a chart you made
with matplotlib, an image you opened with Pillow, or a NumPy array of pixels. Give
it to ``memes.meme`` without quotation marks:

.. code-block:: python

   from PIL import Image

   photo = Image.open("my_photo.jpg").rotate(180)
   fig, ax = memes.meme(photo, "my sleep schedule")

.. image:: _static/examples/ug_pillow.png
   :alt: The tabby cat upside down, with the caption "my sleep schedule"
   :width: 300px

The tutorial page :doc:`tutorial/plot_3_your_photo` goes through this step by step. If
Python cannot find your picture, see :ref:`err-photo-not-found`.

.. _memifying-existing-figures:

Caption a chart
---------------

Make the chart with matplotlib, then give it to
:func:`~memeplotlib.memify` with your caption:

.. code-block:: python

   import matplotlib.pyplot as plt

   fig, ax = plt.subplots()
   ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
   ax.set_title("Cups of coffee this week")
   fig = memes.memify(fig, "exam week", make_room=True)

.. image:: _static/examples/ug_chart_top.png
   :alt: Bar chart titled "Cups of coffee this week", rising from 1 on Monday to 7 on Friday, with the caption "exam week" above the title
   :width: 400px

``fig`` is the *figure*, the whole picture. ``ax`` is the *axes*, the chart
inside it.

``make_room=True`` makes the figure taller and writes the caption in the new
space. Without it, the figure keeps its size and the caption covers whatever is
under it. If you use ``fig.tight_layout()``, put it before ``memify``.

The first caption goes at the top and a second one goes at the bottom. To put a
single caption at the bottom, add ``position="bottom"``:

.. code-block:: python

   fig, ax = plt.subplots()
   ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
   ax.set_title("Cups of coffee this week")
   fig = memes.memify(fig, "exam week", position="bottom", make_room=True)

.. image:: _static/examples/ug_chart_bottom.png
   :alt: The same bar chart with the caption "exam week" below the days of the week
   :width: 400px

``position="center"`` writes the caption across the middle of the chart.

For a longer sentence, use ``layout="top"`` instead of ``make_room=True``. It
writes above the chart in a white bar, as it does for a photo:

.. code-block:: python

   fig, ax = plt.subplots()
   ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
   ax.set_title("Cups of coffee this week")
   fig = memes.memify(fig, "Nobody talk to me until I finish cup number seven",
                      layout="top")

.. image:: _static/examples/ug_chart_bar.png
   :alt: The same bar chart below a white bar, where black text says "Nobody talk to me until I finish cup number seven"
   :width: 400px

If your figure has several charts, you can caption just one. Give ``memify`` the
axes of that chart instead of the figure:

.. code-block:: python

   fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
   left.plot(["Mon", "Tue", "Wed", "Thu", "Fri"], [8, 7, 6, 4, 2])
   left.set_title("Hours of sleep")
   right.plot(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
   right.set_title("Cups of coffee")
   memes.memify(right, "this is fine")

.. image:: _static/examples/ug_one_chart.png
   :alt: Two line charts side by side. Hours of sleep fall from 8 to 2 without a caption. Cups of coffee rise from 1 to 7, with the caption "this is fine" at the top of that chart
   :width: 600px

The caption is on the chart itself here, because ``make_room`` and ``layout``
work only on a whole figure.

The options for font, color and outline work here too. In a script, add
``show=True`` to see the chart. You may see a message
that begins ``findfont: Failed to find font weight bold``. It is harmless.

If your chart was made with ``plt.bar()`` or with pandas, you may not have a
``fig``. Write ``fig = plt.gcf()`` in the same cell, after the chart, to get it.

The tutorial page :doc:`tutorial/plot_4_your_chart` goes through this step by step.

.. _rendering-onto-existing-axes:

Put several memes side by side
------------------------------

Use :func:`~memeplotlib.grid`. Write each meme in parentheses, starting with the
template, and put square brackets around them all:

.. code-block:: python

   fig, axes = memes.grid([
       ("buzz", "homework", "homework everywhere"),
       ("doge", "such study", "very tired"),
   ])

.. image:: _static/examples/ug_side_by_side.png
   :alt: Two memes side by side. Left: Buzz Lightyear with "homework" and "homework everywhere". Right: Doge with "such study" and "very tired"
   :width: 600px

There are two memes in a row. Add ``columns=3`` to change that, and
``savefig="my_memes.png"`` to save them in one file. To change the color or font
of one meme, use ``memes.Meme("doge", "such study", color="yellow")`` in place of
its parentheses.

A photo works too: write its file name first, as in
``("my_photo.jpg", "did you say", "exam tomorrow")``.

The tutorial page :doc:`tutorial/plot_5_several_memes` goes through this step by step.

Put a meme next to a chart
~~~~~~~~~~~~~~~~~~~~~~~~~~

Make a figure with several places in it. Draw the chart in one of them, and use
``ax=`` to put the meme in another:

.. code-block:: python

   import matplotlib.pyplot as plt

   fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
   left.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
   left.set_title("Cups of coffee this week")
   memes.meme("doge", "such study", "very tired", ax=right)
   right.set_aspect("equal")
   fig.tight_layout()

.. image:: _static/examples/ug_meme_and_chart.png
   :alt: Left: a bar chart of cups of coffee, rising from 1 on Monday to 7 on Friday. Right: Doge with "such study" and "very tired"
   :width: 600px

``plt.subplots(1, 2)`` makes one row with two places, which are called
``left`` and ``right`` here. ``figsize=(12, 5)`` is the width and height of
the whole figure in inches. A meme is stretched to fill its place, and
``right.set_aspect("equal")`` gives it back its own shape.
``fig.tight_layout()`` narrows the gaps.

In a script, add ``plt.show()`` at the end to open the window.

.. _global-configuration:

Use the same style for every meme
---------------------------------

Set the style once in ``memes.config``, and every meme you make afterward uses
it:

.. code-block:: python

   memes.config["color"] = "yellow"

   fig, ax = memes.meme("morpheus", "what if I told you",
                        "the answer is in the syllabus")

.. image:: _static/examples/ug_same_style.png
   :alt: Morpheus meme with yellow captions: "what if I told you" and "the answer is in the syllabus"
   :width: 400px

You can set ``"font"``, ``"outline_color"``, ``"outline_width"`` and
``"style"`` in the same way. Size is the exception: write ``fontsize=`` in each
meme.

To undo your changes, reset the settings:

.. code-block:: python

   memes.config.reset()

The settings also go back to normal when you restart the notebook or run the
script again. For one meme that should look different, write the option in that
meme, such as ``color="white"``. It is used instead of the setting.

For every setting, see :doc:`advanced/configuration`.

.. _object-oriented-api:

Build a meme one step at a time
-------------------------------

Use ``memes.Meme``, with a capital *M*, to start a meme and add captions to it
later:

.. code-block:: python

   my_meme = memes.Meme("buzz")
   my_meme.top("homework")
   my_meme.line(1, "homework everywhere", color="yellow")
   my_meme.show()

In a notebook, you can write ``my_meme`` on the last line of a cell instead of
``my_meme.show()``.

.. image:: _static/examples/ug_step_by_step.png
   :alt: Buzz Lightyear meme with the top caption "homework" in white and the bottom caption "homework everywhere" in yellow
   :width: 400px

The most common reason to do this is to give one caption its own look, as
``line()`` does here. Captions are numbered from 0, like the items in a list, so
number 1 is the second caption.

For a plain caption, use ``top()``, ``bottom()``, or ``text()`` with a number,
as in ``my_meme.text(2, "third caption")``. To save the meme, use
``my_meme.save("my_meme.png")``.

For everything else it can do, see :doc:`advanced/meme_class`.

Save and share
--------------

Add ``savefig=`` with a file name:

.. code-block:: python

   fig, ax = memes.meme("doge", "such study", "very tired",
                        savefig="my_meme.png")

.. image:: _static/examples/ug_saved.png
   :alt: Doge meme: "such study" and "very tired"
   :width: 300px

**Where the file goes.** It is saved in the folder your notebook is in. For a
script, it is the folder you ran the script from. A file that already has the
same name is replaced without asking, except the photo that you put captions on. If Python says there is no such file or
directory, see :ref:`err-save-folder`.

**File types.** The ending of the name decides the type. ``.png`` suits almost
everything. You can also use ``.jpg``, or ``.pdf`` for printing.

**A web app or an email.** Give ``savefig`` an open file, such as ``io.BytesIO()``,
to get the picture without a file on your computer.

**Several memes in one file.** Use ``memes.grid`` with ``savefig=``, as in
`Put several memes side by side`_.

**Moving pictures.** Many templates also exist as an animation. Ask for one with
``extension="gif"`` and save it with the ending ``.gif``:

.. code-block:: python

   fig, ax = memes.meme("buzz", "homework", "homework everywhere",
                        extension="gif", savefig="my_meme.gif")

Your notebook shows only the first picture of the animation. Open the file to see
it move. This works only for memes that the memegen website draws, as explained
in :ref:`Why captions can look different <rendering-backends>`.

**Sharper captions.** Add ``width=1200`` to ask for a picture 1200 pixels wide.
The letters get smoother edges, but the photo behind them stays the same. This
works only for memes that the memegen website draws, as explained in
:ref:`Why captions can look different <rendering-backends>`.

**Charts and memes side by side.** Save the whole figure when it is finished. A
higher ``dpi``, the number of dots per inch, gives a larger and sharper chart:

.. code-block:: python

   fig.savefig("my_chart.png", dpi=300)

.. _accessibility-alt-text:

Write a good description
------------------------

*Alt text* is a short description of a picture. People who cannot see the
picture hear it read aloud by their computer or phone. memeplotlib writes a
simple one for you, and you can replace it with ``alt_text=``:

.. code-block:: python

   fig, ax = memes.meme(
       "grumpycat", "surprise group project", "no",
       alt_text="Grumpy Cat frowns at the camera. The captions say "
                "'surprise group project' and 'no'.",
   )

.. image:: _static/examples/ug_alt_text.png
   :alt: Grumpy Cat frowns at the camera. The captions say 'surprise group project' and 'no'.
   :width: 300px

A good description says what the picture shows and repeats the words on it. One
or two sentences are enough. Do not write it all in capitals, because some
programs spell out words in capitals one letter at a time.

Write your own for a chart or your own photo. memeplotlib knows your captions,
but not what is in the picture.

For a figure with several memes, memeplotlib joins their descriptions.

To see the description, print it:

.. code-block:: python

   print(memes.get_alt_text(fig))

When you post a meme online, look for a box called *alt text* or *image
description* and paste the description there.

For how the description is stored in the file, see :doc:`advanced/alt_text`.

What happens behind the scenes
------------------------------

You do not need this section to make memes. It answers three questions that
come up often.

.. _rendering-backends:

Why captions can look different
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The memegen website draws most memes and sends you the finished picture.
Some things it cannot do:

* draw on your own pictures
* change the outline or the size of the letters
* use the fonts on your computer
* keep your lowercase letters
* write in alphabets such as Greek or Chinese, or symbols such as ♥
* fit the white bar of ``layout="top"`` to a long caption

For these, memeplotlib draws the captions on your computer instead. See
:doc:`advanced/backends`.

.. _caching:

Why the second time is faster
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

memeplotlib keeps a copy of each picture it downloads. If you make the same
meme again, it uses the copy. See :doc:`advanced/caching`.

.. _memegen-api-key:

What the small Memegen.link mark is
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

memegen puts its name in the bottom left corner of its pictures. It is part of
using the free service. See :doc:`advanced/api_key` for how to remove it.
