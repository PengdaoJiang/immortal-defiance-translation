"""Narrow offline checks of the actual standard install paths; no formal writes."""
from __future__ import annotations

import ast
from contextlib import ExitStack
import copy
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
from tests.test_m3_reference_inputs import AssemblyWiringTests

OPTIMIZED = "--baseline" not in sys.argv
REAL_RECEIPTS = p.validate_task_receipts


def load_candidate():
    source = ROOT / "scripts/novel_pipeline.py"
    before = p.sha256_bytes(source.read_bytes())
    with tempfile.TemporaryDirectory(prefix="install-reuse-code-") as directory:
        root = Path(directory)
        (root / "scripts").mkdir()
        shutil.copyfile(source, root / "scripts/novel_pipeline.py")
        subprocess.run(["git", "apply", "--ignore-space-change", str(HERE / "install-path-reuse.patch")],
                       cwd=root, check=True, capture_output=True)
        text = (root / "scripts/novel_pipeline.py").read_text(encoding="utf-8")
        names = {"assemble_m3_naming_system", "assemble_m4_task_receipts"}
        nodes = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name in names]
        assert {n.name for n in nodes} == names
        for node in nodes:
            exec(compile(ast.get_source_segment(text, node), str(source), "exec"), p.__dict__)
    assert p.sha256_bytes(source.read_bytes()) == before
    return before


class InstallPathTests(unittest.TestCase):
    def setUp(self):
        self.fx = AssemblyWiringTests()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)

    def post_m2(self, *, formal=True, version=2):
        fx = self.fx
        for constant, name, content in (
            ("M3_NAMING_SNAPSHOT_PATH", "m3.json", {"status": "stale"}),
            ("PILOT_APPROVAL_PATH", "pilot.json", {}),
            ("STYLE_FREEZE_PATH", "style.json", {}),
            ("GATE_PATH", "gate.json", {}),
        ):
            path = fx.root / name
            path.write_text(json.dumps(content), encoding="utf-8")
            self.stack.enter_context(mock.patch.object(p, constant, path))
        p.M2_NOMENCLATURE_SNAPSHOT_PATH.write_text(json.dumps({
            "schema_version": version, "chinese_projection_sha256": "A" * 64}), encoding="utf-8")
        self.stack.enter_context(mock.patch.object(p, "TASK_RECEIPTS_PATH",
            fx.registry if formal else fx.root / "another-registry.tsv"))
        self.stack.enter_context(mock.patch.object(p, "_m3_post_m2_successor_prestate", return_value={}))
        self.stack.enter_context(mock.patch.object(p, "_prepare_m3_successor_registry",
            return_value=("new fixture registry", fx.chain, {"M3-N2N4-A"})))
        guard_report = copy.deepcopy(fx.reports[0])
        guard_report["chinese_research_complete"] = True
        self.guard = self.stack.enter_context(mock.patch.object(p,
            "require_m2_external_acceptance_for_m3", return_value=guard_report))
        if OPTIMIZED and formal and version == 2:
            fx.reports.pop(0)

    def call(self):
        return p.assemble_m3_naming_system(self.fx.candidate,
            registry_path=self.fx.registry, successor_registry_path=self.fx.registry,
            candidate_bindings=self.fx.bindings)

    def test_formal_post_m2_runs_guard_once_keeps_candidate_and_post_write(self):
        self.post_m2()
        result = self.call()
        self.guard.assert_called_once()
        self.assertEqual(p.validate_nomenclature.call_count, 2 if OPTIMIZED else 3)
        self.assertEqual(p.validate_termbase.call_count, 2)
        self.assertTrue(result["valid"])
        if OPTIMIZED:
            candidate, final = p.validate_nomenclature.call_args_list
            self.assertIn("current_view", candidate.kwargs)
            self.assertNotIn("current_view", final.kwargs)

    def test_private_registry_keeps_original_checks(self):
        self.post_m2(formal=False)
        self.call()
        self.guard.assert_called_once()
        self.assertEqual(p.validate_nomenclature.call_count, 3)

    def test_legacy_snapshot_keeps_original_checks(self):
        self.post_m2(version=1)
        self.call()
        self.guard.assert_not_called()
        self.assertEqual(p.validate_nomenclature.call_count, 3)

    def test_guard_failure_never_writes(self):
        self.post_m2()
        self.guard.side_effect = p.PipelineError("real guard denial")
        with self.assertRaisesRegex(p.PipelineError, "real guard denial"):
            self.call()
        p._atomic_replace_file_set.assert_not_called()

    def test_candidate_failure_never_writes(self):
        self.post_m2()
        self.fx.reports[0 if OPTIMIZED else 1]["valid"] = False
        with self.assertRaisesRegex(p.PipelineError, "complete N2-N4"):
            self.call()
        p._atomic_replace_file_set.assert_not_called()

    def test_post_write_failure_still_rejects(self):
        self.post_m2()
        self.fx.reports[-1]["valid"] = False
        with self.assertRaisesRegex(p.PipelineError, "post-write verification"):
            self.call()
        self.assertEqual(p.validate_termbase.call_count, 2)


class M4ResultTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m4-result-reuse-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.registry = self.root / "registry.tsv"
        self.registry.write_bytes(b"original registry")
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.receipts = {"valid": True, "by_id": {"P": {}, "C": {}, "A": {}},
                         "errors": [], "receipt_count": 3}
        self.naming = {"valid": True, "warnings": ["actual unreduced warning"]}
        self.pilot = {"complete": True, "errors": [], "details": ["actual pilot result"]}
        self.style = {"complete": True, "errors": [], "details": ["actual style result"]}
        self.stack.enter_context(mock.patch.object(p, "ROOT", self.root))
        self.stack.enter_context(mock.patch.object(p, "_prepare_task_receipt_merge",
            return_value=("combined registry", [], p.sha256_bytes(self.registry.read_bytes()))))
        self.stack.enter_context(mock.patch.object(p, "validate_task_receipts", return_value=self.receipts))
        self.stack.enter_context(mock.patch.object(p, "load_json", return_value={}))
        self.stack.enter_context(mock.patch.object(p, "_m4_control_receipt_ids", return_value={"P", "C", "A"}))
        self.stack.enter_context(mock.patch.object(p, "_current_corpus_for_assembly",
            return_value=(None, None, None, None, object(), "A" * 64)))
        self.validate = self.stack.enter_context(mock.patch.object(p, "validate_nomenclature", return_value=self.naming))
        self.entry = self.stack.enter_context(mock.patch.object(p, "_m4_entry_is_authorized", return_value=True))
        self.pilot_check = self.stack.enter_context(mock.patch.object(p, "validate_pilot_approval", return_value=self.pilot))
        self.style_check = self.stack.enter_context(mock.patch.object(p, "validate_style_freeze", return_value=self.style))

    def call(self):
        return p.assemble_m4_task_receipts(self.root / "candidate.tsv", registry_path=self.registry)

    def test_returns_actual_checks_once_without_breaking_receipt_result_identity(self):
        result = self.call()
        self.assertIs(result, self.receipts)
        self.assertEqual(self.registry.read_bytes(), b"combined registry")
        self.validate.assert_called_once()
        self.entry.assert_called_once()
        self.pilot_check.assert_called_once()
        self.style_check.assert_called_once()
        if OPTIMIZED:
            self.assertIs(result["nomenclature_report"], self.naming)
            self.assertIs(result["pilot_report"], self.pilot)
            self.assertIs(result["style_report"], self.style)
            self.assertEqual(result["source_critical_sha256"], "A" * 64)
        else:
            self.assertNotIn("nomenclature_report", result)

    def test_m3_gate_failure_keeps_registry(self):
        self.entry.return_value = False
        with self.assertRaisesRegex(p.PipelineError, "locked M3 gate"):
            self.call()
        self.assertEqual(self.registry.read_bytes(), b"original registry")

    def test_style_failure_keeps_registry(self):
        self.style["complete"] = False
        with self.assertRaisesRegex(p.PipelineError, "final receipt preflight"):
            self.call()
        self.assertEqual(self.registry.read_bytes(), b"original registry")

    def test_concurrent_registry_change_is_not_overwritten(self):
        def change(**kwargs):
            self.registry.write_bytes(b"concurrent append")
            return self.style
        self.style_check.side_effect = change
        with self.assertRaisesRegex(p.PipelineError, "changed during M4 preflight"):
            self.call()
        self.assertEqual(self.registry.read_bytes(), b"concurrent append")

    def real_nested_receipt_checks(self, *, drift=False):
        header = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, [])
        self.stack.enter_context(mock.patch.object(p, "_prepare_task_receipt_merge",
            return_value=(header, [], p.sha256_bytes(self.registry.read_bytes()))))
        self.stack.enter_context(mock.patch.object(p, "_m4_control_receipt_ids", return_value=set()))
        self.stack.enter_context(mock.patch.object(p, "validate_task_receipts", REAL_RECEIPTS))
        governance = p._pipeline_governance
        actual_scans = self.stack.enter_context(mock.patch.object(governance,
            "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached))

        def repeated(report, *args, receipt_path, **kwargs):
            checked = p.validate_task_receipts(receipt_path)
            self.assertTrue(checked["valid"], checked["errors"])
            if report is self.style and drift:
                receipt_path.write_bytes(b"unexpected changed candidate registry")
            return report

        self.validate.side_effect = lambda *a, **k: repeated(self.naming, *a, **k)
        self.pilot_check.side_effect = lambda *a, **k: repeated(self.pilot, *a, **k)
        self.style_check.side_effect = lambda *a, **k: repeated(self.style, *a, **k)
        actual_write = p.atomic_write_text

        def outside_scope(path, text):
            self.assertIsNone(governance._active_receipt_context())
            actual_write(path, text)

        self.stack.enter_context(mock.patch.object(p, "atomic_write_text", side_effect=outside_scope))
        return actual_scans

    def test_same_registry_four_consumers_share_one_actual_scan_before_write(self):
        scans = self.real_nested_receipt_checks()
        self.call()
        self.assertEqual(scans.call_count, 1 if OPTIMIZED else 4)

    def test_shared_read_scope_rechecks_changed_receipt_before_any_write(self):
        scans = self.real_nested_receipt_checks(drift=True)
        if OPTIMIZED:
            with self.assertRaisesRegex(p.PipelineError, "receipt input bytes changed"):
                self.call()
            self.assertEqual(self.registry.read_bytes(), b"original registry")
            p.atomic_write_text.assert_not_called()
            self.assertEqual(scans.call_count, 1)
        else:
            # The old path has no shared-scope exit recheck; retain that fact.
            self.call()
            self.assertEqual(scans.call_count, 4)

    def test_outer_read_scope_is_rejected_before_preparation_or_write(self):
        with p._pipeline_governance.receipt_validation_context():
            if OPTIMIZED:
                with self.assertRaisesRegex(p.PipelineError, "read-only receipt context"):
                    self.call()
                p._prepare_task_receipt_merge.assert_not_called()
                self.assertEqual(self.registry.read_bytes(), b"original registry")
            else:
                self.call()
                self.assertEqual(self.registry.read_bytes(), b"combined registry")


if __name__ == "__main__":
    start = time.perf_counter()
    baseline_hash = p.sha256_bytes((ROOT / "scripts/novel_pipeline.py").read_bytes())
    if OPTIMIZED and "--deployed" not in sys.argv:
        baseline_hash = load_candidate()
    suite = unittest.TestSuite()
    for case in (InstallPathTests, M4ResultTests):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(case))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName("tests.test_m3_reference_inputs"))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName("tests.test_m3_successor"))
    module = importlib.import_module("tests.test_milestones")
    for case in vars(module).values():
        if isinstance(case, type) and issubclass(case, unittest.TestCase):
            for name in dir(case):
                if name.startswith("test_m4_receipt_assembler_"):
                    suite.addTest(case(name))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({"mode": "deployed" if "--deployed" in sys.argv else "candidate" if OPTIMIZED else "baseline",
        "formal_script_sha256": baseline_hash, "tests_run": result.testsRun,
        "failures": len(result.failures), "errors": len(result.errors),
        "elapsed_seconds": round(time.perf_counter() - start, 3),
        "scope": "offline fixtures, not actual literary acceptance or an end-to-end performance benchmark"}))
    raise SystemExit(not result.wasSuccessful())
