"""Mechanical item edits use exact historical P evidence, never new approval."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta


class LegacyItemFieldChangeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="legacy-item-changes-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.path = "data/old-P.producer.json"
        self.records = [self.item("NOM-1"), self.item("NOM-2"), self.item("NOM-3")]
        self.document = {"batch_id": "B1", "stage": "M3", "item_records": self.records}
        self.baseline = self.make_baseline(self.document)

    @staticmethod
    def item(item_id):
        return {"item_id": item_id, "selected_rendering_id": "REND-1",
                "n3_rendering_design": {"selected": "REND-1", "reason": "old reason"},
                "exact_current_projection": {"promotion": {"description": "old description"}},
                "actual_uses": {"source_key_sha256s": ["D" * 64], "conditions": "only this speaker"},
                "effective_inherited_literary_chain": {"original_author": "task-old-P"}}

    def make_baseline(self, document):
        raw = json.dumps(document, ensure_ascii=False).encode()
        digest = hashlib.sha256(raw).hexdigest().upper()
        storage = self.root / "evidence/P.json"
        storage.parent.mkdir(parents=True, exist_ok=True)
        storage.write_bytes(raw)
        view = delta.PinnedEditorialView(self.root, [{"path": self.path, "storage_path": "evidence/P.json", "sha256": digest}])
        # The original logical file deliberately does not exist. Only the view
        # knows its exact relocated storage, so a root/path read cannot work.
        return {"version_id": "E" * 64, "inherited_acceptance": True, "evidence_view": view,
                "package_responsibilities": [{"batch_id": "B1", "receipts": [
                    {"role": "producer", "receipt_id": "R-P", "task_id": "task-old-P",
                     "output_path": self.path, "output_sha256": digest},
                    {"role": "counter-reviewer", "receipt_id": "R-C", "task_id": "task-old-C"},
                    {"role": "adjudicator", "receipt_id": "R-A", "task_id": "task-old-A"}]}],
                "item_bindings": [{"batch_id": "B1", "item_id": item["item_id"], "item_record": copy.deepcopy(item),
                                   "bindings": [{"path": "data/current-use.jsonl", "sha256": "F" * 64, "bytes": 12}],
                                   "extra_metadata": {"preserve": True}} for item in document["item_records"]]}

    def change(self, index=0, field="n3_rendering_design", after=None):
        before = self.records[index]
        for key in field.split("/"):
            before = before[key]
        return {"item_id": self.records[index]["item_id"], "document": self.path,
                "document_sha256": self.baseline["package_responsibilities"][0]["receipts"][0]["output_sha256"],
                "pointer": f"/item_records/{index}/{field}", "before": copy.deepcopy(before),
                "after": after if after is not None else {**before, "cultural_transfer_successor": {"reason": "new reason", "limit": "unchanged use"}}}

    def adapt(self, rows, baseline=None):
        return delta.adapt_legacy_item_field_changes(baseline or self.baseline, rows)

    def test_complete_records_metadata_conditions_and_responsibilities_preserved(self):
        original_items = copy.deepcopy(self.baseline["item_bindings"])
        original_responsibilities = copy.deepcopy(self.baseline["package_responsibilities"])
        original_bytes = (self.root / "evidence/P.json").read_bytes()
        row = self.change()
        result = self.adapt([row])
        self.assertEqual(len(result["item_bindings"]), 3)
        self.assertEqual(result["item_bindings"][1:], original_items[1:])
        current = result["item_bindings"][0]
        self.assertEqual(current["item_record"]["n3_rendering_design"], row["after"])
        for key in original_items[0]["item_record"]:
            if key != "n3_rendering_design":
                self.assertEqual(current["item_record"][key], original_items[0]["item_record"][key])
        self.assertEqual(current["bindings"], original_items[0]["bindings"])
        self.assertEqual(current["extra_metadata"], original_items[0]["extra_metadata"])
        self.assertEqual(result["package_responsibilities"], original_responsibilities)
        self.assertEqual(result["item_changes"][0]["pointer"], "/n3_rendering_design")
        self.assertTrue(result["candidate_only"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual(self.baseline["item_bindings"], original_items)
        self.assertEqual((self.root / "evidence/P.json").read_bytes(), original_bytes)
        result["item_bindings"][1]["item_record"]["actual_uses"].clear()
        self.assertEqual(self.baseline["item_bindings"], original_items)

    def test_seventeen_json_changes_and_one_tsv_returned_without_execution(self):
        self.records = [self.item(f"NOM-{index}") for index in range(16)]
        self.baseline = self.make_baseline({"batch_id": "B1", "item_records": self.records})
        rows = [self.change(index) for index in range(16)]
        rows.append(self.change(8, "exact_current_projection/promotion/description", "new description"))
        table_row = {"item_id": "NOM-8", "table": "data/termbase/entities.tsv",
                     "row_key": {"entity_id": "ENT-1"}, "field": "description",
                     "before": "old description", "after": "new description"}
        rows.append(table_row)
        result = self.adapt(rows)
        self.assertEqual(len(result["item_changes"]), 17)
        self.assertEqual(len(result["item_bindings"]), 16)
        self.assertEqual(result["remaining_field_rows"], [table_row])
        self.assertEqual(result["item_bindings"][8]["item_record"]["exact_current_projection"]["promotion"]["description"], "new description")
        self.assertEqual(result["original_producer_bindings"][0]["path"], self.path)
        self.assertEqual(self.adapt(list(reversed(rows)))["item_changes"], result["item_changes"])

    def test_wrong_index_id_hash_unknown_path_and_noncanonical_index_rejected(self):
        for field, value in (("pointer", "/item_records/1/n3_rendering_design"),
                             ("pointer", "/item_records/00/n3_rendering_design"),
                             ("pointer", "/item_records/0"),
                             ("item_id", "NOM-missing"),
                             ("document_sha256", "0" * 64),
                             ("document", "data/unknown.producer.json"),
                             ("document", "../outside.producer.json")):
            row = self.change()
            row[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(delta.EditorialDeltaError):
                self.adapt([row])

    def test_wrong_before_and_changed_baseline_item_rejected(self):
        row = self.change()
        row["before"] = {"wrong": "value"}
        with self.assertRaises(delta.EditorialDeltaError):
            self.adapt([row])
        self.baseline["item_bindings"][0]["item_record"]["actual_uses"]["conditions"] = "lost condition"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "current item differs"):
            self.adapt([self.change()])

    def test_duplicate_and_parent_child_changes_rejected(self):
        row = self.change()
        child = self.change(field="n3_rendering_design/reason", after="new reason")
        for second in (row, {**row, "after": {"different": True}}, child):
            with self.subTest(second=second), self.assertRaisesRegex(delta.EditorialDeltaError, "overlapping"):
                self.adapt([row, second])

    def test_duplicate_item_or_responsibility_is_rejected(self):
        self.baseline["item_bindings"].append(copy.deepcopy(self.baseline["item_bindings"][0]))
        with self.assertRaises(delta.EditorialDeltaError):
            self.adapt([self.change()])
        self.baseline = self.make_baseline(self.document)
        self.baseline["package_responsibilities"].append(copy.deepcopy(self.baseline["package_responsibilities"][0]))
        with self.assertRaises(delta.EditorialDeltaError):
            self.adapt([self.change()])

    def test_view_evidence_hash_and_producer_membership_must_match(self):
        row = self.change()
        wrong = "0" * 64
        self.baseline["package_responsibilities"][0]["receipts"][0]["output_sha256"] = wrong
        row["document_sha256"] = wrong
        with self.assertRaisesRegex(delta.EditorialDeltaError, "evidence bytes differ"):
            self.adapt([row])
        self.baseline = self.make_baseline({"batch_id": "wrong-package", "item_records": self.records})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "records/package differ"):
            self.adapt([self.change()])

    def test_item_identity_cannot_be_changed(self):
        row = self.change(field="item_id", after="NOM-new")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "item identity"):
            self.adapt([row])

    def test_empty_rows_preserve_every_record_but_never_grant_acceptance(self):
        result = self.adapt([])
        self.assertEqual(result["item_bindings"], self.baseline["item_bindings"])
        self.assertEqual(result["item_changes"], [])
        self.assertFalse(result["formal_acceptance"])
        self.baseline["inherited_acceptance"] = False
        self.assertFalse(self.adapt([self.change()])["formal_acceptance"])

    def test_malformed_locator_and_missing_view_rejected(self):
        for row in ({"item_id": "NOM-1", "asset": "data/not-a-field.jsonl"},
                    {**self.change(), "op": "remove"}, {**self.change(), "document": None},
                    {**self.change(), "document": {}}, {**self.change(), "item_id": []}):
            with self.subTest(row=row), self.assertRaises(delta.EditorialDeltaError):
                self.adapt([row])
        baseline = dict(self.baseline)
        baseline.pop("evidence_view")
        with self.assertRaises(delta.EditorialDeltaError):
            self.adapt([], baseline)


if __name__ == "__main__":
    unittest.main()
