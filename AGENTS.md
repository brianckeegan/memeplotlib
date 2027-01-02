# memeplotlib — guidance for coding agents

Read this before making non-trivial changes. The full conventions are in
[docs/conventions.rst](docs/conventions.rst); this file is the operational
distillation.

## Project layout

`memeplotlib` is a small library that renders image-macro memes via
`matplotlib` and the [memegen](https://api.memegen.link) API. Public API is
re-exported from `memeplotlib/__init__.py`. The source lives under
`src/memeplotlib/`.

| Module | Role |
|---|---|
| `_api.py` | Functional API: `meme()`, `memify()`. Sentinel-based detection of user-supplied knobs feeds the dispatcher's `auto`-backend selector. |
| `_meme.py` | OO API: `Meme` builder with chainable `top/bottom/text/line/with_backend` and a `render/show/save` cycle. |
| `_template.py` | `Template`, `TemplateRegistry`, `TextPosition`. `Template` carries `lines_count`, `overlays_count`, `styles`, `is_memegen`, `api_base`. |
| `_client.py` | Connection to memegen: one retrying `requests.Session` per thread, and the API key header. |
| `_geometry.py` | Generated snapshot of upstream caption boxes for templates where the top/bottom-or-bands guess is wrong. Regenerate with `python scripts/update_template_geometry.py`; never hand-edit. |
| `_url.py` | memegen URL builder: `build_memegen_url`, `OverlaySpec`, `MEMEGEN_FONT_ALIASES`, `memegen_font_for`. |
| `_rendering.py` | `render_meme`: checks the options and chooses a backend (`_select_backend`). |
| `_backends/` | One module per backend: `memegen.py` (downloads the finished meme), `pillow.py` (multiline shrink-to-fit, outlines, caption bar) and `matplotlib.py` (`Axes.text`, also used on charts). They don't choose or fall back; `_rendering.py` does. |
| `_memify.py` | `render_memify`: captions on a chart or figure. |
| `_fonts.py` | Font lookup shared by the Pillow and matplotlib backends (matplotlib's font manager, Mona Sans fallback). |
| `_save.py` | `output_path` / `save_figure`: the one place that writes image files, with borderless defaults and alt text metadata. |
| `_warn.py` | `warn_user`: a `UserWarning` attributed to the caller's line, not to memeplotlib. Also the messages about ignored options and wrong arguments. |
| `_layout.py` | `figure_for_image` creates the figure for a picture. `extend_figure` adds space above or below a figure without changing its charts, for `memify(make_room=True)` and `memify(layout="top")`. |
| `_gallery.py` | Figures with several pictures: `gallery()`, `preview()`, `grid()`. |
| `_fallback.py` | Finds fonts for characters that the caption font lacks, and the system's color emoji font. |
| `_alt.py` | Alt text: generated descriptions for `meme`/`memify`/`Meme`, `get_alt_text`, and savefig metadata (PNG/SVG `Description`, PDF `Subject`). |
| `_text.py` | Text styling helpers (`upper`/`lower`/`none`) and memegen URL encoding (`encode_text_for_url`). |
| `_config.py` | RcParams-style `MemeplotlibConfig` mapping + `rc_context` context manager. |
| `_cache.py` | `decode_image` (EXIF-aware, read-only RGBA). Two-level cache: in-memory LRU + disk cache via `platformdirs`. Caches both blanks and memegen-rendered URLs (keyed by URL hash). |
| `__main__.py` | Argparse CLI: `memeplotlib {list,search,info,gallery,preview,meme}`. |
| `_mcp.py` | MCP server using the official `mcp` SDK. |
| `fonts/` | Bundled SIL OFL display fonts: Mona Sans Condensed Black (stands in for Impact) and Anton (by name only). Ship the files unmodified: "Mona Sans" is a reserved font name. |

## API contract — match this for new code

- **`ax=None` pattern.** Public rendering functions accept `ax: Axes | None = None` and create a new figure/axes when `None`. Mirrors `seaborn` and `pandas.plot`.
- **Return `(Figure, Axes)`** (or just `Axes` for single-axes helpers). Do **not** call `plt.show()` implicitly. `meme()` and `memify()` default to `show=False`.
- **`Meme` class is chainable** — `top/bottom/text/line/with_backend` return `self`. Don't break this.
- **`config` is a `MutableMapping`**, not an attribute namespace. Use `config["font"] = ...`, never `config.font = ...`. For scoped overrides, use `with rc_context({"font": "comic"}):`.
- **`config` keys are validated**: setting an unknown key raises `KeyError`; setting a wrong-typed value raises `ValueError`. The set of keys is fixed in `_config._VALIDATORS`.
- **NumPy-format docstrings** for every public function and method. Sections in this order: Parameters, Returns, Raises, Notes, Examples. Same-line summaries (`"""Do X."""\n\nLong body...`) are the matplotlib convention and are excluded from `numpydoc validate` (GL01).
- **Type hints on every public signature**, `mypy --strict src/memeplotlib` clean. Use `# type: ignore[code]` only for matplotlib internals that strict typing genuinely cannot express, with a one-line comment explaining why.

### Rendering backends — match this for new code

- **Three backends**: `"memegen"` (default for memegen catalog templates),
  `"pillow"` (default for custom images / when client-only knobs are
  passed), `"matplotlib"` (legacy, opt-in). The `"auto"` policy picks
  between the first two; `"matplotlib"` must be requested explicitly.
- **Sentinel pattern in `meme()`**: every knob that should influence
  backend selection (`outline_color`, `outline_width`, `fontsize`) defaults
  to the module-private `_UNSET` sentinel — never `None` — so the
  dispatcher can tell "user passed it" from "user accepted the default".
- **Forward `**kwargs` to `Axes.text`** under the matplotlib backend only.
  Passing any `**text_kwargs` under `backend="auto"` selects the
  matplotlib backend (the only one that can apply them); under an
  explicit `backend="memegen"` or `"pillow"` they are ignored with a
  `UserWarning`.
- **Never drop an option silently**: if the chosen backend can't apply a
  per-call option, warn through `warn_ignored_options`.
- **memegen never honors custom outlines**: any non-default
  `outline_color` / `outline_width`, passed or set in `config`, forces the
  Pillow backend under `auto`. memegen always renders a hard-coded black
  stroke.
- **`layout="top"` is a Pillow job under `auto`**, because memegen's caption bar
  has a fixed height and cuts text off. memegen draws it only when another
  option needs memegen. Bars default to black text as typed, no outline.
- **A figure holds one frame.** `save_figure` writes memegen's own file for an
  animated meme (`_backends.memegen.fetch_animation`).
- **Per-line overrides** belong on `Meme.line(index, text, ...)`, not
  `Meme.text(index, text)`. `text()` keeps its existing
  `(index, text)` signature; `line()` extends it with kwarg overrides
  and forces the Pillow backend.
- **Memegen font set is a closed set** — `_url.MEMEGEN_FONT_ALIASES`
  enumerates names memegen accepts. `memegen_font_for(font)` returns
  `None` for fonts memegen can't render; the dispatcher then routes to
  Pillow.
- **memegen URL escapes**: build URLs via `build_memegen_url`, never
  string-concatenate paths. Empty lines are encoded as `_` to preserve
  slot ordering. Tilde escapes (`~q`, `~a`, ...) must NOT be
  percent-encoded by query-param quoting; `_format_query_value` keeps
  `~,/:` safe.
- **Backend selection respects `config["backend"]`**: `render_meme` first
  collapses `backend="auto"` to `config["backend"]`, then runs the
  heuristic in `_select_backend`.

## Test conventions

- Tests live in `tests/`, mirroring `src/memeplotlib/` modules.
- All network is mocked. The autouse `_block_real_network` fixture in
  `tests/conftest.py` disables real TCP socket creation. Tests that
  legitimately need a TCP listener (pytest-httpserver) opt out via
  `@pytest.mark.allow_network`.
- Use the `memegen` fixture for a stand-in service, `requested(memegen)` for the
  addresses that were asked for, and `template_json()` for a template's data.
- Unexpected warnings fail the test (`filterwarnings` in `pyproject.toml`).
- `tests/test_docstrings.py` runs the docstring examples, so don't mark them `+SKIP`.
  `tests/test_docs_code.py` runs the code on the docs pages that it lists.
- HTTP responses are mocked with `responses`. For retry / timeout
  behavior `responses` cannot model, use `pytest-httpserver`.
- `tests/test_docs_templates.py` checks the template IDs in the README, docs,
  examples and tutorial against `tests/memegen_template_ids.txt`. Refresh that
  list with `python scripts/update_template_geometry.py`; never hand-edit.
- Image-comparison tests use `pytest-mpl` with baselines under
  `tests/baseline/` (matplotlib >= 3.11) and
  `tests/baseline/mpl-pre-3.11/` (older matplotlib, which the
  oldest-dependencies release job installs; text extents differ). Regenerate with
  `pytest --mpl-generate-path=tests/baseline`, or
  `.../tests/baseline/mpl-pre-3.11` under matplotlib < 3.11.
- `tests/test_boundaries.py` (unusual input) and `tests/test_random_captions.py`
  (Hypothesis, same captions every run). Render-time text goes through
  `_text.clean_caption` first; sizes through `_text.check_sizes`.
- Coverage gate: `fail_under = 85` (currently 98%).

## Definitions of done

**Adding a new public function** — needs all of: numpy-format docstring;
`ax=None` if it draws; type hints; tests in the matching `tests/test_*.py`
including a `**kwargs` forward test if applicable; entry in `docs/api.rst`; row in
the table of `docs/choosing.rst` (and a box in its flow chart if beginners need it);
addition to `__init__.__all__` and re-export.

**Adding or editing a part of the tutorial or a beginner page** — `docs/gallery/tutorial/plot_*.py` become
pages and notebooks under `docs/tutorial/` (generated, not committed). Follow
"Writing for beginners" and "Writing a part of the tutorial" in
[docs/conventions.rst](docs/conventions.rst).

**Adding an example to any page or docstring** — follow "Choosing memes for the docs" in
`docs/conventions.rst`: a new meme each time, at most four pages per template, one joke per
page. `docs/tools/sample_photo.py` downloads the sample photo `my_photo.jpg`.

**Changing the rendering pipeline** — regenerate `tests/baseline/` with
`pytest --mpl-generate-path=tests/baseline` and visually inspect the diffs
before committing. If a baseline change is intentional, mention it in the
commit body.

**Bumping a runtime dependency** — update `pyproject.toml`, the
`oldest-dependencies` job in `release-tests.yml`, and the conda recipe at
`packaging/conda/meta.yaml` (it uses `matplotlib-base`, not `matplotlib`). The conda-forge
recipe describes the latest *published* release, so it changes after the release: see
"After publishing" in [CONTRIBUTING.md](CONTRIBUTING.md#releasing).

**Cutting a release** — follow "Releasing" in [CONTRIBUTING.md](CONTRIBUTING.md#releasing).
It lists the files to change, the tests to run and the checks after publishing. Agents
also follow these rules:

- Merging the release PR publishes nothing. Publishing the *GitHub release* uploads to PyPI
  and the `brianckeegan` conda channel, and a version on PyPI can't be replaced. Stop and
  ask before that step.
- Never push to `conda-forge/memeplotlib-feedstock`: conda-forge publishes every branch
  there. Work from a fork, and let the maintainer merge.
- Test the published packages in new environments with an empty cache, without `PYTHONPATH`.
  The conda-forge index can take an hour or more to list a new version, and conda and
  micromamba can keep using a saved copy of the old one.

## Commands

```bash
# Install
pip install -e ".[dev,docs,mcp]"

# Quality gates
ruff check .
black --check .
mypy --strict src/memeplotlib

# Tests (with image comparison and coverage)
pytest --cov --mpl

# Regenerate image baselines
pytest --mpl-generate-path=tests/baseline

# Docs (warnings as errors)
sphinx-build -W docs docs/_build
# Preview one part of the tutorial
sphinx-build -D sphinx_gallery_conf.filename_pattern=plot_2 docs docs/_build

# numpydoc validation (uses [tool.numpydoc_validation] from pyproject.toml)
numpydoc lint src/memeplotlib/_api.py src/memeplotlib/_meme.py src/memeplotlib/_url.py

# Build & inspect wheel
python -m build && unzip -l dist/*.whl | grep -E "fonts/|LICENSE"

# CLI
memeplotlib list
memeplotlib meme buzz "hello" "world" --out /tmp/hello.png

# MCP server
memeplotlib-mcp   # reads JSON-RPC on stdin
```

## Things that bit us

- **memegen silently leaves out characters its fonts lack**: Greek, Cyrillic, CJK,
  and even "♥" and the en dash. `_url.memegen_drops` lists them, and `auto` then
  uses Pillow. The rule comes from trying characters on the live service.
- **Right-to-left text comes out backward** in matplotlib < 3.11, and in Pillow
  without raqm and FriBiDi (usual on Windows). Tests that draw it must expect a warning.
- **matplotlib < 3.11 can't open color emoji fonts** (`FT2Font` raises). Only
  Pillow may touch `_fallback.emoji_font()`. Test font changes on both versions.

- **Pillow draws text from the ascender line, not from the visible glyphs.**
  `textbbox` returns nonzero `left`/`top`; subtract them when positioning
  text or captions land too low and get clipped.
- **`requests` keeps custom headers on cross-host redirects** (it strips
  only `Authorization`). `_client._Session` drops `X-API-KEY`; send any
  request carrying the key through `get_session()`.
- **The mcp SDK runs sync tools in worker threads.** Anything touching
  pyplot in `_mcp.py` must hold `_render_lock`.
- **macOS APFS is case-insensitive** by default. `Meme` (class) and
  `meme` (function) collide as autosummary stub filenames. Use direct
  `.. autoclass::` / `.. autofunction::` blocks in `docs/api.rst`
  instead of `.. autosummary:: :toctree: generated`.
- **Sphinx-gallery hits the live memegen API** when building docs. Any
  failed tutorial part or example fails the build, memegen outages included;
  `docs/conf.py` explains why and what to do.
- **`pydata-sphinx-theme`** must be in the `docs` extras of
  `pyproject.toml`. It's referenced from `docs/conf.py::html_theme` and
  `sphinx-build` will hard-fail without it.
- **Hatch's default file-include misses `src/memeplotlib/fonts/*.ttf`**
  in some configurations — we set
  `[tool.hatch.build.targets.wheel.force-include]` explicitly to
  guarantee the bundled fonts ship in the wheel.
- **`responses` doesn't model timeout / connection errors** — use
  `pytest-httpserver` for retry-and-timeout tests, opt out of the global
  socket block with `@pytest.mark.allow_network`.
- **`config["cache_dir"]` is resolved lazily** by `TemplateCache` when
  no explicit `cache_dir` is passed. The autouse `_isolated_cache_dir`
  fixture in `tests/conftest.py` points it and the platform default at `tmp_path`, so tests never
  touch the user's real cache. Tests touching the registry should still
  `monkeypatch.setitem(config, "cache_enabled", False)` when they need
  a guaranteed cache miss. `Template.get_image()` honors
  `config["cache_enabled"]` so disabling at the config level is
  sufficient — you do not also need to construct a fresh `TemplateCache`.
- **memegen rendered URLs are dynamic** — the path embeds caption text,
  so mock them with a regex (`memegen_rendered_pattern` in `tests/conftest.py`)
  rather than hard-coding the full URL.
- **Tests get the default backend**, like users. A test that looks at `ax.texts` needs
  the `matplotlib_backend` fixture; the other backends draw a picture.

## Branching / PRs

- Feature branches: `feat/<short-name>`.
- Bugfix branches: `fix/<short-name>`.
- Open one PR per logical change. `ci.yml` runs lint only (ruff, black,
  `mypy --strict`) on every push/PR — run `pytest --cov --mpl` locally
  before pushing. The full Python 3.11–3.15 × ubuntu/macos/windows matrix,
  oldest-dependencies job, docs build and wheel check live in `release-tests.yml`: it gates every
  PyPI publish and can be run by hand (Actions → "Release tests" → Run
  workflow); run it on the release PR before merging.
- Release Drafter writes the draft of the GitHub release notes from PR
  labels: `breaking`, `feature`, `fix`, `docs`, `internal`.
