"""
Object-Oriented API
===================

Build memes step-by-step or with method chaining using the
:class:`~memeplotlib.Meme` class.

For anyone who wants to add captions one at a time.
"""

# %%
# Step-by-Step Construction
# --------------------------
#
# Create a :class:`~memeplotlib.Meme`, set text on each position, then render.

from memeplotlib import Meme

m = Meme("xy")
m.top("label")
m.bottom("all the axes")
fig, ax = m.render()

# %%
# Method Chaining
# ----------------
#
# The fluent interface lets you build a meme in a single expression.

fig, ax = Meme("ackbar").top("a 3D pie chart").bottom("it's a trap").render()

# %%
# Constructor Shorthand
# ----------------------
#
# Text lines can also be passed directly to the constructor.

m = Meme("blb", "gets 100% accuracy", "on the training data")
fig, ax = m.render()
