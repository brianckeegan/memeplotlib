# Contributing to memeplotlib

Thanks for your interest in contributing to memeplotlib!

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/brianckeegan/memeplotlib.git
   cd memeplotlib
   ```

2. Install in editable mode with dev dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

3. Run the tests:
   ```bash
   pytest
   ```

## Code Style

- **Type hints**: Use type annotations on all public functions (PEP 604 union syntax `X | Y`).
- **Docstrings**: NumPy-style docstrings on all public classes and functions.
- **Imports**: Always include `from __future__ import annotations` at the top of each module.
- **Linting**: We use [ruff](https://docs.astral.sh/ruff/) with a line length of 99. Run `ruff check .` before submitting. [black](https://black.readthedocs.io/) formats the code.
- **Naming**: Private modules use a leading underscore (e.g., `_api.py`). Public API is re-exported from `__init__.py`.

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=memeplotlib

# Run the tests that use the live memegen service, which are skipped by default
pytest -m "integration or slow"
```

## Building the Docs

```bash
pip install -e ".[docs]"
sphinx-build -W docs docs/_build
```

Then open `docs/_build/index.html` in a browser. The build needs an internet
connection, because it runs the tutorial and the examples. See
[docs/conventions.rst](docs/conventions.rst) for how to write tutorial pages and other
beginner pages.

## Pull Request Process

1. Create a feature branch from `main`.
2. Make your changes with clear, descriptive commits.
3. Add or update tests for any new or changed functionality.
4. Ensure these pass:
   ```bash
   pytest --mpl
   ruff check .
   black --check .
   mypy --strict src/memeplotlib
   ```
5. Open a PR with a description of what changed and why.

## Adding New Templates

memeplotlib discovers templates dynamically from the [memegen API](https://api.memegen.link).
The service doesn't say where each template's captions go, so
`src/memeplotlib/_geometry.py` holds a copy of that data. Refresh it with
`python scripts/update_template_geometry.py`; don't edit it by hand.

## Releasing

This part is for maintainers. A release reaches four places:

| Place | How it gets there |
| --- | --- |
| [PyPI](https://pypi.org/project/memeplotlib/) | `publish_pypi.yml`, when you publish the GitHub release and the release tests pass |
| [`brianckeegan` conda channel](https://anaconda.org/brianckeegan/memeplotlib) | `publish_conda.yml`, when you publish the GitHub release |
| [conda-forge](https://anaconda.org/conda-forge/memeplotlib) | a pull request on the [feedstock](https://github.com/conda-forge/memeplotlib-feedstock), after PyPI has the release |
| [The website](https://brianckeegan.github.io/memeplotlib/) | `docs.yml`, on every merge to `main` and every release |

### Prepare the release

1. On a branch, write the new version in these files. `tests/test_versions.py` checks that
   the first four agree with each other, but not the date or the two lists of changes.
   - `src/memeplotlib/__init__.py` (`__version__`)
   - `pyproject.toml` (`version`)
   - `packaging/conda/meta.yaml` (`version`)
   - `CITATION.cff` (`version`, and also `date-released`)
   - `CHANGELOG.md`: move the entries under "Unreleased" to a heading with the version and
     the date.
   - `docs/whats_new.rst`: add a section for the version at the top.
2. If a dependency changed, check that `pyproject.toml`, `packaging/conda/meta.yaml` and the
   `oldest-dependencies` job in `release-tests.yml` have the same oldest versions.
3. Open a pull request. Then run the full tests on its branch: Actions → "Release tests" →
   "Run workflow". Merge when they pass.

### Publish

Merging doesn't publish anything. On the
[releases page](https://github.com/brianckeegan/memeplotlib/releases), open the draft that
Release Drafter wrote, check that the tag is the new version with a `v` in front (such as
`v1.2.3`) and that the target is `main`, and publish it.

Check first: PyPI never accepts the same version twice, so you can only fix a mistake with a
new version.

### After publishing

1. Wait for the "Publish to PyPI", "Publish to Conda", "Deploy Docs to GitHub Pages" and
   "Regenerate Example Images" workflows. The last one may push new pictures to `main`.
   If "Publish to Conda" can't sign in, the `ANACONDA_API_TOKEN` secret has probably expired.
   Save a new token and run the job again. PyPI needs no token.
2. Update conda-forge. Its bot opens a pull request on the feedstock, usually within a few
   hours, with the new version and `sha256`. The bot may not notice other changes, so
   compare the recipe with `packaging/conda/meta.yaml`: dependencies, commands and license
   files. You can push fixes to the bot's branch. Merge when the checks pass.

   If the bot doesn't open one, do it from a **fork** of the feedstock. In
   `recipe/recipe.yaml`, set `version`, set `sha256` to the one that PyPI shows for the
   `.tar.gz` file, and set the build `number` to 0. Never push a branch to the feedstock
   itself, because conda-forge publishes every branch there.
3. Copy the changes in the feedstock's recipe to `packaging/conda-forge/recipe.yaml`.
4. Install the release from each place in a new environment, and make a meme with it:

   ```bash
   python -m pip install --no-cache-dir memeplotlib==1.2.3
   conda create -n test-release --override-channels -c conda-forge memeplotlib=1.2.3
   ```

   conda-forge can take an hour or more to list a new version. If conda still doesn't find it,
   run `conda clean --index-cache` and try again.

To change only the recipe, and not the version, add 1 to the build `number` on the feedstock.
