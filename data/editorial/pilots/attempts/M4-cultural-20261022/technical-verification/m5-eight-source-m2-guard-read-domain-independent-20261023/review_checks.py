"""Frozen branch increment: real original guard + original observer, once."""
from pathlib import Path
import ast
import difflib
import hashlib
import importlib.util
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2-guard-read-domain-20261023"
READS = {}
def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input drift: " + key
    READS[key] = entry
    return raw
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    for name, expected in {
        "REPORT.md": "4BA2CC9899B344D7EB6D4129EEB40C023B3C7E86881EB94B98854B0411FF5BA3",
        "input-locks.json": "9753FF7CEE915DAF202DD3285236AC948AC397F1D6A1567A8A0B93E028A28CCF",
        "output-locks.json": "A95D794A8652088DB8206BB9ADDB6DFFEF761537638F68AA783C4EC9E8047827",
        "candidate.patch": "BB132CE3DAC99DFB62AAF49ECA6137076A858DE6C5AA89BA4FED62EF05B653C8",
    }.items(): assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    author_inputs = json.loads(read(AUTHOR / "input-locks.json"))
    author_outputs = json.loads(read(AUTHOR / "output-locks.json"))
    for entry in author_inputs["files"] + author_outputs["files"]:
        raw = read(ROOT / entry["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == entry["sha256"] and len(raw) == entry["bytes"]
    sys.path.insert(0, str(AUTHOR))
    spec = importlib.util.spec_from_file_location("independent_actual_guard_checks", AUTHOR / "checks.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Existing frozen test logic is unchanged; only save() is redirected.
    module.save = save
    P = module.P
    formal = read(ROOT / "scripts/novel_pipeline.py")
    before, candidate = module.source()
    assert hashlib.sha256(candidate.encode()).hexdigest().upper() == "64B7D656E78F3435D53BB6788EB7856A262ED52032C0318F0376A22FF4E76DC6"
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert patch.encode() == read(AUTHOR / "candidate.patch")
    proof_calls = []
    real_proof = P._m2_source_old_read_bindings
    def proof(*args, **kwargs):
        # Real proof, with the existing receipt cache ending before the old
        # registry read domain and actual guard. No cross-domain reuse.
        with P._pipeline_governance.receipt_validation_context():
            result = real_proof(*args, **kwargs)
        proof_calls.append(dict(bound_inputs=len(result[0]), old_critical=result[2]))
        return result
    guard_calls = []
    real_guard = P.require_m2_external_acceptance_for_m3
    def guard(*args, **kwargs):
        result = real_guard(*args, **kwargs)
        guard_calls.append(dict(valid=result["valid"], chinese_research_complete=result["chinese_research_complete"], errors=result["errors"], projection=result["chinese_projection_sha256"]))
        return result
    saved_open = Path.open
    with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=proof), mock.patch.object(P, "require_m2_external_acceptance_for_m3", side_effect=guard):
        module.main()
    assert Path.open is saved_open and read(ROOT / "scripts/novel_pipeline.py") == formal
    result = json.loads((HERE / "results.json").read_bytes())
    assert len(proof_calls) == len(guard_calls) == 1
    assert proof_calls[0]["bound_inputs"] == 10
    assert result["all_negatives_rejected"] and result["negatives_count"] == 14
    assert result["guard_readset"]["both_old_physical_and_current_formal_monitored"]
    assert result["actual_24_formal_inputs_unchanged"] and result["exception_restored_old_and_current_readers"]
    for key, entry in module.READS.items():
        assert key not in READS or READS[key] == entry
        READS[key] = entry
    for key, entry in READS.items(): assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], key
    alias = json.loads((HERE / "alias-results.json").read_bytes())
    assert alias["candidate_LF_sha256"] == hashlib.sha256(candidate.encode()).hexdigest().upper()
    save("review-results.json", dict(reviewer_task_id="/root/m3_final_delivery_verification_sol", exact_patch_reconstructed=True,
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), author_input_hashes_checked=len(author_inputs["files"]),
        author_output_hashes_checked=len(author_outputs["files"]), real_proof_calls=proof_calls, real_original_guard_calls=guard_calls,
        actual_nested_guard_readset_dependencies=result["guard_readset"]["dependency_count"], actual_guard_negatives=14,
        independent_branch_fixture=alias, formal_writes_Git_outer_QA_or_assembly=False, real_M2_transaction_success_not_claimed=True))
    save("test-inputs.json", dict(files=list(READS.values())))
    print(json.dumps(dict(actual_guard_calls=len(guard_calls), readset_dependencies=result["guard_readset"]["dependency_count"], actual_guard_negatives=14, independent_fixture_passed=True, all_passed=True), ensure_ascii=False), flush=True)
if __name__ == "__main__": main()
