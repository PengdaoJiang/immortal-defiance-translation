"""Freeze this complete bounded increment; never copy recursive payloads."""
from pathlib import Path
import hashlib
import json
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(HERE))
from candidate_loader import BASE, candidate_source

def ref(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
def doc(path): return json.loads(path.read_bytes())
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    assert not (HERE / "output-locks.json").exists(), "never replace a frozen increment"
    names = ["candidate_loader.py", "candidate.patch", "old_source_reads.py", "bounded_checks.py", "bounded-results.json",
        "bounded-test-log.txt", "prepare_m1_poststate.py", "m1-history-boundaries.py", "m1-history-boundaries.json",
        "ACTUAL-ATTEMPTS.md", "REPORT.md", "freeze.py",
        "m1-poststate-v4/zh-review.tsv", "m1-poststate-v4/gate.proposed.json", "m1-poststate-v4/results.json",
        "m1-poststate-v4/input-locks.json"]
    inputs = {}
    for path in (HERE.parent / "input-locks.json", HERE / "m1-poststate-v4/input-locks.json"):
        for item in doc(path)["files"]:
            actual = ref(ROOT / item["path"])
            assert actual == item, item["path"]
            assert item["path"] not in inputs or inputs[item["path"]] == actual
            inputs[item["path"]] = actual
    combination = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023/physical-m2"
    extras = [HERE.parent / "source_transaction_helpers.py", HERE.parent / "REPORT.md", HERE.parent / "input-locks.json", HERE.parent / "output-locks.json",
        ROOT / "tests/test_m2_accepted_successor.py", combination / "source-predecessor-registry-4EC3.tsv",
        combination / "source-predecessor-gate-DFD4.json",
        ROOT / "data/editorial/history/m2-chinese-nomenclature-snapshot-2698C00313C7FBA44CC646A846BA541380FDD22816B2DC13B24024F66DBE23CA.json"]
    for path in extras:
        item = ref(path)
        assert item["path"] not in inputs or inputs[item["path"]] == item
        inputs[item["path"]] = item
    m1 = doc(HERE / "m1-poststate-v4/results.json")
    assert m1["valid"] and m1["complete_for_translation"] and not m1["errors"]
    assert m1["final_scope_count"] == 2093 and m1["final_batch_count"] == 182
    assert len(m1["changed_alignment_rows"]) == 46
    governance = {"producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path", "updated_at"}
    content = [row["scope_id"] for row in m1["changed_alignment_rows"] if set(row["fields"]) - governance]
    assert set(content) == {"SU-000005", "SU-000047", "SU-000048", "SU-000055", "SU-000060"}
    boundaries = doc(HERE / "m1-history-boundaries.json")
    assert len(boundaries["cases"]) == 10 and all(item["rejected"] for item in boundaries["cases"])
    assert all(item["repaired_without_source_precheck_is_not_terminal"] for item in boundaries["route_checks"])
    bounded = doc(HERE / "bounded-results.json")
    assert bounded["tests"] == 29 and bounded["failures"] == bounded["errors"] == 0
    before, candidate = candidate_source()
    import difflib
    expected_patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert (HERE / "candidate.patch").read_bytes() == expected_patch.encode()
    code = dict(formal_raw_sha256=BASE, formal_LF_sha256=hashlib.sha256(before.encode()).hexdigest().upper(),
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), patch=ref(HERE / "candidate.patch"),
        complete_source_file_copied=False, formal_applied=False,
        existing_functions_changed=["_m1_source_successor_reconstructor", "validate_chinese_alignment", "assemble_m1_alignment_ledger", "_m2_accepted_successor_evidence", "_assemble_m2_external_repair"],
        original_predecessor_validator_body_AST_unchanged=True,
        complete_actual_M1_positive=True, actual_new_M2_PROJECT_positive=False)
    save("code-lock.json", code)
    # Protect the same formal 24 targets plus source/M1/baseline/code. These are
    # observed before source installation, not a second proposed post-registry.
    protected = [item for item in inputs.values() if item["path"].startswith("data/") or item["path"] in {"scripts/novel_pipeline.py", "build/zh-critical.txt", "仙逆.txt"}]
    assert ref(ROOT / "scripts/novel_pipeline.py")["sha256"] == BASE
    assert ref(ROOT / "data/governance/task-receipts.tsv")["sha256"] == "4EC3FA60925C7C06F7607B86AF2A1879728A72C1AE98D8FD765153F0AE39B2B1"
    assert ref(ROOT / "data/editorial/gate.json")["sha256"] == "DFD422A94DA97FA21B53BDA9FE1EC52957BC76010FB786F6D5DAE905475DF6B5"
    for item in protected: assert ref(ROOT / item["path"]) == item
    save("protection-checks.json", dict(all_match=True, formal_writes=False, Git=False, full_QA_guard_M2_M3_assembly=False,
        private_standard_M1_assembly=True, actual_new_M2_PROJECT_positive=False, files=protected))
    save("input-locks.json", dict(schema_version=1, scope="direct bounded increment/actual M1 preparation; original frozen evidence referenced, not copied; no future PROJECT acceptance", files=sorted(inputs.values(), key=lambda value: value["path"])))
    names += ["code-lock.json", "protection-checks.json", "input-locks.json"]
    save("output-locks.json", dict(schema_version=1, scope="private whole minimum cross-source increment and actual standard M1 target; pending independent review, not formal install", files=[ref(HERE / name) for name in names]))
    print(json.dumps(dict(inputs=len(inputs), outputs=len(names), report=ref(HERE / "REPORT.md"), code=code,
        inputs_lock=ref(HERE / "input-locks.json"), outputs_lock=ref(HERE / "output-locks.json")), indent=2))

if __name__ == "__main__": main()
