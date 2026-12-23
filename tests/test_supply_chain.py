"""Verify workflow pins, dependency sources, citation files and docs SEO assets."""

from __future__ import annotations

import re
import runpy
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")
SHA_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")


def test_workflows_pin_actions_to_full_shas() -> None:
    workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
    assert workflows
    unpinned: list[str] = []
    for wf in workflows:
        for lineno, line in enumerate(wf.read_text(encoding="utf-8").splitlines(), 1):
            match = USES_RE.match(line)
            if not match:
                continue
            ref = match.group(1)
            if ref.startswith("./"):
                continue
            if not SHA_RE.match(ref):
                unpinned.append(f"{wf.name}:{lineno}: {ref}")
    assert not unpinned, f"Unpinned GitHub Actions refs: {unpinned}"


def test_pyproject_has_no_unpinned_git_sources() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    uv_sources = pyproject.get("tool", {}).get("uv", {}).get("sources", {})
    for pkg, spec in uv_sources.items():
        if isinstance(spec, dict) and "git" in spec:
            assert spec.get("rev") or spec.get("tag"), (
                f"Unpinned git source for {pkg}: {spec}"
            )


def test_citation_files_name_the_newest_release() -> None:
    script = runpy.run_path(str(ROOT / "scripts" / "sync_release_metadata.py"))
    stale = [path.name for path in script["stale_files"](ROOT)]
    assert stale == []


def test_docs_seo_assets_exist() -> None:
    robots = (ROOT / "docs" / "source" / "robots.txt").read_text(encoding="utf-8")
    assert "Content-Signal: search=yes, ai-input=yes, ai-train=yes" in robots
    assert "Sitemap: https://pychum.rgoswami.me/sitemap.xml" in robots
    assert (ROOT / "docs" / "source" / "llms.txt").is_file()
    assert (ROOT / "docs" / "source" / "llms-full.txt").is_file()
