"""In-memory transport guards; no literary acceptance or publication fixture."""
from __future__ import annotations

import copy
import unittest

from scripts import editorial_delta as delta


class RevisionDomainGuardTests(unittest.TestCase):
    def setUp(self):
        self.key = "A" * 64
        self.evidence_fields = (
            "origin", "use_review_origin", "adjudication_origin",
            "reviewed_delta", "reviewed_naming",
        )
        self.record = {
            "association": {"source_key_sha256": self.key, "linked_item_ids": ["NOM-1"]},
            "raw_source": {"source_paragraph_id": "SU-1-P1", "zh_critical": "完整原文"},
            "current_projection": {
                "associated_item_ids": ["NOM-1"],
                "current_reviewed_use": {
                    "origin": {"path": "old/naming.jsonl", "sha256": "B" * 64, "line_1_based": 1},
                    "use_review_origin": {"path": "old/uses.jsonl", "sha256": "C" * 64,
                                          "line_1_based": 2},
                    "adjudication_origin": {"path": "old/a.md", "sha256": "D" * 64},
                    "reviewed_delta": {"before": {"english": "Old form"},
                                       "after": {"english": "Original reviewed form"}},
                    "reviewed_naming": {"item_id": "NOM-1", "after": {"english": "Original name"}},
                    "source_key_sha256": self.key,
                    "resolved_after": {"standard_rendering_id": "REND-1",
                                       "associated_rendering_ids": ["REND-1"]},
                },
                "reason": "Complete current interpretation.",
                "conditions": ["character speech only", "not narrator endorsement"],
            },
        }

    def replaced_projection(self, projection):
        return delta._apply(self.record, [delta._operation({
            "pointer": "/current_projection", "before": self.record["current_projection"],
            "after": projection,
        })])

    def test_parent_replacement_cannot_rewrite_any_original_review_field(self):
        original = copy.deepcopy(self.record)
        for kind in ("primary", "additional", "dependency"):
            for field in self.evidence_fields:
                with self.subTest(kind=kind, field=field):
                    projection = copy.deepcopy(self.record["current_projection"])
                    value = projection["current_reviewed_use"][field]
                    if "sha256" in value:
                        value["sha256"] = "E" * 64
                    else:
                        value["after"]["english"] = "Invented old review output"
                    with self.assertRaisesRegex(delta.EditorialDeltaError, "ownership|source identity"):
                        delta._check_revision_use_identity(kind, self.record, self.replaced_projection(projection))
        self.assertEqual(self.record, original)

    def test_parent_replacement_cannot_delete_or_relocate_original_review_fields(self):
        for field in self.evidence_fields:
            for relocate in (False, True):
                with self.subTest(field=field, relocate=relocate):
                    projection = copy.deepcopy(self.record["current_projection"])
                    value = projection["current_reviewed_use"].pop(field)
                    if relocate:
                        projection["another_location"] = {field: value}
                    with self.assertRaises(delta.EditorialDeltaError):
                        delta._check_revision_use_identity("primary", self.record,
                                                           self.replaced_projection(projection))

    def test_current_derived_selection_and_literary_fields_can_change(self):
        projection = copy.deepcopy(self.record["current_projection"])
        projection["current_reviewed_use"]["resolved_after"] = {
            "standard_rendering_id": "REND-2", "associated_rendering_ids": ["REND-2"],
        }
        projection["reason"] = "New reviewed current interpretation."
        projection["conditions"].append("Additional current exception.")
        after = self.replaced_projection(projection)
        for kind in ("primary", "additional", "dependency"):
            delta._check_revision_use_identity(kind, self.record, after)
        for field in self.evidence_fields:
            self.assertEqual(after["current_projection"]["current_reviewed_use"][field],
                             self.record["current_projection"]["current_reviewed_use"][field])

    def test_shared_root_mirror_guard_preserves_the_same_original_evidence(self):
        # The publisher runs both guards: component first, then its exact
        # additional mirror. The latter also protects nested review evidence.
        shared = {"related_items": ["NOM-1"],
                  "after_effective_record": copy.deepcopy(self.record["current_projection"])}
        changed = copy.deepcopy(shared)
        changed["after_effective_record"]["current_reviewed_use"]["origin"]["sha256"] = "E" * 64
        delta._check_revision_use_identity("shared-root", shared, changed)
        with self.assertRaises(delta.EditorialDeltaError):
            delta._check_revision_use_identity("additional", self.record,
                                               self.replaced_projection(changed["after_effective_record"]))

    def test_nonlocal_domains_normalize_hash_keys_including_overlay_and_dependency(self):
        record = {"actual_uses": {
            "current_use_asset": "data/primary.jsonl", "source_key_sha256s": ["a" * 64, "b" * 64],
            "additional_current_source_asset": "data/additional.jsonl",
            "additional_source_key_sha256s": ["c" * 64],
            "shared_root_component_asset": "data/shared.jsonl",
            "shared_root_interface_source_keys": ["d" * 64],
            "current_reviewed_use_assets": [{"current_asset": "data/primary.jsonl",
                "reviewed_source_key_sha256s": ["A" * 64, "B" * 64],
                "source_key_sha256s": ["b" * 64]}],
            "explicit_dependency_edges": [{"source_key_sha256": "e" * 64}],
        }}
        original = copy.deepcopy(record)
        self.assertEqual(delta._declared_revision_use_locations(record), {
            ("data/primary.jsonl", "B" * 64), ("data/primary.jsonl", "E" * 64),
            ("data/additional.jsonl", "C" * 64), ("data/shared.jsonl", "D" * 64),
        })
        self.assertEqual(record, original)

    def test_nonlocal_case_variants_identify_the_same_affected_consumer(self):
        def locations(key):
            return delta._declared_revision_use_locations({"actual_uses": {
                "additional_current_source_asset": "data/shared.jsonl",
                "additional_source_key_sha256s": [key],
            }})
        self.assertEqual(locations("a" * 64), locations("A" * 64))
        self.assertTrue(locations("a" * 64).intersection({("data/shared.jsonl", "A" * 64)}))

    def test_local_keys_remain_case_sensitive_even_when_they_look_like_hashes(self):
        selected = delta._declared_revision_use_locations({"actual_uses": {
            "current_cultural_transfer_successor": {
                "current_asset_local_path": "data/local.jsonl",
                "local_use_keys": ["Local-1", "local-1", "a" * 64],
            },
        }})
        self.assertEqual(selected, {("data/local.jsonl", key) for key in ("Local-1", "local-1", "a" * 64)})
        self.assertNotIn(("data/local.jsonl", "A" * 64), selected)


if __name__ == "__main__":
    unittest.main()
