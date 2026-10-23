"""Bounded read-only replay of frozen materialization and two pure components."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import io
import json
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018"
MATERIAL = AUTHOR / "m5-eight-source-materialization-20261023"
COMPONENT = AUTHOR / "m5-eight-source-install-preparation-20261023"
sys.path[:0] = [str(ROOT), str(COMPONENT)]
from scripts import novel_pipeline as p

observed_outputs = []


def compare_output_no_write(path, raw):
    path = Path(path)
    path.relative_to(MATERIAL)
    assert path.is_file(), "Unexpected new output: " + str(path)
    actual = path.read_bytes()
    assert raw == actual, "Frozen materialization mismatch: " + str(path)
    observed_outputs.append({"path": path.relative_to(ROOT).as_posix(), "bytes": len(raw),
                             "sha256": hashlib.sha256(raw).hexdigest().upper()})


def execute_read_only(file):
    namespace = {"__file__": str(file), "__name__": "bounded_read_only_replay"}
    with mock.patch.object(p, "atomic_write_bytes", side_effect=compare_output_no_write):
        exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), namespace)
    return namespace


if __name__ == "__main__":
    # Every attempted output is compared to the frozen exact target, never written.
    material = execute_read_only(MATERIAL / "materialize.py")
    direct = execute_read_only(MATERIAL / "check_materialization.py")
    result = material["result"]
    assert len(observed_outputs) == 29
    assert result["changed_source_lines"] == [276, 1753, 1783, 2060, 2280, 2281, 2285, 2288]
    assert result["body_paragraphs_before_after"] == [120697, 120697]
    assert result["unchanged_body_paragraph_count"] == 120689
    assert sum(pack["unchanged_scope_records"] for pack in result["m1_packages"]) == 41

    spec = importlib.util.spec_from_file_location("frozen_eight_components", COMPONENT / "targeted_checks.py")
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    checks.HERE = HERE  # Temporary fixtures only; frozen author files are never changed.
    stream = io.StringIO()
    tests = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(checks.Components))
    (HERE / "component-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    assert tests.wasSuccessful(), stream.getvalue()
    assert len(checks.CASES) == 61
    before, after = ast.parse(checks.source), ast.parse(checks.candidate)
    additions = {"_source_anchored_patch_delta", "_m1_reconstruct_unchanged_input_sha256"}
    after.body = [node for node in after.body if not (isinstance(node, ast.FunctionDef) and node.name in additions)]
    assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)

    # Actual new manifests must reject old-input inheritance in all four changed packages.
    actual_changed_rejections = []
    for package in result["m1_packages"]:
        batch = package["batch_id"]
        pr, cr, ar, producer, predecessor = checks.chains[batch]
        current = json.loads((ROOT / package["canonical_input"]["path"]).read_bytes())
        try:
            p._m1_reconstruct_unchanged_input_sha256(
                current=current, predecessor=predecessor, producer=producer, receipts=checks.receipts,
                producer_receipt_id=pr["receipt_id"], review_receipt_id=cr["receipt_id"],
                adjudication_receipt_id=ar["receipt_id"])
        except p.PipelineError as exc:
            actual_changed_rejections.append({"batch_id": batch, "error": str(exc)})
        else:
            raise AssertionError("Actual changed M1 input incorrectly inherited: " + batch)
    output = {
        "scope": "Exact output comparison through existing pure source functions; no full QA/guard/assembly/production caller",
        "exact_materialized_outputs_compared_without_writes": observed_outputs,
        "before_critical_sha256": result["before_critical_sha256"],
        "after_critical_sha256": result["after_critical_sha256"],
        "changed_lines": result["changed_source_lines"], "changed_paragraphs": result["changed_paragraph_ids"],
        "changed_units": result["changed_units"], "unchanged_paragraphs": result["unchanged_body_paragraph_count"],
        "four_m1_inputs_subjects_and_41_records_verified": True,
        "unresolved_boundaries_and_empty_governance_verified": True,
        "component_test_methods": tests.testsRun, "component_cases": len(checks.CASES),
        "component_failures": len(tests.failures), "component_errors": len(tests.errors),
        "actual_changed_input_inheritance_rejected": actual_changed_rejections,
        "candidate_lf_sha256": hashlib.sha256(checks.candidate.encode()).hexdigest().upper(),
        "component_ast_only_two_added_functions_no_callers": True,
    }
    (HERE / "results.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Only source/material inputs are permanent dependencies; changing M2/M3/registry
    # are reported as observations, not this parallel task's installation prestate.
    reads = {ref["path"]: ref for ref in material["READS"].values()}
    runtime = []
    volatile = {"data/governance/task-receipts.tsv", "data/editorial/m2-chinese-nomenclature-snapshot.json",
                "data/editorial/m3-english-naming-snapshot.json"}
    for rel, raw in checks.READS.items():
        ref = {"path": rel, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
        (runtime if rel in volatile else []).append(ref) if rel in volatile else reads.__setitem__(rel, ref)
    (HERE / "read-observations.json").write_text(json.dumps({"permanent": list(reads.values()),
        "runtime_observations_not_installation_prestate": runtime}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"exact_output_comparisons": len(observed_outputs), "component_methods": tests.testsRun,
        "component_cases": len(checks.CASES), "changed_actual_manifest_rejections": len(actual_changed_rejections)}, ensure_ascii=False))
