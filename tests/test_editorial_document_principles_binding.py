"""Evidence-only principle transport over real temporary accepted-chain fixtures."""
from __future__ import annotations

from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_document_principles as rules_fixture
from tests import test_editorial_effective_version as version_fixture


class DocumentPrinciplesBindingTests(unittest.TestCase):
    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.fx.initialize()
        self.rules = rules_fixture.EditorialDocumentPrinciplesTests(methodName="runTest")
        self.rules.setUp()
        self.addCleanup(self.rules.doCleanups)
        self.originals = {}
        for source in self.rules.root.rglob("*"):
            if not source.is_file():
                continue
            target = self.root / source.relative_to(self.rules.root)
            self.assertFalse(target.exists())
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            self.originals[target] = target.read_bytes()

    def load(self):
        return delta.load_editorial_version_inputs(self.root, self.store)

    def bind(self):
        return delta.bind_document_principles(
            self.root, self.store, *self.rules.refs,
            expected_pointer_sha256=delta.read_editorial_pointer(self.root, self.store)["pointer_sha256"])

    def test_absent_declaration_does_not_accept_mutable_caller_injection(self):
        loaded = self.load()
        loaded["publication"]["manifest"]["document_principles"] = dict(zip(
            ("producer_lock", "review_lock", "adjudication_lock"), self.rules.refs))
        self.assertIsNone(delta.read_current_document_principles(loaded))

    def test_binding_preserves_current_values_and_complete_original_dispositions(self):
        before = self.load()
        result = self.bind()
        after = self.load()
        self.assertEqual(len(result["added_paths"]), 25)
        self.assertEqual(before["version_id"], after["version_id"])
        self.assertEqual(before["inputs"], after["inputs"])
        self.assertNotEqual(before["publication"]["pointer_sha256"], after["publication"]["pointer_sha256"])
        packet = delta.read_current_document_principles(after)
        self.assertEqual(len(packet["operations"]), 18)
        self.assertEqual(packet["accepted_new_operation_indices"], [4])
        self.assertEqual(packet["inherited_accepted_operation_indices"], self.rules.KEPT)
        self.assertEqual([row["reported_disposition"] for row in packet["review_generations"]],
                         ["accepted", "rework-required"])
        for generation in packet["review_generations"]:
            self.assertEqual(len(generation["roles"]), 3)
            for role in generation["roles"]:
                self.assertEqual(role["text"], after["evidence_view"].read_text(role["report_reference"]["path"]))
        self.assertFalse(packet["formal_acceptance"])
        self.assertFalse(packet["document_patch_installed"])
        self.assertEqual({path: path.read_bytes() for path in self.originals}, self.originals)
        packet["operations"][0]["after"] = "Caller mutation"
        self.assertNotEqual(delta.read_current_document_principles(after)["operations"][0]["after"], "Caller mutation")

    def test_replay_and_read_never_reopen_original_paths_or_create_versions(self):
        self.bind()
        loaded = self.load()
        original_read = Path.read_bytes

        def guarded(path):
            self.assertNotIn(path.resolve(), self.originals)
            return original_read(path)

        before = self.fx.publication_bytes()
        with mock.patch.object(Path, "read_bytes", guarded), \
                mock.patch.object(delta, "stage_editorial_version", side_effect=AssertionError("unexpected stage")):
            self.assertTrue(self.bind()["already_bound"])
            self.assertEqual(len(delta.read_current_document_principles(loaded)["operations"]), 18)
        self.assertEqual(before, self.fx.publication_bytes())

    def test_failed_commit_preserves_pointer_and_exact_retry_succeeds(self):
        pointer = self.store / "current.json"
        before = pointer.read_bytes()
        with mock.patch.object(delta, "commit_editorial_pointer", side_effect=delta.EditorialDeltaError("CAS failure")):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "CAS failure"):
                self.bind()
        self.assertEqual(pointer.read_bytes(), before)
        self.assertEqual(len(self.bind()["added_paths"]), 25)

    def test_item_successor_preserves_bound_principles_and_rechecks_frozen_chain(self):
        self.bind()
        before = self.load()
        prior_rules = delta.read_current_document_principles(before)
        fields, _ = self.fx.second_rows()
        chain = self.fx.separate_chain(fields[:1], [], label="after_principles")
        original_read = Path.read_bytes

        def guarded(path):
            self.assertNotIn(path.resolve(), self.originals)
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", guarded):
            result = self.fx.advance(chain, before["publication"])
            after = self.load()
            current_rules = delta.read_current_document_principles(after)
        self.assertIsNotNone(current_rules)
        self.assertEqual(after["publication"]["manifest"]["document_principles"],
                         before["publication"]["manifest"]["document_principles"])
        self.assertEqual({key: value for key, value in current_rules.items()
                          if key not in {"version_id", "pointer_sha256"}},
                         {key: value for key, value in prior_rules.items()
                          if key not in {"version_id", "pointer_sha256"}})
        self.assertEqual(result["transported_operations"], 1)
        old_items = before["inputs"]["effective_items"]
        new_items = after["inputs"]["effective_items"]
        self.assertEqual(new_items["items"][0], old_items["items"][0])
        self.assertEqual(new_items["local_successors"][0], old_items["local_successors"][0])
        self.assertEqual(new_items["items"][1]["item_record"],
                         {**old_items["items"][1]["item_record"], "conditions": fields[0]["after"]})
        for name in before["current_view"].paths:
            if name != "data/editorial/effective-items.json":
                self.assertEqual(after["current_view"].read_bytes(name), before["current_view"].read_bytes(name))
        self.assertEqual({path: path.read_bytes() for path in self.originals}, self.originals)
        pointer = (self.store / "current.json").read_bytes()
        storage, _ = after["evidence_view"]._entries[self.rules.refs[0]["path"]]
        (self.root / storage).write_bytes(b"Damaged frozen original P lock")
        with mock.patch.object(Path, "read_bytes", guarded):
            with self.assertRaises(delta.EditorialDeltaError):
                delta.read_current_document_principles(after)
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)

    def test_pointer_drift_and_damaged_frozen_evidence_reject_without_fallback(self):
        self.bind()
        loaded = self.load()
        read_chain = delta.read_legacy_locked_review_chain

        def drift(*args, **kwargs):
            result = read_chain(*args, **kwargs)
            pointer = self.store / "current.json"
            pointer.write_bytes(pointer.read_bytes() + b" ")
            return result

        with mock.patch.object(delta, "read_legacy_locked_review_chain", side_effect=drift):
            with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
                delta.read_current_document_principles(loaded)
        loaded = self.load()
        storage, _ = loaded["evidence_view"]._entries[self.rules.refs[0]["path"]]
        (self.root / storage).write_bytes(b"Damaged frozen evidence")
        with self.assertRaises(delta.EditorialDeltaError):
            delta.read_current_document_principles(loaded)


if __name__ == "__main__":
    unittest.main()
