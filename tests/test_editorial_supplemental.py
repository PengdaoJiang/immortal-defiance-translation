"""Complete local-use/source inheritance, without literary re-adjudication."""
import copy
import unittest

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_current_consumers as fixture


class EditorialSupplementalTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.EditorialCurrentConsumerTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.use_path = "build/original/actual-use-successors.jsonl"
        self.source_path = "build/original/sources.json"
        self.read_path = "build/original/source-read-locks.json"
        self.text = "传闻天尊曾来。"
        self.use = {"local_use_key": "LOCAL-1", "item_id": "NOM-1", "source_paragraph_id": "SU-1-P1",
                    "full_zh_critical": self.text, "critical_text_sha256": delta._sha(self.text.encode()),
                    "span_zero_based_half_open": [2, 4], "consumed_zh": "天尊", "after_english": "Celestial Venerable",
                    "voice_and_conditions": "Reported speech only; not narrator confirmation.",
                    "count_policy": "One nominal unit, not a sentence translation."}
        self.source = {"local_key": "SOURCE-1", "support": "Complete synthetic support.",
                       "limit": "Not a religious affiliation claim.", "url": "https://example.test/reference",
                       "accessed_at": "2026-10-19"}
        self.files = {self.use_path: delta._encoded(self.use) + b"\n",
                      self.source_path: delta._encoded([self.source]),
                      self.read_path: delta._encoded({"paragraph_manifest": "build/original/paragraphs.jsonl",
                                                      "sha256": "F" * 64,
                                                      "records": [{"paragraph_id": "SU-1-P1",
                                                                   "critical_sha256": self.use["critical_text_sha256"]}]})}
        self.item = {"item_id": "NOM-1", "bindings": [], "item_record": {
            "item_id": "NOM-1", "n2_correspondence": {"source_local_keys": ["SOURCE-1"]},
            "actual_uses": {"historical_condition": "Keep unchanged", "current_cultural_transfer_successor": {
                "current_asset_local_path": self.use_path, "item_selector": "NOM-1",
                "local_use_keys": ["LOCAL-1"], "inherit_existing_assets_and_raw": True}}}}

    def prepare(self, *, paragraph_raw=None, extra_items=(), mutate_chain=None, mutate_baseline=None):
        view = self.fx.view(self.files)
        manifest = delta._encoded({"source_critical_sha256": delta._sha(self.text.encode())})
        manifest_path = "data/nomenclature/manifest.json"
        chain = {"scope": ["NOM-1"], "evidence_view": view,
                 "producer_input_files": [{"path": manifest_path, "sha256": delta._sha(manifest)},
                                          {"path": "build/original/paragraphs.jsonl", "sha256": "F" * 64}],
                 "producer_outputs": [{"path": path, "sha256": delta._sha(raw), "bytes": len(raw)}
                                      for path, raw in self.files.items()]}
        chain["bindings"] = [{"path": name, "storage_path": storage, "sha256": digest}
                             for name, (storage, digest) in view._entries.items()]
        if paragraph_raw is not None:
            name = "build/manifests/paragraphs.jsonl"
            self.fx.write(name, paragraph_raw)
            chain["producer_input_files"].append({"path": name, "sha256": delta._sha(paragraph_raw),
                                                   "bytes": len(paragraph_raw)})
        chain["scope"].extend(item["item_id"] for item in extra_items)
        if mutate_chain is not None:
            mutate_chain(chain)
        self.last_chain = chain
        supplemental = delta.read_reviewed_supplemental_payload(chain)
        baseline_files = self.fx.current_files()
        baseline_files["build/zh-critical.txt"] = self.text.encode()
        items = {"schema": "editorial-effective-items-v1", "items": copy.deepcopy([self.item, *extra_items])}
        baseline = {"current_view": self.fx.view(baseline_files),
                    "evidence_view": self.fx.view({manifest_path: manifest})}
        if mutate_baseline is not None:
            mutate_baseline(baseline)
        binding = delta.bind_reviewed_supplemental_payload(baseline, chain, items, supplemental)
        items["local_successors"] = [{"scope": chain["scope"], "reports": [],
                                     "adjudication_text": "Complete A qualification stays with the use.",
                                     "supplemental": binding}]
        current = {**baseline_files, **supplemental["files"],
                   "data/editorial/effective-items.json": delta._encoded(items)}
        return current, items, binding

    def test_all_use_source_conditions_and_original_keys_reach_consumer(self):
        current, items, binding = self.prepare()
        view = self.fx.view(current)
        consumed = pipeline.load_editorial_current_inputs(view, translation_members=[], metadata_present=False)
        payload = consumed["local_successor_payloads"][0]
        self.assertEqual(payload["uses"], [self.use])
        self.assertEqual(payload["sources"], [self.source])
        self.assertIn("Complete A qualification", payload["adjudication_text"])
        self.assertEqual(binding["counts"], {"uses": 1, "sources": 1, "renderings": 0})
        self.assertEqual(items["items"][0]["item_record"], self.item["item_record"])
        self.assertEqual(pipeline.select_current_local_uses(view, self.use_path, "NOM-1", ["LOCAL-1"]), [self.use])
        self.assertFalse(consumed["formal_acceptance"])

    def test_missing_source_key_or_owner_use_is_not_silently_omitted(self):
        for field in ("source", "use"):
            original = copy.deepcopy(self.item)
            if field == "source":
                self.item["item_record"]["n2_correspondence"]["source_local_keys"] = ["MISSING"]
            else:
                self.item["item_record"]["actual_uses"]["current_cultural_transfer_successor"]["local_use_keys"] = []
            with self.subTest(field=field), self.assertRaises(delta.EditorialDeltaError):
                self.prepare()
            self.item = original

    def test_bad_span_conditions_or_source_reading_is_rejected(self):
        for field, value in (("span_zero_based_half_open", [0, 2]), ("voice_and_conditions", ""),
                             ("source_paragraph_id", "OTHER")):
            row = {**self.use, field: value}
            self.files[self.use_path] = delta._encoded(row) + b"\n"
            with self.subTest(field=field), self.assertRaises(delta.EditorialDeltaError):
                self.prepare()

    def test_current_source_change_and_wrong_owner_prevent_consumption(self):
        current, _, _ = self.prepare()
        view = self.fx.view(current)
        with self.assertRaisesRegex(pipeline.PipelineError, "another object"):
            pipeline.select_current_local_uses(view, self.use_path, "NOM-OTHER", ["LOCAL-1"])
        current["build/zh-critical.txt"] += b"changed"
        with self.assertRaisesRegex(pipeline.PipelineError, "source dependency is stale"):
            pipeline.load_editorial_current_inputs(self.fx.view(current), translation_members=[], metadata_present=False)

    def test_old_reading_cannot_be_relabelled_as_a_new_current_source(self):
        from unittest import mock
        original = delta.bind_reviewed_supplemental_payload

        def changed_source(baseline, *args):
            baseline["current_view"] = self.fx.view({"build/zh-critical.txt": "完全不同的原文。".encode()})
            return original(baseline, *args)

        with mock.patch.object(delta, "bind_reviewed_supplemental_payload", side_effect=changed_source):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "different current source version"):
                self.prepare()

    def test_reading_manifest_must_be_the_same_exact_input_P_recorded(self):
        self.files[self.read_path] = delta._encoded({"paragraph_manifest": "wrong.jsonl", "sha256": "F" * 64,
                                                    "records": []})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "paragraph input lock"):
            self.prepare()

    def test_missing_hash_is_not_a_matching_source_identity(self):
        reading = {"paragraph_manifest": "build/original/paragraphs.jsonl", "sha256": None, "records": []}
        self.files[self.read_path] = delta._encoded(reading)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "paragraph input lock"):
            self.prepare()

    def test_unique_selection_order_is_not_forced_to_physical_file_order(self):
        second = {**self.use, "local_use_key": "LOCAL-2"}
        self.files[self.use_path] += delta._encoded(second) + b"\n"
        self.item["item_record"]["actual_uses"]["current_cultural_transfer_successor"]["local_use_keys"] = ["LOCAL-2", "LOCAL-1"]
        current, _, _ = self.prepare()
        result = pipeline.select_current_local_uses(self.fx.view(current), self.use_path, "NOM-1", ["LOCAL-2", "LOCAL-1"])
        self.assertEqual(result, [second, self.use])

    def test_bound_asset_drift_or_missing_asset_never_falls_back(self):
        current, _, _ = self.prepare()
        current[self.source_path] += b" "
        with self.assertRaisesRegex(pipeline.PipelineError, "differs"):
            pipeline.load_editorial_current_inputs(self.fx.view(current), translation_members=[], metadata_present=False)
        del current[self.source_path]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            pipeline.load_editorial_current_inputs(self.fx.view(current), translation_members=[], metadata_present=False)

    def test_sources_document_envelope_keeps_original_bytes_and_complete_source_rows(self):
        envelope = {"producer_task_id": "/root/isolated_producer", "sources": [self.source],
                    "limits": {"scope": "component correspondence only", "no_claim": ["whole fictional title"]}}
        original = delta._encoded(envelope) + b"\r\n"
        self.files[self.source_path] = original
        current, _, binding = self.prepare()
        view = self.fx.view(current)
        consumed = pipeline.load_editorial_current_inputs(view, translation_members=[], metadata_present=False)
        self.assertEqual(consumed["local_successor_payloads"][0]["sources"], [self.source])
        self.assertEqual(view.read_json(self.source_path), envelope)
        self.assertEqual(view.read_bytes(self.source_path), original)
        self.assertEqual(self.files[self.source_path], original)
        self.assertEqual(binding["counts"]["sources"], 1)
        for malformed in ({"sources": {}}, {"producer_task_id": "/root/isolated_producer"}):
            with self.subTest(envelope=malformed):
                self.files[self.source_path] = delta._encoded(malformed)
                with self.assertRaisesRegex(delta.EditorialDeltaError, "complete records"):
                    self.prepare()

    def test_explicit_empty_keys_inherit_only_when_no_rows_belong_to_that_owner(self):
        retained = copy.deepcopy(self.item)
        retained["item_id"] = retained["item_record"]["item_id"] = "NOM-RETAINED"
        directive = retained["item_record"]["actual_uses"]["current_cultural_transfer_successor"]
        directive.update(item_selector="NOM-RETAINED", local_use_keys=[])
        current, items, _ = self.prepare(extra_items=[retained])
        view = self.fx.view(current)
        consumed = pipeline.load_editorial_current_inputs(view, translation_members=[], metadata_present=False)
        self.assertEqual(consumed["local_successor_payloads"][0]["uses"], [self.use])
        self.assertEqual(items["items"][1]["item_record"], retained["item_record"])
        self.assertNotIn(self.use_path, {ref["path"] for ref in items["items"][1]["bindings"]})
        for key, value in (("inherit_existing_assets_and_raw", False), ("item_selector", "OTHER"),
                           ("local_use_keys", ["MISSING"])):
            bad = copy.deepcopy(retained)
            bad["item_record"]["actual_uses"]["current_cultural_transfer_successor"][key] = value
            with self.subTest(field=key), self.assertRaisesRegex(delta.EditorialDeltaError, "missing reviewed local uses"):
                self.prepare(extra_items=[bad])
        self.files[self.use_path] += delta._encoded({**self.use, "item_id": "NOM-RETAINED",
                                                    "local_use_key": "RETAINED-ACTUAL-ROW"}) + b"\n"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "completely bound"):
            self.prepare(extra_items=[retained])

    def test_consumer_rechecks_empty_inheritance_instead_of_silently_skipping_rows(self):
        current, items, _ = self.prepare()
        for field, value in (("local_use_keys", []), ("inherit_existing_assets_and_raw", False)):
            bad = copy.deepcopy(items)
            directive = bad["items"][0]["item_record"]["actual_uses"]["current_cultural_transfer_successor"]
            directive.update(local_use_keys=[])
            directive[field] = value
            changed = {**current, "data/editorial/effective-items.json": delta._encoded(bad)}
            with self.subTest(field=field), self.assertRaisesRegex(pipeline.PipelineError, "empty local-use inheritance"):
                pipeline.load_editorial_current_inputs(self.fx.view(changed), translation_members=[], metadata_present=False)

    def test_exact_P_input_paragraphs_can_prove_sources_without_fabricating_a_reading_record(self):
        del self.files[self.read_path]
        paragraph = {"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                     "critical_sha256": self.use["critical_text_sha256"], "source_line": 1}
        raw = delta._encoded(paragraph) + b"\n"
        current, _, binding = self.prepare(paragraph_raw=raw)
        self.assertIsNone(binding["source_read_record"])
        self.assertEqual(binding["source_paragraph_manifest"], {
            "path": "build/manifests/paragraphs.jsonl", "sha256": delta._sha(raw), "bytes": len(raw)})
        self.assertIn({"path": "build/manifests/paragraphs.jsonl",
                       "storage_path": "build/manifests/paragraphs.jsonl", "sha256": delta._sha(raw)},
                      self.last_chain["bindings"])
        self.assertEqual(self.last_chain["evidence_view"].read_bytes("build/manifests/paragraphs.jsonl"), raw)
        self.assertNotIn(self.read_path, current)
        self.assertNotIn("build/manifests/paragraphs.jsonl", current)
        consumed = pipeline.load_editorial_current_inputs(self.fx.view(current), translation_members=[], metadata_present=False)
        self.assertEqual(consumed["local_successor_payloads"][0]["uses"], [self.use])
        self.assertFalse(consumed["formal_acceptance"])
        self.assertFalse(consumed["publishable"])

    def test_missing_or_changed_P_paragraph_lock_is_not_replaced_by_current_text(self):
        del self.files[self.read_path]
        paragraph = {"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                     "critical_sha256": self.use["critical_text_sha256"]}
        raw = delta._encoded(paragraph) + b"\n"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "reading record or locked paragraph manifest"):
            self.prepare()

        def wrong_lock(chain):
            chain["producer_input_files"][-1]["sha256"] = "F" * 64

        def drift(chain):
            self.fx.write("build/manifests/paragraphs.jsonl", raw + b" ")

        for label, mutate in (("wrong_hash", wrong_lock), ("changed_bytes", drift)):
            with self.subTest(case=label), self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                self.prepare(paragraph_raw=raw, mutate_chain=mutate)

    def test_locked_paragraph_input_still_requires_unique_ID_full_text_and_self_hash(self):
        del self.files[self.read_path]
        paragraph = {"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                     "critical_sha256": self.use["critical_text_sha256"]}
        other = "不同的源段。"
        cases = {
            "duplicate": [paragraph, paragraph],
            "wrong_self_hash": [{**paragraph, "critical_sha256": "F" * 64}],
            "different_text": [{**paragraph, "zh_critical": other, "critical_sha256": delta._sha(other.encode())}],
            "different_ID": [{**paragraph, "paragraph_id": "OTHER"}],
        }
        for label, records in cases.items():
            with self.subTest(case=label), self.assertRaises(delta.EditorialDeltaError):
                self.prepare(paragraph_raw=b"".join(delta._encoded(row) + b"\n" for row in records))

    def test_existing_invalid_source_read_record_does_not_fall_through_to_paragraph_cache(self):
        self.files[self.read_path] = delta._encoded({"paragraph_manifest": "wrong.jsonl", "sha256": "F" * 64,
                                                    "records": []})
        paragraph = {"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                     "critical_sha256": self.use["critical_text_sha256"]}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "paragraph input lock"):
            self.prepare(paragraph_raw=delta._encoded(paragraph) + b"\n")

    def test_parent_frozen_paragraph_evidence_survives_active_cache_reserialization(self):
        import json

        del self.files[self.read_path]
        name = "build/manifests/paragraphs.jsonl"
        paragraph = {"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                     "critical_sha256": self.use["critical_text_sha256"]}
        raw = delta._encoded(paragraph) + b"\n"
        rebuilt = (json.dumps(paragraph, ensure_ascii=False, sort_keys=True) + "\r\n").encode()
        self.assertNotEqual(delta._sha(raw), delta._sha(rebuilt))
        self.assertEqual(delta._json(raw), delta._json(rebuilt))
        store = self.fx.root / "build/isolated-frozen-evidence"
        staged = delta.stage_editorial_version(self.fx.root, store, {"purpose": "test byte storage only"}, {name: raw})
        frozen = delta._read_editorial_version(self.fx.root, store, staged)["logical_bindings"][0]

        def inherit(baseline):
            previous = baseline["evidence_view"]
            bindings = [{"path": path, "storage_path": storage_path, "sha256": digest}
                        for path, (storage_path, digest) in previous._entries.items()]
            baseline["evidence_view"] = delta.PinnedEditorialView(self.fx.root, [*bindings, frozen])
            self.fx.write(name, rebuilt)

        current, _, binding = self.prepare(paragraph_raw=raw, mutate_baseline=inherit)
        self.assertIn(frozen, self.last_chain["bindings"])
        self.assertEqual(self.last_chain["evidence_view"].read_bytes(name), raw)
        self.assertEqual((self.fx.root / name).read_bytes(), rebuilt)
        self.assertEqual(binding["source_paragraph_manifest"]["sha256"], delta._sha(raw))
        self.assertIsNone(binding["source_read_record"])
        self.assertFalse((store / "current.json").exists())
        consumed = pipeline.load_editorial_current_inputs(self.fx.view(current), translation_members=[], metadata_present=False)
        self.assertEqual(consumed["local_successor_payloads"][0]["uses"], [self.use])
        self.assertFalse(consumed["formal_acceptance"])

    def test_corrupted_parent_frozen_bytes_never_fall_back_to_valid_active_cache(self):
        del self.files[self.read_path]
        name = "build/manifests/paragraphs.jsonl"
        raw = delta._encoded({"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                              "critical_sha256": self.use["critical_text_sha256"]}) + b"\n"
        store = self.fx.root / "build/isolated-corrupted-evidence"
        staged = delta.stage_editorial_version(self.fx.root, store, {"purpose": "test byte storage only"}, {name: raw})
        frozen = delta._read_editorial_version(self.fx.root, store, staged)["logical_bindings"][0]

        def corrupt(baseline):
            previous = baseline["evidence_view"]
            bindings = [{"path": path, "storage_path": storage_path, "sha256": digest}
                        for path, (storage_path, digest) in previous._entries.items()]
            parent = delta.PinnedEditorialView(self.fx.root, [*bindings, frozen])
            self.assertEqual(parent.read_bytes(name), raw)  # Cached valid bytes must not hide later damage.
            baseline["evidence_view"] = parent
            self.fx.write(frozen["storage_path"], b"corrupted frozen evidence")

        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.prepare(paragraph_raw=raw, mutate_baseline=corrupt)
        self.assertEqual((self.fx.root / name).read_bytes(), raw)
        self.assertFalse((store / "current.json").exists())

    def test_parent_paragraph_identity_must_match_P_even_when_active_cache_matches(self):
        del self.files[self.read_path]
        name = "build/manifests/paragraphs.jsonl"
        raw = delta._encoded({"paragraph_id": self.use["source_paragraph_id"], "zh_critical": self.text,
                              "critical_sha256": self.use["critical_text_sha256"]}) + b"\n"

        def conflicting_parent(baseline):
            previous = baseline["evidence_view"]
            bindings = [{"path": path, "storage_path": storage, "sha256": digest}
                        for path, (storage, digest) in previous._entries.items()]
            alternate = self.fx.view({name: raw + b"\n"})
            storage, digest = alternate._entries[name]
            baseline["evidence_view"] = delta.PinnedEditorialView(self.fx.root, [
                *bindings, {"path": name, "storage_path": storage, "sha256": digest}])

        with self.assertRaisesRegex(delta.EditorialDeltaError, "differs from P's original input lock"):
            self.prepare(paragraph_raw=raw, mutate_baseline=conflicting_parent)

    def test_binding_merge_allows_storage_relocation_but_not_a_new_content_identity(self):
        live = {"path": "build/manifests/paragraphs.jsonl", "storage_path": "build/manifests/paragraphs.jsonl",
                "sha256": "A" * 64}
        frozen = {**live, "storage_path": "build/isolated/versions/old/files/000001.blob"}
        relocated = {**frozen, "storage_path": "build/isolated/versions/new/files/000001.blob"}
        for groups in (([live], [frozen]), ([frozen], [live]), ([frozen], [relocated]),
                       ([frozen], [{**live, "sha256": live["sha256"].lower()}])):
            with self.subTest(groups=groups):
                result = delta._merge_exact_bindings(*groups)
                self.assertEqual(result, [frozen])
                self.assertIsNot(result[0], frozen)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting evidence bindings"):
            delta._merge_exact_bindings([frozen], [{**relocated, "sha256": "B" * 64}])


if __name__ == "__main__":
    unittest.main()
