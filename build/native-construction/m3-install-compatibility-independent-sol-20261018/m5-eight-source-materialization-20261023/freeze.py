"""Freeze the private source materialization, without pinning live M2/M3 state."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
PREPARATION = HERE.parent / "m5-eight-source-install-preparation-20261023"
def lock(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
inputs = {}
def include(path):
    value = lock(path)
    inputs[value["path"]] = value
    return value
own_prefix = HERE.relative_to(ROOT).as_posix() + "/"
for ref in json.loads((HERE / "generation-input-locks.json").read_text(encoding="utf-8"))["files"]:
    actual = lock(ROOT / ref["path"])
    assert actual == ref, ref["path"]
    # Generated reference hash readbacks are outputs, not new input evidence.
    if not ref["path"].startswith(own_prefix): inputs[ref["path"]] = ref
for ref in json.loads((PREPARATION / "output-locks.json").read_text(encoding="utf-8"))["files"]:
    assert include(ROOT / ref["path"]) == ref, ref["path"]
include(PREPARATION / "output-locks.json")
for relative in ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
                 "scripts/novel_pipeline.py", "scripts/pipeline_governance.py",
                 "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-four-source-install-readiness-20261022/implementation-candidate/source_delta_helpers.py"]:
    include(ROOT / relative)
assert inputs["scripts/novel_pipeline.py"]["sha256"] == "2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48"
for forbidden in ("data/governance/task-receipts.tsv", "data/editorial/m2-chinese-nomenclature-snapshot.json",
                  "data/editorial/m3-english-naming-snapshot.json", "data/editorial/pretranslation-gate.json"):
    assert forbidden not in inputs, forbidden
doc = {"scope": "Actual private eight-source/four-M1 materialization; no literary signature/acceptance",
       "reading_domain": "Standard mechanical full source generation/comparison, not full literary reading; confirmed exact eight-line payload and numbered materialization, four immutable predecessor ledgers and M1 old inputs/scope payloads. No live changing M2/M3 controls/registry pinned.",
       "files": sorted(inputs.values(), key=lambda ref: ref["path"])}
(HERE / "input-locks.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
outputs = [lock(path) for path in sorted(HERE.rglob("*")) if path.is_file() and path.name != "output-locks.json"]
(HERE / "output-locks.json").write_text(json.dumps({"scope": "Frozen unsigned private source/M1 targets only; formal installation not performed", "files": outputs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name in ("HANDOFF.md", "input-locks.json", "output-locks.json", "materialization-results.json", "direct-checks.json"):
    print(json.dumps(lock(HERE / name)))
print(json.dumps({"inputs": len(inputs), "outputs": len(outputs), "output_bytes": sum(ref["bytes"] for ref in outputs)}))
