[![CI](https://github.com/brianckeegan/memeplotlib/actions/workflows/ci.yml/badge.svg)](https://github.com/brianckeegan/memeplotlib/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-stable-blue.svg)](https://brianckeegan.github.io/memeplotlib/)
[![PyPI version](https://img.shields.io/pypi/v/memeplotlib.svg)](https://pypi.org/project/memeplotlib/)
[![conda version](https://img.shields.io/conda/vn/brianckeegan/memeplotlib.svg)](https://anaconda.org/brianckeegan/memeplotlib)
[![Python versions](https://img.shields.io/pypi/pyversions/memeplotlib.svg)](https://pypi.org/project/memeplotlib/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

<!-- PyPI shows this file too, and it can't follow relative links. Give every link and image its full address. -->

<img width="500" alt="memeplotlib logo" src="https://raw.githubusercontent.com/brianckeegan/memeplotlib/main/docs/_static/logo.png">

One does not simply make memes in Python. Now one does: memeplotlib slaps big white
captions on the classics, on your cat, and on any
[matplotlib](https://matplotlib.org/) chart that was asking for it. Such plot. Very
caption. Wow.

## Install

You need Python 3.11 or later. Use pip:

```bash
pip install memeplotlib
```

Or use conda:

```bash
conda install -c brianckeegan -c conda-forge memeplotlib
```

## Make your first meme

```python
import memeplotlib as memes

fig, ax = memes.meme(
    "buzz",
    "plots",
    "plots everywhere",
    savefig="my_meme.png",
)
```

<img width="400" alt="Buzz Lightyear stands beside a worried Woody and points into the distance. The captions say 'plots' and 'plots everywhere'." src="https://raw.githubusercontent.com/brianckeegan/memeplotlib/main/docs/_static/examples/plots_everywhere.png">

`"buzz"` is the name of the template. The two captions come after it, and
`savefig` saves the meme as a picture file.

**New here?
[Start with part 1 of the tutorial](https://brianckeegan.github.io/memeplotlib/tutorial/plot_1_first_meme.html).**
It explains each step. You need a few weeks of Python, and no experience with
matplotlib.

## Use your own photo

Write the name of a picture file in place of the template. This example uses a
[dog at a computer](https://api.memegen.link/images/noidea.jpg), saved in the same
folder as the code:

```python
import memeplotlib as memes

fig, ax = memes.meme(
    "my_photo.jpg",
    "I have no idea",
    "what axis=1 does",
    savefig="dog_meme.png",
)
```

<img width="400" alt="A golden retriever sits at a computer with its paws on the keyboard. The captions say 'I have no idea' and 'what axis=1 does'." src="https://raw.githubusercontent.com/brianckeegan/memeplotlib/main/docs/_static/examples/ug_own_dog.png">

## Caption your own chart

Make a chart and add a caption with `memify`. `make_room=True` adds space for the
caption, so that it covers nothing:

```python
import matplotlib.pyplot as plt
import memeplotlib as memes

fig, ax = plt.subplots()
ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], [1, 2, 2, 4, 7])
ax.set_title("Errors this week")
fig = memes.memify(
    fig, "I only changed one line", make_room=True, savefig="my_chart.png"
)
```

<img width="400" alt="Bar chart titled 'Errors this week', rising from 1 on Monday to 7 on Friday, with the caption 'I only changed one line' above the title." src="https://raw.githubusercontent.com/brianckeegan/memeplotlib/main/docs/_static/examples/ug_chart_room.png">

## Learn more

- [Tutorial](https://brianckeegan.github.io/memeplotlib/tutorial/index.html):
  short parts that you can also download as notebooks.
- [User guide](https://brianckeegan.github.io/memeplotlib/user_guide.html):
  how to change the font, color or size, use emoji, put several memes in one
  picture, and more.
- [Fixing Common Errors](https://brianckeegan.github.io/memeplotlib/common_errors.html):
  what each message means and what to do.
- [Questions and answers](https://brianckeegan.github.io/memeplotlib/faq.html):
  privacy, using memes in class or in a paper, and more.
- [What's new](https://brianckeegan.github.io/memeplotlib/whats_new.html):
  the newest features, with examples.
- [Advanced guides](https://brianckeegan.github.io/memeplotlib/advanced/index.html):
  rendering backends, every setting, caching, alt text and the `Meme` class.
- [API reference](https://brianckeegan.github.io/memeplotlib/api.html):
  every function and class.

## Command line and MCP server

You can make a meme from a terminal, without writing Python:

```bash
memeplotlib meme buzz "plots" "plots everywhere" -o my_meme.png
```

AI assistants can make memes through the included
[Model Context Protocol](https://modelcontextprotocol.io) (MCP) server. To
install it, run `pip install "memeplotlib[mcp]"`.
The docs cover
[the command line](https://brianckeegan.github.io/memeplotlib/cli.html) and
[AI assistants](https://brianckeegan.github.io/memeplotlib/advanced/mcp.html).

## Contributing

Bug reports and ideas are welcome in the
[issues](https://github.com/brianckeegan/memeplotlib/issues). To change the
code or the docs, read
[CONTRIBUTING.md](https://github.com/brianckeegan/memeplotlib/blob/main/CONTRIBUTING.md).

## Citing

To cite memeplotlib in a paper, choose *Cite this repository* on
[GitHub](https://github.com/brianckeegan/memeplotlib).

## License

memeplotlib is released under the
[MIT License](https://github.com/brianckeegan/memeplotlib/blob/main/LICENSE).
It includes two fonts under the SIL Open Font License 1.1:
[Mona Sans](https://github.com/brianckeegan/memeplotlib/blob/main/src/memeplotlib/fonts/OFL-MonaSans.txt)
and [Anton](https://github.com/brianckeegan/memeplotlib/blob/main/src/memeplotlib/fonts/OFL.txt).
The templates come from [memegen](https://github.com/jacebrowning/memegen), a
free and open-source website.
