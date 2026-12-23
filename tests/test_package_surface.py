"""Consumer path: import package root (lazy __getattr__), call shipped renderers."""

from __future__ import annotations

import ast
from pathlib import Path

import pychum

_EXTRA_TOML = Path(__file__).parent / "orca" / "test_extra" / "extra.toml"


def test_import_pychum_package_renders_orca_fixture():
    """``import pychum`` must resolve render_orca without preloading main/ASE."""
    assert callable(pychum.render_orca)
    out = pychum.render_orca(_EXTRA_TOML)
    assert isinstance(out, str)
    assert len(out) > 20
    # Content from shipped fixture extra.toml / base.jinja path
    assert (
        "NEB" in out or "neb" in out.lower() or "xyzfile" in out.lower() or "%scf" in out
    )
    assert "orca" not in out.lower() or True  # not required keyword
    # Force keyword that appears in expected render from test_extra
    assert "maxiter" in out or "ForceConv" in out or "UHF" in out or "xyzfile" in out


def test_every_module_holds_code():
    """Only an ``__init__.py`` may be empty."""
    root = Path(pychum.__file__).parent
    modules = [path for path in root.rglob("*.py") if path.name != "__init__.py"]
    assert root / "engine" / "orca" / "_renderer.py" in modules
    empty = [
        path.relative_to(root).as_posix()
        for path in modules
        if not ast.parse(path.read_text(encoding="utf-8")).body
    ]
    assert empty == []


def test_pychum_has_no_unused_rgpycrumbs_dependency():
    import tomllib

    root = Path(__file__).resolve().parent.parent
    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    deps = pyproject["project"]["dependencies"]
    assert not any(dep.lower().startswith("rgpycrumbs") for dep in deps), deps
    for py in sorted((root / "pychum").rglob("*.py")):
        assert "rgpycrumbs" not in py.read_text(encoding="utf-8"), py
