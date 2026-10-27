"""Bounded reading tests, not a new acceptance mechanism.

The existing fixture creates real temporary P/C/A chains. Extra current-view
metadata below is mechanically sealed only to exercise reading boundaries;
neither that seal nor these tests claims literary approval for the additions.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_current_cli as cli_fixture


class CurrentLiteraryInputsTests(unittest.TestCase):
    def setUp(self):
        self.fx = cli_fixture.EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.support = "data/nomenclature/isolated/shared-conditions.md"
        self.support_text = "Complete shared conditions.\nOnly character speech.\nNever narrator assertion.\n"

        def change(manifest, files):
            raw = self.support_text.encode()
            files[self.support] = raw
            name = "data/editorial/effective-items.json"
            doc = json.loads(files[name])
            for ordinal, item in enumerate(doc["items"]):
                record = item["item_record"]
                record["actual_uses"]["source_key_sha256s"] = [("A" if ordinal == 0 else "B") * 64]
                record["actual_uses"]["complete_package_condition_asset"] = self.support
                record["exact_current_projection"]["promotion"] = {
                    "owner_id": "ENT-SHARED", "alias": ordinal == 1,
                    "condition": "Only the exact selected form; shared owner does not merge names.",
                }
                item["bindings"].append({"field": "complete_package_condition_asset", "path": self.support,
                                         "sha256": delta._sha(raw), "bytes": len(raw)})
            files[name] = delta._encoded(doc)
        self.fx.fx.seal_invalid_test_version(change)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def read(self, ids=("NOM-000001",)):
        # Preserve the original full-export contract; compact mode is tested separately.
        return pipeline.read_current_literary_inputs(self.loaded, list(ids), include_document_text=True)

    def test_complete_conditions_and_bound_responsibility_text_are_retained(self):
        packet = self.read()
        item = packet["items"][0]
        self.assertEqual(item["item"]["item_record"]["conditions"], self.fx.fx.after_conditions)
        use = item["actual_uses"][0]["record"]
        self.assertEqual(use["current_projection"]["exceptions"], ["narrator is not asserting this"])
        self.assertEqual(use["current_cultural_transfer_successor"]["conditions"], self.fx.fx.after_conditions)
        documents = {row["path"]: row for row in packet["current_documents"]}
        self.assertEqual(documents[self.support]["text"], self.support_text)
        evidence = {row["path"]: row for row in packet["evidence_documents"]}
        for ref in packet["local_successors"][0]["reports"]:
            self.assertEqual(evidence[ref["path"]]["text"], self.loaded["evidence_view"].read_text(ref["path"]))
        self.assertIn("Baseline guidance cannot override", packet["baseline_background"]["consumption_rule"])
        self.assertFalse(packet["formal_acceptance"])
        self.assertFalse(packet["full_literary_qa"])
        self.assertFalse(packet["use_coverage_proven"])

    def test_same_owner_alias_does_not_expand_or_cross_select(self):
        packet = self.read(["NOM-000002"])
        self.assertEqual(packet["item_ids"], ["NOM-000002"])
        self.assertEqual(len(packet["items"]), 1)
        item = packet["items"][0]
        self.assertTrue(item["item"]["item_record"]["exact_current_projection"]["promotion"]["alias"])
        self.assertEqual(item["selected_candidate"]["english_form"], "Second Synthetic Name")
        self.assertEqual(item["actual_uses"][0]["record"]["association"]["source_key_sha256"], "B" * 64)
        self.assertEqual(packet["local_successors"], [])

    def test_missing_frozen_report_fails_even_when_original_file_exists(self):
        report = self.loaded["inputs"]["effective_items"]["local_successors"][0]["reports"][1]
        self.assertTrue((self.root / report["path"]).is_file())
        manifest = self.loaded["publication"]["manifest"]
        refs = delta._merge_exact_bindings(manifest["baseline_evidence"], manifest["review_evidence"])
        self.loaded["evidence_view"] = delta.PinnedEditorialView(
            self.root, [row for row in refs if row["path"] != report["path"]])
        with self.assertRaisesRegex(pipeline.PipelineError, "missing frozen literary input"):
            self.read()

    def test_missing_current_binding_fails_without_fallback(self):
        _, _, refs = self.fx.fx.pointer_view()
        refs.pop(self.support)
        self.fx.fx.base.write(self.support, self.support_text.encode())
        self.loaded["current_view"] = delta.PinnedEditorialView(self.root, list(refs.values()))
        self.loaded["version_id"] = self.loaded["current_view"].version_id
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared current consumer"):
            self.read()

    def test_frozen_views_never_read_original_logical_locations(self):
        target = self.root / "build/frozen-literary-read"
        delta.freeze_editorial_version(self.root, self.store, target)
        self.loaded = delta.load_editorial_version_inputs(self.root, target)
        allowed = {(self.root / storage).resolve()
                   for view in (self.loaded["current_view"], self.loaded["evidence_view"])
                   for storage, _ in view._entries.values()}
        allowed.add((target / "current.json").resolve())
        allowed.add((self.root / self.loaded["publication"]["manifest_ref"]["manifest_path"]).resolve())
        original = Path.read_bytes

        def guarded(path):
            self.assertIn(path.resolve(), allowed, f"unbound filesystem read: {path}")
            return original(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            packet = self.read()
        self.assertEqual(packet["items"][0]["selected_candidate"]["item_id"], "NOM-000001")

    def test_return_mutation_cannot_change_loaded_inputs_or_later_reads(self):
        before = copy.deepcopy(self.loaded["inputs"])
        packet = self.read()
        packet["items"][0]["item"]["item_record"]["conditions"].clear()
        packet["items"][0]["actual_uses"][0]["record"]["current_projection"]["exceptions"].clear()
        packet["local_successors"][0]["scope"].clear()
        packet["current_documents"][0]["text"] = "changed"
        self.assertEqual(self.loaded["inputs"], before)
        self.assertEqual(self.read()["items"][0]["item"]["item_record"]["conditions"], self.fx.fx.after_conditions)

    def test_explicit_unique_existing_ids_are_required(self):
        for ids in ([], ["NOM-000001", "NOM-000001"], ["NOM-UNKNOWN"], "NOM-000001"):
            with self.subTest(ids=ids), self.assertRaises(pipeline.PipelineError):
                pipeline.read_current_literary_inputs(self.loaded, ids)


if __name__ == "__main__":
    unittest.main()
