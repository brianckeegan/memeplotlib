API Conventions
================

Wait, it's all matplotlib? Always has been. memeplotlib follows the conventions of the
scientific Python stack — :mod:`matplotlib`, :mod:`numpy`, :mod:`pandas`,
:mod:`seaborn`. If you write a new public function or method, match these patterns so
the library feels native to anyone coming from those tools.

The ``ax=None`` pattern
------------------------

Public rendering functions accept an optional ``ax`` keyword argument.
If ``None`` (the default), they create a new ``Figure``/``Axes``. If
provided, they render onto the supplied ``Axes``.

.. code-block:: python

   import matplotlib.pyplot as plt
   import memeplotlib as memes

   fig, ax = plt.subplots()
   memes.meme("stonks", "", "stonks", ax=ax)  # renders into ax

This mirrors :mod:`seaborn` and :func:`pandas.DataFrame.plot`. A supplied
``Axes`` belongs to the caller: never change its figure's margins, size or
layout.

Return ``(Figure, Axes)``, do not call ``plt.show``
----------------------------------------------------

:func:`~memeplotlib.meme` returns ``(fig, ax)`` so the caller can
continue customizing or save the figure. ``show=False`` is the default —
matching matplotlib's idiom of explicit display. Pass ``show=True`` if
you want auto-display in a script.

.. code-block:: python

   fig, ax = memes.meme("xy", "return", "the figure")
   ax.set_title("annotated by the caller", fontsize=10)
   fig.savefig("figure.png", dpi=200)

Forward ``**kwargs`` to ``Axes.text``
--------------------------------------

:func:`~memeplotlib.memify` and the ``backend="matplotlib"`` path of
:func:`~memeplotlib.meme` accept extra ``**kwargs`` that are passed
through to :meth:`matplotlib.axes.Axes.text` for each rendered caption. This lets you tweak ``alpha``, ``rotation``, ``zorder``,
or any other matplotlib text parameter without library-side support:

.. code-block:: python

   memes.meme("fry", "not sure if rotated", "or my neck hurts",
              rotation=15, alpha=0.8, backend="matplotlib")

Under ``backend="auto"``, passing any ``**text_kwargs`` selects the
matplotlib backend, the only renderer that draws with ``Axes.text``.
Neither memegen nor Pillow has an equivalent, so an explicit
``backend="memegen"`` or ``backend="pillow"`` ignores them and emits a
``UserWarning``.

Backends
---------

memeplotlib ships three rendering backends:

``"memegen"``
    Build a memegen rendering URL via
    :func:`~memeplotlib.build_memegen_url` and ``imshow`` the response.
    Honors every memegen parameter — ``font``, ``color``, ``style``,
    ``template_style``, ``width``, ``height``, ``layout``, ``background``,
    ``overlays``, ``extension``.

``"pillow"``
    Download the blank, draw captions client-side with
    ``PIL.ImageDraw``. Honors per-line ``fontsize``, custom
    outlines, and per-line overrides via :meth:`memeplotlib.Meme.line`.

``"matplotlib"``
    Legacy: draw captions with :meth:`matplotlib.axes.Axes.text` plus
    :class:`matplotlib.patheffects.Stroke`. Forwards ``**kwargs`` to ``Axes.text``.

The default ``"auto"`` selects ``"memegen"`` for memegen-catalog
templates with no client-only knobs, and ``"pillow"`` otherwise.
Passing any of ``fontsize``, a non-default ``outline_color`` /
``outline_width``, or per-line overrides forces Pillow under ``auto``, and so do
characters that memegen can't draw and ``layout="top"``;
passing ``**text_kwargs`` selects ``"matplotlib"``. An outline customized
through ``config`` counts as non-default too. A per-call option that the
chosen backend can't apply is ignored with a ``UserWarning``, never
silently. See :doc:`url_construction` for the URL grammar.

``rc_context`` for scoped config overrides
-------------------------------------------

The :data:`~memeplotlib.config` mapping is RcParams-style. For
short-lived overrides, use :func:`~memeplotlib.rc_context` — same shape
as :func:`matplotlib.rc_context`:

.. code-block:: python

   with memes.rc_context({"font": "comic", "color": "yellow"}):
       memes.meme("remembers", "remember my old style", "rc_context does")
   # config is restored on block exit

Setting ``config["..."] = ...`` mutates the singleton globally; use
``rc_context`` whenever you don't want that.

NumPy-format docstrings
------------------------

Every public function uses NumPy-format docstrings:

.. code-block:: python

   def meme(template, *lines, ax=None, font=None, **text_kwargs):
       """Render an image-macro meme.

       Parameters
       ----------
       template : str
           Memegen template ID, file path, or URL.
       *lines : str
           Caption lines.
       ax : matplotlib.axes.Axes, optional
           Render onto this axes. If None, a new figure is created.
       **text_kwargs
           Forwarded to :meth:`Axes.text`.

       Returns
       -------
       fig : matplotlib.figure.Figure
       ax : matplotlib.axes.Axes
       """

The docs use :mod:`numpydoc` (not ``napoleon``). Run
``numpydoc lint src/memeplotlib/_api.py`` (or another file) to check.

Writing for beginners
----------------------

These rules cover the tutorial in ``docs/gallery/tutorial/`` and the beginner pages of the
user guide.

* **Reader.** A student who has run notebook cells and used variables, lists
  and functions, but not matplotlib. Error messages can stop them.
* **Goal.** Make a good meme. Explain a Python idea only when the next step
  needs it, in a sentence or two.
* **Voice.** A calm textbook: "In this section you will create an image macro.
  The ``meme()`` function takes a template name followed by the text for each
  caption." The first paragraph is the exception; see "Choosing memes for the docs"
  below.
* **One new idea per code block.** Each block runs as written. Its result
  follows, and then a sentence on what changed.
* **Define a term where it first appears**: template, caption, argument, file
  path, figure, axes.
* **Notebooks first.** Then say what differs in a script.
* **Leave out** backends, caching, API keys, ``rc_context`` and URL building.
  Link to the advanced pages instead.
* **Alt text on every image**, and no exercises.

Choosing memes for the docs
----------------------------

These rules cover every page, the example gallery and the docstrings.

* **Jokes about Python**, above all matplotlib, and also NumPy, pandas, SciPy and
  scikit-learn. A student who has used them for a few weeks should understand a joke
  without an explanation.
* **One reference per page, in the first paragraph.** Steps, headings, links and error
  messages stay plain. A reader who misses the joke must not miss any information.
* **A new meme for each example.** Repeat one only where the examples build on each other
  or compare options. Use a template on three or four pages at most. Buzz Lightyear
  belongs to the README, the home page and the first part of the tutorial.
  ``tests/test_docs_templates.py`` counts them.
* **Well-known and safe for any classroom.** Leave out politicians, alcohol, smoking,
  memes that make fun of a group of people and memes that hate groups have used.
* **The sample photo** of the tutorial and the user guide is the empty picture of a meme.
  The build downloads it, because we can't license a copy (``docs/tools/sample_photo.py``).

Writing a part of the tutorial
-------------------------------

Each part is a Python file, ``docs/gallery/tutorial/plot_<number>_<name>.py``. sphinx-gallery
runs it and builds a page, a notebook and a script from it. The parts appear in
file name order. ``docs/gallery/tutorial/plot_1_first_meme.py`` shows everything below.

Give every part this outline:

1. What you will make, with the finished picture
2. What you need
3. The steps, one section each
4. The complete code, in one block
5. If something went wrong
6. Next

**Text and code.** The docstring at the top holds the title and the first
section. After it, a ``# %%`` line starts a block of text, written as comments,
and the code below the comments is the next cell. "The complete code" repeats
the imports, so that a reader can copy that block alone.

**Formatting.** Notebooks understand only part of reStructuredText: headings,
bold, italics, lists, links, ``code`` in double backticks, and the
``code-block``, ``note``, ``warning`` and ``image`` directives. Roles such as ``:func:`` and ``:doc:``
show up as raw text, so write a plain ``meme()`` instead.

**Links to other pages.** Write the full address on one line, without an
``#anchor``, and with a single underscore at the end:

.. code-block:: rst

   # Read the `user guide <https://brianckeegan.github.io/memeplotlib/user_guide.html>`_

It works in the notebook. On the site it becomes an internal link, and the build
fails if the page doesn't exist.

**The finished picture.** Make "The complete code" the last block that draws
anything, and put ``# sphinx_gallery_thumbnail_number = -1`` inside it. Then
show the small version of that picture in the docstring:

.. code-block:: rst

   .. image:: /tutorial/images/thumb/sphx_glr_plot_1_first_meme_thumb.png
      :alt: Describe the picture here, on one line and without double quotes.

**Other pictures.** The build adds the figure that each code block draws, so
draw one figure per block and don't commit pictures of the results. Assign the
result, as in ``fig, ax = memes.meme(...)``, or the page and the notebook also
print it as text.

**Alt text.** Memes use the description that memeplotlib generates, or the
``alt_text`` you pass. A plain matplotlib chart has none, and that fails the
build. Add a comment inside its code block; readers of the page and the notebook
don't see it. The comment also replaces a generated description that says too
little, for example after :func:`~memeplotlib.memify`:

.. code-block:: python

   # sphinx_gallery_alt_text = "Bar chart of hours slept. Friday is the lowest, at 4 hours."
   bars = ax.bar(days, hours)

**Notebook and script.** Write the main text for a notebook. Put what differs in
a script in a ``note`` that begins with ``**In a script:**``. Every notebook
starts with a cell that installs memeplotlib, so don't add one.

**Saved files.** Code runs inside ``docs/gallery/tutorial/``. Save pictures there as ``.png``,
which git ignores.

**Preview one part**, in a few seconds, without running the others:

.. code-block:: bash

   sphinx-build -D sphinx_gallery_conf.filename_pattern=plot_2 docs docs/_build

Then open ``docs/_build/tutorial/`` in a browser. Before committing, run the full
build, ``sphinx-build -W docs docs/_build``. It skips parts that haven't
changed; delete ``docs/tutorial/`` to run them all again. Run the part as a script as well, and open its notebook,
``docs/tutorial/plot_<number>_<name>.ipynb``.

**Failures.** The tutorial uses the live memegen service, and any error in it or in an
example fails the build. ``docs/conf.py`` says what to do during an outage.

Test conventions
-----------------

* All network calls are mocked. The autouse ``_block_real_network``
  fixture in ``tests/conftest.py`` disables real TCP sockets. Tests
  using :mod:`pytest_httpserver` opt out via
  ``@pytest.mark.allow_network``.
* Tests draw with the default backend. Use the ``matplotlib_backend`` fixture to
  look at the text objects of a figure, and the ``memegen`` fixture for a stand-in
  service that knows the ``buzz`` template.
* A warning that a test doesn't expect is an error.
* ``tests/test_docstrings.py`` runs the examples in the docstrings.
* Image-comparison tests use :mod:`pytest_mpl`. Baselines live in
  ``tests/baseline/``. Regenerate with
  ``pytest --mpl-generate-path=tests/baseline``. Tests of Pillow captions use the
  ``basic_layout`` fixture, because Pillow places letters differently where the raqm
  library is missing.
* ``tests/test_boundaries.py`` holds unusual input: exact limits, wrong objects and
  damaged files. ``tests/test_random_captions.py`` lets Hypothesis invent
  captions, the same ones in every run.
* Mocked HTTP responses use the :mod:`responses` library; for retry or
  timeout behavior that ``responses`` cannot model, use
  :mod:`pytest_httpserver`.
