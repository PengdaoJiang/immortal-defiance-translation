"""Freeze only this private preparation; keep original component bytes intact."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
PRIOR = HERE.parent / "m5-four-source-install-readiness-20261022/implementation-candidate"
def lock(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
inputs = {}
def include(path):
    entry = lock(path)
    inputs[entry["path"]] = entry
    return entry
for ref in json.loads((HERE / "test-input-locks.json").read_text(encoding="utf-8"))["files"]:
    assert include(ROOT / ref["path"]) == ref, ref["path"]
old_locks = json.loads((PRIOR / "output-locks.json").read_text(encoding="utf-8"))
include(PRIOR / "output-locks.json")
for ref in old_locks["files"]:
    assert include(ROOT / ref["path"]) == ref, ref["path"]
for relative in ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
                 "scripts/novel_pipeline.py", "scripts/pipeline_governance.py",
                 "data/nomenclature/items.tsv", "data/nomenclature/forms.tsv",
                 "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-four-source-install-readiness-20261022/REPORT.md"]:
    include(ROOT / relative)
assert inputs["scripts/novel_pipeline.py"]["sha256"] == "2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48"
document = {"scope": "Private eight-source component adaptation and exact four-package readiness only",
            "reading_domain": "Confirmed allocation outputs and original P's numbered-payload confirmation; actual five old M1 manifests and 15 selected outputs for mechanical chain checks, not renewed literary reading; existing four ledgers, bounded target/neighbors and relevant source functions. No full corpus source scan, source generation or QA.",
            "files": sorted(inputs.values(), key=lambda ref: ref["path"])}
(HERE / "input-locks.json").write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
outputs = [lock(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
(HERE / "output-locks.json").write_text(json.dumps({"scope": "Private components only, no source-successor acceptance or formal writes", "files": outputs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name in ("REPORT.md", "components.patch", "input-locks.json", "output-locks.json"):
    print(json.dumps(lock(HERE / name)))
print(json.dumps({"inputs": len(inputs), "outputs": len(outputs), "old_component_outputs_unchanged": True}))
