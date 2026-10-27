"""Current Chinese reading slices; temporary seals do not grant acceptance."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_current_cli as cli_fixture


class CurrentM2InputsTests(unittest.TestCase):
    def setUp(self):
        self.fx = cli_fixture.EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in (self.root / "data").rglob("*") if path.is_file()}
        self.notes = "完整当前中文后继：仅保当地声源；不能把传闻升为旁白断言。"
        self.tables = {
            "items": [{"item_id": "NOM-000001", "zh_form": "同形", "notes": self.notes,
                       "research_status": "approved"},
                      {"item_id": "NOM-000002", "zh_form": "同形", "notes": "Different explicit object.",
                       "research_status": "approved"}],
            "forms": [{"form_id": "FORM-000001", "item_id": "NOM-000001", "zh_form": "异形",
                       "notes": "Exact local relation only."}],
            "chinese-origins": [
                {"claim_id": "ZHOR-000001", "item_id": "NOM-000001", "source_id": "SRC-TEST",
                 "claim_text": "Complete bounded claim.", "notes": "Not narrator knowledge.", "status": "supported"},
                {"claim_id": "ZHOR-000002", "item_id": "NOM-000001", "source_id": "",
                 "claim_text": "Historical local statement with no declared external source.", "status": "superseded"}],
            "name-analysis": [{"name_analysis_id": "NAME-000001", "item_id": "NOM-000001",
                               "relationship_scope": "Only the disclosed relationship.",
                               "disclosure_constraint": "Keep the complete exception.", "status": "approved"}],
            "dossiers": [{"dossier_id": "DOS-000001", "item_id": "NOM-000001", "stage": "M2",
                          "dossier_path": "data/isolated/old-unbound.json", "status": "superseded",
                          "notes": "Original responsibility reference, not a renewed approval."}],
        }
        self.sources = [{"source_id": "SRC-TEST", "title": "Exact original source title",
                         "notes": "Source support is bounded, not complete doctrinal equivalence."}]
        self.groups = [{"group_id": "SHARED", "input_ids": ["item:NOM-000001", "item:NOM-000002"],
                        "item_ids": ["NOM-000001", "NOM-000002"], "required_claim_ids": [],
                        "mode": "no-additional-external", "rationale": "Both keep their own local meaning.",
                        "limits": {"voice": "speaker", "exceptions": ["Do not merge the same-shaped names."]},
                        "evidence": [{"path": "data/isolated/old-unbound.json", "sha256": "F" * 64}]}]
        self.seal()

    def seal(self, change=None):
        tables, sources, groups = copy.deepcopy((self.tables, self.sources, self.groups))
        if change:
            change(tables, sources, groups)
        _, view, _ = self.fx.fx.pointer_view()
        naming = view.read_json("data/nomenclature/manifest.json")
        screening_path = naming["screening_evidence"]["path"]
        screening = view.read_json(screening_path)
        screening["dispositions"] = groups
        raw = delta._encoded(screening)
        naming["screening_evidence"]["sha256"] = delta._sha(raw)

        def mutate(manifest, files):
            for name, rows in tables.items():
                files[f"data/nomenclature/{name}.tsv"] = self.fx.table_bytes(
                    pipeline.NOMENCLATURE_TABLE_SCHEMAS[name], rows)
            files["data/research/sources.tsv"] = self.fx.table_bytes(pipeline.RESEARCH_SOURCE_HEADER, sources)
            files[screening_path] = raw
            files["data/nomenclature/manifest.json"] = delta._encoded(naming)
        self.fx.fx.seal_invalid_test_version(mutate)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def read(self, ids=("NOM-000001",)):
        return pipeline.read_current_literary_inputs(self.loaded, list(ids))

    def test_full_current_chinese_rows_conditions_history_and_original_responsibilities(self):
        packet = self.read()
        m2 = packet["m2_current"]
        self.assertTrue(m2["explicit_references_complete"])
        rows = m2["items"][0]["tables"]
        self.assertEqual(rows["items"][0]["row"]["notes"], self.notes)
        self.assertEqual(rows["name-analysis"][0]["row"]["disclosure_constraint"], "Keep the complete exception.")
        self.assertEqual([row["row"]["status"] for row in rows["chinese-origins"]], ["supported", "superseded"])
        self.assertEqual(rows["dossiers"][0]["row"]["dossier_path"], "data/isolated/old-unbound.json")
        self.assertEqual(m2["dispositions"][0]["record"], self.groups[0])
        self.assertEqual(m2["sources"][0]["row"]["notes"], self.sources[0]["notes"])
        self.assertEqual(rows["items"][0]["origin"]["row_key"], {"item_id": "NOM-000001"})
        self.assertFalse(m2["formal_acceptance"])
        self.assertIsNone(packet["document_principles"])
        self.assertEqual(packet["local_successors"], self.loaded["inputs"]["effective_items"]["local_successors"])
        self.assertEqual(self.originals, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                        for path in (self.root / "data").rglob("*") if path.is_file()})

    def test_shared_disposition_does_not_expand_items_or_same_shape_sources(self):
        packet = self.read(["NOM-000002"])
        m2 = packet["m2_current"]
        self.assertEqual([row["item_id"] for row in m2["items"]], ["NOM-000002"])
        self.assertEqual(m2["dispositions"][0]["record"]["item_ids"], ["NOM-000001", "NOM-000002"])
        self.assertEqual(m2["sources"], [])
        self.assertTrue(m2["explicit_references_complete"])
        self.assertEqual(len(self.read(["NOM-000001", "NOM-000002"])["m2_current"]["dispositions"]), 1)

    def test_explicit_claim_and_inherited_source_links_are_kept_without_word_matching(self):
        def change(tables, sources, groups):
            groups[0].update(item_ids=[], input_ids=["TP-423"], required_claim_ids=["ZHOR-000001"],
                             inherited_chain={"members": [{"source_ids": [], "claim_ids": ["ZHOR-000001"],
                                                           "external_claims": [{"source_id": "SRC-INLINE", "limits": "Keep inline limit."}]}]})
            sources.append({"source_id": "SRC-INLINE", "notes": "Exact explicitly linked inline claim source."})
        self.seal(change)
        m2 = self.read()["m2_current"]
        self.assertEqual(m2["dispositions"][0]["matched_claim_ids"], ["ZHOR-000001"])
        self.assertEqual(m2["items"][0]["disposition_group_ids"], ["SHARED"])
        self.assertEqual({row["row"]["source_id"] for row in m2["sources"]}, {"SRC-TEST", "SRC-INLINE"})
        self.assertTrue(m2["explicit_references_complete"])

    def test_missing_declared_source_or_disposition_is_explicit_not_invented(self):
        self.seal(lambda tables, sources, groups: sources.clear())
        m2 = self.read()["m2_current"]
        self.assertFalse(m2["explicit_references_complete"])
        self.assertEqual(m2["unresolved_references"], [{"kind": "missing-source", "source_id": "SRC-TEST"}])
        self.seal(lambda tables, sources, groups: groups.clear())
        self.assertIn({"kind": "no-explicit-disposition", "item_id": "NOM-000001"},
                      self.read()["m2_current"]["unresolved_references"])

    def test_missing_required_claim_and_conflicting_input_binding_are_rejected(self):
        changes = [lambda tables, sources, groups: groups[0].update(required_claim_ids=["ZHOR-MISSING"]),
                   lambda tables, sources, groups: groups.append({**copy.deepcopy(groups[0]), "group_id": "CONFLICT"}),
                   lambda tables, sources, groups: tables["name-analysis"].append(copy.deepcopy(tables["name-analysis"][0]))]
        for change in changes:
            with self.subTest(change=change):
                self.seal(change)
                with self.assertRaisesRegex(pipeline.PipelineError, "missing or ambiguous|conflicting"):
                    self.read()

    def test_item_input_aliases_conflict_without_forbidding_shared_claim_links(self):
        for separate_group in (False, True):
            def duplicate_alias(tables, sources, groups):
                if separate_group:
                    groups.append({**copy.deepcopy(groups[0]), "group_id": "ALIASED-INPUT",
                                   "item_ids": [], "input_ids": ["NOM-000001"]})
                else:
                    groups[0]["input_ids"].append("NOM-000001")
            with self.subTest(separate_group=separate_group):
                self.seal(duplicate_alias)
                with self.assertRaisesRegex(pipeline.PipelineError, "conflicting disposition bindings"):
                    self.read()

        def shared_claims(tables, sources, groups):
            groups[0].update(required_claim_ids=["ZHOR-000001"])
            groups.append({**copy.deepcopy(groups[0]), "group_id": "SHARED-CLAIM",
                           "item_ids": ["NOM-000001"], "input_ids": ["TP-423"]})
        self.seal(shared_claims)
        m2 = self.read()["m2_current"]
        self.assertEqual(m2["items"][0]["disposition_group_ids"], ["SHARED", "SHARED-CLAIM"])
        self.assertTrue(m2["explicit_references_complete"])

    def test_result_and_loaded_input_mutation_cannot_replace_pinned_chinese_rows(self):
        expected = self.read()["m2_current"]
        packet = self.read()
        packet["m2_current"]["dispositions"][0]["record"]["limits"].clear()
        self.loaded["inputs"]["nomenclature"]["items"][0]["notes"] = "Poisoned caller copy"
        self.loaded["inputs"]["m2_screening"]["dispositions"] = []
        self.assertEqual(self.read()["m2_current"], expected)

    def test_current_source_and_table_binding_drift_are_rejected(self):
        view = self.loaded["current_view"]
        logical = "data/research/sources.tsv"
        view.read_bytes(logical)
        path = self.root / view._entries[logical][0]
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.read()

    def test_unfrozen_dossier_reference_is_not_read_from_live_workspace(self):
        original = Path.read_bytes
        blocked = (self.root / "data/isolated/old-unbound.json").resolve()

        def guard(path):
            self.assertNotEqual(path.resolve(), blocked)
            return original(path)
        with mock.patch.object(Path, "read_bytes", guard):
            packet = self.read()
        self.assertEqual(packet["m2_current"]["dispositions"][0]["record"]["evidence"], self.groups[0]["evidence"])


if __name__ == "__main__":
    unittest.main()
