---
title: Installation
---

# Installation

`formulae-api` needs **Python 3.9 or later** and **pandas 2.0 or later**. It is
not published on PyPI, so you install it from the project folder.

```bash
uv venv
uv pip install -e ".[dev]"
```

Without [uv](https://docs.astral.sh/uv/):

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

For the charts of the [examples](../examples/index.md), also install:

```bash
uv pip install matplotlib seaborn jupyter
```

## Get the data

The timing files are not included with the project. Download the seasons you
need, for example:

```bash
python scripts/download.py 12
```

See [Data](data.md).

## Check the installation

```bash
.venv/bin/python -c "import formulae_api; print(formulae_api.__version__)"
```

## Run the tests

```bash
.venv/bin/python -m pytest                               # all tests
.venv/bin/python -m pytest tests/test_season.py          # every round of your data
.venv/bin/python -m pytest tests/test_season.py -k r03   # round 3 of each season
```

Some tests currently fail because of gaps in the data. See the
[release notes](../release-notes.md).

Next: the [quick start](quick-start.md).
