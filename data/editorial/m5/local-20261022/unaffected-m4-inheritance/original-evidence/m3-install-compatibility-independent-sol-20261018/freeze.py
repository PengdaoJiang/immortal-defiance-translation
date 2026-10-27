"""Freeze direct references and private outputs; never writes formal inputs."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
def lock(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}

actual = json.loads((HERE / "actual-payload-results.json").read_text(encoding="utf-8"))
inputs = {ref["path"]: ref for ref in actual["reads"] if not ref["path"].startswith(HERE.relative_to(ROOT).as_posix() + "/")}
for rel in ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
    "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/editorial_delta.py",
    "tests/test_m3_successor.py", "tests/test_m3_reference_inputs.py",
    "build/storage-cleanup-20261022/m3-reference-inputs.patch",
    "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-three-existing-install-readiness-20261022/REPORT.md",
    "build/native-construction/m3-final-four-repairs-c-20261018/m5-three-existing-final-author-20261022/input-locks.json",
    "build/native-construction/m3-final-four-repairs-c-20261018/m5-three-existing-final-author-20261022/output-locks.json"]:
    inputs[rel] = lock(ROOT / rel)
drift = [ref["path"] for ref in actual["reads"] if lock(ROOT / ref["path"]) != ref]
assert not drift, drift
assert inputs["scripts/novel_pipeline.py"]["sha256"] == "48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546"
doc = {"scope": "private M4 unaffected-inheritance candidate; exact direct inputs, no new acceptance",
       "reading_domain": "Relevant code and existing bounded fixtures; frozen 15 physical inputs and two prepared package JSONs parsed only for exact diffs, six uses and three assets; current selected six M4 outputs mechanically validated, ordinary author applicability statement read completely; no renewed whole-package literary adjudication.",
       "files": sorted(inputs.values(), key=lambda ref: ref["path"])}
(HERE / "input-locks.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
outputs = [lock(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
(HERE / "output-locks.json").write_text(json.dumps({"scope": "private candidate only; no production install or acceptance", "files": outputs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name in ["REPORT.md", "input-locks.json", "output-locks.json", "candidate.patch", "attachment-metadata.json"]:
    print(json.dumps(lock(HERE / name)))
print(json.dumps({"inputs": len(inputs), "outputs": len(outputs), "direct_input_drift": drift}))
