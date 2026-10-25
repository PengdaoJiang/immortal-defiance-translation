"""Build the private two-file compatibility diff; never edit its live inputs."""
from __future__ import annotations

import ast
import difflib
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CODE = ROOT / "scripts/novel_pipeline.py"
SCHEMA = ROOT / "data/nomenclature/schema.md"
EXPECTED_RAW = "81634765813850C7223C2E324AB7BDD183EF89A9F971CEF8166C02CC4525436F"
EXPECTED_SCHEMA = "66285F31A15D89EF29B58ECF9555B90022CA97DE3DBAC02CA6B8E09A2AE06E1A"
FIELDS = ("depth", "cultural_density", "recurrence_scope", "mistranslation_risk")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def build() -> tuple[str, str, str, str]:
    raw = CODE.read_bytes()
    schema_raw = SCHEMA.read_bytes()
    assert sha(raw) == EXPECTED_RAW, "live code is not the authorized base"
    assert sha(schema_raw) == EXPECTED_SCHEMA, "live contract differs from read base"
    before = raw.decode("utf-8").replace("\r\n", "\n")
    after = before
    for field in FIELDS:
        old = f'        if row["{field}"] not in {{'
        new = f'        if (not external_route or row["{field}"] != "") and row["{field}"] not in {{'
        assert after.count(old) == 1, field
        after = after.replace(old, new, 1)
    schema_before = schema_raw.decode("utf-8").replace("\r\n", "\n")
    old = "## Controlled values\n\n"
    new = old + "Only the current `schema_version=2` / `acceptance_profile=zh-external-screening-v2` route permits an empty cell in `items.depth`, `items.cultural_density`, `items.recurrence_scope`, or `items.mistranslation_risk` when no planning rating was established. Populated cells must still use the enumerations below; historical v1 requires them. Empty is not `D`, `low`, approval, a no-upstream conclusion, or a waiver of screening, required N1 research, source qualification, name analysis, source anchors, or independent P/C/A. Keep all four columns and previously established values unchanged. The exact empty or populated values remain in the governed item subjects and Chinese projection; this compatibility rule neither fills nor erases ratings. Existing seed coverage and the historical v1 completion rules are unchanged.\n\n"
    assert schema_before.count(old) == 1
    schema_after = schema_before.replace(old, new, 1)
    return before, after, schema_before, schema_after


def diff() -> str:
    before, after, schema_before, schema_after = build()
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py")) + "".join(
        difflib.unified_diff(schema_before.splitlines(True), schema_after.splitlines(True),
            fromfile="a/data/nomenclature/schema.md", tofile="b/data/nomenclature/schema.md"))


if __name__ == "__main__":
    before, after, schema_before, schema_after = build()
    compile(after, str(CODE), "exec")
    print("base LF", sha(before.encode()))
    print("candidate LF", sha(after.encode()))
    print("schema candidate LF", sha(schema_after.encode()))
    print(diff())
