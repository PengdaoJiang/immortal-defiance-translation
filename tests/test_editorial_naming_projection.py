"""Pure naming projection over temporary, genuinely locked P/C/A fixtures.

The synthetic chain exercises actual readers; it is not literary acceptance.
All current and historical bytes live in the temporary test directory.
"""
from __future__ import annotations

import copy
import csv
import io
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_legacy_review_chain as legacy_fixture


class EditorialNamingProjectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="naming-projection-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.asset = "data/current/handoffs.jsonl"
        self.entity = self.complete("entities", entity_id="ENT-0001", en_preferred="Old", zh_canonical="原中文")
        self.place = self.complete("entities", entity_id="ENT-0004", en_preferred="Old City", zh_canonical="城")
        self.term = self.complete("terms", term_id="TERM-0003", en_preferred="Beast", en_forbidden="Beast God")
        self.alias = self.complete("aliases", alias_id="ALIAS-0002", entity_id="ENT-0001", en_alias="Prince Old")
        self.names = [self.complete("name-analysis", name_analysis_id=f"NAME-{number:06d}",
                                   item_id=f"NOM-{number:06d}", pinyin_form="Old" if number == 1 else "",
                                   recommended_strategy="pinyin" if number == 1 else "hybrid",
                                   literal_elements="old Chinese") for number in (1, 2)]
        self.records = [self.item(1, "PERSONS", "Old", self.entity),
                        self.item(2, "TITLES", "Prince Old", self.entity, alias=True),
                        self.item(3, "SPECIES", "Beast", self.term),
                        self.item(4, "PLACES", "Old City", self.place)]
        self.records.append(self.item(5, "PERSONS", "Unchanged", self.complete(
            "entities", entity_id="ENT-0005", en_preferred="Unchanged")))
        self.rows = [self.naming(number, text) for number, text in
                     ((1, "New"), (2, "Prince New"), (3, "New Beast"), (4, "New City"))]
        self.current_records = copy.deepcopy(self.records)
        # Separately accepted Chinese changes MUST NOT be restored from old P.
        self.current_records[0]["exact_current_projection"]["item"]["notes"] = "accepted Chinese repair"
        self.current_records[0]["exact_current_projection"]["name_analysis"][0]["literal_elements"] = "accepted Chinese repair"
        self.names[0]["literal_elements"] = "accepted Chinese repair"
        self.handoffs = [self.handoff(item) for item in self.current_records if item["item_id"] in
                         {"NOM-000001", "NOM-000002", "NOM-000004"}]
        self.handoffs.append({"item_id": "NOM-UNRELATED", "history": "Old and Prince Old remain here"})
        self.current_raw = {
            "data/termbase/entities.tsv": self.tsv("entities", [self.entity, self.place,
                self.current_records[4]["exact_current_projection"]["promotion"]["owner_rows"][0]]),
            "data/termbase/terms.tsv": self.tsv("terms", [self.term]),
            "data/termbase/aliases.tsv": self.tsv("aliases", [self.alias]),
            "data/nomenclature/name-analysis.tsv": self.tsv("name-analysis", self.names),
            "data/nomenclature/rendering-candidates.tsv": self.tsv("rendering-candidates", [
                candidate for item in self.records for candidate in item["exact_current_projection"]["rendering_candidates"]]),
            self.asset: b"".join(delta._encoded(row) + b"\r\n" for row in self.handoffs),
        }
        responsibilities, evidence_bindings, self.p_refs = [], [], []
        for family in ("PERSONS", "TITLES", "SPECIES", "PLACES"):
            batch = "TEST-" + family
            document = {"batch_id": batch, "item_records": [copy.deepcopy(item) for item in self.records
                if item["exact_current_projection"]["selection"]["package"] == family.lower()]}
            logical = f"data/original/{family}.producer.json"
            raw = delta._encoded(document)
            ref = {"path": logical, "sha256": delta._sha(raw), "bytes": len(raw)}
            self.p_refs.append(ref)
            evidence_bindings.append(self.put(logical, raw, "evidence/" + family + ".json"))
            responsibilities.append({"batch_id": batch, "receipts": [
                {"role": "producer", "output_path": logical, "output_sha256": ref["sha256"]}]})
        self.baseline = {"version_id": "A" * 64,
                         "evidence_view": delta.PinnedEditorialView(self.root, evidence_bindings),
                         "package_responsibilities": responsibilities, "item_bindings": []}
        for item in self.current_records:
            self.baseline["item_bindings"].append({"item_id": item["item_id"], "item_record": item,
                "batch_id": "TEST-" + item["exact_current_projection"]["selection"]["package"].upper(),
                "bindings": [{"path": self.asset, "sha256": delta._sha(self.current_raw[self.asset]),
                              "bytes": len(self.current_raw[self.asset])}], "extra_metadata": "retain"})
        self.pin_current()
        self.sign()

    @staticmethod
    def schema(name):
        return (pipeline.TERMBASE_TABLE_SCHEMAS if name in pipeline.TERMBASE_TABLE_SCHEMAS
                else pipeline.NOMENCLATURE_TABLE_SCHEMAS)[name]

    @classmethod
    def complete(cls, name, **values):
        return {key: values.get(key, "approved" if key == "status" else "") for key in cls.schema(name)}

    @classmethod
    def tsv(cls, name, rows):
        output = io.StringIO(newline="")
        writer = csv.writer(output, delimiter="\t", lineterminator="\r\n")
        writer.writerow(cls.schema(name))
        writer.writerows([[row[key] for key in cls.schema(name)] for row in rows])
        return output.getvalue().encode()

    def put(self, logical, raw, storage=None):
        storage = storage or logical
        target = self.root / storage
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return {"path": logical, "storage_path": storage, "sha256": delta._sha(raw)}

    def pin_current(self):
        bindings = [self.put(name, raw, "current/" + str(number) + ".bytes")
                    for number, (name, raw) in enumerate(self.current_raw.items())]
        self.baseline["current_view"] = delta.PinnedEditorialView(self.root, bindings)

    def item(self, number, family, english, owner, alias=False):
        item_id, rid = f"NOM-{number:06d}", f"REND-{number:06d}"
        kind = "terms" if "term_id" in owner else "entities"
        owner_id = owner.get("entity_id", owner.get("term_id"))
        strategy = "hybrid" if alias else "pinyin"
        candidate = self.complete("rendering-candidates", rendering_id=rid, item_id=item_id,
                                  english_form=english, strategy=strategy, semantic_review="Old judgment.")
        selected = {"item_id": item_id, "rendering_id": rid, "standard_owner_id": owner_id,
                    "english_main": english, "raw_selected_expression": english, "package": family.lower(),
                    "conditional_limit": "Original full limit.", "effective_A_sha256": "B" * 64}
        return {"item_id": item_id, "selected_rendering_id": rid, "n2_correspondence": None,
                "n3_rendering_design": {"selected_rendering_id": rid, "candidate_ids": [rid]},
                "n4_system_review": {"canonical_owner_id": owner_id, "canonical_rendering": english},
                "exact_current_projection": {"item": {"item_id": item_id, "notes": "old Chinese"},
                    "selection": selected, "rendering_candidates": [candidate], "english_precedents": [],
                    "name_analysis": [copy.deepcopy(self.names[number - 1])] if number in (1, 2) else [],
                    "promotion": {"owner_id": owner_id, "owner_table": kind, "owner_rows": [copy.deepcopy(owner)],
                        "matching_alias_rows": [copy.deepcopy(self.alias)] if alias else [],
                        "matching_variant_rows": [], "entity_relation_rows": []}},
                "actual_uses": {"exact_scope_handoff_asset": self.asset} if number in (1, 2, 4) else {},
                "effective_inherited_literary_chain": {"before": english, "conditions": ["All historical conditions."]}}

    def naming(self, number, english):
        item = self.records[number - 1]
        projection = item["exact_current_projection"]
        family = projection["selection"]["package"].upper()
        candidate = {key: f"Complete {key}; only the source's disclosed scope." for key in (
            "english_form", "strategy", "register", "semantic_review", "ecological_review", "phonology_review",
            "morphology_review", "false_association_review", "derivatives", "notes")}
        candidate.update(english_form=english, strategy="hybrid" if number == 2 else "established-term")
        before = {"selected_rendering_id": item["selected_rendering_id"], "english_main": projection["selection"]["english_main"]}
        after = {"selected_rendering_id": f"PENDING:{item['item_id']}:new", "english_main": english, "candidate": candidate}
        if number == 2:
            before.update(alias_id="ALIAS-0002", alias_en_alias=before["english_main"])
            after["alias_en_alias"] = english
        else:
            before["owner_en_preferred"], after["owner_en_preferred"] = before["english_main"], english
        if number == 3:
            before["owner_en_forbidden"] = after["owner_en_forbidden"] = "Beast God"
        if number in (1, 2):
            before.update(name_analysis_id=f"NAME-{number:06d}", recommended_strategy=self.names[number - 1]["recommended_strategy"],
                          pinyin_form=self.names[number - 1]["pinyin_form"])
            after.update(recommended_strategy=candidate["strategy"], pinyin_form=before["pinyin_form"])
        return {"item_id": item["item_id"], "current_P_pointer": family + ":/item_records/0",
                "owner_id": projection["promotion"]["owner_id"], "before": before, "after": after,
                "n2": {"professional_root": english, "source_reference": "PENDING:SOURCE",
                       "evidence_type": "attested root; fictional use is analytical", "fictional_whole_attested": False},
                "unchanged_boundaries": ["The full original voice, uncertainty and conditions remain."]}

    def handoff(self, item):
        projection = item["exact_current_projection"]
        selection = copy.deepcopy(projection["selection"])
        owner = copy.deepcopy(projection["promotion"]["owner_rows"][0])
        candidate = copy.deepcopy(projection["rendering_candidates"][0])
        common = {"item_id": item["item_id"], "strategy": candidate["strategy"],
                  "conditions": {"full": "All original conditions, no summary."},
                  "frozen_P_payloads": [{"proposed_main": selection["english_main"]}],
                  "owner_alias_correspondence": {"owner_row_before": copy.deepcopy(owner),
                                                 "alias_row_before": copy.deepcopy(self.alias)}}
        if item["item_id"] == "NOM-000004":
            return {**common, "proposed_main": selection, "selected_rendering_fields": candidate,
                    "standard_owner": {"table": "termbase/entities.tsv", "row_key": {"entity_id": owner["entity_id"]}, "fields": owner},
                    "owner_main_relation": {"owner_english": owner["en_preferred"], "main_english": selection["english_main"], "same_bytes": True}, "aliases": []}
        return {**common, "proposed_main": selection["english_main"], "rendering_id": selection["rendering_id"],
                "exact_current_selection": selection, "current_owner_row": owner,
                "current_NAME_English_carriers": copy.deepcopy(projection["name_analysis"])}

    def sign(self):
        self.fx = legacy_fixture.EditorialLegacyReviewChainTests(methodName="runTest")
        self.fx.root = self.root
        raw = b"".join(delta._encoded(row) + b"\n" for row in self.rows)
        self.naming_ref = self.fx.put("build/naming/exact-naming-delta.jsonl", raw)

        def mutate(stage, document):
            if stage == "p-input":
                document["files"].extend(copy.deepcopy(self.p_refs))
            elif stage == "p-lock":
                document["files"] = [row for row in document["files"] if not row["path"].endswith("exact-field-deltas.jsonl")]
                document["files"].append(self.naming_ref)
            elif stage == "a-input":
                document["scope"] = [row["item_id"] for row in self.rows]
        self.fx.build_chain(mutate)
        self.chain = self.fx.read()
        self.payload = delta.read_effective_legacy_payload(self.chain)

    def project(self):
        return delta.project_reviewed_naming_rows(self.baseline, self.payload, self.chain)

    def test_original_chinese_history_n2_and_ids_survive_complete_projection(self):
        original = copy.deepcopy(self.baseline["item_bindings"])
        payload = copy.deepcopy(self.payload)
        original_bytes = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}
        result = self.project()
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual(result["item_bindings"][4]["item_record"], original[4]["item_record"])
        self.assertEqual(self.baseline["item_bindings"], original)
        self.assertEqual(self.payload, payload)
        for number, binding in enumerate(result["item_bindings"][:4]):
            record, old, row = binding["item_record"], original[number]["item_record"], self.rows[number]
            self.assertIsNone(record["n2_correspondence"])
            self.assertEqual(record["n3_rendering_design"], old["n3_rendering_design"])
            self.assertEqual(record["selected_rendering_id"], old["selected_rendering_id"])
            self.assertEqual(record["exact_current_projection"]["rendering_candidates"], old["exact_current_projection"]["rendering_candidates"])
            self.assertEqual(record["exact_current_projection"]["item"], old["exact_current_projection"]["item"])
            self.assertEqual(record["effective_inherited_literary_chain"], old["effective_inherited_literary_chain"])
            self.assertEqual(record["current_reviewed_naming"]["reviewed_delta"], row)
            self.assertEqual(record["current_reviewed_naming"]["origin"], self.payload["row_origins"]["naming_rows"][number])
            self.assertEqual(result["rendering_rows"][number]["row"], row["after"]["candidate"])
            self.assertEqual(len(result["rendering_rows"][number]["row"]), 10)
            self.assertEqual(result["rendering_rows"][number]["origin"]["pointer"], "/after/candidate")
            self.assertEqual(record["exact_current_projection"]["selection"]["current_local_candidate_key"], row["after"]["selected_rendering_id"])
        self.assertEqual(original_bytes, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                         for path in self.root.rglob("*") if path.is_file()})
        result["item_bindings"][0]["item_record"]["current_reviewed_naming"]["reviewed_delta"].clear()
        self.assertEqual(self.payload, payload)

    def test_owner_alias_name_tables_handoffs_and_unchanged_physical_lines(self):
        result = self.project()
        self.assertEqual(len(result["files"]), 5)
        alias_item = result["item_bindings"][1]["item_record"]["exact_current_projection"]
        self.assertEqual(alias_item["promotion"]["owner_rows"][0]["en_preferred"], "New")
        self.assertEqual(alias_item["promotion"]["matching_alias_rows"][0]["en_alias"], "Prince New")
        self.assertEqual(alias_item["selection"]["english_main"], "Prince New")
        name = result["item_bindings"][0]["item_record"]["exact_current_projection"]["name_analysis"][0]
        self.assertEqual(name["literal_elements"], "accepted Chinese repair")
        self.assertEqual(name["pinyin_form"], "Old")
        self.assertEqual(name["recommended_strategy"], "established-term")
        raw_lines = result["files"][self.asset].splitlines(keepends=True)
        self.assertEqual(raw_lines[-1], self.current_raw[self.asset].splitlines(keepends=True)[-1])
        for before, raw in zip(self.handoffs[:3], raw_lines):
            after = delta._json(raw)
            for key in ("frozen_P_payloads", "owner_alias_correspondence", "conditions"):
                self.assertEqual(after[key], before[key])
        self.assertEqual(delta._json(raw_lines[1])["current_owner_row"]["en_preferred"], "New")
        self.assertEqual(delta._json(raw_lines[2])["selected_rendering_fields"]["english_form"], "New City")
        self.assertEqual(result["files"]["data/termbase/entities.tsv"].splitlines(keepends=True)[-1],
                         self.current_raw["data/termbase/entities.tsv"].splitlines(keepends=True)[-1])
        for binding in result["item_bindings"]:
            self.assertEqual(binding["bindings"][0]["sha256"], delta._sha(result["files"][self.asset]))
        self.assertFalse(any("n2_correspondence" in change["pointer"] or "candidate_ids" in change["pointer"]
                             or "selected_rendering_id" in change["pointer"] for change in result["item_changes"]))

    def test_returned_changes_reproduce_items_exactly_and_are_not_noops(self):
        result = self.project()
        for original, binding in zip(self.baseline["item_bindings"], result["item_bindings"]):
            changes = [row for row in result["item_changes"] if row["item_id"] == binding["item_id"]]
            for row in changes:
                self.assertTrue(row.get("before_is_absent") or not delta._equal(row["before"], row["after"]))
            projected = delta._apply(original["item_record"], [delta._operation(row) for row in changes])
            self.assertEqual(projected, binding["item_record"])

    def test_candidate_envelopes_are_consumed_by_the_existing_single_allocator(self):
        result = self.project()
        allocated = delta.project_reviewed_rendering_candidates(
            self.baseline["current_view"], result["item_bindings"], result["rendering_rows"], self.chain,
            current_files=result["files"])
        self.assertEqual(set(allocated["allocations"]), set(result["rendering_keys"].values()))
        self.assertEqual(len(set(allocated["allocations"].values())), 4)
        self.assertFalse(allocated["formal_acceptance"])
        self.assertEqual(allocated["item_bindings"][1]["item_record"]["exact_current_projection"]["promotion"]["owner_rows"][0]["en_preferred"], "New")

    def test_wrong_or_mutated_locked_origin_rejected(self):
        for key, value in (("sha256", "0" * 64), ("path", "../escape.jsonl"),
                           ("line_1_based", 2), ("pointer", "/1")):
            payload = copy.deepcopy(self.payload)
            payload["row_origins"]["naming_rows"][0][key] = value
            with self.subTest(key=key), self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_naming_rows(self.baseline, payload, self.chain)
        payload = copy.deepcopy(self.payload)
        payload["naming_rows"][0]["n2"]["fictional_whole_attested"] = True
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_naming_rows(self.baseline, payload, self.chain)

    def test_wrong_original_p_pointer_and_input_lock_rejected(self):
        original = self.rows[0]["current_P_pointer"]
        for pointer in ("TITLES:/item_records/0", "PERSONS:/item_records/1", "PERSONS:/item_records/00"):
            self.rows[0]["current_P_pointer"] = pointer
            self.sign()
            with self.subTest(pointer=pointer), self.assertRaises(delta.EditorialDeltaError):
                self.project()
        self.rows[0]["current_P_pointer"] = original
        self.sign()
        self.chain["producer_input_files"] = [ref for ref in self.chain["producer_input_files"] if ref["path"] != self.p_refs[0]["path"]]
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_current_english_before_conflict_is_not_silently_rebased(self):
        record = self.baseline["item_bindings"][0]["item_record"]
        record["exact_current_projection"]["selection"]["english_main"] = "Other current naming"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
            self.project()

    def test_alias_cannot_become_shared_owner_and_conflicting_main_rejected(self):
        for mutate in (lambda row: row["after"].update(owner_en_preferred="Prince New"),
                       lambda row: row["after"].update(alias_en_alias="Different title")):
            original = copy.deepcopy(self.rows)
            mutate(self.rows[1])
            self.sign()
            with self.assertRaises(delta.EditorialDeltaError):
                self.project()
            self.rows = original

    def test_unscoped_shared_current_mirror_is_not_partly_updated(self):
        self.baseline["item_bindings"][4]["item_record"]["exact_current_projection"]["promotion"]["owner_rows"] = [copy.deepcopy(self.entity)]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "beyond the explicit scope"):
            self.project()

    def test_same_role_identity_and_missing_or_mismatched_name_before_rejected(self):
        self.chain["recorded_task_ids"][1] = self.chain["recorded_task_ids"][0]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "distinct recorded roles"):
            self.project()
        self.sign()
        del self.rows[0]["after"]["pinyin_form"]
        self.sign()
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_original_p_before_conflict_even_when_current_matches_rejected(self):
        self.rows[0]["before"]["english_main"] = "Not old P"
        self.rows[0]["before"]["owner_en_preferred"] = "Not old P"
        self.sign()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
            self.project()

    def test_current_table_wrong_owner_and_duplicate_key_rejected(self):
        name = "data/termbase/aliases.tsv"
        original = self.current_raw[name]
        for rows in ([{**self.alias, "entity_id": "ENT-WRONG"}], [self.alias, self.alias]):
            self.current_raw[name] = self.tsv("aliases", rows)
            self.pin_current()
            with self.subTest(rows=rows), self.assertRaises(delta.EditorialDeltaError):
                self.project()
        self.current_raw[name] = original

    def test_duplicate_scope_candidate_and_unknown_after_not_dropped(self):
        for mutate in (lambda row: row["after"].update(unhandled_literary_field="must not vanish"),
                       lambda row: row["after"]["candidate"].update(english_form="different English")):
            original = copy.deepcopy(self.rows)
            mutate(self.rows[0])
            self.sign()
            with self.assertRaises(delta.EditorialDeltaError):
                self.project()
            self.rows = original
        self.sign()
        self.payload["naming_rows"].append(copy.deepcopy(self.payload["naming_rows"][0]))
        self.payload["row_origins"]["naming_rows"].append(copy.deepcopy(self.payload["row_origins"]["naming_rows"][0]))
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_handoff_wrong_before_missing_or_stale_binding_rejected(self):
        original = self.current_raw[self.asset]
        for rows in ([{**self.handoffs[0], "proposed_main": "wrong"}, *self.handoffs[1:]], self.handoffs[1:]):
            raw = b"".join(delta._encoded(row) + b"\n" for row in rows)
            self.current_raw[self.asset] = raw
            for binding in self.baseline["item_bindings"]:
                binding["bindings"][0].update(sha256=delta._sha(raw), bytes=len(raw))
            self.pin_current()
            with self.subTest(rows=rows), self.assertRaises(delta.EditorialDeltaError):
                self.project()
        self.current_raw[self.asset] = original
        self.pin_current()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "byte binding"):
            self.project()

    def test_relocated_views_and_input_drift_no_live_fallback(self):
        self.assertFalse((self.root / self.p_refs[0]["path"]).exists())
        self.assertFalse((self.root / "data/termbase/entities.tsv").exists())
        self.assertEqual(len(self.project()["rendering_rows"]), 4)
        # A fresh pinned view sees changed original bytes and must reject them.
        self.put(self.p_refs[0]["path"], b"{}", "evidence/PERSONS.json")
        old_bindings = []
        for ref in self.p_refs:
            storage = "evidence/" + Path(ref["path"]).name.split(".")[0] + ".json"
            old_bindings.append({"path": ref["path"], "storage_path": storage,
                                 "sha256": delta._sha((self.root / storage).read_bytes())})
        self.baseline["evidence_view"] = delta.PinnedEditorialView(self.root, old_bindings)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "exact lock"):
            self.project()


if __name__ == "__main__":
    unittest.main()
