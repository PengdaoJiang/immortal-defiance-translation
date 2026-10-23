"""Exact finite locks for this one reader successor; no tree copying."""
from pathlib import Path
import ast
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
    assert not (HERE / "output-locks.json").exists(), "do not overwrite frozen output"
    result = doc(HERE / "results.json")
    assert len(result["proof_calls"]) == 1 and result["historical_evidence_count"] == 443
    assert len(result["actual_21_inherited_groups"]) == 21
    assert len(result["negatives"]) == 8 and all(row["rejected"] for row in result["negatives"])
    P = load_candidate()
    dossier_path = ROOT / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json"
    producer = doc(dossier_path)
    manifest_path = ROOT / producer["input_manifest"]["path"]
    manifest = doc(manifest_path)
    protection = []
    for ref in manifest["accepted_successor"]["predecessor_files"]:
        current = entry(ROOT / ref["formal_path"])
        witness = entry(ROOT / ref["path"])
        assert current["sha256"] == witness["sha256"] == ref["sha256"], ref["formal_path"]
        protection.append(current)
    assert {row["path"] for row in protection} == {path.relative_to(ROOT).as_posix() for path in P._m2_successor_formal_paths()}
    assert len(protection) == 24
    extras = ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md", "project.json",
        "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/m3_m2_validation_reuse.py", "仙逆.txt",
        "data/alignment/zh-review.tsv", "build/zh-critical.txt",
        "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m2-standard-install-20261023.json"]
    inputs = {row["path"]: row for row in doc(HERE / "read-inputs.json")["files"]}
    extra_paths = [ROOT / path for path in extras] + [dossier_path, manifest_path]
    directory = dossier_path.parent
    extra_paths += [directory / "counter-review.json", directory / "adjudication/adjudication.json"]
    extra_paths += [ROOT / ref["path"] for ref in manifest["accepted_successor"]["source_inputs"]]
    extra_paths += [ROOT / ref["path"] for ref in manifest["accepted_successor"]["source_predecessor"].values()]
    extra_paths += [ROOT / ref["path"] for ref in manifest["accepted_successor"]["predecessor_files"]]
    prior = HERE.parent / "m5-eight-source-m2m3-transaction-20261023/integration-candidate"
    extra_paths += [prior / "bounded-results.json", prior / "output-locks.json"]
    for path in extra_paths + [ROOT / row["path"] for row in protection]:
        ref = entry(path)
        assert ref["path"] not in inputs or inputs[ref["path"]] == ref
        inputs[ref["path"]] = ref
    for row in inputs.values(): assert entry(ROOT / row["path"]) == row
    assert entry(ROOT / "scripts/novel_pipeline.py")["sha256"] == BASE
    before, candidate = candidate_source()
    def nodes(source): return {node.name: node for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = nodes(before), nodes(candidate)
    changed = sorted(name for name in old if ast.dump(old[name], include_attributes=False) != ast.dump(new[name], include_attributes=False))
    assert changed == ["validate_m2_external_screening", "validate_nomenclature"], changed
    import difflib
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert (HERE / "candidate.patch").read_bytes() == patch.encode()
    save("code-lock.json", dict(formal_raw_sha256=BASE, formal_LF_sha256=hashlib.sha256(before.encode()).hexdigest().upper(),
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), patch=entry(HERE / "candidate.patch"),
        existing_functions_changed=changed, added_functions=["_m2_screening_evidence_reader"],
        global_locked_reader_and_transaction_guards_AST_unchanged=True, formal_applied=False, full_source_copy=False))
    save("protection-checks.json", dict(exact_24_signed_predecessors_match=True, files=protection,
        formal_writes=False, formal_source=entry(ROOT / "build/zh-critical.txt"), formal_M1=entry(ROOT / "data/alignment/zh-review.tsv"),
        full_QA_guard_assembly_Git=False))
    save("input-locks.json", dict(schema_version=1, scope="exact failure/current24/signed source/project references and bounded tests; no copied evidence tree", files=sorted(inputs.values(), key=lambda ref: ref["path"])))
    names = ["REPORT.md", "candidate_loader.py", "historical_reader.py", "candidate.patch", "checks.py", "results.json",
        "read-inputs.json", "freeze.py", "code-lock.json", "protection-checks.json", "input-locks.json"]
    save("output-locks.json", dict(schema_version=1, scope="private historical critical group-evidence reader; pending independent review, not transaction success", files=[entry(HERE / name) for name in names]))
    print(json.dumps(dict(inputs=len(inputs), outputs=len(names), report=entry(HERE / "REPORT.md"), code=doc(HERE / "code-lock.json"),
        inputs_lock=entry(HERE / "input-locks.json"), outputs_lock=entry(HERE / "output-locks.json")), indent=2))

if __name__ == "__main__": main()
