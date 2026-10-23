"""Independent bounded tests only; no production QA, assembly or writes."""
from pathlib import Path
import ast
import copy
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-unaffected-m4-inheritance-20261022"
sys.path[:0] = [str(ROOT), str(AUTHOR)]
spec = importlib.util.spec_from_file_location("frozen_author_tests", AUTHOR / "targeted_tests.py")
author = importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)
p = author.p


class IndependentBoundaries(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="independent-fixture-", dir=HERE)
        self.addCleanup(temp.cleanup)
        self.f = author.Fixture(Path(temp.name))
        context = mock.patch.multiple(p, **self.f.paths)
        context.start()
        self.addCleanup(context.stop)

    def update_asset(self):
        f = self.f
        f.jsonl(f.new_add, f.use_rows)
        for ref in f.new_doc["attachments"]:
            if ref.get("path") == f.new_add:
                ref.update(f.ref(f.new_add))
        for delta in f.annotation["asset_deltas"]:
            if delta["after"]["path"] == f.new_add:
                delta["after"] = f.ref(f.new_add)
        f.refresh()

    def test_new_use_keys_must_bind_their_exact_declared_item(self):
        # Both items are in scope, but this key is declared only by item 1.
        self.f.use_rows[0]["linked_item_ids"] = [self.f.changed[1]]
        self.f.use_rows[0]["current_projection"]["item_id"] = self.f.changed[1]
        self.update_asset()
        with self.assertRaises(p.PipelineError):
            self.f.verify()

    def test_other_use_domain_cannot_change_behind_six_added_keys(self):
        # A real existing use-domain field must not evade the bounded delta.
        self.f.new_records[0]["actual_uses"]["shared_root_interface_source_keys"] = ["F" * 64]
        self.f.refresh()
        with self.assertRaises(p.PipelineError):
            self.f.verify()

    def test_real_overlay_domain_cannot_be_added_behind_six_added_keys(self):
        self.f.new_records[0]["actual_uses"]["current_reviewed_use_assets"] = [{
            "current_asset": "data/fixture/undeclared-current-primary.jsonl", "source_keys": ["E" * 64]}]
        self.f.refresh()
        with self.assertRaises(p.PipelineError):
            self.f.verify()

    def test_final_callback_rechecks_retained_m4_inputs(self):
        # Compile only the real nested commit callback, not the assembler.
        function = next(n for n in ast.parse(author.source).body
                        if isinstance(n, ast.FunctionDef) and n.name == "assemble_m3_naming_system")
        callback = next(n for n in ast.walk(function)
                        if isinstance(n, ast.FunctionDef) and n.name == "verify_formal_projection")
        f = self.f
        scopes, _ = f.verify()
        self.assertEqual(scopes, author.SCOPES)
        old = f.originals[f.paths["PILOT_APPROVAL_PATH"]]
        f.write(f.paths["PILOT_APPROVAL_PATH"], old + b" ")
        environment = {
            "candidate_view": None, "inherited_payloads": {}, "PipelineError": p.PipelineError,
            "corpus": f.corpus, "critical_sha256": f.critical, "registry_path": f.registry,
            "config": {}, "source_text": "", "lines": [], "records": [], "post_write": {},
            "frozen_projection_sha256": "A" * 64,
            "validate_nomenclature": lambda *a, **k: {"valid": True, "english_naming_complete": True,
                                                       "chinese_projection_sha256": "A" * 64},
            "validate_termbase": lambda *a, **k: {"valid": True},
            "successor_originals": f.originals, "successor_inputs": {}, "preserved_m4_scopes": scopes,
        }
        exec(compile(ast.Module(body=[callback], type_ignores=[]), "exact-current-callback", "exec"), environment)
        with self.assertRaises(p.PipelineError):
            environment["verify_formal_projection"]()


if __name__ == "__main__":
    prior_spec = importlib.util.spec_from_file_location("original_m3_tests", ROOT / "tests/test_m3_successor.py")
    prior = importlib.util.module_from_spec(prior_spec)
    prior_spec.loader.exec_module(prior)
    prior.p = p
    import scripts.editorial_delta as editorial
    tree = ast.parse((ROOT / "tests/test_m3_reference_inputs.py").read_text(encoding="utf-8"))
    nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "logical_paths"),
             next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BindingTests")]
    namespace = {"p": p, "Path": Path, "copy": copy, "unittest": unittest, "tempfile": tempfile,
                 "mock": mock, "editorial": editorial, "EditorialDeltaError": editorial.EditorialDeltaError,
                 "digest": p.sha256_bytes, "HERE": HERE}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "existing-bindings-tests", "exec"), namespace)
    suites = [
        ("frozen-54-replay", unittest.TestSuite([
            unittest.defaultTestLoader.loadTestsFromModule(prior),
            unittest.defaultTestLoader.loadTestsFromTestCase(namespace["BindingTests"]),
            unittest.defaultTestLoader.loadTestsFromTestCase(author.BoundedInheritanceTests)])),
        ("independent-boundaries", unittest.defaultTestLoader.loadTestsFromTestCase(IndependentBoundaries)),
    ]
    summaries = []
    for label, suite in suites:
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        log = stream.getvalue()
        (HERE / f"{label}.log").write_text(log, encoding="utf-8")
        summaries.append({"label": label, "tests_run": result.testsRun, "successful": result.wasSuccessful(),
                          "failures": [(str(t), detail) for t, detail in result.failures],
                          "errors": [(str(t), detail) for t, detail in result.errors]})
        print(label, "tests", result.testsRun, "failures", len(result.failures), "errors", len(result.errors))
    (HERE / "test-results.json").write_text(json.dumps(summaries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("candidate LF sha256", hashlib.sha256(author.source.encode()).hexdigest().upper())
    sys.exit(0 if all(r["successful"] for r in summaries) else 1)
