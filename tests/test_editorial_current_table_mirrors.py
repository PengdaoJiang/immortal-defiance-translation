"""Small pinned current fixtures; no receipt or publication simulation."""
from __future__ import annotations

import copy
import csv
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class CurrentTableMirrorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="current-table-mirrors-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.item_id, self.name_id = "NOM-000011", "NAME-000002"
        self.item_path = "data/nomenclature/items.tsv"
        self.name_path = "data/nomenclature/name-analysis.tsv"
        self.form_path = "data/nomenclature/forms.tsv"
        self.asset = "data/current/explicit-handoff.jsonl"
        self.item_row = {"item_id": self.item_id, "notes": "old meaning", "canonical_owner_id": "ENT-0011"}
        self.names = [
            {"name_analysis_id": "NAME-000001", "item_id": self.item_id, "literal_elements": "historical name"},
            {"name_analysis_id": self.name_id, "item_id": self.item_id,
             "literal_elements": "old structure", "notes": "complete existing condition"},
        ]
        self.carrier = {"item_id": self.item_id, "current_NAME_English_carriers": copy.deepcopy(self.names),
                        "frozen_P_payload": {"literal_elements": "old structure"}, "conditions": ["speaker", "exception"]}
        self.files = {
            self.item_path: self.tsv("items", [self.item_row]),
            self.name_path: self.tsv("name-analysis", self.names),
            self.form_path: self.tsv("forms", [{"form_id": "FORM-001", "item_id": self.item_id, "notes": "old form"}]),
            self.asset: self.carrier_bytes(),
        }
        self.items = {self.item_id: {"item_id": self.item_id, "item_record": {
            "item_id": self.item_id, "exact_current_projection": {
                "item": copy.deepcopy(self.item_row), "name_analysis": copy.deepcopy(self.names)},
            "actual_uses": {"exact_scope_handoff_asset": self.asset},
            "previous_reviewed_condition": ["retain this existing change"]},
            "bindings": []}}
        self.fields = [
            self.change(self.item_path, {"item_id": self.item_id}, "notes", "old meaning", "new meaning"),
            self.change(self.name_path, {"name_analysis_id": self.name_id}, "literal_elements", "old structure", "new structure"),
            self.change(self.name_path, {"name_analysis_id": self.name_id}, "notes", "complete existing condition", "new bounded condition"),
        ]
        self.refresh()

    @staticmethod
    def tsv(table, rows):
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=pipeline.NOMENCLATURE_TABLE_SCHEMAS[table],
                                delimiter="\t", lineterminator="\r\n")
        writer.writeheader(); writer.writerows(rows)
        return stream.getvalue().encode()

    def carrier_bytes(self):
        return (delta._encoded({"item_id": "NOM-000099", "unrelated": "unchanged"}) +
                b"\r\n\r\n" + delta._encoded(self.carrier) + b"\r\n")

    def add_termbase(self):
        def complete(table, **values):
            return {field: values.get(field, "") for field in pipeline.TERMBASE_TABLE_SCHEMAS[table]}

        owner = complete("entities", entity_id="ENT-0011", zh_canonical="计都", en_preferred="Ketu",
                         description="Complete owner description.", status="approved")
        alias = complete("aliases", alias_id="ALIAS-0011", entity_id="ENT-0011", zh_alias="计都王子",
                         en_alias="Prince Ketu", relation_type="title", valid_from_unit="SU-1", status="approved")
        term = complete("terms", term_id="TERM-0013", zh="合成境界", en_preferred="Synthetic Realm",
                        definition_or_scope="Complete term scope.", status="approved")
        values = {"entities": owner, "aliases": alias, "terms": term}
        for table, row in values.items():
            self.files[f"data/termbase/{table}.tsv"] = self.termbase_tsv(table, [row])
        projection = self.items[self.item_id]["item_record"]["exact_current_projection"]
        projection["promotion"] = {"owner_id": "ENT-0011", "owner_table": "entities",
                                    "owner_rows": [copy.deepcopy(owner)], "matching_alias_rows": [copy.deepcopy(alias)]}
        projection["selection"] = {"standard_owner_id": "ENT-0011", "english_main": "Prince Ketu"}
        for identity, table, row in (("NOM-000012", "entities", owner), ("NOM-000013", "terms", term)):
            owner_id = row["entity_id" if table == "entities" else "term_id"]
            self.items[identity] = {"item_id": identity, "bindings": [], "item_record": {
                "item_id": identity, "conditions": ["untouched condition"], "exact_current_projection": {
                    "item": {"item_id": identity, "canonical_owner_id": owner_id},
                    "selection": {"standard_owner_id": owner_id, "english_main": row["en_preferred"]},
                    "promotion": {"owner_id": owner_id, "owner_table": table,
                                  "owner_rows": [copy.deepcopy(row)], "matching_alias_rows": []}}}}
        self.refresh()
        return values

    @staticmethod
    def termbase_tsv(table, rows):
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=pipeline.TERMBASE_TABLE_SCHEMAS[table],
                                delimiter="\t", lineterminator="\r\n")
        writer.writeheader(); writer.writerows(rows)
        return stream.getvalue().encode()

    def change(self, path, row_key, field, before, after):
        return {"item_id": self.item_id, "table": path, "row_key": row_key, "field": field,
                "before": before, "after": after, "table_sha256": delta._sha(self.files[path])}

    def refresh(self):
        references = []
        for index, (name, raw) in enumerate(self.files.items()):
            storage = f"frozen/{index}.blob"
            path = self.root / storage
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            references.append({"path": name, "storage_path": storage, "sha256": delta._sha(raw)})
        self.view = delta.PinnedEditorialView(self.root, references)
        self.items[self.item_id]["bindings"] = [{"field": "exact_scope_handoff_asset", "path": self.asset,
            "sha256": delta._sha(self.files[self.asset]), "bytes": len(self.files[self.asset])}]
        for row in self.fields:
            row["table_sha256"] = delta._sha(self.files[row["table"]])

    def project(self, fields=None):
        return delta.project_current_revision_table_mirrors(self.view, self.items, self.fields if fields is None else fields)

    def test_exact_current_mirrors_keep_history_other_fields_and_physical_lines(self):
        before = copy.deepcopy(self.items)
        files = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        operations, carriers = self.project()
        self.assertEqual(len(operations), 3)
        self.assertEqual(len(carriers), 2)
        self.assertEqual([row["pointer"] for row in operations], [
            "/exact_current_projection/item/notes", "/exact_current_projection/name_analysis/1/literal_elements",
            "/exact_current_projection/name_analysis/1/notes"])
        changed = delta._apply(before[self.item_id]["item_record"], [delta._operation(row) for row in operations])
        self.assertEqual(changed["previous_reviewed_condition"], before[self.item_id]["item_record"]["previous_reviewed_condition"])
        self.assertEqual(changed["exact_current_projection"]["name_analysis"][0], self.names[0])
        for row in carriers:
            self.assertEqual(row["line_1_based"], 3)
            self.assertEqual(row["asset_sha256"], delta._sha(self.files[self.asset]))
            self.assertEqual(row["raw_line_sha256"], delta._sha(self.files[self.asset].splitlines()[2]))
        projected_carrier = delta._apply(self.carrier, [delta._operation(row) for row in carriers])
        self.assertEqual(projected_carrier["frozen_P_payload"], self.carrier["frozen_P_payload"])
        self.assertEqual(projected_carrier["conditions"], self.carrier["conditions"])
        self.assertEqual(self.items, before)
        self.assertEqual(files, {path: path.read_bytes() for path in files})

    def test_other_known_table_does_not_read_handoff_or_guess_projection(self):
        row = self.change(self.form_path, {"form_id": "FORM-001"}, "notes", "old form", "new form")
        self.items[self.item_id]["item_record"]["actual_uses"]["exact_scope_handoff_asset"] = "unavailable.jsonl"
        original = self.view.read_bytes
        with mock.patch.object(self.view, "read_bytes", side_effect=lambda path: original(path)
                               if path == self.form_path else self.fail("unrelated table read a handoff")):
            self.assertEqual(self.project([row]), ([], []))

    def test_only_existing_name_field_mirrors_are_changed(self):
        self.carrier["current_NAME_English_carriers"][1].pop("notes")
        self.files[self.asset] = self.carrier_bytes()
        self.refresh()
        operations, carriers = self.project()
        self.assertEqual(len(operations), 3)
        self.assertEqual(len(carriers), 1)
        self.items[self.item_id]["item_record"]["actual_uses"] = {}
        self.items[self.item_id]["bindings"] = []
        self.assertEqual(self.project()[1], [])
        self.items[self.item_id]["item_record"]["exact_current_projection"] = {}
        self.assertEqual(self.project(), ([], []))

    def test_exact_binding_field_alone_and_lowercase_hashes_are_supported(self):
        self.items[self.item_id]["item_record"]["actual_uses"] = {}
        self.items[self.item_id]["bindings"][0]["sha256"] = self.items[self.item_id]["bindings"][0]["sha256"].lower()
        for row in self.fields:
            row["table_sha256"] = row["table_sha256"].lower()
        self.assertEqual(tuple(map(len, self.project())), (3, 2))

    def test_duplicate_or_wrong_owner_rows_and_mirrors_fail(self):
        original_items, original_files = copy.deepcopy(self.items), dict(self.files)
        defects = ("table-duplicate", "projection-duplicate", "carrier-duplicate", "table-owner", "projection-owner", "carrier-owner")
        for defect in defects:
            self.items, self.files = copy.deepcopy(original_items), dict(original_files)
            if defect == "table-duplicate":
                self.files[self.name_path] = self.tsv("name-analysis", [*self.names, self.names[1]])
            elif defect == "table-owner":
                names = copy.deepcopy(self.names); names[1]["item_id"] = "NOM-OTHER"
                self.files[self.name_path] = self.tsv("name-analysis", names)
            elif defect.startswith("projection"):
                names = self.items[self.item_id]["item_record"]["exact_current_projection"]["name_analysis"]
                names.append(copy.deepcopy(names[1])) if defect.endswith("duplicate") else names[1].update(item_id="NOM-OTHER")
            else:
                carrier = copy.deepcopy(self.carrier)
                names = carrier["current_NAME_English_carriers"]
                names.append(copy.deepcopy(names[1])) if defect.endswith("duplicate") else names[1].update(item_id="NOM-OTHER")
                self.files[self.asset] = delta._encoded(carrier) + b"\n"
            self.refresh()
            with self.subTest(defect=defect), self.assertRaises(delta.EditorialDeltaError):
                self.project([self.fields[1]])

    def test_wrong_before_hash_and_conflicting_edits_fail(self):
        for row in ({**self.fields[1], "before": "wrong"}, {**self.fields[1], "table_sha256": "F" * 64}):
            with self.assertRaises(delta.EditorialDeltaError):
                self.project([row])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting|duplicate"):
            self.project([self.fields[1], {**self.fields[1], "after": "other decision"}])
        self.items[self.item_id]["item_record"]["exact_current_projection"]["name_analysis"][1]["literal_elements"] = "drift"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "mirror before"):
            self.project([self.fields[1]])
        self.items[self.item_id]["item_record"]["exact_current_projection"]["name_analysis"][1]["literal_elements"] = "old structure"
        self.items[self.item_id]["bindings"][0]["sha256"] = "F" * 64
        with self.assertRaisesRegex(delta.EditorialDeltaError, "item binding"):
            self.project([self.fields[1]])

    def test_identity_owner_and_ambiguous_keys_cannot_change(self):
        cases = [{**self.fields[0], "field": "item_id"}, {**self.fields[0], "field": "canonical_owner_id"},
                 {**self.fields[1], "field": "name_analysis_id"},
                 {**self.fields[1], "row_key": {"name_analysis_id": self.name_id, "item_id": self.item_id}}]
        for row in cases:
            with self.subTest(row=row), self.assertRaises(delta.EditorialDeltaError):
                self.project([row])
        self.assertEqual(self.project([]), ([], []))

    def test_carrier_before_duplicate_item_and_missing_frozen_binding_fail_without_fallback(self):
        original_files = dict(self.files)
        self.carrier["current_NAME_English_carriers"][1]["literal_elements"] = "carrier drift"
        self.files[self.asset] = self.carrier_bytes()
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "handoff mirror before"):
            self.project([self.fields[1]])
        self.carrier["current_NAME_English_carriers"][1]["literal_elements"] = "old structure"
        self.files[self.asset] = original_files[self.asset] + delta._encoded(self.carrier) + b"\n"
        self.refresh()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "handoff item record"):
            self.project([self.fields[1]])
        self.files = original_files
        self.refresh()
        self.view = delta.PinnedEditorialView(self.root, [
            {"path": path, "storage_path": storage, "sha256": digest}
            for path, (storage, digest) in self.view._entries.items() if path != self.asset])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.project([self.fields[1]])

    def test_shared_entity_field_updates_every_explicit_owner_projection_only(self):
        values = self.add_termbase()
        original = copy.deepcopy(self.items)
        field = self.change("data/termbase/entities.tsv", {"entity_id": "ENT-0011"},
                            "description", values["entities"]["description"], "Reviewed owner description.")
        read = self.view.read_bytes
        with mock.patch.object(self.view, "read_bytes", side_effect=lambda path: read(path)
                               if path == field["table"] else self.fail("owner edit read an unrelated handoff")):
            operations, carriers = self.project([field])
        self.assertEqual({op["record_key"] for op in operations}, {self.item_id, "NOM-000012"})
        self.assertEqual(carriers, [])
        for op in operations:
            self.assertEqual(op["pointer"], "/exact_current_projection/promotion/owner_rows/0/description")
        self.assertEqual(self.items, original)

    def test_term_and_alias_fields_keep_shared_owner_main_and_unrelated_content(self):
        values = self.add_termbase()
        original = copy.deepcopy(self.items)
        alias = self.change("data/termbase/aliases.tsv", {"alias_id": "ALIAS-0011"},
                            "en_alias", "Prince Ketu", "Ketu the Prince")
        term = self.change("data/termbase/terms.tsv", {"term_id": "TERM-0013"},
                           "definition_or_scope", values["terms"]["definition_or_scope"], "Reviewed bounded scope.")
        term["item_id"] = "NOM-000013"
        operations, carriers = self.project([alias, term])
        self.assertEqual(len(operations), 2)
        self.assertEqual(carriers, [])
        self.assertEqual(operations[0]["pointer"], "/exact_current_projection/promotion/matching_alias_rows/0/en_alias")
        changed = delta._apply(self.items[self.item_id]["item_record"], [delta._operation(operations[0])])
        self.assertEqual(changed["exact_current_projection"]["promotion"]["owner_rows"], [values["entities"]])
        self.assertEqual(changed["exact_current_projection"]["selection"]["english_main"], "Prince Ketu")
        self.assertEqual(self.items, original)

    def test_termbase_identity_and_relation_changes_are_rejected(self):
        self.add_termbase()
        tables = {"entities": ("entity_id", "ENT-0011", self.item_id,
                               ["entity_id", "zh_canonical", "category", "first_source_unit"]),
                  "aliases": ("alias_id", "ALIAS-0011", self.item_id,
                              ["alias_id", "entity_id", "relation_type", "zh_alias", "valid_from_unit", "valid_to_unit"]),
                  "terms": ("term_id", "TERM-0013", "NOM-000013", ["term_id", "zh", "category"])}
        for table, (key, identity, item_id, fields) in tables.items():
            for field in fields:
                row = self.change(f"data/termbase/{table}.tsv", {key: identity}, field, "", "changed")
                row["item_id"] = item_id
                with self.subTest(table=table, field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "identity|ownership"):
                    self.project([row])

    def test_termbase_requires_exact_hash_before_and_unique_real_row(self):
        values = self.add_termbase()
        row = self.change("data/termbase/aliases.tsv", {"alias_id": "ALIAS-0011"}, "en_alias", "Prince Ketu", "Ketu the Prince")
        for altered in ({**row, "before": "wrong"}, {**row, "table_sha256": "F" * 64},
                        {**row, "row_key": {"alias_id": "ALIAS-0011", "entity_id": "ENT-0011"}}):
            with self.assertRaises(delta.EditorialDeltaError):
                self.project([altered])
        self.files[row["table"]] = self.termbase_tsv("aliases", [values["aliases"], values["aliases"]])
        self.refresh()
        row["table_sha256"] = delta._sha(self.files[row["table"]])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicated"):
            self.project([row])

    def test_termbase_missing_ambiguous_or_conflicting_promotion_is_not_invented(self):
        self.add_termbase()
        row = self.change("data/termbase/aliases.tsv", {"alias_id": "ALIAS-0011"}, "en_alias", "Prince Ketu", "Ketu the Prince")
        original = copy.deepcopy(self.items)
        for defect in ("missing", "wrong-owner", "wrong-table", "duplicate-alias", "wrong-alias-owner", "before", "missing-owner", "identity"):
            self.items = copy.deepcopy(original)
            projection = self.items[self.item_id]["item_record"]["exact_current_projection"]
            promotion = projection["promotion"]
            if defect == "missing": projection.pop("promotion")
            elif defect == "wrong-owner": promotion["owner_id"] = "ENT-OTHER"
            elif defect == "wrong-table": promotion["owner_table"] = "terms"
            elif defect == "duplicate-alias": promotion["matching_alias_rows"] *= 2
            elif defect == "wrong-alias-owner": promotion["matching_alias_rows"][0]["entity_id"] = "ENT-OTHER"
            elif defect == "before": promotion["matching_alias_rows"][0]["en_alias"] = "drift"
            elif defect == "missing-owner": promotion["owner_rows"] = []
            else: projection["item"]["canonical_owner_id"] = "ENT-OTHER"
            with self.subTest(defect=defect), self.assertRaises(delta.EditorialDeltaError):
                self.project([row])

    def test_shared_owner_with_missing_mirror_is_rejected_not_silently_skipped(self):
        self.add_termbase()
        row = self.change("data/termbase/entities.tsv", {"entity_id": "ENT-0011"}, "en_preferred", "Ketu", "New Ketu")
        second = self.items["NOM-000012"]["item_record"]["exact_current_projection"]["promotion"]
        second["owner_rows"] = []
        with self.assertRaisesRegex(delta.EditorialDeltaError, "relation|owner"):
            self.project([row])


if __name__ == "__main__":
    unittest.main()
