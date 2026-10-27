"""Exact current-use routing only; temporary bytes confer no acceptance."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class CurrentItemUseDomainTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.serial = 0
        self.owner = "NOM-A"
        self.primary, self.additional = "data/primary.jsonl", "data/additional.jsonl"
        self.shared, self.local = "data/shared.jsonl", "data/local.jsonl"
        self.edge = {"source_key_sha256": "B" * 64, "json_pointer": "/payload/dependencies/0",
                     "edge_type": "explicit-dependency-not-owner"}
        self.primary_row = {"association": {"source_key_sha256": "A" * 64,
                                            "linked_item_ids": [self.owner]},
                            "current_projection": {"associated_item_ids": [self.owner],
                                                   "conditions": ["speaker only", "not narrator"]},
                            "explicit_dependency_edges": []}
        self.dependency_row = {"association": {"source_key_sha256": "B" * 64,
                                               "linked_item_ids": ["NOM-B"]},
                               "current_projection": {"associated_item_ids": ["NOM-B"]},
                               "explicit_dependency_edges": [{**self.edge, "item_id": self.owner}]}
        self.shared_row = {"related_items": [self.owner, "NOM-B"],
                           "source": {"path": "history/uses.tsv", "sha256": "F" * 64, "line_1_based": 2},
                           "before_original_BU_record": {"voice": "speaker", "text": "original"},
                           "after_effective_record": {"voice": "speaker", "text": "current",
                                                      "conditions": ["only this branch", "not identity"]},
                           "component": "shared interface, not direct ownership"}
        self.aggregate = {"source_key_sha256": "D" * 64, "linked_item_ids": [],
                          "interface_related_item_ids": list(self.shared_row["related_items"]),
                          "original_source": copy.deepcopy(self.shared_row["source"]),
                          "full_locked_handoff_record": copy.deepcopy(self.shared_row),
                          "current_projection": copy.deepcopy(self.shared_row["after_effective_record"])}
        self.additional_row = {"source_key_sha256": "C" * 64, "linked_item_ids": [self.owner],
                               "current_projection": {"conditions": ["whole interpretation retained"]}}
        text = "完整原句"
        self.local_row = {"item_id": self.owner, "local_use_key": "LOCAL-1", "full_zh_critical": text,
                          "critical_text_sha256": pipeline.sha256_bytes(text.encode()),
                          "span_zero_based_half_open": [0, 2], "consumed_zh": text[:2],
                          "voice_and_conditions": "character utterance; not narrator certainty",
                          "after_english": "complete"}
        self.files = {self.primary: [self.primary_row, self.dependency_row],
                      self.additional: [self.additional_row, self.aggregate],
                      self.shared: [self.shared_row], self.local: [self.local_row]}
        self.uses = {"current_use_asset": self.primary, "source_key_sha256s": ["A" * 64],
                     "additional_current_source_asset": self.additional,
                     "additional_source_key_sha256s": ["C" * 64],
                     "shared_root_component_asset": self.shared,
                     "shared_root_interface_source_keys": ["D" * 64],
                     "current_cultural_transfer_successor": {
                         "current_asset_local_path": self.local, "local_use_keys": ["LOCAL-1"]},
                     "explicit_dependency_edges": [self.edge]}

    def fixture(self, files=None, uses=None):
        self.serial += 1
        refs, bindings = [], []
        for name, records in (self.files if files is None else files).items():
            raw = b"".join(json.dumps(row, ensure_ascii=False).encode() + b"\n" for row in records)
            storage = f"build/frozen-{self.serial}/{name}"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            digest = pipeline.sha256_bytes(raw)
            refs.append({"path": name, "storage_path": storage, "sha256": digest})
            bindings.append({"path": name, "sha256": digest, "bytes": len(raw)})
        item = {"item_id": self.owner, "bindings": bindings,
                "item_record": {"item_id": self.owner, "actual_uses": copy.deepcopy(
                    self.uses if uses is None else uses)}}
        return delta.PinnedEditorialView(self.root, refs), item

    def select(self, files=None, uses=None):
        view, item = self.fixture(files, uses)
        return pipeline.select_current_item_use_domains(view, item)

    def test_all_five_domains_keep_complete_conditions_and_dependency_is_not_owner(self):
        domains = {row["kind"]: row for row in self.select()}
        self.assertEqual(set(domains), {"primary", "additional", "shared-root", "local", "dependency"})
        for kind, original in [("primary", self.primary_row), ("additional", self.additional_row),
                               ("shared-root", self.shared_row), ("local", self.local_row),
                               ("dependency", self.dependency_row)]:
            self.assertEqual(domains[kind]["records"], [original])
        self.assertEqual(domains["dependency"]["records"][0]["current_projection"]["associated_item_ids"], ["NOM-B"])
        mirror = domains["shared-root"]["mirrors"][0]
        self.assertEqual(mirror["key"], "D" * 64)
        self.assertEqual(mirror["record"], self.aggregate)
        self.assertEqual(mirror["projection_pointer"], "/current_projection")
        self.assertEqual(mirror["source_projection_pointer"], "/after_effective_record")

    def test_same_record_can_have_primary_and_dependency_roles(self):
        files, uses = copy.deepcopy(self.files), copy.deepcopy(self.uses)
        edge = {**self.edge, "source_key_sha256": "A" * 64}
        files[self.primary][0]["explicit_dependency_edges"] = [{**edge, "item_id": self.owner}]
        uses["explicit_dependency_edges"].append(edge)
        domains = {row["kind"]: row for row in self.select(files, uses)}
        self.assertEqual(domains["dependency"]["keys"], ["B" * 64, "A" * 64])
        self.assertEqual(domains["primary"]["records"][0], domains["dependency"]["records"][1])

    def test_empty_domains_verify_relations_and_allow_other_items_package_attachments(self):
        uses = copy.deepcopy(self.uses)
        for key in ("source_key_sha256s", "additional_source_key_sha256s", "shared_root_interface_source_keys", "explicit_dependency_edges"):
            uses[key] = []
        uses["current_cultural_transfer_successor"]["local_use_keys"] = []
        self.assertEqual(self.select({name: [] for name in self.files}, uses), [])
        other = {self.primary: [{"association": {"source_key_sha256": "A" * 64},
                                 "current_projection": {"associated_item_ids": ["NOM-B"]}}],
                 self.additional: [{"source_key_sha256": "C" * 64, "linked_item_ids": ["NOM-B"]}],
                 self.shared: [{"related_items": ["NOM-B"]}],
                 self.local: [{"item_id": "NOM-B", "local_use_key": "OTHER-LOCAL"}]}
        self.assertEqual(self.select(other, uses), [])

    def test_missing_key_declarations_are_not_empty_domains(self):
        for field in ("source_key_sha256s", "additional_source_key_sha256s", "shared_root_interface_source_keys"):
            with self.subTest(field=field):
                uses = copy.deepcopy(self.uses)
                del uses[field]
                with self.assertRaisesRegex(pipeline.PipelineError, "requires both"):
                    self.select(uses=uses)
        uses = copy.deepcopy(self.uses)
        del uses["current_cultural_transfer_successor"]["local_use_keys"]
        with self.assertRaisesRegex(pipeline.PipelineError, "explicit key list"):
            self.select(uses=uses)

    def test_false_empty_declarations_reject_each_actual_relation(self):
        fields = {"primary": "source_key_sha256s", "additional": "additional_source_key_sha256s",
                  "shared-root": "shared_root_interface_source_keys", "dependency": "explicit_dependency_edges"}
        for kind, field in fields.items():
            with self.subTest(kind=kind):
                uses = copy.deepcopy(self.uses)
                uses[field] = []
                with self.assertRaisesRegex(pipeline.PipelineError, "empty " + kind):
                    self.select(uses=uses)
        uses = copy.deepcopy(self.uses)
        uses["current_cultural_transfer_successor"]["local_use_keys"] = []
        with self.assertRaisesRegex(pipeline.PipelineError, "empty local"):
            self.select(uses=uses)

    def test_shared_successor_updates_mirror_but_never_rewrites_original_handoff(self):
        files = copy.deepcopy(self.files)
        after = {**self.shared_row["after_effective_record"], "text": "reviewed successor"}
        files[self.shared][0]["after_effective_record"] = after
        files[self.additional][1]["current_projection"] = after
        shared = next(row for row in self.select(files) if row["kind"] == "shared-root")
        self.assertEqual(shared["records"][0]["after_effective_record"], after)
        self.assertEqual(shared["mirrors"][0]["record"]["full_locked_handoff_record"], self.shared_row)

    def test_dependency_duplicate_does_not_hide_an_omitted_second_relation(self):
        files, uses = copy.deepcopy(self.files), copy.deepcopy(self.uses)
        second = {**self.edge, "json_pointer": "/payload/dependencies/1"}
        files[self.primary][1]["explicit_dependency_edges"].append({**second, "item_id": self.owner})
        uses["explicit_dependency_edges"].append(copy.deepcopy(self.edge))
        with self.assertRaisesRegex(pipeline.PipelineError, "unique explicit current relation"):
            self.select(files, uses)

    def test_nonempty_primary_additional_and_local_domains_cannot_omit_explicit_relations(self):
        for kind, asset, original, field in [
                ("primary", self.primary, self.primary_row, "source_key_sha256"),
                ("additional", self.additional, self.additional_row, "source_key_sha256"),
                ("local", self.local, self.local_row, "local_use_key")]:
            with self.subTest(kind=kind):
                files = copy.deepcopy(self.files)
                extra = copy.deepcopy(original)
                if kind == "primary":
                    extra["association"][field] = "E" * 64
                else:
                    extra[field] = "EXTRA-LOCAL" if kind == "local" else "E" * 64
                files[asset].append(extra)
                with self.assertRaisesRegex(pipeline.PipelineError, kind + " domain"):
                    self.select(files)

    def test_indexes_parse_each_pinned_asset_once_without_leaking_mutation(self):
        view, item = self.fixture()
        with mock.patch.object(view, "read_jsonl", wraps=view.read_jsonl) as read:
            first = pipeline.select_current_item_use_domains(view, item)
            first[0]["records"][0]["current_projection"]["conditions"].clear()
            second = pipeline.select_current_item_use_domains(view, item)
        self.assertEqual(len(read.call_args_list), len(self.files))
        self.assertEqual(second[0]["records"][0], self.primary_row)

    def test_route_authority_metadata_is_preserved_not_promoted_to_dependency_owner(self):
        files = copy.deepcopy(self.files)
        authority = {"kind": "same-original-P-current-route-successor",
                     "semantic_target_item_ids": [self.owner], "source_key_sha256": "A" * 64,
                     "raw_history_rule": "retain original authority and bytes"}
        files[self.primary][0]["explicit_dependency_edges"].append(authority)
        domains = {row["kind"]: row for row in self.select(files)}
        self.assertEqual(domains["dependency"]["keys"], ["B" * 64])
        self.assertIn(authority, domains["primary"]["records"][0]["explicit_dependency_edges"])

    def test_hash_key_case_is_canonical_without_rewriting_original_records_or_local_keys(self):
        files, uses = copy.deepcopy(self.files), copy.deepcopy(self.uses)
        files[self.primary][0]["association"]["source_key_sha256"] = "a" * 64
        files[self.primary][1]["association"]["source_key_sha256"] = "b" * 64
        files[self.primary][1]["explicit_dependency_edges"][0]["source_key_sha256"] = "b" * 64
        uses["source_key_sha256s"] = ["a" * 64]
        uses["explicit_dependency_edges"][0]["source_key_sha256"] = "b" * 64
        files[self.local][0]["local_use_key"] = "Case-sensitive"
        uses["current_cultural_transfer_successor"]["local_use_keys"] = ["Case-sensitive"]
        domains = {row["kind"]: row for row in self.select(files, uses)}
        self.assertEqual(domains["primary"]["keys"], ["A" * 64])
        self.assertEqual(domains["dependency"]["keys"], ["B" * 64])
        self.assertEqual(domains["primary"]["records"][0]["association"]["source_key_sha256"], "a" * 64)
        self.assertEqual(domains["local"]["keys"], ["Case-sensitive"])

    def test_identical_multi_role_bindings_are_not_new_dependencies_but_conflicts_reject(self):
        view, item = self.fixture()
        item["bindings"].append({**item["bindings"][0], "field": "second-existing-role"})
        self.assertEqual(len(pipeline.select_current_item_use_domains(view, item)), 5)
        item["bindings"][-1]["bytes"] += 1
        with self.assertRaisesRegex(pipeline.PipelineError, "dependency bytes disagree"):
            pipeline.select_current_item_use_domains(view, item)

    def test_explicit_empty_local_may_use_global_frozen_payload_without_redundant_item_binding(self):
        files, uses = copy.deepcopy(self.files), copy.deepcopy(self.uses)
        files[self.local][0]["item_id"] = "NOM-B"
        uses["current_cultural_transfer_successor"]["local_use_keys"] = []
        view, item = self.fixture(files, uses)
        item["bindings"] = [ref for ref in item["bindings"] if ref["path"] != self.local]
        self.assertNotIn("local", [row["kind"] for row in pipeline.select_current_item_use_domains(view, item)])
        item["item_record"]["actual_uses"]["current_cultural_transfer_successor"]["local_use_keys"] = ["LOCAL-1"]
        with self.assertRaisesRegex(pipeline.PipelineError, "exact dependency binding"):
            pipeline.select_current_item_use_domains(view, item)
        item["item_record"]["actual_uses"]["current_cultural_transfer_successor"]["local_use_keys"] = []
        missing = delta.PinnedEditorialView(self.root, [
            {"path": path, "storage_path": storage, "sha256": digest}
            for path, (storage, digest) in view._entries.items() if path != self.local])
        with self.assertRaisesRegex(pipeline.PipelineError, "exact dependency binding"):
            pipeline.select_current_item_use_domains(missing, item)
        files[self.local][0]["item_id"] = self.owner
        contradictory, item = self.fixture(files, uses)
        item["bindings"] = [ref for ref in item["bindings"] if ref["path"] != self.local]
        with self.assertRaisesRegex(pipeline.PipelineError, "empty local"):
            pipeline.select_current_item_use_domains(contradictory, item)

    def test_shared_missing_ambiguous_or_drifted_mapping_rejects(self):
        for change in ("source", "before", "mirror", "missing", "duplicate", "unlisted"):
            with self.subTest(change=change):
                files = copy.deepcopy(self.files)
                if change == "source":
                    files[self.shared][0]["source"]["line_1_based"] = 3
                elif change == "before":
                    files[self.shared][0]["before_original_BU_record"]["text"] = "changed history"
                elif change == "mirror":
                    files[self.additional][1]["current_projection"]["conditions"] = []
                elif change == "missing":
                    files[self.additional].pop()
                elif change == "duplicate":
                    files[self.additional].append(copy.deepcopy(self.aggregate))
                else:
                    second = copy.deepcopy(self.shared_row)
                    second["source"]["line_1_based"] = 3
                    files[self.shared].append(second)
                with self.assertRaises(pipeline.PipelineError):
                    self.select(files)

    def test_cross_asset_reviewed_routing_uses_current_ids_not_historical_owner(self):
        old, new = "data/old.jsonl", "data/new.jsonl"
        files = {old: [{"association": {"source_key_sha256": "A" * 64, "linked_item_ids": [self.owner]},
                        "current_projection": {"associated_item_ids": ["NOM-B"]}}],
                 new: [{"association": {"source_key_sha256": "B" * 64},
                        "current_projection": {"associated_item_ids": [self.owner]}}]}
        uses = {"current_use_asset": old, "source_key_sha256s": ["A" * 64],
                "current_reviewed_use_assets": [
                    {"current_asset": old, "source_key_sha256s": [], "reviewed_source_key_sha256s": ["A" * 64]},
                    {"current_asset": new, "source_key_sha256s": ["B" * 64], "reviewed_source_key_sha256s": ["B" * 64]}]}
        self.assertEqual([(row["kind"], row["current_asset"], row["keys"]) for row in self.select(files, uses)],
                         [("primary", new, ["B" * 64])])

    def test_binding_hash_size_missing_dependency_and_mutation_are_isolated(self):
        for change in ("hash", "size", "missing"):
            with self.subTest(change=change):
                view, item = self.fixture()
                if change == "hash":
                    item["bindings"][0]["sha256"] = "0" * 64
                elif change == "size":
                    item["bindings"][0]["bytes"] += 1
                else:
                    item["bindings"].pop(0)
                with self.assertRaises(pipeline.PipelineError):
                    pipeline.select_current_item_use_domains(view, item)
        view, item = self.fixture()
        allowed = {(self.root / storage).resolve() for storage, _ in view._entries.values()}
        original = Path.read_bytes
        def guarded(path):
            self.assertIn(path.resolve(), allowed)
            return original(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            result = pipeline.select_current_item_use_domains(view, item)
            view.verify()
        result[0]["records"][0]["current_projection"]["conditions"].clear()
        result[2]["mirrors"][0]["record"]["full_locked_handoff_record"].clear()
        again = pipeline.select_current_item_use_domains(view, item)
        self.assertEqual(again[0]["records"][0], self.primary_row)
        self.assertEqual(again[2]["mirrors"][0]["record"]["full_locked_handoff_record"], self.shared_row)


if __name__ == "__main__":
    unittest.main()
