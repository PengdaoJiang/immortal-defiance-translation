"""Freeze direct evidence and byte locks only in this private directory."""
from pathlib import Path
import ast
import hashlib
import json
from candidate_loader import ROOT, HERE, candidate_text

def identity(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}

def save(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

initial = json.loads((HERE / "formal-state.json").read_bytes())
after = [{"path": row["path"], "expected": row["expected"], "actual": identity(ROOT / row["path"])["sha256"]} for row in initial["checks"]]
assert all(row["expected"] == row["actual"] for row in after), "formal prestate drift"
save("formal-state-after.json", {"checked": len(after), "all_prestate_bytes_unchanged": True, "checks": after})
before, candidate = candidate_text()
old_nodes = {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(before).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
new_nodes = {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(candidate).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
changed = sorted(name for name in old_nodes if old_nodes[name] != new_nodes.get(name))
added = sorted(set(new_nodes) - set(old_nodes))
assert changed == ["_m3_inherited_item_carrier_author", "_m3_locked_inherited_item_context", "validate_m3_n2n4_batch_artifacts"]
assert added == ["_m3_locked_package_predecessor_context", "_m3_package_inherited_review_reason"]
save("code-checks.json", {"formal_raw": identity(ROOT / "scripts/novel_pipeline.py"),
    "before_lf_sha256": hashlib.sha256(before.encode()).hexdigest().upper(), "candidate_lf_sha256": hashlib.sha256(candidate.encode()).hexdigest().upper(),
    "patch": identity(HERE / "candidate.patch"), "changed_existing_definitions": changed, "added_definitions": added,
    "all_other_existing_definitions_AST_unchanged": True})
inputs = {}
for name in ["read-inputs.json", "test-inputs.json"]:
    for row in json.loads((HERE / name).read_bytes())["files"]:
        actual = identity(ROOT / row["path"])
        assert actual == row, "input drift: " + row["path"]
        inputs[row["path"]] = row
ready = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023"
context_paths = [ROOT / path for path in ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md", "docs/workflow/continuation-20260919.md", "scripts/novel_pipeline.py", "scripts/pipeline_governance.py",
    "build/native-construction/m3-final-four-repairs-c-20261018/m5-three-existing-final-author-20261022/final-20261023/confirmation.md"]]
context_paths += [ready / name for name in ["handoff.md", "input-locks.json", "output-locks.json", "current-package-bindings.json"]]
for row in initial["checks"]:
    context_paths.append(ROOT / row["path"])
for path in context_paths:
    row = identity(path)
    assert row["path"] not in inputs or inputs[row["path"]] == row
    inputs[row["path"]] = row
save("input-locks.json", {"schema_version": 1, "scope": "Direct inputs to bounded two-package carrier/C-format compatibility; no recursive historical payload copies", "files": [inputs[key] for key in sorted(inputs)]})
outputs = [identity(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
save("output-locks.json", {"schema_version": 1, "files": outputs})
print(json.dumps({"inputs": len(inputs), "outputs": len(outputs), "report": identity(HERE / "REPORT.md"), "input_lock": identity(HERE / "input-locks.json"), "output_lock": identity(HERE / "output-locks.json"), "code_checks": identity(HERE / "code-checks.json")}, indent=2))
