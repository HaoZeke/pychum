# pychum

Generates input files for single computational chemistry runs: ORCA from TOML, eOn and NWChem from Python.

[![docs](https://github.com/HaoZeke/pychum/actions/workflows/docs.yml/badge.svg)](https://pychum.rgoswami.me)
[![PyPI](https://img.shields.io/pypi/v/pychum)](https://pypi.org/project/pychum/)

![pychum](branding/logo/pychum_logo.png)

A **pure-python** library to generate input files for various common
computational chemistry workflows. This means:

- ORCA input from one `toml` file (NEB, geometry scans, extra blocks)
- The `config.ini` of eOn, and the NWChem side of its socket potential
- Dataclasses that check the values, and Jinja templates that write them
- Part of the [`rgpycrumbs`](https://github.com/HaoZeke/rgpycrumbs) suite alongside [`chemparseplot`](https://github.com/HaoZeke/chemparseplot) (shared unit helpers live in `chemparseplot.units`; suite pins live in **rgpkgs**)

This is a spin-off from `wailord` ([here](https://wailord.xyz)). **Tool split:**

- **`pychum`** - sole path for **single-run input generation** (ORCA Jinja/TOML,
  NWChem socket for eOn). Prefer `pychum` over wailord `inpGenerator`.
- **`chemparseplot`** - sole path for **parsing and plotting outputs** (including
  ORCA NEB via a public API that may use OPI internally; do not depend on `opi`
  directly).
- **`wailord`** - optional **batch/experiment** orchestration only; should call
  pychum + chemparseplot rather than reimplement ORCA I/O.

It is a companion to [`chemparseplot`](https://github.com/HaoZeke/chemparseplot)
(v1.8+ recommended) for uniform visualizations of computational chemistry outputs.

## Install

```bash
pip install pychum
```

pychum needs Python 3.11 or newer.

### Ecosystem Overview

`pychum` is part of the `rgpycrumbs` suite of interlinked libraries.

![pychum writes the input of eOn and ORCA, and chemparseplot reads their output](branding/logo/ecosystem.png)

### Features

#### Supported Engines

- NEB calculations
  - ORCA
  - EON
- Single point calculations
  - ORCA
  - EON

### Rationale

I needed to run a bunch of systems. `jobflow` / Fireworks / AiiDA were ideal,
until I realized only VASP is really well supported by them.

Also there were some minor problems with the ORCA input parser...

- It chokes on multiple `#` symbols, so `# MaxIter 50 # something` will error
  out on `SOMETHING`
- No real ordering or syntax highlighting in major IDEs

Along with other minor inconveniences which make for enough friction over time
to necessitate this library.

## Usage

A function takes the configuration and returns the text of the input file:

```python
import pychum

print(pychum.render_orca("water.toml"))
```

The [tutorial](https://pychum.rgoswami.me/tutorial.html) shows the TOML file for it, an NEB, and the inputs of eOn and NWChem.

## Development

```bash
uv sync --all-extras
uv run pytest               # the tests
uvx prek run -a             # the linters
pixi run -e docs docbld     # the manual in docs/build
```

The notebooks in `nb` show the intermediate steps of a generated file:

```bash
uv run --with jupyterlab --with jupytext jupyter lab
```

[CONTRIBUTING.md](CONTRIBUTING.md) says how to send a change.
A maintainer releases as the [shared guide](https://github.com/stackhands/.github/blob/main/RELEASING.md) describes.

### Adding ORCA blocks

Changes are to be made in the following files under the `pychum/engine/orca/` folder:

- The relevant `.jinja` file in the `_blocks` directory
- The configuration loading mechanism in `config_loader.py`
- The dataclasses in `_dataclasses.py`
- A sample test `.toml` file under `tests/test_orca`

While working on this, it may be instructive to use the `nb` folder notebooks.
Also all PRs must include a full test suite for the new blocks.

## License

MIT. However, this is an academic resource, so **please cite** as much as possible
via:

- The Zenodo DOI for general use.
- The `wailord` paper for ORCA usage
