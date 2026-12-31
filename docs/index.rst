memeplotlib
===========

One does not simply make memes in Python. Now one does: memeplotlib slaps big white
captions on the classics, on your cat, and on any matplotlib chart that was asking for
it. Such plot. Very caption. Wow.

.. code-block:: python

   import memeplotlib as memes

   fig, ax = memes.meme(
       "buzz",
       "homework",
       "homework everywhere",
       savefig="my_meme.png",
   )

.. image:: _static/examples/first_meme.png
   :alt: Buzz Lightyear stands beside a worried Woody and points into the distance. The captions say "homework" and "homework everywhere"
   :width: 400px

New here?
---------

:doc:`Start with part 1 of the tutorial <tutorial/plot_1_first_meme>`. You will install
memeplotlib, make a meme and save it. You need a few weeks of Python, and no
experience with matplotlib. The :doc:`other parts <tutorial/index>` cover
templates, your own photos and charts, several memes in one picture, the place of
each caption, many memes at once, and memes that move.

Look something up
-----------------

Not sure which function you need? Follow the chart in :doc:`choosing`.

The :doc:`user guide <user_guide>` shows how to do one thing at a time, such as
changing the color or saving a meme. If you get an error message, find it in
:doc:`common_errors`. The :doc:`faq` answers questions such as whether other people
can see your captions, and :doc:`whats_new` lists the newest features.

Advanced guides and reference
-----------------------------

If you already know matplotlib, the :doc:`advanced guides <advanced/index>`
explain how memes are drawn, every setting and the command line. You can also
:doc:`let an AI assistant make the memes <advanced/mcp>`. The :doc:`example gallery <auto_examples/index>` shows code
next to its result, and the :doc:`API reference <api>` describes every function.

.. toctree::
   :hidden:

   Install <install>
   Tutorial <tutorial/index>
   Which function? <choosing>
   User guide <user_guide>
   Fixing Common Errors <common_errors>
   Advanced guides <advanced/index>
   Example gallery <auto_examples/index>
   Reference <api>
   Questions and answers <faq>
   What's new <whats_new>
