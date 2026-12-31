:html_theme.sidebar_secondary.remove: true

Choosing the Right Function
===========================

Two red buttons, one sweaty finger: which function is the right one? Start at the top
and answer the questions. Every green box is a link that shows you how. The code in the
boxes is short, so write your own captions and file names.

.. container:: flow

   .. container:: flow-start

      What do you want to write on?

   .. container:: flow-lanes

      .. container:: flow-lane

         .. container:: flow-head

            A well-known meme

         .. container:: flow-question

            Do you know which template you want?

         .. container:: flow-side

            .. container:: flow-label

               No

            .. container:: flow-answer

               :ref:`See templates as pictures <template-discovery>`

               ``memes.gallery("dog")``

         .. container:: flow-down

            Yes

         .. container:: flow-question

            Do you know where each caption goes?

         .. container:: flow-side

            .. container:: flow-label

               No

            .. container:: flow-answer

               :ref:`Number the places <guide-captions>`

               ``memes.preview("db")``

         .. container:: flow-down

            Yes

         .. container:: flow-answer

            :doc:`Make a meme <tutorial/plot_1_first_meme>`

            ``memes.meme("yoda", "plot you must")``

      .. container:: flow-lane

         .. container:: flow-head

            Your own photo

         .. container:: flow-question

            Can the words cover the photo?

         .. container:: flow-side

            .. container:: flow-label

               No

            .. container:: flow-answer

               :ref:`Write above it <guide-above>`

               ``memes.meme("dog.jpg", "wow", layout="top")``

         .. container:: flow-down

            Yes

         .. container:: flow-question

            Do they go at the top and the bottom?

         .. container:: flow-side

            .. container:: flow-label

               No

            .. container:: flow-answer

               :doc:`Choose each place <tutorial/plot_6_place_captions>`

               ``my_meme.line(0, "wow", position=place)``

         .. container:: flow-down

            Yes

         .. container:: flow-answer

            :doc:`Write on the photo <tutorial/plot_3_your_photo>`

            ``memes.meme("dog.jpg", "wow")``

      .. container:: flow-lane

         .. container:: flow-head

            Your own chart

         .. container:: flow-question

            Is it one of several charts in a figure?

         .. container:: flow-side

            .. container:: flow-label

               Yes

            .. container:: flow-answer

               :ref:`Caption that chart <memifying-existing-figures>`

               ``memes.memify(ax, "wow")``

         .. container:: flow-down

            No

         .. container:: flow-question

            Is the caption a whole sentence?

         .. container:: flow-side

            .. container:: flow-label

               Yes

            .. container:: flow-answer

               :ref:`Write it above the chart <memifying-existing-figures>`

               ``memes.memify(fig, "wow", layout="top")``

         .. container:: flow-down

            No

         .. container:: flow-answer

            :doc:`Caption the chart <tutorial/plot_4_your_chart>`

            ``memes.memify(fig, "wow", make_room=True)``

      .. container:: flow-lane

         .. container:: flow-head

            Several memes

         .. container:: flow-question

            Does one of them belong next to a chart?

         .. container:: flow-side

            .. container:: flow-label

               Yes

            .. container:: flow-answer

               :ref:`Put it into the figure <guide-next-to-chart>`

               ``memes.meme("stonks", "", "up", ax=ax)``

         .. container:: flow-down

            No

         .. container:: flow-question

            Does each one need its own file?

         .. container:: flow-side

            .. container:: flow-label

               Yes

            .. container:: flow-answer

               :doc:`Use a loop <tutorial/plot_7_many_memes>`

               ``for day in days:``

         .. container:: flow-down

            No

         .. container:: flow-answer

            :doc:`Put them in one picture <tutorial/plot_5_several_memes>`

            ``memes.grid([("success", "yes"), ("grumpycat", "no")])``

   .. container:: flow-start

      Then finish it

   .. container:: flow-finish

      .. container:: flow-answer

         :ref:`Change the look <guide-look>`

         ``color="yellow"``

      .. container:: flow-answer

         :ref:`Change one caption <object-oriented-api>`

         ``memes.Meme("ackbar").line(1, "a trap", color="yellow")``

      .. container:: flow-answer

         :ref:`Describe the picture <accessibility-alt-text>`

         ``alt_text="A dog looks surprised."``

      .. container:: flow-answer

         :ref:`Save it <guide-save>`

         ``savefig="my_meme.png"``

Everything has this line in front of it:

.. code-block:: python

   import memeplotlib as memes

``fig`` is a figure that you made with matplotlib, and ``ax`` is one of the charts in
it. ``fig, ax = plt.subplots()`` makes both.

All functions at a glance
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Name
     - What it does
   * - :func:`~memeplotlib.meme`
     - Writes captions on a template or on your own picture. See :doc:`tutorial/plot_1_first_meme`.
   * - :func:`~memeplotlib.memify`
     - Writes captions on a chart or a whole figure. See :doc:`tutorial/plot_4_your_chart`.
   * - :class:`~memeplotlib.Meme`
     - Builds a meme one caption at a time, each with its own look. See :doc:`tutorial/plot_6_place_captions`.
   * - :class:`~memeplotlib.TextPosition`
     - Describes the place of one caption. See :doc:`tutorial/plot_6_place_captions`.
   * - :func:`~memeplotlib.grid`
     - Puts several memes in one picture. See :doc:`tutorial/plot_5_several_memes`.
   * - :func:`~memeplotlib.gallery`
     - Shows the templates that match a word. See :ref:`template-discovery`.
   * - :func:`~memeplotlib.preview`
     - Shows where each caption of a template goes. See :ref:`guide-captions`.
   * - :class:`~memeplotlib.TemplateRegistry`
     - Searches and lists the templates as text. See :doc:`tutorial/plot_2_templates`.
   * - :func:`~memeplotlib.get_alt_text`
     - Returns the description of a meme. See :ref:`accessibility-alt-text`.
   * - :data:`~memeplotlib.config`
     - Holds the look that every new meme starts with. See :ref:`global-configuration`.
   * - :func:`~memeplotlib.rc_context`
     - Changes that look for a few lines only. See :doc:`advanced/configuration`.
   * - :class:`~memeplotlib.Template`
     - Turns a picture into a template of your own. See :doc:`advanced/templates`.
   * - :func:`~memeplotlib.build_memegen_url`
     - Returns the web address of a meme, without drawing it. See :doc:`url_construction`.
   * - :func:`~memeplotlib.clear_cache`
     - Deletes the pictures kept on your computer. See :ref:`caching`.
