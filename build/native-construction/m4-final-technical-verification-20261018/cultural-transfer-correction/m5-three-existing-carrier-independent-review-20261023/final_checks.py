"""Independent exact-patch replay; no full QA/guard/assembly or author-tree writes."""
from pathlib import Path
import ast
import copy
import hashlib
import importlib.util
import io
import json
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-three-existing-carrier-inheritance-20261023"
sys.path[:0] = [str(AUTHOR), str(ROOT)]
spec = importlib.util.spec_from_file_location("frozen_carrier_tests", AUTHOR / "test_carrier_inheritance.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
p = checks.p


class IndependentBoundaries(unittest.TestCase):
    def test_changed_item_cannot_take_current_unchanged_C_reason(self):
        for package in checks.PACKAGES:
            review = package["env"]["review"]
            for item in package["context"]["changed_item_ids"]:
                index = next(i for i, r in enumerate(package["producer"]["item_records"]) if r["item_id"] == item)
                invented_label = {"item_id": item, "recommendation": "accepted",
                    "review_basis": "unchanged-complete-effective-P-C-A-inherited-not-newly-reread",
                    "producer_item_pointer": f"/item_records/{index}"}
                self.assertIsNone(p._m3_package_inherited_review_reason(
                    package["producer"], review, invented_label, item, package["context"]))
                with self.assertRaises(p.PipelineError):
                    p._m3_inherited_item_carrier_author(package["context"], package["producer"]["item_records"][index],
                        ("n4_system_review", "promotion_representation"), package["receipt"]["task_id"])

    def test_blind_producer_still_rejected_by_unchanged_actual_receipt_contract(self):
        # The local helper accepts matching schema context values; the real role
        # contract must still reject blind-review for producer. No registry write.
        raw = checks.REGISTRY.read_bytes()
        rows = checks.rows(checks.REGISTRY)
        producer_id = checks.PACKAGES[0]["receipt"]["receipt_id"]
        for row in rows:
            if row["receipt_id"] == producer_id:
                row["context_policy"] = "blind-review"
        modified = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows).encode()
        def read_bound(relative):
            path = ROOT / relative
            return modified if path.resolve() == checks.REGISTRY.resolve() else path.read_bytes()
        ids = checks.REPLAY["selected_current_receipts"]
        report = p._pipeline_governance.validate_selected_task_receipts(ids, checks.REGISTRY,
            workspace_root=ROOT, byte_reader=read_bound)
        self.assertFalse(report["valid"])
        self.assertTrue(any("producer" in e and "context" in e for e in report["errors"]), report["errors"])
        self.assertEqual(checks.REGISTRY.read_bytes(), raw)

    def test_AST_change_surface_matches_exact_two_local_readers(self):
        before, after = [ast.parse(s) for s in checks.candidate_text()]
        def functions(tree):
            return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.FunctionDef)}
        old, new = functions(before), functions(after)
        self.assertEqual(set(new) - set(old), {"_m3_locked_package_predecessor_context", "_m3_package_inherited_review_reason"})
        self.assertEqual({k for k in old if old[k] != new[k]}, {
            "_m3_locked_inherited_item_context", "_m3_inherited_item_carrier_author", "validate_m3_n2n4_batch_artifacts"})
        self.assertNotIn("assemble_m3_naming_system", {k for k in old if old[k] != new[k]})


if __name__ == "__main__":
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(checks.RefusalTests),
                               unittest.defaultTestLoader.loadTestsFromTestCase(IndependentBoundaries)])
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (HERE / "final-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    before, after = checks.candidate_text()
    summary = {"scope": checks.REPLAY["scope"], "tests_run": result.testsRun, "successful": result.wasSuccessful(),
        "failures": [(str(t), s) for t, s in result.failures], "errors": [(str(t), s) for t, s in result.errors],
        "actual_replay": checks.REPLAY, "candidate_LF_sha256": hashlib.sha256(after.encode()).hexdigest().upper(),
        "context_boundary": "Matching local schema value never overrides unchanged selected receipt producer role checks; blind producer rejected",
        "no_production_or_author_tree_write": True}
    (HERE / "final-results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (HERE / "final-read-observations.json").write_text(json.dumps({"files": list(checks.INPUTS.values())},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
        "carrier_counts": [len(q["interfaces"]) for q in checks.PACKAGES], "candidate_LF_sha256": summary["candidate_LF_sha256"]}))
    raise SystemExit(0 if result.wasSuccessful() else 1)
