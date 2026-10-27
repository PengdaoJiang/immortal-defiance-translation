"""Old no-delta transaction regressions and fixed eight-path routing units.

Literary validators in the inherited transaction fixtures are stubs. Routing
tests stub only the prior binding return and are not a real new PROJECT proof.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from unittest import mock
from candidate_loader import HERE, ROOT, candidate_source, load_candidate

sys.path.insert(0, str(ROOT))
P = load_candidate()
CASE_ROOT = HERE / "unit-fixtures"
CASE_ROOT.mkdir(exist_ok=True)
tempfile.tempdir = str(CASE_ROOT)

class FixedReadRoutingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="old-source-read-", dir=CASE_ROOT)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paths = [self.root / f"bound-{i}.txt" for i in range(8)]
        for path in self.paths: path.write_bytes(b"actual new bytes\r\n")
        self.originals = {path: path.read_bytes() for path in self.paths}
        self.bindings = {path: b"actual locked old bytes\r\n" for path in self.paths}
        self.outside = self.root / "unmapped.txt"
        self.outside.write_bytes(b"unmapped actual bytes")
        self.old_corpus, self.alignment = object(), {"valid": True, "complete_for_translation": True}
        self.stack = mock.patch.object(P, "_m2_source_old_read_bindings", return_value=(self.bindings,
            self.old_corpus, "A" * 64, (), self.alignment, []))
        self.stack.start()
        self.addCleanup(self.stack.stop)
    def scope(self):
        return P._m2_source_predecessor_reads(object(), "B" * 64, {}, {},
            candidate_root=self.root, originals=self.originals)
    def test_only_fixed_reads_and_original_open_restored(self):
        original_open = Path.open
        with self.scope() as values:
            self.assertIs(values[0], self.old_corpus)
            for path in self.paths:
                self.assertEqual(path.read_bytes(), self.bindings[path])
                self.assertEqual(path.read_text(encoding="utf-8"), "actual locked old bytes\n")
            self.assertEqual(self.outside.read_bytes(), b"unmapped actual bytes")
        self.assertIs(Path.open, original_open)
        self.assertEqual({path: path.read_bytes() for path in self.paths}, self.originals)
    def test_mapped_write_and_append_rejected(self):
        with self.scope():
            for mode in ("w", "wb", "a", "r+", "x"):
                with self.subTest(mode=mode), self.assertRaisesRegex(P.PipelineError, "read-only"):
                    self.paths[0].open(mode)
        self.assertEqual(self.paths[0].read_bytes(), self.originals[self.paths[0]])
    def test_exception_restores_current_reads(self):
        original_open = Path.open
        with self.assertRaisesRegex(ValueError, "unit failure"):
            with self.scope(): raise ValueError("unit failure")
        self.assertIs(Path.open, original_open)
        self.assertEqual(self.paths[0].read_bytes(), self.originals[self.paths[0]])
    def test_prestate_drift_rejects_before_routing(self):
        original_open = Path.open
        self.paths[0].write_bytes(b"drift")
        with self.assertRaisesRegex(P.PipelineError, "changed before"):
            with self.scope(): pass
        self.assertIs(Path.open, original_open)
    def test_physical_drift_rejects_after_routing(self):
        original_open = Path.open
        with self.assertRaisesRegex(P.PipelineError, "changed during"):
            with self.scope():
                # Simulate an outside physical writer, not an allowed mapped write.
                with original_open(self.paths[0], "wb") as handle: handle.write(b"drift")
        self.assertIs(Path.open, original_open)
    def test_old_predecessor_validator_body_is_verbatim_and_only_five_formal_functions_change(self):
        before, candidate = candidate_source()
        old_nodes = {node.name: node for node in ast.parse(before).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        new_nodes = {node.name: node for node in ast.parse(candidate).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        changed = sorted(name for name in old_nodes if ast.dump(old_nodes[name], include_attributes=False)
            != ast.dump(new_nodes[name], include_attributes=False))
        self.assertEqual(changed, ["_assemble_m2_external_repair", "_m1_source_successor_reconstructor", "_m2_accepted_successor_evidence", "assemble_m1_alignment_ledger", "validate_chinese_alignment"])
        # The third existing function changes only a historical lifecycle set;
        # its source, exact identity/input, actual new chains and closures stay.
        old_text = ast.get_source_segment(before, old_nodes["_m1_source_successor_reconstructor"])
        new_text = ast.get_source_segment(candidate, new_nodes["_m1_source_successor_reconstructor"])
        self.assertEqual(new_text, old_text.replace(
            'historical[0].get("status") not in {"completed", "superseded"}',
            'historical[0].get("status") not in {"completed", "superseded", "stale"}'))
        assembly = old_nodes["_assemble_m2_external_repair"]
        original_block = next(node for node in assembly.body if isinstance(node, ast.If)
            and isinstance(node.test, ast.Name) and node.test.id == "accepted_successor")
        expected = [ast.dump(node, include_attributes=False) for node in original_block.body]
        actual = [ast.dump(node, include_attributes=False) for node in new_nodes["_m2_validate_accepted_predecessor"].body]
        self.assertEqual(actual, expected)

def main():
    module_path = ROOT / "tests/test_m2_accepted_successor.py"
    spec = importlib.util.spec_from_file_location("bounded_old_m2_transaction_tests", module_path)
    previous = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = previous
    spec.loader.exec_module(previous)
    previous.p = P
    previous.SIGNED_SUCCESSOR_INPUTS = P._m2_signed_successor_inputs
    suite = unittest.TestSuite((unittest.defaultTestLoader.loadTestsFromModule(previous),
        unittest.defaultTestLoader.loadTestsFromTestCase(FixedReadRoutingTests)))
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (HERE / "bounded-test-log.txt").write_text(log.getvalue(), encoding="utf-8", newline="\n")
    (HERE / "bounded-results.json").write_text(json.dumps({"tests": result.testsRun,
        "failures": len(result.failures), "errors": len(result.errors),
        "synthetic_contract_fixtures_only": True, "new_PROJECT_real_positive": False,
        "formal_writes_or_fullQA_guard_assembly": False}, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(log.getvalue())
    assert result.wasSuccessful()

if __name__ == "__main__": main()
