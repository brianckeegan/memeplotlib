Templates in Depth
==================

Gotta catch 'em all! The :class:`~memeplotlib.TemplateRegistry` class lets you search
and browse the available meme templates:

.. code-block:: python

   from memeplotlib import TemplateRegistry

   reg = TemplateRegistry()

   # Search by ID, name or keyword
   for r in reg.search("dog"):
       print(r["id"], r["name"])

   # List all templates
   all_templates = reg.list_all()

   # Fetch a specific template
   template = reg.get("spiderman")

   # Force refresh from the API
   reg.refresh()

A search needs every word, in any order. If nothing matches, it tries again with
similar spellings, so ``"boyfreind"`` finds ``db``. ``get()`` needs the exact ID and
raises :class:`~memeplotlib.TemplateNotFoundError`, which suggests similar ones.

Two functions draw templates instead of listing them:

.. code-block:: python

   import memeplotlib as memes

   # The templates that a search finds, each labeled with its ID
   fig, axes = memes.gallery("star", limit=6, columns=3)

   # One template with numbered captions, next to memegen's example
   fig, axes = memes.preview("gru")

Templates from your own pictures
--------------------------------

Templates are represented by the :class:`~memeplotlib.Template` dataclass.
You can create templates from local images or URLs using class methods:

.. code-block:: python

   from PIL import Image

   from memeplotlib import Template

   # From a local image
   t = Template.from_image("my_photo.jpg", lines=3, name="Custom")

   # From a URL (this one isn't downloaded until you draw it)
   t = Template.from_image("https://example.com/image.png")

   # From a Pillow image, a NumPy array or a matplotlib figure
   t = Template.from_image(Image.open("my_photo.jpg").convert("L"))

   # From the memegen API
   t = Template.from_memegen("gru")

An array is a picture of height × width, for grayscale, or height × width × 3 or 4,
for RGB or RGBA. Integers go from 0 to 255 and floats from 0 to 1. A small array
is enlarged without smoothing, so that a caption fits on it. A figure is drawn as it
looks at that moment; later changes to it don't show.

Pass a template to :func:`~memeplotlib.meme` or :class:`~memeplotlib.Meme` to put
captions on it:

.. code-block:: python

   from memeplotlib import Meme

   Meme(t, "plan a chart", "draw it", "no labels", "no labels").show()

A template from a picture has as many caption boxes as ``lines`` says: at the top
and bottom for two, and otherwise bands of equal height. If you write more
captions, it gets more bands.

To place the boxes yourself, set ``t.text_positions`` to a list of
:class:`~memeplotlib.TextPosition`. The numbers are fractions of the picture,
measured from its top-left corner:

.. code-block:: python

   from memeplotlib import Meme, Template, TextPosition

   t = Template.from_image("my_photo.jpg")
   t.text_positions = [
       TextPosition(anchor_x=0.0, anchor_y=0.0, scale_x=0.5, scale_y=0.3),
       TextPosition(anchor_x=0.5, anchor_y=0.7, scale_x=0.5, scale_y=0.3),
   ]
   Meme(t, "my code", "me, not helping").show()

Captions without a box are then ignored with a ``UserWarning``.
