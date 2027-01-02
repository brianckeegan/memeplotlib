# Changelog

All notable changes to memeplotlib are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- memeplotlib is on conda-forge: `conda install -c conda-forge memeplotlib`. The README
  and the install page use it in place of the `brianckeegan` channel.

## [1.1.2] — 2026-12-31

New examples in the documentation. The library works the same as 1.1.1.

### Changed

- The examples in the documentation use about 40 well-known memes, with jokes about
  Python, matplotlib and data. Most of them showed Buzz Lightyear or a photo of a cat.
- The examples in the help of functions and commands changed in the same way.
- The source package contains `AGENTS.md`, the instructions for coding agents, in place
  of `CLAUDE.md`.

## [1.1.1] — 2026-12-31

Clear errors for mistakes in `overlays` and `background`, and more documentation: a
flow chart, four new parts of the tutorial and new guides. There are no new functions.

### Changed

- Four new parts of the tutorial: place each caption, make many memes with a loop, put a
  picture into a template, and make a meme that moves.
- A flow chart for choosing the right function, new sections in the user guide, and
  advanced guides on charts, on using memeplotlib in apps and on AI assistants (MCP).
- The lessons in the documentation are now called the tutorial. Links to the old
  addresses still work.
- A mistake in `overlays` is an error that says what to write. An unknown key, such as
  `url`, was ignored. A file name in `overlays` or `background` is an error as well,
  because memegen can only use pictures on the web.
- `help(meme)` shows `font=<default>` instead of `font=<object object at 0x...>`.

## [1.1.0] — 2026-12-31

Emoji and other alphabets in captions, captions beside a chart instead of on top of
it, and pictures of templates to choose from. The documentation is rewritten for
students with a few weeks of Python and no experience with matplotlib (#131).

### Added

- Five lessons, which can also be downloaded as notebooks or scripts: make your
  first meme, find templates, caption your own photo, caption your own chart, and
  put several memes in one picture (#134, #135, #136, #137).
- A page on fixing common errors (#138).
- Rules for writing beginner pages, and a lesson format that the docs build
  checks (#133).
- `memes.gallery("dog")` shows templates as pictures, each labeled with its ID.
- `memes.preview("db")` numbers the caption places of a template, next to a finished
  example.
- `memes.grid([...])` puts several memes in one figure without stretching them.
- Your own picture takes any number of captions. Three or more are spread from top
  to bottom; before, all but two were ignored.
- `meme` and `Meme` accept a Pillow image, a NumPy array or a matplotlib figure as
  the picture.
- Captions can hold emoji and letters of any alphabet that a font on your computer
  has, instead of empty boxes. Emoji are in color, except on charts.
- More problems on the page of common errors, such as an old version of memeplotlib
  and mistakes with `grid`.
- `memify(..., make_room=True)` makes the figure taller, so that captions don't
  cover the title or the labels.
- `memify` can caption one chart of several: give it the axes instead of the
  figure.
- `layout="top"` puts the captions in a white bar above the picture. It now works
  for your own photos and, in `memify`, for charts.
- A `Meme` on the last line of a notebook cell shows the picture.
- Memes with `extension="gif"` or `"webp"` keep their animation when you save them
  to a file with that ending. Before, only one frame was saved.
- `meme`, `Meme` and `Template.from_image` accept `pathlib.Path` objects, and
  `meme` accepts a `Template`.
- Type checkers such as mypy and Pyright see memeplotlib's type hints.
- Pages on installing memeplotlib, questions and answers, and what's new.
- `CITATION.cff`, so that GitHub shows how to cite memeplotlib, and `SECURITY.md`.
- `memes.clear_cache()` deletes the templates and memes kept on your computer.
- `memeplotlib gallery dog` and `memeplotlib preview db` save pictures of templates
  from the command line.
- `savefig=` and `Meme.save` accept an open file, such as `io.BytesIO()`.
- `memify(..., dpi=200)` sets the resolution of the saved file.

### Changed

- Searching for templates finds words in any order and forgives small spelling
  mistakes. If a template isn't found, the error suggests similar ones.
- With `layout="top"`, memeplotlib draws the bar itself, as tall as the text needs.
  memegen's bar cuts off longer captions. Use `backend="memegen"` for the old look.
- Captions look much closer to Impact on computers without that font. The
  stand-in is now Mona Sans Condensed Black instead of Anton. At the same font
  size, captions are about as wide as before, but the letters are 15% shorter.
  Use `font="Anton"` for the old look.
- The user guide is a short, plain reference for one task at a time (#140).
  Backends, configuration, caching, API keys, templates and the `Meme` class
  moved to their own advanced guides (#139).
- The docs home page and the README lead to the first lesson, and the README's
  pictures and links also work on PyPI (#141).
- The example gallery is for matplotlib users. "Quick Start" and "Memify
  Existing Plots" are gone, because lessons replace them (#141).

### Fixed

- Captions on memegen's templates no longer lose Greek, Cyrillic, Chinese and other
  letters, or symbols such as `♥` and `–`. memegen leaves these out without saying
  so; memeplotlib now draws such captions itself.
- A misspelled option is always an error, and the message suggests the right one.
  Without captions, `meme("buzz", colour="red")` used to ignore it. The error is now
  a `TypeError`, not an `AttributeError`.
- `memify` and the matplotlib backend no longer crash on a closed figure with
  matplotlib 3.11 (`'FigureCanvasBase' object has no attribute 'get_renderer'`).
  In a notebook, that was any chart drawn in an earlier cell.
- A list or a number as a caption gives a `TypeError` that says what to write. It
  was an `AttributeError` from inside the library.
- Dollar signs in captions are drawn as typed by `memify` and the matplotlib
  backend. They were read as math, which garbled captions such as
  `"$5 to $10"` or crashed. Pass `parse_math=True` for the old behavior.
- `memify` captions stay in front of every chart in the figure, the chart stays
  the current axes (so a later `plt.xlabel()` works), and a call that fails no
  longer leaves an empty layer behind.
- `Meme.show()` draws the meme again if its figure was closed, as notebooks do
  after each cell. `Meme.save()` uses the `dpi` given to `render()`.
- `Meme.line()` without styling clears the styling set for that line before.
- The matplotlib backend lines up left- and right-aligned captions with their
  text box.
- Two spaces in a row no longer become an underscore on the memegen backend.
- 16-bit grayscale images keep their shades instead of turning white.
- Custom backgrounds warn when captions beyond the second are left out, and the
  Pillow backend warns about characters its font lacks.
- `.tif`, `.avif`, `.jfif`, `.heic` and `.heif` names are read as files, not as
  template IDs.
- `None` for `fontsize`, `outline_color` or `outline_width` means the default in
  `meme`, as it already did in `Meme`.
- A saved file's alt text describes every meme in the figure.
- MCP server: `bottom` without `top` stays at the bottom.
- The conda package includes the `memeplotlib` and `memeplotlib-mcp` commands on
  Windows.
- `memify` and the matplotlib backend no longer print `findfont: Failed to find
  font weight bold for Anton`.
- Captions with Windows line endings (`\r\n`) no longer crash on your own pictures.
  Tabs, other control characters and broken emoji don't cause errors either.
- If the cache folder can't be written, there is a warning and the meme is still
  made. It was an error.
- `memify(plt, ...)`, `memify` without a figure, and `ax=fig` give a `TypeError` that
  says what to pass.
- Saving a meme under the name of the picture that it uses is an error, so that it
  can't replace your photo.
- Impossible sizes, such as `fontsize=0`, `dpi=0` or `width=-1`, an unknown `layout`
  and a `TextPosition` without a size are errors, in `config` too.
- Long captions are drawn much faster on your own pictures. 10,000 characters take
  seconds, and Chinese or Japanese text of that length no longer takes minutes.
- Very tall and very flat pictures no longer fail or use up the memory.
- Arrays with small rounding errors, such as `1.0000001`, are accepted.
- Examples in the docs that crashed, showed nothing or put captions on the wrong
  part of a template (#132).
- Hebrew, Arabic and other right-to-left captions give a warning where the installed
  matplotlib or Pillow would draw them backward. The warning says how to fix it.
- A `Meme` can be copied and pickled, for example for `multiprocessing`.
- A file that isn't a picture, such as an SVG, gives an error that says so. It used to
  say that there is no such template.

## [1.0.0] — 2026-12-25

The first stable release: from here on, breaking changes bump the major
version. It comes out of a correctness, consistency and security review of
0.6.0. It fixes clipped captions in Pillow renders, stops the memegen API key
from leaking on redirects, makes fonts, colors and options behave the same in
every backend, and tightens what the MCP server may do. Upgrading is
recommended for everyone, especially if you use a memegen API key.

### Breaking

- **Python 3.11 or later is required** (#123); 3.10 is past end of life.
  Python 3.14 and 3.15 are now tested.
- **Higher minimum versions** (#123): requests 2.32.4 (was 2.20), numpy
  1.23.2 (was 1.16) and Pillow 10.3.0 (was 8.0). The release tests now also
  run against exactly these minimums.
- **The MCP `meme` tool keeps existing files** (#121). Writing to an existing
  `out_path` fails unless `overwrite=true` is passed.
- **Figures you pass with `ax=` keep their margins and layout** (#114).
  Memes in subplots now sit inside the usual subplot margins; call
  `fig.subplots_adjust(...)` yourself for a borderless grid.
- **`Template.get_image()` returns a read-only array** (#109), because the
  cache shares it. `.copy()` it before editing.

### Security

- The memegen API key is no longer forwarded when the server redirects to
  another host (#106).
- URL query strings, which can hold access tokens, no longer end up in
  template names, generated alt text and saved files' metadata (#118).
- `TemplateCache.clear()` deletes only files memeplotlib wrote. It used to
  delete everything in `config["cache_dir"]` (#109).
- Publishing workflows run with read-only tokens by default and no longer
  interpolate inputs into shell scripts (#119). Their third-party actions are
  pinned to exact commits (#124).

### Changed

- **Fonts resolve the same way in the Pillow and matplotlib backends**
  (#113), through matplotlib's font manager. Pillow now finds installed
  fonts on Linux, and both fall back to the bundled Anton font with a
  warning. The matplotlib backend used to fall back to DejaVu Sans.
- A custom outline set through `config` selects the Pillow backend under
  `"auto"`, as it already did when passed as an argument (#111).
- Options the chosen backend can't apply emit a `UserWarning` (#111).
- `Meme.text` and `Meme.line` raise `ValueError` for a negative index (#118).

### Added

- `Template.api_base`: the memegen server a template came from, which also
  renders it (#108).
- memegen's Arabic font, `lalezar` (alias `ar`) (#125).
- MCP tool annotations: the catalog tools are marked read-only (#116).

### Fixed

- Pillow captions were drawn too low, cutting off bottom captions. They are
  now centered in their box with the outline included (#107).
- Long captions shrink until they fit, and words are no longer split when a
  smaller font would do (#107).
- Caption boxes are up to date with upstream memegen: 23 more templates
  have their own, and 15 moved (#125).
- Photos with an EXIF orientation tag are no longer sideways (#110).
- The Pillow and memegen backends accept matplotlib colors such as
  `"tab:blue"` (#112).
- Custom `api_base` servers no longer share the public server's cached
  catalog, and changing `config["api_base"]` takes effect immediately (#108).
- Malformed catalog files are ignored, cache writes are atomic, and the
  in-memory cache is thread-safe (#109).
- `Meme.save` accepts `bbox_inches`, `pad_inches` and `metadata=None`; output
  names without a suffix embed alt text and are reported correctly (#115).
- The CLI reports unreadable images and unwritable paths on one line (#115).
- Concurrent MCP renders no longer close each other's figures; PDF and SVG
  output returns a PNG preview; failed renders leave no temp files (#116).
- MCP clients see why a call failed (template not found, invalid option, ...)
  instead of only "Error executing tool" (#121).
- `config.clear()` no longer loops forever (#117).
- `~` in template and output paths, `.` and `..` captions, `alt_text=""` in
  `meme()`, text kwarg aliases such as `weight=`, and axes inside subfigures
  (#114, #118).
- A server error that outlasts the retries raises the documented
  `requests.HTTPError` instead of `RetryError` (#118).

## [0.6.0] — 2026-10-26

This release comes out of a full accessibility, consistency, documentation
and performance review, plus a check against current upstream memegen. It
adds alt text for every meme, brings the memegen backend back in line with
the upstream API, ports the MCP server to mcp 2.x and makes it return real
image content, and fixes a set of rendering and CLI rough edges.

### Breaking

- **MCP `meme` tool returns image content** (#91). The tool now returns an
  MCP image block plus a text block with `{"path", "alt_text"}`, and the same
  dict as structured content. The `base64_png` key is gone: read the image
  content block instead.
- **The `[mcp]` extra requires mcp 2.x** (#91): `mcp>=2,<3` (was
  `mcp>=1.0,<2`). The server uses `MCPServer`, mcp 2's rename of `FastMCP`.
- **`**text_kwargs` under `backend="auto"` select the matplotlib backend**
  (#54), the only one that can apply them. Under an explicit `"memegen"` or
  `"pillow"` backend they are ignored with a `UserWarning` instead of
  silently.
- **memegen keeps each template's own font and colors by default** (#79,
  #80). memeplotlib no longer sends `font=` and `color=` unless you set them,
  so memegen renders match memegen.link.
- **Thicker Pillow outlines on large templates** (#90). The Pillow stroke
  now scales with font size (`font_size * outline_width / 24`; the default
  2.0 matches memegen's size / 12) instead of a fixed pixel width.

### Added

- **Alt text** (#69). `meme()`, `memify()` and `Meme` generate a description
  from the template and captions (override with `alt_text=`). Read it with
  `get_alt_text(fig)`; `savefig` embeds it as PNG/SVG `Description` or PDF
  `Subject`, and the CLI and MCP tool return it.
- **memegen API key** (#86). Set `config["api_key"]` or `MEMEPLOTLIB_API_KEY`
  to send `X-API-KEY` (only to the configured API base) and remove the
  watermark.
- **Template caption geometry** (#92). Pillow and matplotlib renders place
  captions in each template's real text boxes for 67 templates whose boxes
  aren't top/bottom (`gru`, `db`, `woman-cat`, ...), from a snapshot of
  upstream `config.yml` files. `scripts/update_template_geometry.py`
  regenerates it.
- **Per-line overrides** for `outline_color`, `outline_width` and `style` on
  `Meme.line` (#76).
- **Full `meme()` surface in the MCP tool and CLI** (#49): `lines` for 3+
  slot templates and all styling and memegen options.
- **Warnings** for caption lines with no slot to render into (#55) and for
  captions that can't fit even at the minimum font size (#68).
- `TemplateNotFoundError` (now a `LookupError`) and `TextPosition` are
  exported, and not-found errors suggest how to search (#70).

### Fixed

- memegen backend drift from upstream:
  - `color=` is per line (#80)
  - the font list is current (#79)
  - overlays are comma-joined into one `style=` (#81)
  - `background=` renders use the `custom` template (#84)
  - non-upper caption styles route to Pillow (#85)
  - an underscore followed by a space encodes like upstream (#78)
  - `config.*` cache artifacts are dropped from `Template.styles` (#77)
  - animated GIF/WebP responses show their last frame, where every caption
    is visible (#83)
  - renders memegen rejects with 422 fall back to Pillow with a warning (#82)
- `Meme` forces Pillow for `fontsize` and outline knobs like `meme()` does
  (#52), and re-renders after edits instead of reusing a stale figure (#53).
- `TemplateCache` honors `config["cache_dir"]` (#51).
- The CLI reports errors on one stderr line, and `info` resolves through the
  cached catalog (#50).
- The MCP server writes its banner to stderr instead of the JSON-RPC stdout
  channel (#47) and closes the figures each call opens (#48).

### Performance

- One HTTP session per thread instead of one per request (#71).
- One process-wide image cache, decoding each download once (#72).
- Cached Pillow font lookup and loading (#73).

### Documentation and CI

- Complete config table, descriptive alt text on doc images, a CLI and MCP
  page, a rendering-backends guide, and corrected docstrings (#74, #75, #88).
- `ci.yml` is lint-only (ruff, black, `mypy --strict`). The full Python
  3.10–3.13 × Linux/macOS/Windows matrix, docs build and wheel check moved to
  `release-tests.yml`, which gates every PyPI publish (#26). Image baselines
  are kept for matplotlib >= 3.11 and, under `tests/baseline/mpl-pre-3.11/`,
  for older matplotlib.

## [0.5.0] — 2026-04-28

This release rewires the rendering pipeline around the memegen API. By
default, memes are now composed **server-side** by memegen and fetched as a
finished image; a new client-side **Pillow** backend handles custom local
images and any feature the API can't express (per-line `fontsize`, custom
outlines, ``**text_kwargs``, per-line overrides). The legacy
matplotlib-text rendering is preserved as `backend="matplotlib"` for
explicit opt-in.

### Breaking

- **Default rendering pipeline changed.** `meme()` calls now hit
  `https://api.memegen.link/images/<id>/<line_1>/.../<line_n>.<ext>?...`
  and `imshow` the response — output appearance, fonts, and stroke shape
  may differ from v0.2 / v0.4 baselines. To preserve exact previous
  behaviour, pass `backend="matplotlib"` or set
  `config["backend"] = "matplotlib"`.
- **memegen never honours custom outlines or per-line `fontsize`.** Under
  `backend="auto"`, passing `outline_color`, `outline_width`, `fontsize`,
  any `**text_kwargs`, or per-line overrides routes to the Pillow
  backend automatically. Under `backend="memegen"` they are silently
  ignored.
- **Image baselines under `tests/baseline/` were regenerated.** Local
  forks pinning the old baselines should regenerate after upgrading.

### Added

- **memegen URL builder.** New public function
  `memeplotlib.build_memegen_url(template_id, lines, *, api_base, ...)` —
  see [docs/url_construction.rst](docs/url_construction.rst) for the full
  grammar (escape table, query parameters, font / style / overlay
  reference). Adapted from
  [jacebrowning/memegen#993](https://github.com/jacebrowning/memegen/issues/993).
- **`backend` parameter** on `meme()` and `Meme`. Values: `"auto"`
  (default), `"memegen"`, `"pillow"`, `"matplotlib"`. Also a
  `Meme.with_backend(...)` chainable setter.
- **memegen knobs on `meme()`**: `template_style`, `extension`, `width`,
  `height`, `layout`, `background`, `overlays`. Mirrors of the same
  query parameters memegen accepts.
- **Per-line overrides** via `Meme.line(index, text, *, fontsize=None,
  color=None, font=None, position=None)`. Using any override forces the
  Pillow backend.
- **Pillow backend** (`memeplotlib._pillow.render_pillow`) with
  TTF resolution from the bundled Anton font and standard system font
  paths, multiline shrink-to-fit via `ImageDraw.textbbox`, and
  stroke-aware caption drawing.
- **Template metadata fields**: `lines_count`, `overlays_count`,
  `styles`, `is_memegen`. The CLI `info` subcommand now surfaces all
  three.
- **CLI flags**: `--backend`, `--ext`, `--width`, `--height`, `--layout`,
  `--background`, `--template-style` on the `meme` / `create`
  subcommand.
- **MCP `meme` tool** accepts `backend`, `extension`, `width`, `height`,
  `template_style`, `font`, `color`, `fontsize`.
- **Config keys**: `backend`, `extension`, `width`, `height`, `layout`,
  `background`. Validated by `_VALIDATORS` like every existing key.
- **`OverlaySpec` `TypedDict`** for ad-hoc overlay placements
  (`{style, center, scale}`).
- **`memegen_rendered_pattern(template_id)` test helper** in
  `tests/conftest.py` for regex-mocking the dynamic rendered URLs.
- **`uses_default_backend` pytest marker** for tests that opt out of
  the legacy-matplotlib autouse fixture.

### Fixed

- **`Template.get_image()` now respects `config["cache_enabled"]`.**
  Previously it always consulted the cache instance regardless of the
  setting — tests that disabled caching via config could still read
  stale data from the user's real cache directory.

### Migration

```python
# Before (v0.4): matplotlib drew the captions client-side.
memes.meme("buzz", "memes", "memes everywhere")

# After (v0.5): memegen renders server-side by default.
# Pin the old behaviour with backend="matplotlib":
memes.meme("buzz", "memes", "memes everywhere", backend="matplotlib")

# Or globally:
memes.config["backend"] = "matplotlib"

# Existing fontsize / outline knobs still work — under backend="auto",
# they transparently route through the Pillow backend instead:
memes.meme("buzz", "hello", fontsize=48, outline_color="red")
```

## [0.2.0] — 2026-04-28

This release modernizes the public API to match scientific-Python
conventions, ships an MCP server for agent harnesses, and adds a real CI
matrix. **Two intentional breaking changes — see Migration below.**

### Breaking

- **`meme()` and `memify()` no longer call `plt.show()` by default.** The
  default for `show=` is now `False`, matching the matplotlib idiom of
  returning the Axes for further customization. Users who relied on
  auto-display can pass `show=True` explicitly.
- **`config` is now a `MutableMapping`, not a dataclass with attributes.**
  Replace `config.font = "comic"` with `config["font"] = "comic"`. Setting
  unknown keys raises `KeyError`; setting wrong-typed values raises
  `ValueError`. The set of valid keys is fixed in
  `MemeplotlibConfig.VALID_KEYS`.
- **`matplotlib >= 3.8`** is now required (was `>= 3.0`). 3.8 is the
  earliest version that exposes `matplotlib.typing` for type-hint use in
  the public API.

### Added

- **`memeplotlib.rc_context`** — a context manager mirroring
  `matplotlib.rc_context` for scoped overrides:
  ```python
  with memes.rc_context({"font": "comic", "color": "yellow"}):
      memes.meme("buzz", "scoped style")
  ```
- **`**kwargs` forwarding** — `meme()`, `memify()`, `render_meme()`, and
  `render_memify()` all forward extra keyword arguments to `Axes.text` for
  each rendered caption (e.g. `alpha`, `rotation`, `zorder`).
- **CLI `meme` subcommand**:
  ```bash
  memeplotlib meme buzz "hello" "world" --out hello.png
  ```
  The previous `create` subcommand stays as a backward-compatible alias.
- **CLI `--version` flag**.
- **CLI `--color`, `--fontsize`, `--dpi` options** on the meme/create
  subcommand.
- **MCP server** (`memeplotlib-mcp` console script, optional `[mcp]`
  extra). Exposes three tools — `meme`, `search_templates`,
  `list_templates` — over the [Model Context Protocol] for use from
  Claude Desktop, Claude Code, and any MCP-compatible client.
- **Conventions page** in the docs (`docs/conventions.rst`) documenting
  the matplotlib-style API contract for future contributors.
- **`CLAUDE.md`** at the repo root with operational guidance for future
  Claude Code sessions, plus an `AGENTS.md` symlink.
- **`pytest-mpl` image-comparison tests** with baselines under
  `tests/baseline/` for the public render APIs.
- **Offline test guarantee** — autouse `_block_real_network` fixture
  blocks raw socket creation; tests that need real TCP (httpserver) opt
  out via `@pytest.mark.allow_network`.
- **Network resilience tests** using `pytest-httpserver` to verify retry
  behavior on 503s and timeout enforcement.
- **CI matrix** (`.github/workflows/ci.yml`): Python {3.10, 3.11, 3.12,
  3.13} × OS {ubuntu, macos, windows}. Lint/format/type-check/test/docs
  on every PR.
- **Release-drafter** workflow (`.github/workflows/release-drafter.yml`)
  for auto-generated release notes from PR labels.
- **Dependabot config** (`.github/dependabot.yml`) — weekly grouped
  pip + GitHub Actions updates.
- **conda-forge recipe draft** at `packaging/conda-forge/meta.yaml` ready
  for submission to `conda-forge/staged-recipes` after the v0.2.0 PyPI
  release lands.

### Changed

- **Sphinx docs** now use `numpydoc` (replacing `napoleon` and
  `sphinx-autodoc-typehints`). Type information is rendered from the
  docstring itself.
- **`docs.yml`** workflow now triggers on push to `main` (was: release
  only) and runs `sphinx-build -W` so warnings are fatal.
- **`docs/api.rst`** rewritten to use direct `.. autoclass::` /
  `.. autofunction::` blocks instead of `autosummary`-with-toctree —
  works around a case-insensitive-filesystem collision between the
  `meme` function and `Meme` class.
- **README** rewritten with CI/codecov/docs badges, rendered example
  images per feature, a new "Use from agents" section, and a "Related
  projects" section.
- **`Template` dataclass** — `_image_array` is now initialized in
  `__post_init__` rather than as a `field(...)`, so `numpydoc validate`
  doesn't flag it as an undocumented public parameter.

### Fixed

- **Wheel ships the bundled Anton font** reliably via an explicit
  `[tool.hatch.build.targets.wheel.force-include]` block.
- **`pydata-sphinx-theme` was missing from docs extras** — referenced in
  `docs/conf.py` but not declared. Now in `[project.optional-dependencies]
  docs`. Stale `html_logo` filename also fixed.
- **mypy `--strict` clean** on `src/memeplotlib`. The 16 baseline errors
  are gone; only two narrow `# type: ignore[code]` comments remain for
  matplotlib internals that strict typing cannot express.
- **`numpydoc validate` clean** across the public API (excluding GL01
  same-line summaries — matplotlib's convention — and EX01/SA01/ES01).
- **Replaced legacy `np.random.randint`** with `np.random.default_rng` in
  test fixtures (NPY002).

### Internal

- New tooling configuration in `pyproject.toml`: `[tool.black]`,
  `[tool.mypy]` (strict), `[tool.coverage.run]`, `[tool.coverage.report]`
  (`fail_under = 85`), `[tool.numpydoc_validation]`, expanded
  `[tool.ruff.lint]` (E, W, F, I, N, UP, B, SIM, NPY).
- Test coverage rose from 75% to ~94%.
- Test count rose from 131 to 193.
- New baseline / inventory snapshots under `docs/_internal/` (excluded
  from sphinx build).

### Migration guide (0.1.0 → 0.2.0)

```python
# Before (0.1.0)
import memeplotlib as memes

memes.config.font = "comic"           # attribute access
memes.config.color = "yellow"
memes.meme("buzz", "memes", "memes everywhere")  # auto-displayed

# After (0.2.0)
import memeplotlib as memes

memes.config["font"] = "comic"        # mapping access
memes.config["color"] = "yellow"
fig, ax = memes.meme("buzz", "memes", "memes everywhere")  # returned, not shown

# Or use rc_context for scoped overrides:
with memes.rc_context({"font": "comic", "color": "yellow"}):
    fig, ax = memes.meme("buzz", "scoped style")
```

To restore the previous auto-display behavior at any single call site:

```python
memes.meme("buzz", "memes", show=True)
```

[Model Context Protocol]: https://modelcontextprotocol.io
