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
