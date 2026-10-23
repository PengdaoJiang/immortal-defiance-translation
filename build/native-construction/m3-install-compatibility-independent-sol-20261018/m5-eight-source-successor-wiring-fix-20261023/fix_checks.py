"""One binding fix: actual callback counterexample and real 12-row positive."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import importlib.util
import io
import json
import sys
from unittest import mock
from candidate_loader import ROOT, HERE, AUTHOR, old_loader, candidate_source, load_candidate

sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance

REVIEW = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-eight-source-successor-wiring-independent-20261023"
READS = {}
def read(path):
    raw = path.read_bytes()
    relative = path.relative_to(ROOT).as_posix()
    entry = {"path": relative, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    assert relative not in READS or READS[relative] == entry, "input drift: " + relative
    READS[relative] = entry
    return raw
def doc(path): return json.loads(read(path))
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    locks = doc(AUTHOR / "output-locks.json")
    for item in locks["files"]:
        raw = read(ROOT / item["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == item["sha256"] and len(raw) == item["bytes"]
    assert hashlib.sha256(read(REVIEW / "REPORT.md")).hexdigest().upper() == "D89B3FBB4B000A4B0E2D85C6BD823E25C8A0DCE409FDAFE51032FDEBC8EA703E"
    actual_registry = read(ROOT / "data/governance/task-receipts.tsv")
    registry_rows = rows(actual_registry)
    by_id = {row["receipt_id"]: row for row in registry_rows}
    ids = tuple(f"RCP-20261011-{role}003" for role in (1, 2, 3))
    receipts = governance.validate_selected_task_receipts(ids, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"]
    producer = doc(ROOT / by_id[ids[0]]["output_path"])
    manifest = doc(ROOT / producer["input_manifest_path"])
    witness = doc(HERE.parent / "m5-eight-source-materialization-20261023/materialization-results.json")
    after_locks = [{"path": name, "sha256": witness["candidate_ledgers"][name]["sha256"]} for name in old_loader.load_candidate().M1_ALIGNMENT_INPUT_PATHS]
    current = {**copy.deepcopy(manifest), "locked_inputs": after_locks}
    ledger = rows(read(ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root/data/alignment/zh-review.tsv"))
    scope_rows = {row["scope_id"]: row for row in ledger}
    batch = {"batch_id": producer["batch_id"], "scope_ids": [row["scope_id"] for row in producer["scope_records"]]}
    kwargs = dict(batch=batch, rows_by_scope=scope_rows, receipts=receipts, producer_receipt_id=ids[0],
        review_receipt_id=ids[1], adjudication_receipt_id=ids[2], dossier_path=by_id[ids[0]]["output_path"], subject_sha256=producer["subject_sha256"])
    prior = old_loader.load_candidate()
    fixed = load_candidate()
    calls = []
    def arbitrary_callback(*args):
        calls.append("arbitrary callback executed")
        return producer["input_manifest_sha256"]
    with mock.patch.object(prior, "chinese_alignment_batch_input_manifest", return_value=current):
        prior_ordinary = prior.validate_m1_alignment_batch_artifacts(object(), **kwargs)
        prior_attack = prior.validate_m1_alignment_batch_artifacts(object(), **kwargs,
            _input_reconstructor=(arbitrary_callback, prior._M1_SOURCE_RECONSTRUCTOR_CAPABILITY))
    assert prior_ordinary and not prior_attack and len(calls) == 1
    calls.clear()
    assert not hasattr(fixed, "_M1_SOURCE_RECONSTRUCTOR_CAPABILITY")
    assert not hasattr(fixed, "_m1_bind_source_reconstructor_issuer")
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=current), mock.patch.object(fixed, "_m1_source_successor_reconstructor", side_effect=AssertionError("no real precheck in this counterexample")):
        fixed_ordinary = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs)
        fixed_attack = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs,
            _input_reconstructor=(arbitrary_callback, prior._M1_SOURCE_RECONSTRUCTOR_CAPABILITY))
    assert fixed_ordinary and fixed_attack and not calls
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=manifest):
        no_delta_errors = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs)
    assert no_delta_errors == []
    result = {"old_real_counterexample_reproduced": True, "old_callback_calls": 1, "fixed_counterexample_rejected": True,
        "fixed_callback_calls": 0, "ordinary_input_drift_errors": fixed_ordinary, "fixed_attack_errors": fixed_attack,
        "ordinary_no_delta_errors": no_delta_errors, "old_public_token_removed": True, "public_registrar_absent": True,
        "actual_old_input_sha256": producer["input_manifest_sha256"], "simulated_current_input_sha256": fixed.canonical_payload_sha256(current),
        "formal_registry_observed_sha256": hashlib.sha256(actual_registry).hexdigest().upper(), "formal_registry_observed_rows": len(registry_rows)}

    # Reuse the reviewer's exact real-row/read-only fixture, but direct its
    # outputs here and provide this exact fixed module. No fixture source edit.
    fixture_path = REVIEW / "real_chain_check.py"
    read(fixture_path)
    spec = importlib.util.spec_from_file_location("real_eight_source_fixture_for_binding_fix", fixture_path)
    fixture = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = fixture
    spec.loader.exec_module(fixture)
    fixture.HERE = HERE
    fixture.load_candidate = lambda: fixed
    issued = []
    original_precheck = fixed._m1_source_successor_reconstructor
    def observed_precheck(*args):
        value = original_precheck(*args)
        issued.append(value)
        return value
    # Observation only: the original complete precheck runs unchanged.
    with mock.patch.object(fixed, "_m1_source_successor_reconstructor", side_effect=observed_precheck):
        fixture.main()
    assert len(issued) == 1
    genuine = issued[0]
    real_result = doc(HERE / "real-chain-results.json")
    assert real_result["real_source_precheck_executed"] is True
    assert real_result["selected_receipt_check"]["selected_count"] == 27
    assert real_result["actual_unchanged_batch_after_real_precheck"]["errors"] == []
    assert len(real_result["changed_four_cannot_fallback"]) == 4
    result["real_four_new_chains_positive"] = True
    result["real_precheck_count"] = 1
    result["actual_new_ids"] = real_result["actual_new_ids"]
    result["selected_actual_outputs"] = 27
    result["after_critical_sha256"] = real_result["after_critical_sha256"]

    class EqualButNotIdentical:
        def __call__(self, *args): return arbitrary_callback(*args)
        def __hash__(self): return hash(genuine[0])
        def __eq__(self, other): return True
    attacks = {"stolen genuine credential with lambda": (arbitrary_callback, genuine[1]),
        "equality spoof is not issued identity": (EqualButNotIdentical(), genuine[1]),
        "genuine closure with wrong credential": (genuine[0], object()),
        "raw callable without issued pair": arbitrary_callback}
    refusals = []
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=current):
        for name, value in attacks.items():
            errors = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs, _input_reconstructor=value)
            assert errors and not calls, (name, errors, calls)
            refusals.append({"case": name, "rejected": True, "callback_calls": 0, "errors": errors})
    result["issued_pair_mutations"] = refusals
    before, candidate = candidate_source()
    old_candidate = old_loader.candidate_source()[1]
    def nodes(text): return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old_nodes, new_nodes = nodes(old_candidate), nodes(candidate)
    changed = sorted(name for name in old_nodes if old_nodes[name] != new_nodes.get(name))
    assert changed == ["_m1_source_successor_reconstructor", "validate_m1_alignment_batch_artifacts"]
    assert sorted(set(new_nodes) - set(old_nodes)) == ["_m1_bind_source_reconstructor_issuer"]
    result.update(changed_existing_definitions_relative_4829=changed, all_other_old_candidate_definitions_AST_unchanged=True,
        no_full_QA_guard_build_or_assembly=True, formal_writes=False, no_new_receipt_or_candidate_registry_emitted=True,
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper())
    assert read(ROOT / "data/governance/task-receipts.tsv") == actual_registry
    for entry in fixture.READS.values():
        if entry["path"] in READS: assert READS[entry["path"]] == entry
        READS[entry["path"]] = entry
    save("fix-results.json", result)
    save("test-inputs.json", {"files": list(READS.values())})
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("errors") and k != "issued_pair_mutations"}, indent=2))

if __name__ == "__main__": main()
