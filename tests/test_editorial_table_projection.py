"""Exact legacy table judgments project into current items, not old evidence."""
from __future__ import annotations

import copy
import csv
import io
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta


class ReviewedTableProjectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="reviewed-table-projection-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.items_path = "data/nomenclature/items.tsv"
        self.names_path = "data/nomenclature/name-analysis.tsv"
        self.handoff = "data/reviewed/explicit-handoff.jsonl"
        self.delta_path = "evidence/original-fields.jsonl"
        self.item_rows = [{"item_id": "NOM-000011", "notes": "old meaning", "kind": "person-name"},
                          {"item_id": "NOM-000012", "notes": "old title", "kind": "title"}]
        self.names = [{"name_analysis_id": "NAME-000001", "item_id": "NOM-000011", "literal_elements": "historical", "notes": "old history"},
                      {"name_analysis_id": "NAME-000002", "item_id": "NOM-000011", "literal_elements": "old structure", "notes": "complete conditions"}]
        self.carriers = [{"item_id": "NOM-000099", "unrelated": "original"},
                         {"item_id": "NOM-000011", "current_NAME_English_carriers": copy.deepcopy(self.names),
                          "frozen_P_payloads": {"notes": "historical P unchanged"}, "conditions": ["speaker", "uncertainty"]}]
        self.old_files = {self.items_path: self.tsv(self.item_rows), self.names_path: self.tsv(self.names),
                          self.handoff: self.jsonl(self.carriers)}
        self.current_files = dict(self.old_files)
        current_carriers = copy.deepcopy(self.carriers)
        current_carriers[0]["unrelated"] = "previously reviewed successor"
        self.current_files[self.handoff] = self.jsonl(current_carriers)
        self.bindings = [
            {"item_id": "NOM-000011", "item_record": {"item_id": "NOM-000011",
                "exact_current_projection": {"item": copy.deepcopy(self.item_rows[0]), "name_analysis": copy.deepcopy(self.names)},
                "actual_uses": {"exact_scope_handoff_asset": self.handoff},
                "previous_accepted_successor": {"conditions": ["do not drop this current change"]}},
             "bindings": [{"field": "exact_scope_handoff_asset", **self.ref(self.handoff, self.current_files[self.handoff])}]},
            {"item_id": "NOM-000012", "item_record": {"item_id": "NOM-000012",
                "exact_current_projection": {"item": copy.deepcopy(self.item_rows[1]), "name_analysis": []}}, "bindings": []},
            {"item_id": "NOM-000099", "item_record": {"item_id": "NOM-000099", "keep": {"all": True}}, "bindings": []},
        ]
        self.fields = [{"item_id": "NOM-000011", "table": self.items_path, "row_key": {"item_id": "NOM-000011"},
                        "field": "notes", "before": "old meaning", "after": "reviewed meaning", "basis": "full original explanation"},
                       {"item_id": "NOM-000012", "table": self.items_path, "row_key": {"item_id": "NOM-000012"},
                        "field": "notes", "before": "old title", "after": "reviewed title", "basis": "bounded original reason"},
                       {"item_id": "NOM-000011", "table": self.names_path, "row_key": {"name_analysis_id": "NAME-000002"},
                        "field": "literal_elements", "before": "old structure", "after": "reviewed structure", "basis": "original word boundary"}]
        self.refresh()

    @staticmethod
    def jsonl(rows):
        return b"".join(delta._encoded(row) + b"\n" for row in rows)

    @staticmethod
    def tsv(rows):
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue().encode()

    @staticmethod
    def ref(path, raw):
        return {"path": path, "sha256": delta._sha(raw), "bytes": len(raw)}

    def view(self, files, prefix):
        refs = []
        for i, (name, raw) in enumerate(files.items()):
            storage = f"{prefix}/{i}.blob"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            refs.append({"path": name, "storage_path": storage, "sha256": delta._sha(raw)})
        return delta.PinnedEditorialView(self.root, refs)

    def refresh(self):
        originals = [{key: value for key, value in field.items() if key != "item_id"} for field in self.fields]
        packet = self.jsonl(originals)
        origin = self.ref(self.delta_path, packet)
        self.baseline = {"current_view": self.view(self.current_files, "current"),
                         "evidence_view": self.view(self.old_files, "old"), "item_bindings": self.bindings}
        self.chain = {"producer_input_files": [self.ref(path, raw) for path, raw in self.old_files.items()],
                      "producer_outputs": [origin], "evidence_view": self.view({self.delta_path: packet}, "review"),
                      "field_scope": [{**{key: field[key] for key in ("item_id", "table", "row_key", "field")},
                          "origin": {"path": self.delta_path, "sha256": origin["sha256"], "line_1_based": i}}
                          for i, field in enumerate(self.fields, 1)]}

    def project(self, fields=None):
        return delta.project_reviewed_table_fields(self.baseline, self.fields if fields is None else fields, self.chain)

    def test_three_exact_fields_preserve_every_other_current_value_and_return_one_name_mirror(self):
        before = copy.deepcopy(self.bindings)
        result = self.project()
        expected = copy.deepcopy(before)
        expected[0]["item_record"]["exact_current_projection"]["item"]["notes"] = "reviewed meaning"
        expected[1]["item_record"]["exact_current_projection"]["item"]["notes"] = "reviewed title"
        expected[0]["item_record"]["exact_current_projection"]["name_analysis"][1]["literal_elements"] = "reviewed structure"
        self.assertEqual(result["item_bindings"], expected)
        self.assertEqual(self.bindings, before)
        self.assertEqual(len(result["item_changes"]), 3)
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual([change["origin"] for change in result["item_changes"]], [s["origin"] for s in self.chain["field_scope"]])
        self.assertEqual(len(result["carrier_rows"]), 1)
        row = result["carrier_rows"][0]
        self.assertEqual(row["record_1_based"], 2)
        self.assertEqual(row["operations"], [{"op": "replace", "pointer": "/current_NAME_English_carriers/1/literal_elements",
                                            "before": "old structure", "after": "reviewed structure"}])
        normalized = delta.normalize_reviewed_carrier_rows(self.chain, self.baseline, result["carrier_rows"])
        self.assertEqual(normalized["original_operations"], 1)
        self.assertEqual(normalized["use_rows"][0]["operations"], row["operations"])
        self.assertEqual(self.baseline["evidence_view"].read_bytes(self.handoff), self.old_files[self.handoff])
        self.assertEqual(self.baseline["current_view"].read_bytes(self.handoff), self.current_files[self.handoff])

    def test_operation_view_can_omit_basis_but_cannot_change_it(self):
        fields = [{key: value for key, value in row.items() if key != "basis"} for row in self.fields]
        self.assertEqual(len(self.project(fields)["item_changes"]), 3)
        fields[0]["basis"] = "different unreviewed reasoning"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "locked original"):
            self.project(fields)

    def test_current_before_and_original_before_are_independently_enforced(self):
        self.bindings[0]["item_record"]["exact_current_projection"]["item"]["notes"] = "different current"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "current item projection"):
            self.project()
        self.bindings[0]["item_record"]["exact_current_projection"]["item"]["notes"] = "old meaning"
        changed = copy.deepcopy(self.item_rows)
        changed[0]["notes"] = "different current table"
        self.current_files[self.items_path] = self.tsv(changed)
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "table before"):
            self.project()

    def test_duplicate_name_key_in_projection_or_handoff_is_rejected(self):
        names = self.bindings[0]["item_record"]["exact_current_projection"]["name_analysis"]
        names.append(copy.deepcopy(names[1]))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "NAME projection"):
            self.project()
        names.pop()
        carriers = copy.deepcopy(self.carriers)
        carriers[1]["current_NAME_English_carriers"].append(copy.deepcopy(self.names[1]))
        self.old_files[self.handoff] = self.current_files[self.handoff] = self.jsonl(carriers)
        self.bindings[0]["bindings"][0].update(self.ref(self.handoff, self.current_files[self.handoff]))
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "NAME handoff mirror"):
            self.project()

    def test_duplicate_table_key_and_duplicate_target_item_record_are_rejected(self):
        self.current_files[self.names_path] = self.tsv([*self.names, self.names[1]])
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "table before"):
            self.project()
        self.current_files[self.names_path] = self.old_files[self.names_path]
        self.current_files[self.handoff] = self.jsonl([*self.carriers, self.carriers[1]])
        self.bindings[0]["bindings"][0].update(self.ref(self.handoff, self.current_files[self.handoff]))
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "handoff item record"):
            self.project()

    def test_missing_producer_lock_wrong_original_hash_and_missing_origin_fail_closed(self):
        for path in (self.items_path, self.handoff):
            self.refresh()
            self.chain["producer_input_files"] = [ref for ref in self.chain["producer_input_files"] if ref["path"] != path]
            with self.subTest(path=path), self.assertRaisesRegex(delta.EditorialDeltaError, "input lock"):
                self.project()
        self.refresh()
        self.chain["producer_input_files"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(delta.EditorialDeltaError, "original bytes"):
            self.project()
        self.refresh()
        self.chain["producer_outputs"] = []
        with self.assertRaisesRegex(delta.EditorialDeltaError, "output origin"):
            self.project()

    def test_wrong_mirror_before_and_undeclared_handoff_do_not_fall_back_to_search(self):
        carrier = copy.deepcopy(self.carriers)
        carrier[1]["current_NAME_English_carriers"][1]["literal_elements"] = "other value"
        self.current_files[self.handoff] = self.jsonl(carrier)
        self.bindings[0]["bindings"][0].update(self.ref(self.handoff, self.current_files[self.handoff]))
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "mirror before"):
            self.project()
        self.bindings[0]["item_record"]["actual_uses"] = {}
        self.bindings[0]["bindings"] = []
        with self.assertRaisesRegex(delta.EditorialDeltaError, "explicit current handoff"):
            self.project()

    def test_binding_field_alone_is_an_explicit_handoff_and_scope_is_exhaustive(self):
        self.bindings[0]["item_record"]["actual_uses"] = {}
        self.assertEqual(len(self.project()["carrier_rows"]), 1)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "exact field scope"):
            self.project(self.fields[:-1])
        self.chain["field_scope"][1] = copy.deepcopy(self.chain["field_scope"][0])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate selectors"):
            self.project()

    def test_unsupported_table_field_and_identity_mutation_are_explicit_errors(self):
        for table, field in ((self.items_path, "kind"), (self.names_path, "item_id"), ("data/other.tsv", "notes")):
            fields = copy.deepcopy(self.fields)
            fields[0].update(table=table, field=field)
            self.fields = fields
            self.refresh()
            with self.subTest(table=table, field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "unsupported reviewed"):
                self.project()


if __name__ == "__main__":
    unittest.main()
