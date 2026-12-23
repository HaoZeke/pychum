Generates input files for single computational chemistry runs: ORCA from TOML, eOn and NWChem from Python.


# Table of Contents

-   [About](#org11d10e4)
    -   [Ecosystem Overview](#orgaaba97d)
    -   [Features](#org6c54325)
    -   [Rationale](#orgd3ba4b9)
-   [Usage](#org69f3a78)
-   [Development](#org2892067)
    -   [Adding ORCA blocks](#org8ed31e9)
    -   [Documentation](#org37a158b)
-   [License](#orge66345d)


<a id="org11d10e4"></a>

# About

![img](branding/logo/pychum_logo.png)

[![Hatch project](https://img.shields.io/badge/%F0%9F%A5%9A-Hatch-purple.svg)](https://github.com/pypa/hatch)

A **pure-python** library to generate input files for various common
computational chemistry workflows. This means:

-   ORCA input from one `toml` file (NEB, geometry scans, extra blocks)
-   The `config.ini` of eOn, and the NWChem side of its socket potential
-   Dataclasses that check the values, and Jinja templates that write them
-   Part of the [`rgpycrumbs`](https://github.com/HaoZeke/rgpycrumbs) suite alongside [`chemparseplot`](https://github.com/HaoZeke/chemparseplot) (shared unit helpers live in `chemparseplot.units`; suite pins live in **rgpkgs**)

This is a spin-off from `wailord` ([here](https://wailord.xyz)). **Tool split:**

-   **`pychum`** — sole path for **single-run input generation** (ORCA Jinja/TOML,
    NWChem socket for eOn). Prefer `pychum` over wailord `inpGenerator`.
-   **`chemparseplot`** — sole path for **parsing and plotting outputs** (including
    ORCA NEB via a public API that may use OPI internally; do not depend on `opi`
    directly).
-   **`wailord`** — optional **batch/experiment** orchestration only; should call
    pychum + chemparseplot rather than reimplement ORCA I/O.

It is a companion to [`chemparseplot`](https://github.com/HaoZeke/chemparseplot)
(v1.8+ recommended) for uniform visualizations of computational chemistry outputs. Install with `pip install pychum` (Python ≥3.11); develop with `pixi run -e test test` or `uv sync --extra test`.


<a id="orgaaba97d"></a>

## Ecosystem Overview

`pychum` is part of the `rgpycrumbs` suite of interlinked libraries.

![img](branding/logo/ecosystem.png)


<a id="org6c54325"></a>

## Features


### Supported Engines

-   NEB calculations
    -   ORCA
    -   EON
-   Single point calculations
    -   ORCA
    -   EON


<a id="orgd3ba4b9"></a>

## Rationale

I needed to run a bunch of systems. `jobflow` / Fireworks / AiiDA were ideal,
until I realized only VASP is really well supported by them.

Also there were some minor problems with the ORCA input parser&#x2026;

-   It chokes on multiple `#` symbols, so `# MaxIter 50 # something` will error
    out on `SOMETHING`
-   No real ordering or syntax highlighting in major IDEs

Along with other minor inconveniences which make for enough friction over time
to necessitate this library.


<a id="org69f3a78"></a>

# Usage

A function takes the configuration and returns the text of the input file:

    import pychum
    
    print(pychum.render_orca("water.toml"))

The [tutorial](https://pychum.rgoswami.me/tutorial.html) shows the TOML file for it, an NEB, and the inputs of eOn and NWChem.


<a id="org2892067"></a>

# Development

Before writing tests it is helpful to often visualize the intermediate steps.
For this we can setup a complete development environment including the notebook
server.

    uv sync --all-extras
    uv run --with jupyterlab --with jupytext jupyter lab

Then go through the `nb` folder notebooks.


<a id="org8ed31e9"></a>

## Adding ORCA blocks

Changes are to be made in the following files under the `pychum/engine/orca/` folder:

-   The relevant `.jinja` file in the `_blocks` directory
-   The configuration loading mechanism in `config_loader.py`
-   The dataclasses in `_dataclasses.py`
-   A sample test `.toml` file under `tests/test_orca`

While working on this, it may be instructive to use the `nb` folder notebooks.
Also all PRs must include a full test suite for the new blocks.


<a id="org37a158b"></a>

## Documentation


### Readme

The `readme` can be constructed via:

    ./scripts/org_to_md.sh readme_src.org readme.md


<a id="orge66345d"></a>

# License

MIT. However, this is an academic resource, so **please cite** as much as possible
via:

-   The Zenodo DOI for general use.
-   The `wailord` paper for ORCA usage
