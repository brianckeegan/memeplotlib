Rendering Backends
==================

Three Spider-Men point at each other, and each one says that it is the real backend. All
of them are: :func:`~memeplotlib.meme` and :class:`~memeplotlib.Meme` can draw captions
three ways. You rarely need to choose; the default ``backend="auto"`` picks for you:

``"memegen"``
    The memegen service renders the finished image server-side, matching
    memegen.link exactly. Used for memegen template IDs when you only set
    options memegen understands (``font``, ``color``, ``template_style``,
    ``width``, ``height``, and others in
    :doc:`/url_construction`).
``"pillow"``
    The blank template is downloaded and captions are drawn locally with
    Pillow. Used for your own images and URLs, and whenever you ask for
    something memegen can't do:

    * an explicit ``fontsize``, ``outline_color`` or ``outline_width``, or an
      outline changed in ``config``
    * a ``style`` other than ``"upper"``
    * a font that memegen doesn't have
    * a character that memegen leaves out (see `Characters that a font lacks`_)
    * ``layout="top"``, unless you also use an option that only memegen has
    * per-line styling with :meth:`Meme.line <memeplotlib.Meme.line>`
``"matplotlib"``
    Captions are drawn as matplotlib text artists. Use it when you need
    extra :meth:`~matplotlib.axes.Axes.text` keyword arguments such as
    ``rotation`` or ``alpha``; passing one selects this backend.
    :func:`~memeplotlib.memify` always draws this way.

For example, with the default ``"auto"``:

.. code-block:: python

   import memeplotlib as memes

   # memegen draws this one.
   memes.meme("handshake", "memegen", "Pillow", "drawing captions",
              font="impact", width=600)

   # Your own image, and options memegen doesn't have, select Pillow.
   memes.meme("my_photo.jpg", "I have no idea", "which backend this is", fontsize=48,
              outline_color="red", outline_width=4)

   # So does styling a single line.
   my_meme = memes.Meme("handshake", "memegen", "Pillow")
   my_meme.line(2, "drawing captions", fontsize=72, color="yellow").render()

   # A keyword argument of Axes.text selects matplotlib.
   memes.meme("handshake", "memegen", "Pillow", "drawing captions",
              rotation=15, alpha=0.8)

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

Characters that a font lacks
----------------------------

memegen has Latin letters, common symbols and emoji. It leaves out every other
character without a message, and that includes Greek, Cyrillic, Chinese, ``♥``,
``π`` and the en dash. ``"auto"`` therefore uses Pillow for a caption with such a
character, and ``backend="memegen"`` warns. memegen doesn't document what it can
draw, so memeplotlib's rule comes from trying characters on the live service. It
doesn't check captions in memegen's Noto Sans, Japanese, Hebrew and Arabic fonts,
which have letters of their own.

The other two backends borrow each missing character from an installed font. They
choose one font per alphabet and prefer bold ones. If no font has a character, a
box appears and there is a ``UserWarning``.

Emoji depend on the backend:

``"memegen"``
    memegen's own emoji.
``"pillow"``
    In color, from Noto Color Emoji on Linux, Apple Color Emoji on macOS or Segoe
    UI Emoji on Windows. Without that font, they have one color.
``"matplotlib"``
    Always in one color, because matplotlib can't draw color fonts. This includes
    :func:`~memeplotlib.memify`.

Borrowed characters go from left to right, one piece after another. In a caption
that mixes right-to-left text with emoji or Latin letters, the pieces can end up
in the wrong order.

Hebrew, Arabic and other right-to-left text needs matplotlib 3.11 or later on charts
and with ``backend="matplotlib"``. The Pillow backend needs the raqm and FriBiDi
libraries, which Pillow often can't find on Windows. Without them, the text is
backward and there is a ``UserWarning``.
