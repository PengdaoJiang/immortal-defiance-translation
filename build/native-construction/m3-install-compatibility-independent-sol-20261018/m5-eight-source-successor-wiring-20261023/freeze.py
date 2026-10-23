"""Freeze bounded private source/M1 work, never formal state."""
from pathlib import Path
import ast
import hashlib
import json
from candidate_loader import ROOT, HERE, PRIOR, candidate_source, BASE

def ref(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
def save(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

material = HERE.parent / "m5-eight-source-materialization-20261023"
witness = json.loads((material / "materialization-results.json").read_bytes())
expected = {key: value["sha256"] for key, value in witness["before_ledgers"].items()}
expected.update({"仙逆.txt": witness["baseline"]["sha256"], "build/zh-critical.txt": witness["before_critical_sha256"],
    "scripts/novel_pipeline.py": BASE, "data/alignment/zh-review.tsv": "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466"})
protected = [{**ref(ROOT / path), "expected": digest} for path, digest in expected.items()]
assert all(row["sha256"] == row["expected"] for row in protected), "source task formal prestate drift"
save("source-state.json", {"scope": "Only source/M1 protection; parallel root M3 installation deliberately excluded", "files": protected, "all_unchanged": True})
before, candidate = candidate_source()
def nodes(text): return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
old_nodes, new_nodes = nodes(before), nodes(candidate)
changed = sorted(name for name in old_nodes if old_nodes[name] != new_nodes.get(name))
added = sorted(set(new_nodes) - set(old_nodes))
assert changed == ["assemble_m1_alignment_ledger", "validate_chinese_alignment", "validate_m1_alignment_batch_artifacts"]
assert added == ["_m1_reconstruct_unchanged_input_sha256", "_m1_source_successor_reconstructor", "_source_anchored_patch_delta"]
save("code-checks.json", {"formal_raw": ref(ROOT / "scripts/novel_pipeline.py"), "base_lf_sha256": hashlib.sha256(before.encode()).hexdigest().upper(),
    "candidate_lf_sha256": hashlib.sha256(candidate.encode()).hexdigest().upper(), "patch": ref(HERE / "candidate.patch"),
    "changed_existing_definitions": changed, "added_definitions": added, "all_other_existing_definitions_AST_unchanged": True,
    "M2_M3_same_source_checks_unchanged": True, "M2_exact_predecessor_count": 24,
    "no_real_registered_new_four_M1_positive_preflight_performed": True})
inputs = {}
for name in ["test-inputs.json", "literary-inputs.json"]:
    for row in json.loads((HERE / name).read_bytes())["files"]:
        actual = ref(ROOT / row["path"])
        assert all(actual[key] == row[key] for key in ("path", "sha256", "bytes")), "input drift: " + row["path"]
        inputs[row["path"]] = actual
extra = ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md", "scripts/novel_pipeline.py", "scripts/pipeline_governance.py",
    "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-m1-receipt-allocation-20261023/producer-allocation-and-archive-map.json",
    "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-m1-author-20261023/author-confirmation.md",
    "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-m1-author-20261023/output-locks.json",
    "build/native-construction/m4-final-adjudicator-20261018/m5-eight-source-m1-adjudication-20261023/adjudication.md",
    "build/native-construction/m4-final-adjudicator-20261018/m5-eight-source-m1-adjudication-20261023/output-locks.json"]
paths = [ROOT / path for path in extra] + [PRIOR, material / "HANDOFF.md", material / "output-locks.json",
    HERE.parent / "m5-eight-source-install-preparation-20261023/REPORT.md",
    HERE.parent / "m5-eight-source-install-preparation-20261023/components.patch"]
paths += [ROOT / row["path"] for row in protected]
for key in ("before_ledgers", "candidate_ledgers"):
    paths += [ROOT / value["path"] for value in witness[key].values()]
for path in paths:
    row = ref(path)
    assert row["path"] not in inputs or inputs[row["path"]] == row
    inputs[row["path"]] = row
save("input-locks.json", {"scope": "Actual bounded source/M1 candidate and two literary-consumer handoff reads; registry is an observed current input, not future permanent prestate",
    "files": [inputs[key] for key in sorted(inputs)]})
outputs = [ref(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
save("output-locks.json", {"files": outputs})
print(json.dumps({"input_count": len(inputs), "output_count": len(outputs), "report": ref(HERE / "REPORT.md"),
    "literary_handoff": ref(HERE / "LITERARY-HANDOFF.md"), "input_lock": ref(HERE / "input-locks.json"), "output_lock": ref(HERE / "output-locks.json")}, indent=2))
