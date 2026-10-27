"""Explicit TP reading over isolated versions, never synthetic acceptance flags.

The shared fixture creates real temporary P/C/A chains. Sealed test-only TP
payloads exercise current reading; sealing does not confer literary approval.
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


class CurrentPreparationInputsTests(unittest.TestCase):
    MATERIAL = "build/translation-preparation/tp4-v2/materials-v2.json"
    MARKDOWN = "docs/research/translation-preparation/tp4-materials-v2.md"
    SCREENING = "data/nomenclature/input-dispositions.json"
    NAMING = "data/nomenclature/manifest.json"
    SNAPSHOT = "data/editorial/m2-chinese-nomenclature-snapshot.json"
    STYLE = "data/editorial/style-freeze.json"

    def setUp(self):
        self.fx = cli_fixture.EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        _, view, _ = self.fx.fx.pointer_view()
        self.documents = {name: view.read_json(name) for name in
                          (self.MATERIAL, self.SCREENING, self.NAMING, self.SNAPSHOT, self.STYLE)}
        self.entries = [
            {"id": "TP-042", "title": "Synthetic rain voice", "first_anchor": "SU-000268-P0046",
             "explicit_su_anchors": ["SU-000268-P0046", "SU-000899-P0052"],
             "body": "Speaker's poetic image.\n\nLater echo is not current narrator assertion.",
             "source_ids": ["B029-C02"], "extra": {"conditions": ["Preserve uncertainty."]}},
            {"id": "TP-155", "title": "Synthetic seal continuity",
             "explicit_su_anchors": ["SU-000799-P0045", "SU-000866-P0048"],
             "body": "Local same-object continuity only; never merge every seal and stone.",
             "source_ids": ["B025-C08", "B028-C01"]},
            {"id": "TP-423", "title": "Synthetic spoken and remembered phrase",
             "body": "External voice SU-000268-P0040.\n\nMemory at SU-002063-P0030—P0035. "
                     "Keep conditionality, voice and the entire final exception.",
             "source_ids": ["B065-C02"], "consolidation_change": "Keep original body-only anchors."},
        ]
        self.documents[self.MATERIAL] = {
            "entries": copy.deepcopy(self.entries), "introduction": "Read the complete entry, including blank lines.",
            "literary_limits": "Candidate pool; not automatic adoption or narrator knowledge.",
            "formal_acceptance": False,
            "consumer_md": {"path": self.MARKDOWN, "sha256": delta._sha(view.read_bytes(self.MARKDOWN))},
        }
        self.unread_path = "data/research/isolated/not-frozen-report.md"
        self.fx.fx.base.write(self.unread_path, b"An active file is not permission to read it.\n")
        self.documents[self.SCREENING] = {
            "source_critical_sha256": self.documents[self.SNAPSHOT]["source_critical_sha256"],
            "input_locks": [], "tp_source_migration": {"rationale": "Retain the exact old/current source boundary."},
            "dispositions": [
                {"group_id": "M2-SHARED", "input_ids": ["TP-042", "TP-155"], "mode": "bounded",
                 "rationale": "Full shared rationale.", "limits": ["Not doctrinal equivalence."],
                 "later_translation_guidance": {"voice": "character", "exception": "Not narrator assertion."},
                 "evidence": [{"path": self.unread_path, "sha256": "A" * 64}]},
                {"group_id": "M2-423", "input_ids": ["TP-423"], "mode": "reuse",
                 "in_book_interpretation": "Distinguish outer voice, inner voice, remembered voice.",
                 "limits": "Do not infer speaker pronunciation or universal philosophy.",
                 "inherited_chain": {"members": [{"source_ids": ["SRC-ISOLATED"],
                                                  "external_claims": [{"limit": "Only the attested form."}]}]},
                 "evidence": []},
            ],
        }
        self.seal()

    def seal(self, edit=None, *, after_locks=None):
        documents = copy.deepcopy(self.documents)
        if edit:
            edit(documents)
        _, view, _ = self.fx.fx.pointer_view()
        documents[self.SCREENING]["input_locks"] = [
            {"path": self.MATERIAL, "sha256": delta._sha(delta._encoded(documents[self.MATERIAL]))},
            {"path": self.MARKDOWN, "sha256": delta._sha(view.read_bytes(self.MARKDOWN))},
        ]
        screening_hash = delta._sha(delta._encoded(documents[self.SCREENING]))
        documents[self.NAMING]["screening_evidence"] = {"path": self.SCREENING, "sha256": screening_hash}
        documents[self.SNAPSHOT]["screening_sha256"] = screening_hash
        if after_locks:
            after_locks(documents)

        def change(manifest, files):
            files.update({name: delta._encoded(document) for name, document in documents.items()})
        self.fx.fx.seal_invalid_test_version(change)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def read(self, ids=("TP-042", "TP-155", "TP-423")):
        return pipeline.read_current_preparation_inputs(self.loaded, list(ids))

    def test_three_real_anchor_shapes_and_complete_conditions_are_preserved(self):
        packet = self.read()
        self.assertEqual(packet["entries"], self.entries)
        self.assertNotIn("first_anchor", packet["entries"][2])
        self.assertNotIn("explicit_su_anchors", packet["entries"][2])
        self.assertEqual(packet["dispositions"], self.documents[self.SCREENING]["dispositions"])
        self.assertEqual(len(packet["dispositions"]), 2)
        self.assertEqual([row["pointer"] for row in packet["entry_origins"]],
                         ["/entries/0", "/entries/1", "/entries/2"])
        self.assertEqual(packet["introduction"], self.documents[self.MATERIAL]["introduction"])
        self.assertEqual(packet["literary_limits"], self.documents[self.MATERIAL]["literary_limits"])
        outcome = packet["tp5_boundary"]
        self.assertEqual(outcome["text"], self.loaded["current_view"].read_text(outcome["path"]))
        self.assertEqual(outcome["sha256"], delta._sha(outcome["text"].encode()))
        self.assertEqual(packet["version_id"], self.loaded["version_id"])
        self.assertFalse(packet["formal_acceptance"])
        self.assertFalse(packet["use_coverage_proven"])
        self.assertTrue(all("text" not in ref for ref in packet["source_documents"]))

    def test_order_is_explicit_and_shared_disposition_does_not_expand_entries(self):
        packet = self.read(["TP-155", "TP-042"])
        self.assertEqual([row["id"] for row in packet["entries"]], ["TP-155", "TP-042"])
        self.assertEqual(len(packet["dispositions"]), 1)
        self.assertEqual(self.read(["TP-155"])["dispositions"][0]["input_ids"], ["TP-042", "TP-155"])

    def test_explicit_unique_existing_ids_are_required(self):
        for ids in ([], "TP-042", ["TP-042", "TP-042"], ["TP-999"], ["rain"], [None]):
            with self.subTest(ids=ids), self.assertRaises(pipeline.PipelineError):
                pipeline.read_current_preparation_inputs(self.loaded, ids)

    def test_missing_or_multiple_disposition_and_repeated_input_are_rejected(self):
        edits = [lambda d: d[self.SCREENING]["dispositions"].pop(),
                 lambda d: d[self.SCREENING]["dispositions"].append(
                     copy.deepcopy(d[self.SCREENING]["dispositions"][1])),
                 lambda d: d[self.SCREENING]["dispositions"][1]["input_ids"].append("TP-423")]
        for edit in edits:
            with self.subTest(edit=edit):
                self.seal(edit)
                with self.assertRaisesRegex(pipeline.PipelineError, "disposition"):
                    self.read()

    def test_malformed_or_duplicate_entries_are_rejected_without_anchor_inference(self):
        edits = [lambda d: d[self.MATERIAL]["entries"].append(copy.deepcopy(self.entries[0])),
                 lambda d: d[self.MATERIAL]["entries"][2].pop("body"),
                 lambda d: d[self.MATERIAL].update(entries={}),
                 lambda d: d[self.SCREENING]["dispositions"][0].update(input_ids="TP-042")]
        for edit in edits:
            with self.subTest(edit=edit):
                self.seal(edit)
                with self.assertRaises(pipeline.PipelineError):
                    self.read()

    def test_companion_hash_and_critical_source_binding_are_checked(self):
        edits = [lambda d: d[self.MATERIAL]["consumer_md"].update(sha256="0" * 64),
                 lambda d: d[self.MATERIAL]["consumer_md"].update(path="docs/wrong.md"),
                 lambda d: d[self.SCREENING].update(source_critical_sha256="0" * 64),
                 lambda d: d[self.STYLE].update(notes="No exact TP5 boundary.")]
        for edit in edits:
            with self.subTest(edit=edit):
                self.seal(edit)
                with self.assertRaises(pipeline.PipelineError):
                    self.read()

    def test_missing_current_binding_never_falls_back_to_existing_original(self):
        pointer, _, refs = self.fx.fx.pointer_view()
        self.assertTrue((self.root / self.MARKDOWN).is_file())
        refs.pop(self.MARKDOWN)
        self.loaded["current_view"] = delta.PinnedEditorialView(self.root, list(refs.values()))
        self.loaded["version_id"] = self.loaded["current_view"].version_id
        with self.assertRaisesRegex(pipeline.PipelineError, "missing frozen literary input"):
            self.read()

    def test_referenced_unfrozen_evidence_is_visible_but_never_read(self):
        original = Path.read_bytes

        def guard(path):
            self.assertNotEqual(path.resolve(), (self.root / self.unread_path).resolve())
            return original(path)
        with mock.patch.object(Path, "read_bytes", guard):
            packet = self.read()
        self.assertEqual(packet["unread_evidence_references"], [{
            "group_id": "M2-SHARED", "reference": {"path": self.unread_path, "sha256": "A" * 64},
            "loaded_as_evidence": False, "frozen_path_present": False}])

    def test_return_mutation_and_loaded_input_mutation_do_not_change_later_reads(self):
        expected = self.read()
        packet = self.read()
        packet["entries"][0]["extra"]["conditions"].clear()
        packet["dispositions"][0]["limits"].clear()
        self.loaded["inputs"]["m2_screening"] = {"dispositions": []}
        self.assertEqual(self.read(), expected)

    def test_pointer_drift_at_start_and_during_final_verification_is_rejected(self):
        pointer_path = self.store / "current.json"
        original_pointer = pointer_path.read_bytes()
        pointer_path.write_bytes(original_pointer + b" ")
        with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
            self.read()
        pointer_path.write_bytes(original_pointer)
        evidence = self.loaded["evidence_view"]
        verify = evidence.verify

        def drift_after_verify():
            verify()
            pointer_path.write_bytes(original_pointer + b" ")
        with mock.patch.object(evidence, "verify", side_effect=drift_after_verify):
            with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
                self.read()

    def test_frozen_physical_bytes_drift_is_rejected_even_after_cached_read(self):
        view = self.loaded["current_view"]
        view.read_bytes(self.MATERIAL)
        storage, _ = view._entries[self.MATERIAL]
        path = self.root / storage
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.read()

    def test_frozen_view_reads_no_original_logical_paths(self):
        target = self.root / "build/frozen-preparation"
        delta.freeze_editorial_version(self.root, self.store, target)
        self.loaded = delta.load_editorial_version_inputs(self.root, target)
        allowed = {(self.root / storage).resolve()
                   for view in (self.loaded["current_view"], self.loaded["evidence_view"])
                   for storage, _ in view._entries.values()}
        allowed.add((target / "current.json").resolve())
        original = Path.read_bytes

        def guard(path):
            self.assertIn(path.resolve(), allowed, f"unexpected original read: {path}")
            return original(path)
        with mock.patch.object(Path, "read_bytes", guard):
            self.assertEqual(self.read()["entries"], self.entries)


if __name__ == "__main__":
    unittest.main()
