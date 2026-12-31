memegen API Key
===============

Do you want to tell the watermark "you shall not pass"? memegen adds a small
"Memegen.link" watermark to rendered images. If you have a memegen API key with image
access, memeplotlib sends it in the ``X-API-KEY`` header and asks for the watermark to
be removed:

.. code-block:: bash

   export MEMEPLOTLIB_API_KEY=...   # preferred: keeps the key out of code

or, per session:

.. code-block:: python

   memes.config["api_key"] = "..."

The key is only sent to the memegen server (``config["api_base"]``, or the
server a template was loaded from), never to other image hosts even if the
server redirects to one, never placed in URLs, and masked in ``repr(memes.config)``.

memeplotlib asks for the watermark to be removed only on memes the memegen
service draws. The other two :doc:`backends <backends>` draw on the blank
template image, which carries the watermark too.
