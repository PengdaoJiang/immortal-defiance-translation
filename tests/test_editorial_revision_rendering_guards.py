"""Pure native-rendering boundaries; these tests confer no literary acceptance."""
from __future__ import annotations

import copy
import unittest

from scripts import editorial_delta as delta


class EditorialRevisionRenderingGuardTests(unittest.TestCase):
    replacements = {"REND-000001": {
        "rendering_id": "REND-000010", "english_form": "Reviewed name",
    }}

    @staticmethod
    def item_relations():
        return {"item_id": "NOM-1", "notes": "Existing bounded interpretation.",
                "n4_system_review": {"canonical_owner_id": "ENT-1", "canonical_rendering": "Old name"},
                "exact_current_projection": {
                    "item": {"item_id": "NOM-1", "canonical_owner_id": "ENT-1", "notes": "Old item note"},
                    "selection": {"item_id": "NOM-1", "standard_owner_id": "ENT-1", "english_main": "Old name"},
                    "promotion": {
                        "owner_id": "ENT-1", "owner_table": "entities",
                        "owner_rows": [{"entity_id": "ENT-1", "en_preferred": "Old name", "notes": "Owner note"}],
                        "matching_alias_rows": [
                            {"alias_id": "ALIAS-1", "entity_id": "ENT-1", "relation_type": "title",
                             "zh_alias": "甲称", "en_alias": "Old title", "valid_from_unit": "SU-1",
                             "valid_to_unit": "", "notes": "First alias note"},
                            {"alias_id": "ALIAS-2", "entity_id": "ENT-1", "relation_type": "nickname",
                             "zh_alias": "乙称", "en_alias": "Old nickname", "valid_from_unit": "SU-2",
                             "valid_to_unit": "SU-3", "notes": "Second alias note"}],
                        "entity_relation_rows": [{"relation_id": "REL-1", "subject_entity_id": "ENT-1"},
                                                 {"relation_id": "REL-2", "subject_entity_id": "ENT-1"}],
                        "matching_variant_rows": [{"term_variant_id": "VAR-1", "term_id": "TERM-1"},
                                                  {"term_variant_id": "VAR-2", "term_id": "TERM-1"}],
                    }}}

    def test_item_relations_allow_current_english_and_notes_without_mutating_inputs(self):
        before = self.item_relations()
        snapshot, after = copy.deepcopy(before), copy.deepcopy(before)
        after["notes"] = "New reviewed bounded interpretation."
        after["n4_system_review"]["canonical_rendering"] = "New name"
        projection = after["exact_current_projection"]
        projection["item"]["notes"] = "New item note"
        projection["selection"]["english_main"] = "New name"
        projection["promotion"]["owner_rows"][0].update(en_preferred="New name", notes="New owner note")
        projection["promotion"]["matching_alias_rows"][0].update(en_alias="New title", notes="New alias note")
        delta._check_revision_item_relations(before, after)
        self.assertEqual(before, snapshot)

    def test_item_relation_row_order_is_not_an_identity(self):
        before = self.item_relations()
        # This guard compares declared identities, not whether a parent
        # projection itself satisfies the separate one-owner target schema.
        before["exact_current_projection"]["promotion"]["owner_rows"].append({"entity_id": "ENT-2"})
        after = copy.deepcopy(before)
        for field in ("owner_rows", "matching_alias_rows", "entity_relation_rows", "matching_variant_rows"):
            after["exact_current_projection"]["promotion"][field].reverse()
        delta._check_revision_item_relations(before, after)

    def test_item_owner_drift_is_rejected_even_inside_parent_replacement(self):
        before = self.item_relations()
        for holder, field, value in (
            ("item", "canonical_owner_id", "ENT-OTHER"),
            ("selection", "standard_owner_id", "ENT-OTHER"),
            ("promotion", "owner_id", "ENT-OTHER"),
            ("promotion", "owner_table", "terms"),
        ):
            with self.subTest(holder=holder, field=field):
                projection = copy.deepcopy(before["exact_current_projection"])
                projection[holder][field] = value
                after = delta._apply(before, [delta._operation({
                    "pointer": "/exact_current_projection", "before": before["exact_current_projection"],
                    "after": projection})])
                with self.assertRaisesRegex(delta.EditorialDeltaError, "owner/alias relations"):
                    delta._check_revision_item_relations(before, after)
        for holder, field in (("n4_system_review", "canonical_owner_id"), (None, "item_id")):
            after = copy.deepcopy(before)
            (after[holder] if holder else after)[field] = "OTHER-IDENTITY"
            with self.subTest(holder=holder), self.assertRaises(delta.EditorialDeltaError):
                delta._check_revision_item_relations(before, after)

    def test_item_relation_parents_cannot_disappear_or_lose_row_identity(self):
        before = self.item_relations()
        for field in ("item", "selection", "promotion"):
            after = copy.deepcopy(before)
            after["exact_current_projection"].pop(field)
            with self.subTest(parent=field), self.assertRaises(delta.EditorialDeltaError):
                delta._check_revision_item_relations(before, after)
        for field in ("exact_current_projection", "n4_system_review"):
            after = copy.deepcopy(before)
            after.pop(field)
            with self.subTest(parent=field), self.assertRaises(delta.EditorialDeltaError):
                delta._check_revision_item_relations(before, after)
        for field in ("owner_rows", "matching_alias_rows", "entity_relation_rows", "matching_variant_rows"):
            after = copy.deepcopy(before)
            after["exact_current_projection"]["promotion"][field].pop()
            with self.subTest(rows=field), self.assertRaises(delta.EditorialDeltaError):
                delta._check_revision_item_relations(before, after)
        for field in ("alias_id", "entity_id", "relation_type", "zh_alias", "valid_from_unit", "valid_to_unit"):
            after = copy.deepcopy(before)
            after["exact_current_projection"]["promotion"]["matching_alias_rows"][0][field] = "DIFFERENT"
            with self.subTest(alias_field=field), self.assertRaises(delta.EditorialDeltaError):
                delta._check_revision_item_relations(before, after)

    def test_current_reference_cannot_disappear_inside_a_replaced_container(self):
        selected = {"rendering_id": "REND-000001", "english_form": "Original name"}
        cases = (
            ({"selection": selected}, {}),
            ({"selection": selected}, {"selection": None}),
            ({"choices": [selected]}, {"choices": []}),
            ({"choices": [{"note": "unrelated"}, selected]},
             {"choices": [{"note": "unrelated"}]}),
        )
        for before, after in cases:
            with self.subTest(after=after):
                # Source/owner identity alone cannot detect these lost current
                # rendering references; propagation has its own narrow duty.
                delta._check_revision_use_identity(
                    "primary", {"current_projection": before}, {"current_projection": after})
                with self.assertRaisesRegex(delta.EditorialDeltaError, "current rendering use"):
                    delta._check_revision_rendering_use(before, after, self.replacements)

    def test_current_ids_and_paired_english_must_both_propagate(self):
        before = {"standard_rendering_id": "REND-000001", "selected_english_main": "Original name",
                  "associated_rendering_ids": ["REND-000001", "REND-000002"],
                  "associated_english_mains": ["Original name", "Other name"]}
        correct = {"standard_rendering_id": "REND-000010", "selected_english_main": "Reviewed name",
                   "associated_rendering_ids": ["REND-000010", "REND-000002"],
                   "associated_english_mains": ["Reviewed name", "Other name"]}
        delta._check_revision_rendering_use(before, correct, self.replacements)
        for field in before:
            with self.subTest(field=field):
                stale = {**correct, field: copy.deepcopy(before[field])}
                with self.assertRaises(delta.EditorialDeltaError):
                    delta._check_revision_rendering_use(before, stale, self.replacements)
        missing_english = {key: value for key, value in correct.items() if key != "selected_english_main"}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "English"):
            delta._check_revision_rendering_use(before, missing_english, self.replacements)

    def test_unchanged_frozen_candidate_and_source_references_are_not_reassigned(self):
        original = {"rendering_id": "REND-000001", "english_form": "Original name",
                    "conditions": ["Preserve the complete inherited exception."]}
        before = {"selection": {"rendering_id": "REND-000001", "english_form": "Original name"},
                  "raw_source": copy.deepcopy(original),
                  "full_locked_handoff_record": copy.deepcopy(original),
                  "rendering_candidates": [copy.deepcopy(original)],
                  "candidate_ids": ["REND-000001"],
                  "other_object": {"rendering_id": "REND-000002", "english_form": "Other name"}}
        snapshot = copy.deepcopy(before)
        after = copy.deepcopy(before)
        after["selection"] = copy.deepcopy(self.replacements["REND-000001"])
        delta._check_revision_use_identity(
            "primary", {"current_projection": before}, {"current_projection": after})
        delta._check_revision_rendering_use(before, after, self.replacements)
        self.assertEqual(before, snapshot)
        for field in before.keys() - {"selection"}:
            self.assertEqual(after[field], before[field])

    def test_complete_nested_candidate_changes_the_subject_without_input_mutation(self):
        # Hash contract only: no fabricated receipt or accepted result is used
        # to claim that this standalone document passes chain validation.
        document = {
            "schema": "editorial-revision-v1", "stage": "M3", "scope_id": "NOM-000001",
            "input_manifest": {"path": "build/test-input.json", "sha256": "A" * 64},
            "evidence_files": [],
            "payload": {"baseline": {"version_id": "B" * 64, "items": {"NOM-000001": {}}},
                        "changes": [], "conditions": {}, "consumers": [],
                        "renderings": [{"item_id": "NOM-000001", "local_key": "candidate-1", "candidate": {
                            "english_form": "Reviewed name", "strategy": "semantic-calque",
                            "literary_conditions": {"voice": "uncertain speaker", "exceptions": ["No other referent."]},
                            "competitive_alternatives": [{"english": "Other option", "reason": "Full comparison."}],
                        }}]},
            "producer_receipt_id": "pending", "review_receipt_id": "pending",
            "adjudication_receipt_id": "pending", "dossier_path": "pending",
        }
        original = copy.deepcopy(document)
        digest = delta.revision_subject_sha256(document)
        changed = copy.deepcopy(document)
        changed["payload"]["renderings"][0]["candidate"]["literary_conditions"]["exceptions"].append("New exception.")
        self.assertNotEqual(delta.revision_subject_sha256(changed), digest)
        self.assertEqual(document, original)


if __name__ == "__main__":
    unittest.main()
