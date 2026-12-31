Templates in Depth
==================

The :class:`~memeplotlib.TemplateRegistry` class lets you search and browse
the available meme templates:

.. code-block:: python

   from memeplotlib import TemplateRegistry

   reg = TemplateRegistry()

   # Search by keyword
   results = reg.search("dog")
   for r in results:
       print(r["id"], r["name"])

   # List all templates
   all_templates = reg.list_all()

   # Fetch a specific template
   template = reg.get("doge")

   # Force refresh from the API
   reg.refresh()

Templates are represented by the :class:`~memeplotlib.Template` dataclass.
You can create templates from local images or URLs using class methods:

.. code-block:: python

   from memeplotlib import Template

   # From a local image
   t = Template.from_image("my_photo.jpg", lines=3, name="Custom")

   # From a URL
   t = Template.from_image("https://example.com/image.png")

   # From a Pillow image, a NumPy array or a matplotlib figure
   t = Template.from_image(image)

   # From the memegen API
   t = Template.from_memegen("buzz")

Pass a template to :func:`~memeplotlib.meme` or :class:`~memeplotlib.Meme` to put
captions on it:

.. code-block:: python

   from memeplotlib import Meme

   Meme(t, "memes", "memes everywhere").show()

A template from a picture has as many caption boxes as ``lines`` says: at the top
and bottom for two, and otherwise bands of equal height. If you write more
captions, it gets more bands. To place the boxes yourself, set
``t.text_positions`` to a list of :class:`~memeplotlib.TextPosition`; extra
captions are then ignored with a ``UserWarning``.
