#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare the citation files with the newest release in CHANGELOG.md.

The first dated heading of the changelog supplies the version and the date of
codemeta.json and CITATION.cff, and pyproject.toml the requirements. Without
--write a difference is an error. TAG, for example v1.6.0, has to name the
version of that heading.
"""

import argparse
import json
import re
import tomllib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = re.compile(
    r"^## \[(\d+\.\d+\.\d+)\]\([^)]+\) - (\d{4}-\d{2}-\d{2})$", re.MULTILINE
)


def newest_release(root):
    """Return the version and the ISO date of the first changelog heading."""
    match = HEADING.search((root / "CHANGELOG.md").read_text(encoding="utf-8"))
    if match is None:
        msg = "CHANGELOG.md has no dated release heading"
        raise ValueError(msg)
    version, published = match.groups()
    return version, date.fromisoformat(published).isoformat()


def stale_files(root):
    """Return the new text of each citation file that is out of date."""
    version, published = newest_release(root)
    with (root / "pyproject.toml").open("rb") as stream:
        requirements = tomllib.load(stream)["project"]["dependencies"]
    stale = {}

    path = root / "codemeta.json"
    codemeta = json.loads(path.read_text(encoding="utf-8"))
    current = codemeta | {
        "version": version,
        "datePublished": published,
        "softwareRequirements": requirements,
    }
    if current != codemeta:
        stale[path] = json.dumps(current, indent=2, ensure_ascii=False) + "\n"

    path = root / "CITATION.cff"
    text = citation = path.read_text(encoding="utf-8")
    for key, value in (("version", version), ("date-released", published)):
        text, count = re.subn(rf"(?m)^{key}: .*$", f'{key}: "{value}"', text)
        if count != 1:
            msg = f"CITATION.cff has {count} top-level {key} lines, not one"
            raise ValueError(msg)
    if text != citation:
        stale[path] = text
    return stale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", nargs="?", help="tag that is about to be released")
    parser.add_argument("--write", action="store_true", help="update the files")
    args = parser.parse_args()

    version, published = newest_release(ROOT)
    if args.tag and args.tag != f"v{version}":
        parser.exit(1, f"CHANGELOG.md starts with {version}, not with {args.tag}\n")
    stale = stale_files(ROOT)
    if stale and not args.write:
        names = " and ".join(path.name for path in stale)
        parser.exit(1, f"{names} do not match {version} of {published}: use --write\n")
    for path, text in stale.items():
        path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
