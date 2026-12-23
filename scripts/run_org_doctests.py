#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2023-present Rohit Goswami <rog32@hi.is>
# SPDX-License-Identifier: MIT
"""Execute the Python code blocks of org-mode files.

The blocks of a file run in sequence, in a shared namespace and in an empty
temporary directory. Blocks of another language with ``:tangle NAME`` are
written there first. What a block prints has to be the next
``#+begin_example`` block. Blocks with ``:eval no`` or SKIP-DOCTEST are skipped.
"""

import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

BLOCK = re.compile(
    r"#\+begin_(src|example)([^\n]*)\n(.*?)#\+end_\1", re.DOTALL | re.IGNORECASE
)
TANGLE = re.compile(r":tangle\s+(\S+)")
# Org puts a comma before a line of a block that starts with * or #+
ESCAPE = re.compile(r"^([ \t]*),(,*(?:\*|#\+))", re.MULTILINE)


def read_blocks(org_path: Path) -> tuple[dict[str, str], list[tuple[int, str, str]]]:
    """Return the files to write, and (line, code, expected output) per block."""
    text = org_path.read_text(encoding="utf-8")
    files: dict[str, str] = {}
    blocks: list[tuple[int, str, str]] = []
    awaits_output = False
    for match in BLOCK.finditer(text):
        kind, header, body = match.groups()
        body = ESCAPE.sub(r"\1\2", body)
        if kind.lower() == "example":
            if awaits_output:
                line, code, _ = blocks[-1]
                blocks[-1] = (line, code, body)
                awaits_output = False
        elif header.split()[:1] == ["python"]:
            if ":eval no" in header or "SKIP-DOCTEST" in body:
                continue
            blocks.append((text[: match.start()].count("\n") + 1, body, ""))
            awaits_output = True
        elif tangle := TANGLE.search(header):
            files[tangle.group(1)] = body
    return files, blocks


def _lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.strip().splitlines()]


def run_blocks(org_path: Path, blocks: list[tuple[int, str, str]]) -> bool:
    """Run the blocks in sequence with a shared namespace."""
    namespace: dict = {}
    all_passed = True
    for i, (line, code, expected) in enumerate(blocks, 1):
        printed = io.StringIO()
        try:
            with contextlib.redirect_stdout(printed):
                exec(compile(code, str(org_path), "exec"), namespace)  # noqa: S102
            if printed.getvalue().strip() and _lines(printed.getvalue()) != _lines(
                expected
            ):
                msg = f"the example block does not show the output:\n{printed.getvalue()}"
                raise ValueError(msg)
            print(f"  Block {i} (line {line}): OK")
        except Exception as e:
            print(f"  Block {i} (line {line}): FAILED")
            print(f"    {type(e).__name__}: {e}")
            all_passed = False
    return all_passed


def main() -> int:
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file.org> [file2.org ...]")
        return 1

    all_passed = True
    for path_str in sys.argv[1:]:
        org_path = Path(path_str)
        if not org_path.exists():
            print(f"File not found: {org_path}")
            all_passed = False
            continue

        files, blocks = read_blocks(org_path)
        if not blocks:
            print(f"{org_path}: no Python block to run")
            all_passed = False
            continue

        print(f"{org_path}: {len(blocks)} Python block(s)")
        with tempfile.TemporaryDirectory() as workdir, contextlib.chdir(workdir):
            for name, body in files.items():
                Path(name).write_text(body, encoding="utf-8")
            if not run_blocks(org_path, blocks):
                all_passed = False

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
