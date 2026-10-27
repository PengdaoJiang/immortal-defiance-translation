"""Finite M3 current-use selection, independent of files or acceptance."""
from __future__ import annotations

import copy
import unittest

from scripts import editorial_delta as delta


class EditorialActiveBindingsTests(unittest.TestCase):
    def producer(self, batch="B1", item="NOM-1", path="data/current.jsonl", digest="A" * 64):
        return {
            "batch_id": batch, "accepted": True,
            "item_records": [{"item_id": item, "selected_rendering_id": "REND-1",
                              "actual_uses": {
                                  "current_use_asset": path,
                                  "source_key_sha256s": ["B" * 64],
                                  "scope_limit": "Only this speaker and sense",
                                  "conditional_carrier": None}}],
            "attachments": [{"formal_target_path": path, "sha256": digest, "bytes": 12,
                             "candidate_local_path": "build/historical-copy.jsonl"}],
        }

    def test_exact_selection_preserves_full_item_without_acceptance(self):
        producer = self.producer()
        before = copy.deepcopy(producer)
        result = delta.m3_active_consumer_bindings([producer])
        self.assertEqual(result["bindings"], [{"path": "data/current.jsonl", "sha256": "A" * 64, "bytes": 12}])
        self.assertEqual(result["item_bindings"][0]["item_record"], producer["item_records"][0])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertFalse(result["attachment_bytes_verified"])
        self.assertFalse(result["dependency_closure_proven"])
        result["item_bindings"][0]["item_record"]["actual_uses"]["source_key_sha256s"].clear()
        self.assertEqual(producer, before)

    def test_unused_attachments_and_inline_provenance_are_not_current_files(self):
        producer = self.producer()
        producer["attachments"].append({"formal_target_path": "data/old.jsonl", "sha256": "C" * 64, "bytes": 99})
        carrier = {"conditional_forms": [{"form": "short", "condition": "only after full name"}],
                   "source_records": [{"path": "build/old-P.json", "sha256": "D" * 64}],
                   "decision_ref": "build/old-P.json#old"}
        producer["item_records"][0]["actual_uses"]["conditional_carrier"] = carrier
        result = delta.m3_active_consumer_bindings([producer])
        self.assertEqual(len(result["bindings"]), 1)
        self.assertEqual(result["item_bindings"][0]["item_record"]["actual_uses"]["conditional_carrier"], carrier)

    def test_all_explicit_nested_asset_shapes(self):
        producer = self.producer()
        uses = producer["item_records"][0]["actual_uses"]
        path = "data/current.jsonl"
        for field in ("current_exact_map_override_asset", "current_exact_map_source_index",
                      "current_original_P_interface_asset"):
            uses[field] = {"path": path, "sha256": "a" * 64}
        uses["current_inherited_AA_exact_bindings"] = {"asset": path, "source_key_sha256s": ["C" * 64], "count": 1}
        uses["current_1931_numeral_return"] = {"original_producer_task_id": "task-P", "delta_asset": path,
            "source_asset": path, "source_key_sha256s": ["C" * 64], "new_P_not_old_A": True}
        uses["R038_routing_not_new_identity"] = {"source_key_sha256": "C" * 64, "carrier_asset": path,
            "direct_item_ids": [], "routing_item_ids": ["NOM-1"], "limit": "no identity merger"}
        uses["conditional_carrier"] = path
        result = delta.m3_active_consumer_bindings([producer])
        self.assertEqual(len(result["bindings"]), 1)
        self.assertEqual(len(result["item_bindings"][0]["bindings"]), 9)

    def test_unknown_field_or_nested_shape_fails_closed(self):
        for extra in ({"new_current_asset": "data/missing.json"},
                      {"current_exact_map_override_asset": {"path": "data/current.jsonl", "sha256": "A" * 64,
                                                            "another_asset": "data/missing.json"}}):
            with self.subTest(extra=extra):
                producer = self.producer()
                producer["item_records"][0]["actual_uses"].update(extra)
                with self.assertRaises(delta.EditorialDeltaError):
                    delta.m3_active_consumer_bindings([producer])

    def test_missing_and_duplicate_attachment_locks_rejected(self):
        for locks in ([], [self.producer()["attachments"][0]] * 2):
            producer = self.producer()
            producer["attachments"] = locks
            with self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([producer])

    def test_reference_hash_and_cross_producer_conflicts_rejected(self):
        producer = self.producer()
        producer["item_records"][0]["actual_uses"]["current_exact_map_source_index"] = {
            "path": "data/current.jsonl", "sha256": "F" * 64}
        with self.assertRaises(delta.EditorialDeltaError):
            delta.m3_active_consumer_bindings([producer])
        for change in ({"sha256": "F" * 64}, {"bytes": 13}):
            second = self.producer("B2", "NOM-2")
            second["attachments"][0].update(change)
            with self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([self.producer(), second])

    def test_unsafe_noncanonical_and_case_aliased_paths_rejected(self):
        for path in ("../outside", "C:/outside", "data/../outside", "data\\current.jsonl", "data/NUL", "data/x. "):
            with self.subTest(path=path), self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([self.producer(path=path)])
        with self.assertRaises(delta.EditorialDeltaError):
            delta.m3_active_consumer_bindings([self.producer(), self.producer("B2", "NOM-2", "data/Current.jsonl")])

    def test_malformed_producers_items_and_locks_rejected(self):
        for producers in ([], {}, [None], [{"batch_id": "B1", "item_records": [], "attachments": []}]):
            with self.subTest(producers=producers), self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings(producers)
        for changes in ({"sha256": "not-a-hash"}, {"bytes": True}, {"bytes": -1}):
            producer = self.producer()
            producer["attachments"][0].update(changes)
            with self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([producer])
        for changes in ({"current_use_asset": None}, {"conditional_carrier": []}):
            producer = self.producer()
            producer["item_records"][0]["actual_uses"].update(changes)
            with self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([producer])

    def test_duplicate_batch_or_item_rejected_and_order_reproducible(self):
        for second in (self.producer("B1", "NOM-2"), self.producer("B2", "NOM-1")):
            with self.assertRaises(delta.EditorialDeltaError):
                delta.m3_active_consumer_bindings([self.producer(), second])
        first, second = self.producer(), self.producer("B2", "NOM-2", "data/another.jsonl")
        self.assertEqual(delta.m3_active_consumer_bindings([first, second]),
                         delta.m3_active_consumer_bindings([second, first]))


if __name__ == "__main__":
    unittest.main()
