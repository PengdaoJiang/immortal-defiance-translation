#!/usr/bin/env python3
"""Compile the proposed insertion-only successor patch without editing source."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def find_root(start: Path) -> Path:
    for parent in start.resolve().parents:
        if (parent / "scripts/m2_recovery_successor.py").is_file():
            return parent
    raise RuntimeError("repository root not found")


ROOT = find_root(Path(__file__))
SOURCE = ROOT / "scripts/m2_recovery_successor.py"
PATCH = Path(__file__).with_name("m2_recovery_successor.py.patch")
EXPECTED_SOURCE_SHA256 = "FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def apply_insertions_in_memory(source: str, patch: str) -> str:
    old = source.splitlines()
    patch_lines = patch.splitlines()
    hunk_starts = [i for i, line in enumerate(patch_lines) if line.startswith("@@ ")]
    if len(hunk_starts) != 3:
        raise AssertionError(f"expected 3 narrow insertion hunks, got {len(hunk_starts)}")
    result: list[str] = []
    source_cursor = 0
    for hunk_number, hunk_line in enumerate(hunk_starts):
        match = re.match(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@", patch_lines[hunk_line])
        if not match:
            raise AssertionError("malformed unified diff hunk header")
        old_start, old_count = int(match.group(1)), int(match.group(2))
        new_count = int(match.group(4))
        begin = old_start - 1
        if begin < source_cursor:
            raise AssertionError("overlapping/out-of-order hunks")
        result.extend(old[source_cursor:begin])
        source_cursor = begin
        end = hunk_starts[hunk_number + 1] if hunk_number + 1 < len(hunk_starts) else len(patch_lines)
        consumed = 0
        produced = 0
        for line in patch_lines[hunk_line + 1 : end]:
            if line.startswith(" "):
                expected = line[1:]
                if source_cursor >= len(old) or old[source_cursor] != expected:
                    raise AssertionError(f"context mismatch at source line {source_cursor + 1}")
                result.append(old[source_cursor])
                source_cursor += 1
                consumed += 1
                produced += 1
            elif line.startswith("+"):
                result.append(line[1:])
                produced += 1
            elif line.startswith("-"):
                expected = line[1:]
                if source_cursor >= len(old) or old[source_cursor] != expected:
                    raise AssertionError(f"deletion mismatch at source line {source_cursor + 1}")
                source_cursor += 1
                consumed += 1
            else:
                raise AssertionError(f"unexpected diff line: {line!r}")
        if consumed != old_count:
            raise AssertionError(f"hunk consumed {consumed}, declared {old_count}")
        if produced != new_count:
            raise AssertionError(f"hunk produced {produced}, declared {new_count}")
    result.extend(old[source_cursor:])
    return "\n".join(result) + "\n"


def main() -> None:
    assert sha(SOURCE) == EXPECTED_SOURCE_SHA256, "locked source module changed"
    modified = apply_insertions_in_memory(SOURCE.read_text(encoding="utf-8"), PATCH.read_text(encoding="utf-8"))
    compile(modified, "candidate:m2_recovery_successor.py", "exec")
    assert "validate_legacy_asset_deliverables_successor" in modified
    assert "LEGACY_ASSET_RETIRED_M3_DELIVERABLES" in modified
    print(json.dumps({
        "valid": True,
        "source_sha256": EXPECTED_SOURCE_SHA256,
        "patch_sha256": sha(PATCH),
        "hunks": 3,
        "source_written": False,
        "python_compile": "pass",
    }, indent=2))


if __name__ == "__main__":
    main()
