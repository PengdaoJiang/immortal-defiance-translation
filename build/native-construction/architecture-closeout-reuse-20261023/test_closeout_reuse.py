"""Offline candidate checks; no formal installation or literary acceptance.

Apply the small patch only to a disposable single-file fixture, then replace
the three candidate functions in this process. Existing validators are intact.
"""
from __future__ import annotations

import ast
from contextlib import ExitStack
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
from tests.test_m3_successor import chain


def load_candidate():
    source = ROOT / "scripts/novel_pipeline.py"
    before = p.sha256_bytes(source.read_bytes())
    with tempfile.TemporaryDirectory(prefix="closeout-reuse-offline-") as directory:
        root = Path(directory)
        (root / "scripts").mkdir()
        shutil.copyfile(source, root / "scripts/novel_pipeline.py")
        subprocess.run(["git", "apply", str(HERE / "candidate.patch")],
                       cwd=root, check=True, capture_output=True)
        text = (root / "scripts/novel_pipeline.py").read_text(encoding="utf-8")
        tree = ast.parse(text)
        names = {"assemble_m2_task_receipts", "_preflight_m3_project_receipts",
                 "assemble_m3_task_receipts"}
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in names]
        if {node.name for node in nodes} != names:
            raise AssertionError("Candidate function scope differs")
        for node in nodes:
            segment = ast.get_source_segment(text, node)
            exec(compile(segment, str(source), "exec"), p.__dict__)
    if p.sha256_bytes(source.read_bytes()) != before:
        raise AssertionError("Formal source changed during fixture preparation")
    return before


class CloseoutReuseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="closeout-case-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.registry = self.root / "registry.tsv"
        self.candidate = self.root / "candidate.tsv"
        self.registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, []), encoding="utf-8")

    def m2(self, *, batch=True, project=True, external=True, formal=True, reject=False):
        rows = ((chain(10, "M2", "M2-N1-TEST") if batch else [])
                + (chain(20, "M2", "PROJECT") if project else []))
        self.candidate.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows), encoding="utf-8")
        by_id = {row["receipt_id"]: row for row in rows}
        report = {"valid": True, "by_id": by_id, "errors": []}
        before = self.registry.read_bytes()
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(p, "ROOT", self.root))
            stack.enter_context(mock.patch.object(p, "TASK_RECEIPTS_PATH",
                                                 self.registry if formal else self.root / "another.tsv"))
            stack.enter_context(mock.patch.object(p, "validate_task_receipts", return_value=report))
            stack.enter_context(mock.patch.object(p, "load_json", return_value={}))
            stack.enter_context(mock.patch.object(p, "_m2_external_route", return_value=external))
            batch_check = stack.enter_context(mock.patch.object(p, "_preflight_m2_accepted_batch_bundle"))
            project_check = stack.enter_context(mock.patch.object(p, "_preflight_m2_project_receipts",
                side_effect=p.PipelineError("actual PROJECT rejection") if reject else None))
            if reject:
                with self.assertRaisesRegex(p.PipelineError, "actual PROJECT rejection"):
                    p.assemble_m2_task_receipts(self.candidate, registry_path=self.registry)
                self.assertEqual(before, self.registry.read_bytes())
            else:
                p.assemble_m2_task_receipts(self.candidate, registry_path=self.registry)
            return batch_check.call_count, project_check.call_count

    def test_v2_batch_plus_project_has_one_preflight(self):
        self.assertEqual(self.m2(), (0, 1))

    def test_legacy_batch_plus_project_keeps_both_preflights(self):
        self.assertEqual(self.m2(external=False), (1, 1))

    def test_batch_only_keeps_batch_check(self):
        self.assertEqual(self.m2(project=False), (1, 0))

    def test_project_only_keeps_project_check(self):
        self.assertEqual(self.m2(batch=False), (0, 1))

    def test_private_registry_behavior_unchanged(self):
        self.assertEqual(self.m2(formal=False), (0, 0))

    def test_project_failure_prevents_registry_write(self):
        self.assertEqual(self.m2(reject=True), (0, 1))

    def test_m3_preflight_returns_exact_report_only_after_chain_checks(self):
        rows = chain(30, "M3", "PROJECT")
        report = {"valid": True, "english_naming_complete": True,
                  "canonical_promotion_complete": True,
                  "accepted_m3_batches": 18, "m3_batch_total": 18,
                  "warnings": ["unchanged real report payload"], "errors": []}
        receipts = {"valid": True, "by_id": {row["receipt_id"]: row for row in rows}}
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(p, "_current_corpus_for_assembly",
                return_value=(None, None, None, None, object(), "A" * 64)))
            validator = stack.enter_context(mock.patch.object(p, "validate_nomenclature", return_value=report))
            stack.enter_context(mock.patch.object(p, "validate_m2_nomenclature_snapshot", return_value={"complete": True}))
            stack.enter_context(mock.patch.object(p, "validate_task_receipts", return_value=receipts))
            stack.enter_context(mock.patch.object(p, "m3_naming_snapshot_subject_sha256", return_value="B" * 64))
            chain_check = stack.enter_context(mock.patch.object(p, "validate_receipt_chain", return_value=[]))
            actual = p._preflight_m3_project_receipts(self.registry)
            self.assertIs(actual["nomenclature_report"], report)
            self.assertEqual(actual["source_critical_sha256"], "A" * 64)
            validator.assert_called_once()
            chain_check.return_value = ["real subject mismatch"]
            with self.assertRaisesRegex(p.PipelineError, "real subject mismatch"):
                p._preflight_m3_project_receipts(self.registry)
            chain_check.return_value = []
            report["valid"] = False
            with self.assertRaisesRegex(p.PipelineError, "complete formal"):
                p._preflight_m3_project_receipts(self.registry)

    def test_m3_assembler_propagates_actual_report_without_second_validator(self):
        rows = chain(40, "M3", "PROJECT")
        text = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows)
        receipts = {"valid": True, "errors": [], "receipt_count": 3,
                    "by_id": {row["receipt_id"]: row for row in rows}}
        actual_naming = {"valid": True, "warnings": ["not reduced or synthesized"]}
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(p, "ROOT", self.root))
            stack.enter_context(mock.patch.object(p, "_prepare_m3_receipt_merge", return_value=(text, rows)))
            stack.enter_context(mock.patch.object(p, "validate_task_receipts", return_value=receipts))
            preflight = stack.enter_context(mock.patch.object(p, "_preflight_m3_project_receipts",
                return_value={"nomenclature_report": actual_naming, "source_critical_sha256": "C" * 64}))
            forbidden = stack.enter_context(mock.patch.object(p, "validate_nomenclature",
                side_effect=AssertionError("repeat full validation outside preflight")))
            result = p.assemble_m3_task_receipts(self.candidate, registry_path=self.registry)
            self.assertIs(result["nomenclature_report"], actual_naming)
            self.assertEqual(result["source_critical_sha256"], "C" * 64)
            self.assertEqual(result["receipt_count"], 3)
            self.assertEqual(self.registry.read_text(encoding="utf-8"), text)
            preflight.assert_called_once()
            forbidden.assert_not_called()
            self.assertNotIn("nomenclature_report", receipts)


if __name__ == "__main__":
    start = time.perf_counter()
    baseline = "--baseline" in sys.argv
    base_hash = p.sha256_bytes((ROOT / "scripts/novel_pipeline.py").read_bytes()) if baseline else load_candidate()
    suite = unittest.TestSuite() if baseline else unittest.defaultTestLoader.loadTestsFromTestCase(CloseoutReuseTests)
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName("tests.test_m3_successor"))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName("tests.test_m2_external_route"))
    legacy = importlib.import_module("tests.test_nomenclature")
    for name in dir(legacy.NomenclatureTests):
        if name.startswith(("test_m2_receipt_", "test_m3_project_receipt_", "test_m3_receipt_")):
            suite.addTest(legacy.NomenclatureTests(name))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({"formal_base_sha256": base_hash,
                      "mode": "baseline" if baseline else "candidate",
                      "candidate_patch_sha256": p.sha256_bytes((HERE / "candidate.patch").read_bytes()),
                      "tests_run": result.testsRun, "failures": len(result.failures),
                      "errors": len(result.errors), "elapsed_seconds": round(time.perf_counter() - start, 3),
                      "failed_test_ids": [test.id() for test, _ in result.failures + result.errors],
                      "scope": "offline behavior and existing fixtures, not real literary acceptance or full installation"}))
    raise SystemExit(not result.wasSuccessful())
