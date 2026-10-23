"""Freeze exact complete increment, excluding the superseded reader-only trial."""
from pathlib import Path
import ast
import difflib
import hashlib
import json
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(HERE))
from candidate_loader import BASE, candidate_source, load_candidate
def entry(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
def doc(path): return json.loads(path.read_bytes())
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    assert not (HERE / "output-locks.json").exists(), "do not replace a frozen increment"
    results = doc(HERE / "results-complete.json")
    assert len(results["actual_candidate_proof_calls"]) == 1
    assert results["actual_candidate_proof_calls"][0]["exact_old_read_domain"] == 10
    assert sum(results["exact_generated_evidence_reads"].values()) == 1251
    assert results["actual_old7404_context"]["no_future_source_locator_on_old_P"]
    assert results["actual_old7404_context"]["exception_restored_current_generated_reads"]
    assert results["post_registry_check"]["proof_calls"] == 1
    assert len(results["negatives"]) == 27 and all(row["rejected"] for row in results["negatives"])
    enum = doc(HERE / "enumeration.json")
    assert enum["groups"] == 2156 and len(enum["direct_evidence"]) == 276
    assert len(enum["direct_drift"]) == 3
    inputs = {}
    for filename in ("enumeration-inputs.json", "read-inputs-complete.json"):
        for row in doc(HERE / filename)["files"]:
            assert entry(ROOT / row["path"]) == row
            assert row["path"] not in inputs or inputs[row["path"]] == row
            inputs[row["path"]] = row
    P = load_candidate()
    producer_path = ROOT / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json"
    producer = doc(producer_path)
    manifest_path = ROOT / producer["input_manifest"]["path"]
    manifest = doc(manifest_path)
    protection = []
    for row in manifest["accepted_successor"]["predecessor_files"]:
        current, witness = entry(ROOT / row["formal_path"]), entry(ROOT / row["path"])
        assert current["sha256"] == witness["sha256"] == row["sha256"]
        protection.append(current)
    assert len(protection) == 24 and {row["path"] for row in protection} == {path.relative_to(ROOT).as_posix() for path in P._m2_successor_formal_paths()}
    extras = ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md", "project.json",
        "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/m3_m2_validation_reuse.py", "仙逆.txt", "data/alignment/zh-review.tsv",
        "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m2-standard-install-20261023-attempt2.json",
        "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-install-20261023.py",
        "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-install-20261023-attempt2/result.json"]
    source_root = HERE.parent / "m5-eight-source-m2-historical-evidence-20261023"
    paths = [ROOT / relative for relative in extras] + [producer_path, manifest_path, source_root / "REPORT.md", source_root / "results.json", source_root / "output-locks.json"]
    paths += [ROOT / row["path"] for row in manifest["accepted_successor"]["predecessor_files"]]
    paths += [ROOT / row["path"] for row in manifest["accepted_successor"]["source_inputs"]]
    paths += [ROOT / row["path"] for row in manifest["accepted_successor"]["source_predecessor"].values()]
    paths += [ROOT / row["path"] for row in protection]
    for path in paths:
        ref = entry(path)
        assert ref["path"] not in inputs or inputs[ref["path"]] == ref
        inputs[ref["path"]] = ref
    before, candidate = candidate_source()
    def nodes(source): return {node.name: node for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = nodes(before), nodes(candidate)
    changed = sorted(name for name in old if ast.dump(old[name], include_attributes=False) != ast.dump(new[name], include_attributes=False))
    assert changed == ["_m2_screening_evidence_reader", "_m2_source_old_read_bindings", "_m2_source_predecessor_reads"]
    assert all(ast.dump(old[name], include_attributes=False) == ast.dump(new[name], include_attributes=False)
        for name in ("validate_m2_external_screening", "validate_nomenclature", "_m2_locked_reference", "_m2_validate_accepted_predecessor", "_assemble_m2_external_repair", "_m1_source_successor_reconstructor"))
    expected = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert (HERE / "candidate.patch").read_bytes() == expected.encode()
    for row in inputs.values(): assert entry(ROOT / row["path"]) == row
    assert entry(ROOT / "scripts/novel_pipeline.py")["sha256"] == BASE
    save("code-lock.json", dict(formal_raw_sha256=BASE, formal_LF_sha256=hashlib.sha256(before.encode()).hexdigest().upper(),
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), patch=entry(HERE / "candidate.patch"),
        existing_functions_changed=changed, added_functions=["_m2_source_generated_metadata"],
        validators_global_reader_commit_rollback_M1_credential_AST_unchanged=True,
        full_source_copy=False, formal_applied=False))
    save("protection-checks.json", dict(exact_24_signed_predecessors_match=True, formal_files=protection,
        current_generated=[entry(ROOT / row["path"]) for row in enum["generated_source_classes"]],
        formal_writes=False, whole_QA_guard_assembly_Git=False, real_M2_transaction_success_not_claimed=True))
    save("input-locks.json", dict(schema_version=1, scope="finite2156 evidence enumeration, exact3 generated classes/old physical witnesses, real three-interface checks; not a recursive literary tree", files=sorted(inputs.values(), key=lambda row: row["path"])))
    names = ["REPORT.md", "candidate_loader.py", "replacement.py", "generated_metadata.py", "candidate.patch",
        "enumerate_inputs.py", "enumeration.json", "enumeration-inputs.json", "checks-complete.py", "results-complete.json",
        "read-inputs-complete.json", "freeze.py", "code-lock.json", "protection-checks.json", "input-locks.json"]
    save("output-locks.json", dict(schema_version=1, scope="complete generated-source class successor; pending independent review, not installed", files=[entry(HERE / name) for name in names]))
    print(json.dumps(dict(inputs=len(inputs), outputs=len(names), report=entry(HERE / "REPORT.md"), code=doc(HERE / "code-lock.json"),
        input_lock=entry(HERE / "input-locks.json"), output_lock=entry(HERE / "output-locks.json")), indent=2))
if __name__ == "__main__": main()
