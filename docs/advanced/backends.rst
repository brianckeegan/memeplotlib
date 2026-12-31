Rendering Backends
==================

:func:`~memeplotlib.meme` and :class:`~memeplotlib.Meme` can draw captions
three ways. You rarely need to choose; the default ``backend="auto"``
picks for you:

``"memegen"``
    The memegen service renders the finished image server-side, matching
    memegen.link exactly. Used for memegen template IDs when you only set
    options memegen understands (``font``, ``color``, ``template_style``,
    ``width``, ``height``, and others in
    :doc:`/url_construction`).
``"pillow"``
    The blank template is downloaded and captions are drawn locally with
    Pillow. Used for your own images and URLs, and whenever you ask for
    something memegen can't do: an explicit ``fontsize``,
    ``outline_color`` or ``outline_width``, an outline changed in
    ``config``, a ``style`` other than ``"upper"``, a character that memegen
    leaves out (it has Latin letters, common symbols and emoji), a font memegen
    doesn't
    have, ``layout="top"`` without an option that only memegen has, or
    per-line styling with :meth:`Meme.line <memeplotlib.Meme.line>`.
``"matplotlib"``
    Captions are drawn as matplotlib text artists. Use it when you need
    extra :meth:`~matplotlib.axes.Axes.text` keyword arguments such as
    ``rotation`` or ``alpha``; passing one selects this backend.
    :func:`~memeplotlib.memify` always draws this way.

For example, with the default ``"auto"``:

.. code-block:: python

   import memeplotlib as memes

   # memegen draws this one.
   memes.meme("buzz", "memes", "memes everywhere", font="impact", width=600)

   # Your own image, and options memegen doesn't have, select Pillow.
   memes.meme("my_photo.jpg", "top", "bottom", fontsize=48,
              outline_color="red", outline_width=4)

   # So does styling a single line.
   memes.Meme("buzz").top("hi").line(1, "world", fontsize=72, color="yellow").render()

   # A keyword argument of Axes.text selects matplotlib.
   memes.meme("buzz", "rotated", rotation=15, alpha=0.8)

Pass ``backend=...`` to force one, or set ``config["backend"]`` to change
the default. ``"memegen"`` can only draw memegen templates; with your own
image it warns and uses Pillow. Options you pass that the chosen backend
can't apply (say, ``width`` with Pillow) are ignored with a
``UserWarning``. Because the backends rasterize text differently, the same
caption can look slightly different across them; ``fontsize`` in
particular is in points for matplotlib but in pixels of the template image
for Pillow, where it is a maximum: text still shrinks to fit its box.

The Pillow and matplotlib backends place captions in each template's text
boxes. memegen's API doesn't publish those boxes, so memeplotlib ships a
snapshot of them from the memegen repository for templates whose boxes
aren't plain top/bottom (``gru``, ``db``, ``woman-cat``, and others). Any
other template gets top/bottom boxes, or equal horizontal bands when it
has three or more lines.
