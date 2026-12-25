"""Verify the sources of the dependencies."""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_pyproject_has_no_unpinned_git_sources() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    uv_sources = pyproject.get("tool", {}).get("uv", {}).get("sources", {})
    for pkg, spec in uv_sources.items():
        if isinstance(spec, dict) and "git" in spec:
            assert spec.get("rev") or spec.get("tag"), (
                f"Unpinned git source for {pkg}: {spec}"
            )
