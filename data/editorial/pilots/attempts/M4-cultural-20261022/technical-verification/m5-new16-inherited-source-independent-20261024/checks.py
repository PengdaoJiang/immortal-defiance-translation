"""Bounded independent review. No guard, source/M1 precheck, QA or accepted fixture.

Replays the frozen author's 25 checks unchanged in memory, with one locals capture
inserted before its final stdout handoff. Additional tests execute the exact new
M1/closure predicate AST against an existing real registry transition only.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-inherited-source-reader-20261024"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {
        "REPORT.md": "DF578106986302107292B2F90B7CED80738E20685532EFB93E4B94A8773FC86C",
        "candidate.patch": "D72781E31DE0A1350FFF9C1C42913BBB1C433CF631C8A68CABD7FC43230AADCE",
        "input-locks.json": "8476B290F0853F5F9C9602F733F7C004F4EB6411F647653B64B6F8356A95BD25",
        "output-locks.json": "251890D8670D3DA51C232E44356183BF025E1D0F9DCD86DF01DD78707E074935",
    }
    seen = set()
    for name, sha in expected.items():
        path = AUTHOR / name
        assert digest(path.read_bytes()) == sha, name
        seen.add(path)
    lock_counts = {}
    for name in ("input-locks.json", "output-locks.json"):
        entries = json.loads((AUTHOR / name).read_bytes())["files"]
        lock_counts[name] = len(entries)
        for entry in entries:
            path = ROOT / entry["path"]
            raw = path.read_bytes()
            assert digest(raw) == entry["sha256"] and len(raw) == entry["bytes"], entry["path"]
            seen.add(path)

    check_path = AUTHOR / "checks.py"
    tree = ast.parse(check_path.read_text(encoding="utf-8-sig"))
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    # This observer records the already-computed real local objects. It changes
    # no production/check call and grants no source precheck or receipt status.
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(check_path), "__name__": "independent_author_replay", "CAPTURE": {}}
    exec(compile(tree, str(check_path), "exec"), env)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        env["main"]()
    replay = json.loads(stdout.getvalue())
    state = env["CAPTURE"]
    candidate, base = state["candidate"], env["base"]
    receipts, originals = state["receipts"], state["originals"]
    assert digest(replay["patch"].encode()) == expected["candidate.patch"]
    assert replay["results"]["passed"] == 25
    assert replay["results"]["candidate_lf_sha256"] == "6B08DA4C3D6893991691F139AAA4C35002E76D7E879948B8AC2C454931ABA86C"
    save("author-replay-results.json", replay["results"])

    extra = []
    def passed(name, detail=None):
        extra.append({"name": name, "passed": True, "detail": detail})

    def reject(name, fn):
        try:
            fn()
        except candidate.PipelineError as exc:
            passed(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)

    old_rows = list(csv.DictReader(io.StringIO(originals[base.TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
    current_rows = list(csv.DictReader(io.StringIO(state["registry_raw"].decode("utf-8-sig")), delimiter="\t"))
    header = base.TASK_RECEIPT_HEADER
    projected = lambda row: {key: row[key] for key in header}
    current_m1 = [projected(row) for row in receipts["by_id"].values() if row["stage"] == "M1"]
    assert [projected(row) for row in receipts["by_id"].values()] == current_rows
    assert current_m1 == [row for row in current_rows if row["stage"] == "M1"]
    old_doc = json.loads(originals[base.M2_NOMENCLATURE_SNAPSHOT_PATH])
    old_ids = base._accepted_control_chain_ids(old_rows, old_doc, "M2", "PROJECT")
    def historical_reader(logical):
        return originals[base.TASK_RECEIPTS_PATH] if logical == base.TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
    historical = base._pipeline_governance.validate_selected_task_receipts(old_ids, workspace_root=ROOT, byte_reader=historical_reader)
    assert historical["valid"], historical["errors"]
    assert [projected(row) for row in historical["by_id"].values()] == old_rows
    assert current_m1 == [projected(row) for row in historical["by_id"].values() if row["stage"] == "M1"]
    passed("real-selected-readers-retain-full-registry-physical-order-and-M1-header-range", {
        "current_registry_rows": len(current_rows), "old_registry_rows": len(old_rows),
        "M1_rows": len(current_m1), "old_selected_outputs": sorted(old_ids),
        "not_an_accepted_same_source_hop": True})

    # Extract exactly the M1/full-closure predicate statements, not a new
    # locator and not an accepted-history simulation. The actual old/current
    # bytes are the real 7631 signed predecessor and present registry.
    replacement_tree = ast.parse((AUTHOR / "candidate-functions.py").read_text(encoding="utf-8"))
    endpoint = next(node for node in replacement_tree.body if isinstance(node, ast.FunctionDef) and node.name == "_m2_source_evidence_endpoint")
    loop = next(node for node in endpoint.body if isinstance(node, ast.While))
    start = next(i for i, node in enumerate(loop.body) if isinstance(node, ast.If) and "cannot change the actual M1 chains" in ast.unparse(node))
    end = next(i for i, node in enumerate(loop.body) if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "registry_raw" for target in node.targets))
    predicate = ast.FunctionDef(name="exact_existing_transition_predicates", args=ast.arguments(posonlyargs=[], args=[ast.arg(arg=name) for name in ("old_rows", "old", "originals", "receipts", "current_m1")], kwonlyargs=[], kw_defaults=[], defaults=[]), body=copy.deepcopy(loop.body[start:end]) + [ast.Return(value=ast.Name(id="closed", ctx=ast.Load()))], decorator_list=[])
    predicate_module = ast.fix_missing_locations(ast.Module(body=[predicate], type_ignores=[]))
    exec(compile(predicate_module, "<exact candidate M1/closure AST only>", "exec"), candidate.__dict__)
    test_predicate = candidate.exact_existing_transition_predicates
    closed = test_predicate(old_rows, old_doc, originals, receipts, current_m1)
    assert len(closed) == 12
    passed("exact-candidate-predicates-accept-real-existing-12-row-lifecycle-transition", {"closed": sorted(closed), "whole_new16_chain_run": False})

    altered = copy.deepcopy(old_rows)
    m1_indices = [i for i, row in enumerate(altered) if row["stage"] == "M1"]
    altered[m1_indices[0]], altered[m1_indices[1]] = altered[m1_indices[1]], altered[m1_indices[0]]
    reject("predicate-rejects-M1-physical-order-change", lambda: test_predicate(altered, old_doc, originals, receipts, current_m1))
    altered = [row for i, row in enumerate(old_rows) if i != m1_indices[0]]
    reject("predicate-rejects-M1-range-loss", lambda: test_predicate(altered, old_doc, originals, receipts, current_m1))
    altered = copy.deepcopy(old_rows)
    altered[m1_indices[0]]["notes"] += " independent fault"
    reject("predicate-rejects-M1-notes-provenance-drift", lambda: test_predicate(altered, old_doc, originals, receipts, current_m1))
    sample = sorted(closed)[0]
    altered = copy.deepcopy(receipts)
    altered["by_id"].pop(sample)
    reject("predicate-rejects-missing-closed-row", lambda: test_predicate(old_rows, old_doc, originals, altered, current_m1))
    for key, value in (("status", "completed"), ("task_id", "/root/not_actual_author"), ("input_sha256", "0" * 64), ("output_sha256", "0" * 64), ("review_of_receipt_id", "RCP-20261023-0000")):
        altered = copy.deepcopy(receipts)
        altered["by_id"][sample][key] = value
        reject("predicate-rejects-closed-" + key + "-drift", lambda altered=altered: test_predicate(old_rows, old_doc, originals, altered, current_m1))

    # Closure's per-row terminal set is additionally bounded by the unchanged
    # selected receipt validator's all-edge lifecycle equality check.
    altered_rows = copy.deepcopy(current_rows)
    entry = next(row for row in altered_rows if row["receipt_id"] == sample)
    entry["status"] = "superseded" if entry["status"] == "stale" else "stale"
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=header, delimiter="\t", lineterminator="\n")
    writer.writeheader(); writer.writerows(altered_rows)
    bad_raw = out.getvalue().encode()
    def bad_registry_reader(logical):
        return bad_raw if logical == base.TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
    mixed = base._pipeline_governance.validate_selected_task_receipts(state["selected_ids"], workspace_root=ROOT, byte_reader=bad_registry_reader)
    assert not mixed["valid"] and any("lifecycle status must agree" in error for error in mixed["errors"])
    passed("unchanged-selected-validator-rejects-mixed-lifecycle-with-full-by-id", mixed["errors"])

    uncovered = copy.deepcopy(receipts)
    uncovered["validated_output_receipt_ids"].remove(state["snapshot"]["review_receipt_id"])
    reject("whole-real-endpoint-rejects-uncovered-current-C-output", lambda: candidate._m2_source_evidence_endpoint(state["snapshot"], uncovered, state["critical"]))
    assert candidate._m2_source_evidence_endpoint(state["snapshot"], receipts, state["critical"])[0] == state["snapshot"]
    passed("real-endpoint-restored-after-independent-negative-tests")

    before_tree = ast.parse(state["source"])
    after_tree = ast.parse(state["candidate_source"])
    named = lambda tree: {node.name: ast.dump(node, include_attributes=False) for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    before_names, after_names = named(before_tree), named(after_tree)
    changed = sorted(name for name in before_names if before_names[name] != after_names[name])
    added = sorted(after_names.keys() - before_names.keys())
    assert changed == ["_m1_registered_source_inputs", "_m2_screening_evidence_reader"] and added == ["_m2_source_evidence_endpoint"]
    passed("complete-module-AST-only-two-readers-and-one-locator", {"changed": changed, "added": added})
    protected_after = {relative: digest((ROOT / relative).read_bytes()) for relative in replay["results"]["protected_before"]}
    assert protected_after == replay["results"]["protected_before"]
    save("independent-results.json", {
        "task_id": "/root/m3_final_delivery_verification_sol", "author_replay_passed": 25,
        "independent_checks": extra, "independent_passed": len(extra), "author_lock_entries_verified": lock_counts,
        "actual_same_source_new16_PCA": False, "actual_same_source_hop_positive_run": False,
        "full_source_M1_metadata_guard_QA_assemble_capture_calls": 0,
        "formal_files_written": False, "protected_after": protected_after,
        "predicate_boundary": "Exact candidate AST predicates tested on existing real 7631 transition; no new16 accepted fixture or whole-hop positive is claimed."})
    seen.update(ROOT / entry["path"] for entry in replay["inputs"]["files"])
    seen.update((AUTHOR / "checks.py", AUTHOR / "candidate-functions.py", ROOT / "scripts/pipeline_governance.py", Path(__file__)))
    for rid in old_ids:
        seen.add(ROOT / historical["by_id"][rid]["output_path"])
    files = []
    for path in sorted(seen):
        raw = path.read_bytes()
        files.append({"path": path.relative_to(ROOT).as_posix(), "sha256": digest(raw), "bytes": len(raw)})
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "files": files})
    print(json.dumps({"replayed": 25, "independent": len(extra), "inputs": len(files), "protected_unchanged": True}))


if __name__ == "__main__":
    main()
