# Changelog

<!-- towncrier release notes start -->

## [1.5.0](https://github.com/HaoZeke/pychum/tree/v1.5.0) - 2026-12-16

### Added

- eOn generator exposes write_movies and Debug config dataclasses and an INI renderer.

### Fixed

- Drop the unused rgpycrumbs runtime dependency and refresh the lock.


## [1.4.5](https://github.com/HaoZeke/pychum/tree/v1.4.5) - 2026-12-09

### Fixed

- Removed unsupported `--locked` flag from `uv build` in release workflow.

## [1.4.4](https://github.com/HaoZeke/pychum/tree/v1.4.4) - 2026-12-08

### Documentation

- Migrated Sphinx documentation to Org-mode only and removed `myst-parser`.
- Full Shibuya theme (Ecosystem nav, intersphinx, autoapi) shared with
  rgpycrumbs and chemparseplot.

### Removed

- `pychum.units` is a deprecation stub and no longer constructs a pint
  `UnitRegistry`. ConfigLoader no longer builds discarded `UnitConversion`
  objects. `pint` is not a runtime dependency; suite unit conversion lives
  in `chemparseplot.units`.

### CI

- Updated GitHub Actions artifact action pins.

## [1.4.3](https://github.com/HaoZeke/pychum/tree/v1.4.3) - 2026-07-09

### Changed

- Require ``rgpycrumbs>=1.9.16`` for suite config/locks (rgpkgs.toml /
  ``~/.config/rgpkgs``). Document that pychum does not invent its own pin file.

## [1.4.2](https://github.com/HaoZeke/pychum/tree/v1.4.2) - 2026-06-27

### Changed

- Documentation aligned with the rgpycrumbs / chemparseplot 1.8 ecosystem (install pins and tutorial links).
- Topic branches collapsed onto `main`; release cut from the integrated line.

### Fixed

- README install/quickstart reflects current ORCA/eOn generators and companion package versions.


## [1.4.1](https://github.com/HaoZeke/pychum/tree/v1.4.1) - 2026-03-23

### Added

- Pixi test environment with multi-env coverage collection (`pixi run cov`).
- 49 new tests in `test_coverage_boost.py` covering units, _base, main, eon/_renderer,
  orca/config_loader, orca/_dataclasses (all validators).

### Fixed

- ASE Atoms iteration in `render_nwchem` (`for atom in atoms` instead of tuple unpacking).

### Changed

- Test coverage boosted from 68% to 99%.

## [1.4.0](https://github.com/HaoZeke/pychum/tree/v1.4.0) - 2026-03-15

### Added

- Diataxis documentation structure: tutorial, API reference (autodoc), developer guides
(dataclasses, templates, validators, ORCA blocks), how-to guides, and reference (glossary).
Switched to shibuya Sphinx theme. ([#docs_tutorials](https://github.com/HaoZeke/pychum/issues/docs_tutorials))


## v1.1.0 - 2026-02-21

### Added

- `uv`-first development workflow, replacing PDM.
- Core dependencies on `rgpycrumbs>=1.1.0` and `chemparseplot>=1.1.0`.
- Standard optional dependency groups for `test`, `lint`, `cli`, and `doc`.

### Changed

- Renamed package and all internal imports back to `pychum` (from `pychumpchem`) for PyPI consistency.
- Updated ORCA input templates and test expectations for NEB blocks.
- Synchronized project version to `1.1.0` across `pixi.toml` and metadata.

### Fixed

- Coverage path configurations in `pyproject.toml`.
- Mass-corrected all legacy `pychum` imports in tests and notebooks.
