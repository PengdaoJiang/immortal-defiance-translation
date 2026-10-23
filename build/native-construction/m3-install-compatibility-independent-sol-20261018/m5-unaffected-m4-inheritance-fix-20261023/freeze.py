"""Lock this private successor and verify old frozen bytes; no formal writes."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
OLD = HERE.parent / "m5-unaffected-m4-inheritance-20261022"
REVIEW = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-unaffected-m4-independent-review-20261023"
def lock(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}

inputs = {}
def include(path):
    value = lock(path)
    inputs[value["path"]] = value
    return value
for directory in (OLD, REVIEW):
    include(directory / "output-locks.json")
    doc = json.loads((directory / "output-locks.json").read_text(encoding="utf-8"))
    for ref in doc["files"]:
        value = include(ROOT / ref["path"])
        assert value == ref, ref["path"]
for relative in ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
                 "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/editorial_delta.py",
                 "tests/test_m3_successor.py", "tests/test_m3_reference_inputs.py"]:
    include(ROOT / relative)
assert inputs["scripts/novel_pipeline.py"]["sha256"] == "48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546"
assert inputs[(REVIEW / "REPORT.md").relative_to(ROOT).as_posix()]["sha256"] == "DB17254180D070E9C52456D4F91C2467115364E9F03F4932CADFB70F21F18B10"
actual = json.loads((HERE / "actual-carrier-results.json").read_text(encoding="utf-8"))
for ref in actual["reads"]:
    value = include(ROOT / ref["path"])
    assert value == ref, ref["path"]
document = {"scope": "Three technical fixes only; no new literary acceptance or production installation",
            "reading_domain": "Accurate independent report/code/four failure logs; frozen predecessor technical source/fixtures; three real changed records and six added projections in two unsigned attachment successors; exact carrier source row. No new whole-package literary adjudication, source scan or full QA.",
            "files": sorted(inputs.values(), key=lambda ref: ref["path"])}
(HERE / "input-locks.json").write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
outputs = [lock(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
(HERE / "output-locks.json").write_text(json.dumps({"scope": "Private technical successor only", "files": outputs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name in ("REPORT.md", "input-locks.json", "output-locks.json", "candidate.patch", "three-fixes.patch"):
    print(json.dumps(lock(HERE / name)))
print(json.dumps({"input_count": len(inputs), "output_count": len(outputs), "old_frozen_outputs_unchanged": True}))
