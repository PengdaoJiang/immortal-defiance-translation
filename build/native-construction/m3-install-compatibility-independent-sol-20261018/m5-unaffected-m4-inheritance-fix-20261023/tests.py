"""Reuse frozen fixtures and real callback; temporary test writes only."""
from pathlib import Path
import ast
import copy
import importlib.util
import io
import json
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
OLD = HERE.parent / "m5-unaffected-m4-inheritance-20261022"
REVIEW = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-unaffected-m4-independent-review-20261023"
sys.path[:0] = [str(HERE), str(ROOT)]
from repair_candidate import candidate_source
base, frozen, source = candidate_source()
spec = importlib.util.spec_from_file_location("unchanged_frozen_tests", OLD / "targeted_tests.py")
author = importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)
p = types.ModuleType("scripts.private_m4_inheritance_fixed_candidate")
p.__file__, p.__package__ = str(ROOT / "scripts/novel_pipeline.py"), "scripts"
sys.modules[p.__name__] = p
exec(compile(source, "private-fixed-candidate", "exec"), p.__dict__)
author.p, author.before, author.source = p, base, source
SCOPES = author.SCOPES
FrozenFixture = author.Fixture


class Fixture(FrozenFixture):
    def __init__(self, root):
        super().__init__(root)
        # Real current rows already have association. Add that same existing
        # packaging to the older synthetic fixture, without changing its uses.
        for row in self.use_rows:
            row["association"] = {"source_key_sha256": row["source_key_sha256"],
                                  "linked_item_ids": list(row["linked_item_ids"])}
        self.refresh_use_asset()

    def refresh_use_asset(self):
        self.jsonl(self.new_add, self.use_rows)
        for ref in self.new_doc["attachments"]:
            if ref.get("path") == self.new_add: ref.update(self.ref(self.new_add))
        for delta in self.annotation["asset_deltas"]:
            if delta["after"]["path"] == self.new_add: delta["after"] = self.ref(self.new_add)
        self.refresh()


author.Fixture = Fixture
# Replay the reviewer's first three methods unchanged, without importing its
# __main__ or writing to its frozen directory. Callback bindings are tested
# below with the new real callback's payloads closure available.
review_tree = ast.parse((REVIEW / "independent_checks.py").read_text(encoding="utf-8"))
review_class = next(node for node in review_tree.body if isinstance(node, ast.ClassDef))
review_class.body = [node for node in review_class.body if not (isinstance(node, ast.FunctionDef)
                    and node.name == "test_final_callback_rechecks_retained_m4_inputs")]
namespace = {"author": author, "p": p, "HERE": HERE, "Path": Path, "tempfile": tempfile,
             "unittest": unittest, "mock": mock}
exec(compile(ast.Module(body=[review_class], type_ignores=[]), "unchanged-review-counterexamples", "exec"), namespace)


class ThreeFixTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="three-fixes-", dir=HERE)
        self.addCleanup(temp.cleanup)
        self.f = Fixture(Path(temp.name))
        patch = mock.patch.multiple(p, **self.f.paths)
        patch.start()
        self.addCleanup(patch.stop)

    def reject(self):
        self.f.refresh_use_asset()
        with self.assertRaises(p.PipelineError): self.f.verify()

    def test_key_reassigned_with_both_top_and_association_must_reject(self):
        row = self.f.use_rows[0]
        row["linked_item_ids"] = [self.f.changed[1]]
        row["association"]["linked_item_ids"] = list(row["linked_item_ids"])
        row["current_projection"]["item_id"] = self.f.changed[1]
        self.reject()

    def test_top_and_association_keys_must_equal(self):
        self.f.use_rows[0]["association"]["source_key_sha256"] = "F" * 64
        self.reject()

    def test_duplicate_association_item_must_reject(self):
        self.f.use_rows[0]["association"]["linked_item_ids"] *= 2
        self.reject()

    def test_per_item_key_duplicates_must_reject(self):
        self.f.new_records[0]["actual_uses"]["additional_source_key_sha256s"] *= 2
        self.reject()

    def test_added_use_domain_must_reject(self):
        self.f.new_records[0]["actual_uses"]["invented_future_domain"] = "not covered"
        self.reject()

    def make_existing_conditional(self):
        old = {"item_id": self.f.changed[1], "english_main_lexeme": "old place", "raw_P_expression": "old place",
               "conditional_forms": [{"form": "the place", "condition": "only when clear"}], "local_limit": "distinct other place"}
        new = {**copy.deepcopy(old), "english_main_lexeme": "new place", "raw_P_expression": "new place"}
        self.f.old_records[1]["actual_uses"]["conditional_carrier"] = old
        self.f.new_records[1]["actual_uses"]["conditional_carrier"] = new
        for row in self.f.use_rows[2:4]: row["current_projection"]["selected_english_main"] = "new place"
        self.f.update_chain(self.f.old_chain, self.f.old_doc)
        self.f.refresh_use_asset()
        return new

    def test_existing_conditional_expression_only_change_passes(self):
        self.make_existing_conditional()
        self.assertEqual(self.f.verify()[0], SCOPES)

    def test_existing_conditional_condition_change_rejects(self):
        self.make_existing_conditional()["local_limit"] = "unrelated extension"
        self.reject()

    def test_existing_conditional_wrong_expression_rejects(self):
        self.make_existing_conditional()["english_main_lexeme"] = "different place"
        self.reject()

    def make_added_conditional(self):
        uses = [{"anchor": row["current_projection"]["source_anchor"],
                 "critical_sha256": row["current_projection"]["source_critical_sha256"],
                 "surface_en": "conditional surface", "condition": "source-bounded fixture"}
                for row in self.f.use_rows[4:6]]
        carrier = {"item_id": self.f.changed[2], "owner_id": "ENT-0003", "selected_rendering_id": "REND-000003",
                   "selected_candidate": "unchanged head", "actual_uses": uses, "conditions_and_limits": "do not generalize"}
        path = "data/fixture/already-authored-proposal.jsonl"
        self.f.jsonl(path, [carrier])
        self.f.new_records[2]["selected_rendering_id"] = "REND-000003"
        self.f.new_records[2]["actual_uses"]["conditional_carrier"] = carrier
        for index, row in enumerate(self.f.use_rows[4:6]):
            row["raw_source"] = {**self.f.ref(path), "line_1_based": 1, "pointer": f"/actual_uses/{index}"}
            row["current_projection"].update(actual_use=copy.deepcopy(uses[index]), selected_english_main="unchanged head")
        self.f.refresh_use_asset()
        return carrier

    def test_added_conditional_exact_source_and_uses_passes(self):
        self.make_added_conditional()
        self.assertEqual(self.f.verify()[0], SCOPES)

    def test_added_conditional_unlocked_condition_change_rejects(self):
        self.make_added_conditional()["conditions_and_limits"] = "global permission"
        self.reject()

    def test_added_conditional_wrong_use_condition_rejects(self):
        self.make_added_conditional()
        self.f.use_rows[4]["current_projection"]["actual_use"]["condition"] = "broadened"
        self.reject()

    def callback(self, *, payloads=None, observed=None):
        function = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "assemble_m3_naming_system")
        callback = next(n for n in ast.walk(function) if isinstance(n, ast.FunctionDef) and n.name == "verify_formal_projection")
        scopes, inputs = self.f.verify()
        environment = {"candidate_view": None, "inherited_payloads": {}, "payloads": payloads or {}, "PipelineError": p.PipelineError,
            "corpus": self.f.corpus, "critical_sha256": self.f.critical, "registry_path": self.f.registry,
            "config": {}, "source_text": "", "lines": [], "records": [], "post_write": {},
            "frozen_projection_sha256": "A" * 64,
            "validate_nomenclature": lambda *a, **k: {"valid": True, "english_naming_complete": True, "chinese_projection_sha256": "A" * 64},
            "validate_termbase": lambda *a, **k: {"valid": True},
            "successor_originals": self.f.originals, "successor_inputs": inputs if observed is None else observed,
            "preserved_m4_scopes": scopes}
        exec(compile(ast.Module(body=[callback], type_ignores=[]), "real-commit-callback", "exec"), environment)
        return environment["verify_formal_projection"]

    def test_original_callback_counterexample_retained_pilot_drift_rejects(self):
        callback = self.callback()
        path = self.f.paths["PILOT_APPROVAL_PATH"]
        self.f.write(path, path.read_bytes() + b" ")
        with self.assertRaises(p.PipelineError): callback()

    def test_callback_observed_statement_drift_rejects(self):
        callback = self.callback()
        self.f.write(self.f.proof_path, b"unannounced change")
        with self.assertRaises(p.PipelineError): callback()

    def test_callback_new_transaction_target_uses_new_payload_not_old_bytes(self):
        path = self.f.paths["TASK_RECEIPTS_PATH"]
        new = b"new installed registry fixture"
        callback = self.callback(payloads={path: new})
        self.f.write(path, new)
        callback()

    def test_callback_bad_new_target_rejects(self):
        path = self.f.paths["TASK_RECEIPTS_PATH"]
        callback = self.callback(payloads={path: b"accurate new fixture"})
        self.f.write(path, b"wrong installed value")
        with self.assertRaises(p.PipelineError): callback()

    def test_existing_transaction_rolls_back_own_write_on_m4_drift(self):
        path = self.f.paths["TASK_RECEIPTS_PATH"]
        before = path.read_bytes()
        payloads = {path: b"new installed fixture"}
        callback = self.callback(payloads=payloads)
        def drift_then_verify():
            pilot = self.f.paths["PILOT_APPROVAL_PATH"]
            self.f.write(pilot, pilot.read_bytes() + b" ")
            callback()
        with self.assertRaises(p.PipelineError): p._atomic_replace_file_set(payloads, verify=drift_then_verify)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("existing_successor_tests", ROOT / "tests/test_m3_successor.py")
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    original.p = p
    import scripts.editorial_delta as editorial
    tree = ast.parse((ROOT / "tests/test_m3_reference_inputs.py").read_text(encoding="utf-8"))
    nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "logical_paths"),
             next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BindingTests")]
    ns = {"p": p, "Path": Path, "copy": copy, "unittest": unittest, "tempfile": tempfile, "mock": mock,
          "editorial": editorial, "EditorialDeltaError": editorial.EditorialDeltaError, "digest": p.sha256_bytes, "HERE": HERE}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "existing-binding-tests", "exec"), ns)
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(original),
        unittest.defaultTestLoader.loadTestsFromTestCase(ns["BindingTests"]),
        unittest.defaultTestLoader.loadTestsFromTestCase(author.BoundedInheritanceTests),
        unittest.defaultTestLoader.loadTestsFromTestCase(namespace["IndependentBoundaries"]),
        unittest.defaultTestLoader.loadTestsFromTestCase(ThreeFixTests)])
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (HERE / "test-results.log").write_text(stream.getvalue(), encoding="utf-8", newline="\n")
    print(stream.getvalue())
    raise SystemExit(not result.wasSuccessful())
