"""Isolated end-to-end migration using real baseline and legacy-chain readers.

Fixtures are imported as modules, never as TestCase aliases to rediscover. No
acceptance result is mocked; only temporary synthetic evidence is signed.
"""
from __future__ import annotations

import copy
import csv
import io
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_baseline_inheritance as baseline_fixture
from tests import test_editorial_legacy_review_chain as legacy_fixture


class EditorialEffectiveVersionTests(unittest.TestCase):
    def setUp(self):
        self.base = baseline_fixture.EditorialBaselineInheritanceTests(methodName="runTest")
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)
        self.root = self.base.root
        self.store = self.root / "build/effective-version"
        self.table_path = "data/termbase/entities.tsv"
        header = pipeline.TERMBASE_TABLE_SCHEMAS["entities"]
        entity = {"entity_id": "ENT-ISOLATED", "zh_canonical": "合成名称", "category": "person",
                  "en_preferred": "Synthetic Name", "status": "approved",
                  "description": "Original description."}
        output = io.StringIO(newline="")
        writer = csv.writer(output, delimiter="\t", lineterminator="\r\n")
        writer.writerow(header)
        writer.writerow([entity.get(key, "") for key in header])
        second_entity = {**entity, "entity_id": "ENT-SECOND", "zh_canonical": "另一合成名称",
                         "en_preferred": "Second Synthetic Name", "description": "Second original description."}
        writer.writerow([second_entity.get(key, "") for key in header])
        self.table_ref = self.base.write(self.table_path, output.getvalue().encode())
        for locks in (self.base.formal, self.base.manifest["formal_projection_locks"]):
            next(row for row in locks if row["path"] == self.table_path).update(self.table_ref)

        # The second item's literary content is unchanged, but both items use
        # the same current carrier and must receive its changed byte identity.
        second = copy.deepcopy(self.base.package_document["item_records"][0])
        second["item_id"] = "NOM-000002"
        self.base.package_document["item_records"].append(second)
        self.second_carrier_document = copy.deepcopy(self.base.attachment_document)
        self.second_carrier_document["association"]["source_key_sha256"] = "B" * 64
        self.second_carrier_document["current_projection"]["reason"] = "Keep the second local interpretation."
        attachment = self.base.write(self.base.attachment_name, b"".join(
            delta._encoded(row) + b"\n" for row in (self.base.attachment_document, self.second_carrier_document)))
        self.base.package_document["attachments"][0].update(
            sha256=attachment["sha256"], bytes=len((self.root / self.base.attachment_name).read_bytes()))
        self.base.package["item_count"] = 2
        self.base.fx.documents["m3"]["item_count"] = 2
        self.base.sync_package()
        self.base.sync_controls()
        self.base.sync_project()
        self.old_producer = copy.deepcopy(self.base.package["producer"])
        self.item_id = self.base.package_document["item_records"][0]["item_id"]
        self.before_conditions = copy.deepcopy(self.base.package_document["item_records"][0]["conditions"])
        self.after_conditions = [*self.before_conditions, "Only character speech; never narrator assertion."]
        self.fields = [
            {"item_id": self.item_id, "document": self.old_producer["output_path"],
             "document_sha256": self.old_producer["output_sha256"],
             "pointer": "/item_records/0/conditions", "before": self.before_conditions,
             "after": self.after_conditions},
            {"item_id": self.item_id, "table": self.table_path, "row_key": {"entity_id": "ENT-ISOLATED"},
             "field": "description", "before": "Original description.", "after": "Refined description."},
        ]
        raw = (self.root / self.base.attachment_name).read_bytes()
        self.carriers = [{
            "item_id": self.item_id, "asset": self.base.attachment_name,
            "asset_sha256": delta._sha(raw), "line_1_based": 1,
            "raw_line_sha256": delta._sha(raw.splitlines()[0]),
            "pointer": "/current_cultural_transfer_successor", "before": None, "before_is_absent": True,
            "after": {"reason": "Complete synthetic successor reason.", "conditions": self.after_conditions,
                      "voice": "character", "exceptions": ["No doctrinal identity claim."]},
        }]
        self.chain = legacy_fixture.EditorialLegacyReviewChainTests(methodName="runTest")
        self.chain.root = self.root
        self.sign_legacy()
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}

    def sign_legacy(self, *, table_lock=True):
        """Use the existing chain fixture and sign this isolated payload in it."""
        field = self.base.write("build/current-change/exact-field-deltas.jsonl",
                                b"".join(delta._encoded(row) + b"\n" for row in self.fields))
        carrier = self.base.write("build/current-change/current-carrier-deltas.jsonl",
                                  b"".join(delta._encoded(row) + b"\n" for row in self.carriers))
        self.field_ref, self.carrier_ref = field, carrier

        def mutate(label, document):
            if label == "p-input":
                if table_lock:
                    document["files"].append(copy.deepcopy(self.table_ref))
                for name in (self.old_producer["output_path"], self.base.attachment_name):
                    raw = (self.root / name).read_bytes()
                    document["files"].append({"path": name, "sha256": delta._sha(raw), "bytes": len(raw)})
            elif label == "p-lock":
                document["files"] = [row for row in document["files"]
                                     if Path(row["path"]).name != "exact-field-deltas.jsonl"] + [field, carrier]
            elif label == "a-input":
                document["scope"] = [self.item_id]
        self.chain.build_chain(mutate)

    def initialize(self):
        return delta.initialize_reviewed_editorial_version(self.root, self.store, *self.chain.locks)

    def second_rows(self):
        """A separately reviewed package still locks the original shared files."""
        item = self.base.package_document["item_records"][1]
        after = [*item["conditions"], "Second character only; retain the first package."]
        fields = [
            {"item_id": item["item_id"], "document": self.old_producer["output_path"],
             "document_sha256": self.old_producer["output_sha256"],
             "pointer": "/item_records/1/conditions", "before": item["conditions"], "after": after},
            {"item_id": item["item_id"], "table": self.table_path, "row_key": {"entity_id": "ENT-SECOND"},
             "field": "description", "before": "Second original description.", "after": "Second refined description."},
        ]
        raw = self.originals[self.base.attachment_name]
        carriers = [{
            "item_id": item["item_id"], "asset": self.base.attachment_name,
            # The historical P input lock supplies the original whole-file SHA.
            "line_1_based": 2, "raw_line_sha256": delta._sha(raw.splitlines()[1]),
            "pointer": "/current_cultural_transfer_successor", "before": None, "before_is_absent": True,
            "after": {"reason": "Complete second successor reason.", "conditions": after,
                      "voice": "character", "exceptions": ["Keep the second scope limited."]},
        }]
        return fields, carriers

    def separate_chain(self, fields, carriers, *, label="second", extra_outputs=None):
        """Sign independent temporary P/C/A evidence without overwriting history."""
        chain = legacy_fixture.EditorialLegacyReviewChainTests(methodName="runTest")
        chain.root = self.root
        chain.IDS = tuple(f"/root/isolated_{label}_{role}" for role in ("producer", "counter", "adjudicator"))
        put = chain.put
        chain.put = lambda name, raw: put(f"build/continuation-{label}/{name}", raw)
        field = chain.put("exact-field-deltas.jsonl", b"".join(delta._encoded(row) + b"\n" for row in fields))
        payloads = [field]
        if carriers:
            payloads.append(chain.put("current-carrier-deltas.jsonl",
                                      b"".join(delta._encoded(row) + b"\n" for row in carriers)))
        for name, raw in (extra_outputs or {}).items():
            payloads.append(chain.put(name, raw))

        def mutate(stage, document):
            if stage == "p-input":
                document["files"].append(copy.deepcopy(self.table_ref))
                for name in (self.old_producer["output_path"], self.base.attachment_name):
                    raw = self.originals[name]
                    document["files"].append({"path": name, "sha256": delta._sha(raw), "bytes": len(raw)})
            elif stage == "p-lock":
                document["files"] = [row for row in document["files"]
                                     if Path(row["path"]).name != "exact-field-deltas.jsonl"] + payloads
            elif stage == "a-input":
                document["scope"] = sorted({row["item_id"] for row in fields})
        chain.build_chain(mutate)
        return chain

    def advance(self, chain, pointer):
        return delta.advance_reviewed_editorial_version(
            self.root, self.store, *chain.locks, expected_pointer_sha256=pointer["pointer_sha256"])

    def publication_bytes(self):
        return {path.relative_to(self.store).as_posix(): path.read_bytes()
                for path in self.store.rglob("*") if path.is_file()}

    def pointer_view(self):
        pointer = delta.read_editorial_pointer(self.root, self.store)
        bindings = {row["path"]: row for row in pointer["manifest"]["inherited_bindings"]}
        for row in pointer["logical_bindings"]:
            bindings[row["path"]] = row
        return pointer, delta.PinnedEditorialView(self.root, list(bindings.values())), bindings

    def consume(self, view):
        return pipeline.load_editorial_current_inputs(view, translation_members=[], metadata_present=False)

    def seal_invalid_test_version(self, mutate):
        """Low-level byte sealing grants no acceptance; exercise reader checks."""
        pointer, _, _ = self.pointer_view()
        manifest = copy.deepcopy(pointer["manifest"])
        manifest.pop("files")
        manifest.pop("file_layout", None)
        files = {row["path"]: (self.root / row["storage_path"]).read_bytes()
                 for row in pointer["logical_bindings"]}
        mutate(manifest, files)
        staged = delta.stage_editorial_version(self.root, self.store, manifest, files)
        delta.commit_editorial_pointer(self.root, self.store, staged, pointer["pointer_sha256"])

    def test_same_evidence_content_can_relocate_without_changing_current_version(self):
        result = self.initialize()
        logical = self.old_producer["output_path"]
        original = self.originals[logical]
        frozen = self.base.write("build/frozen-evidence/original-producer.blob", original)
        binding = {"path": logical, "storage_path": frozen["path"], "sha256": frozen["sha256"]}
        self.seal_invalid_test_version(lambda manifest, files: manifest["review_evidence"].append(binding))
        (self.root / logical).write_bytes(b"The active old location is no longer the historical evidence.")
        loaded = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(loaded["version_id"], result["version_id"])
        self.assertEqual(loaded["evidence_view"].read_bytes(logical), original)
        self.assertFalse(loaded["formal_acceptance"])
        (self.root / frozen["path"]).write_bytes(b"damaged immutable bytes")
        with self.assertRaises(delta.EditorialDeltaError):
            delta.load_editorial_version_inputs(self.root, self.store)

    def test_different_evidence_content_cannot_be_disguised_as_a_storage_move(self):
        self.initialize()
        frozen = self.base.write("build/frozen-evidence/different-producer.blob", b"different evidence")
        binding = {"path": self.old_producer["output_path"], "storage_path": frozen["path"],
                   "sha256": frozen["sha256"]}
        self.seal_invalid_test_version(lambda manifest, files: manifest["review_evidence"].append(binding))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting evidence"):
            delta.load_editorial_version_inputs(self.root, self.store)

    def test_frozen_store_is_self_contained_preserves_content_and_reads_original_chain(self):
        self.initialize()
        before = delta.load_editorial_version_inputs(self.root, self.store)
        original_store = self.publication_bytes()
        current_bytes = {path: before["current_view"].read_bytes(path) for path in before["current_view"].paths}
        evidence_bytes = {path: before["evidence_view"].read_bytes(path) for path in before["evidence_view"].paths}
        target = self.root / "build/self-contained-version"
        result = delta.freeze_editorial_version(self.root, self.store, target)
        self.assertEqual(result["version_id"], before["version_id"])
        self.assertEqual(original_store, self.publication_bytes())
        self.assertEqual(result["current_file_count"], len(current_bytes))
        self.assertEqual(result["evidence_file_count"], len(evidence_bytes))
        self.assertEqual(result["unique_payload_count"], len({delta._sha(raw) for raw in
                                                            [*current_bytes.values(), *evidence_bytes.values()]}))
        self.assertLess(result["unique_payload_count"], len(current_bytes) + len(evidence_bytes))
        self.assertEqual(len(list(target.rglob("*.blob"))), result["unique_payload_count"])
        for flag in ("formal_acceptance", "publishable", "default_consumers_switched", "new_literary_adjudication"):
            self.assertIs(result[flag], False)

        read_bytes = Path.read_bytes
        reads = []
        def only_new_store(path):
            self.assertTrue(path.is_relative_to(target), f"external physical dependency: {path}")
            reads.append(path)
            return read_bytes(path)

        with mock.patch.object(Path, "read_bytes", only_new_store):
            frozen = delta.load_editorial_version_inputs(self.root, target)
            for path, raw in current_bytes.items():
                self.assertEqual(frozen["current_view"].read_bytes(path), raw)
            for path, raw in evidence_bytes.items():
                self.assertEqual(frozen["evidence_view"].read_bytes(path), raw)
            chain = delta.read_legacy_locked_review_chain(
                self.root, *self.chain.locks, evidence_view=frozen["evidence_view"])
            self.assertTrue(chain["chain_locked"])
            self.assertEqual(chain["recorded_task_ids"], list(self.chain.IDS))
            self.assertEqual(chain["scope"], [self.item_id])
            self.assertFalse(chain["new_acceptance"])
        self.assertTrue(reads)
        self.assertEqual(frozen["inputs"], before["inputs"])
        self.assertEqual(len(frozen["inputs"]["effective_items"]["local_successors"]), 1)
        old_manifest, new_manifest = before["publication"]["manifest"], frozen["publication"]["manifest"]
        self.assertEqual(new_manifest["files"], [])
        self.assertEqual({row["path"] for row in new_manifest["inherited_bindings"]}, set(current_bytes))
        changed = {"files", "file_layout", "inherited_bindings", "baseline_evidence", "review_evidence"}
        self.assertEqual({key: value for key, value in old_manifest.items() if key not in changed},
                         {key: value for key, value in new_manifest.items() if key not in changed})
        for field in ("baseline_evidence", "review_evidence"):
            self.assertEqual([{key: value for key, value in row.items() if key != "storage_path"}
                              for row in new_manifest[field]],
                             [{key: value for key, value in row.items() if key != "storage_path"}
                              for row in old_manifest[field]])
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_freeze_rejects_damaged_evidence_before_creating_target_or_changing_source_pointer(self):
        self.initialize()
        pointer = (self.store / "current.json").read_bytes()
        target = self.root / "build/bad-freeze"
        path = self.root / self.chain.locks[0]["path"]
        path.write_bytes(path.read_bytes() + b"damaged locked evidence")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            delta.freeze_editorial_version(self.root, self.store, target)
        self.assertFalse(target.exists())
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)

    def test_freeze_rejects_existing_or_out_of_scope_targets_without_writes(self):
        self.initialize()
        original_store = self.publication_bytes()
        target = self.root / "build/existing-freeze"
        target.mkdir()
        marker = target / "untouched.txt"
        marker.write_bytes(b"existing user content")
        for destination in (target, self.store, self.store / "nested-freeze", self.root / "outside-build"):
            with self.subTest(destination=destination), self.assertRaises(delta.EditorialDeltaError):
                delta.freeze_editorial_version(self.root, self.store, destination)
        self.assertEqual(marker.read_bytes(), b"existing user content")
        self.assertEqual(list(target.iterdir()), [marker])
        self.assertFalse((self.store / "nested-freeze").exists())
        self.assertEqual(original_store, self.publication_bytes())

    def test_freeze_write_failure_leaves_source_untouched_and_no_target_pointer(self):
        self.initialize()
        original_store = self.publication_bytes()
        target = self.root / "build/interrupted-freeze"
        with mock.patch.object(delta, "stage_editorial_version", side_effect=OSError("isolated write failure")):
            with self.assertRaisesRegex(OSError, "isolated write failure"):
                delta.freeze_editorial_version(self.root, self.store, target)
        self.assertFalse((target / "current.json").exists())
        self.assertEqual(original_store, self.publication_bytes())

    def test_freeze_rejects_source_pointer_change_during_final_read_without_rolling_it_back(self):
        initial = self.initialize()
        target = self.root / "build/concurrent-freeze"
        load = delta.load_editorial_version_inputs
        concurrent_pointer = b'{"concurrent":"writer changed the source pointer"}\n'

        def change_after_final_read(root, store):
            result = load(root, store)
            if Path(store) == target:
                (self.store / "current.json").write_bytes(concurrent_pointer)
            return result

        with mock.patch.object(delta, "load_editorial_version_inputs", side_effect=change_after_final_read):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "source editorial version changed"):
                delta.freeze_editorial_version(self.root, self.store, target)
        self.assertEqual((self.store / "current.json").read_bytes(), concurrent_pointer)
        self.assertEqual(load(self.root, target)["version_id"], initial["version_id"])

    def assert_no_pointer(self):
        self.assertIsNone(delta.read_editorial_pointer(self.root, self.store))
        self.assertFalse((self.store / "current.lock").exists())
        self.assertFalse(list((self.root / "build").glob(".editorial-assembly-*")))

    def test_real_baseline_and_complete_legacy_delta_publish_only_isolated_current_version(self):
        baseline = delta.read_accepted_editorial_baseline(self.root)
        result = self.initialize()
        pointer, view, bindings = self.pointer_view()
        self.assertEqual(pointer, result["pointer"])
        self.assertEqual(view.version_id, result["version_id"])
        self.assertEqual(pointer["manifest"]["baseline_version_id"], baseline["version_id"])
        self.assertEqual(result["transported_operations"], 3)
        self.assertEqual(result["scope_item_ids"], [self.item_id])
        for key in ("formal_installation", "default_consumers_switched", "new_literary_adjudication"):
            self.assertIs(result[key], False)
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(reopened["publication"], pointer)
        self.assertEqual(reopened["version_id"], result["version_id"])
        self.assertFalse(reopened["formal_acceptance"])
        self.assertFalse(reopened["default_consumers_switched"])
        self.assertEqual(reopened["evidence_view"].read_bytes(self.old_producer["output_path"]),
                         self.originals[self.old_producer["output_path"]])
        consumed = reopened["inputs"]
        self.assertEqual(consumed["errors"], [])
        self.assertFalse(consumed["formal_acceptance"])
        self.assertFalse(consumed["publishable"])
        self.assertEqual(consumed["termbase"]["entities"][0]["description"], "Refined description.")
        effective = consumed["effective_items"]
        self.assertEqual(effective["inherited_package_responsibilities"], baseline["package_responsibilities"])
        self.assertEqual(effective["items"][0]["item_record"]["conditions"], self.after_conditions)
        self.assertEqual(effective["items"][1]["item_record"], baseline["item_bindings"][1]["item_record"])
        self.assertEqual(effective["local_successors"][0]["recorded_task_ids"], list(self.chain.IDS))
        a_path = next(ref["path"] for ref in self.chain.role_files["a"] if ref["path"].endswith("adjudication.md"))
        self.assertEqual(effective["local_successors"][0]["adjudication_text"],
                         self.originals[a_path].decode())
        self.assertIn("C-BN-01 retained in full", effective["local_successors"][0]["adjudication_text"])
        carrier_raw = view.read_bytes(self.base.attachment_name)
        self.assertEqual(view.read_jsonl(self.base.attachment_name)[0], {
            **self.base.attachment_document, "current_cultural_transfer_successor": self.carriers[0]["after"]})
        for item in effective["items"]:
            lock = next(row for row in item["bindings"] if row["path"] == self.base.attachment_name)
            self.assertEqual((lock["sha256"], lock["bytes"]), (delta._sha(carrier_raw), len(carrier_raw)))
        for name in (self.table_path, self.base.attachment_name, "data/editorial/effective-items.json"):
            self.assertNotEqual(bindings[name]["storage_path"], name)
        self.assertNotIn(self.old_producer["output_path"], {row["path"] for row in pointer["logical_bindings"]})
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_existing_pointer_cannot_be_overwritten_or_create_another_version(self):
        self.initialize()
        previous = {path.relative_to(self.store).as_posix(): path.read_bytes()
                    for path in self.store.rglob("*") if path.is_file()}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "cannot overwrite"):
            self.initialize()
        self.assertEqual(previous, {path.relative_to(self.store).as_posix(): path.read_bytes()
                                    for path in self.store.rglob("*") if path.is_file()})
        self.assertFalse((self.store / "current.lock").exists())

    def test_current_consumer_missing_binding_never_reads_existing_old_formal_asset(self):
        self.initialize()
        _, _, bindings = self.pointer_view()
        del bindings[self.base.attachment_name]
        view = delta.PinnedEditorialView(self.root, list(bindings.values()))
        self.assertTrue((self.root / self.base.attachment_name).exists())
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.consume(view)

    def test_public_pointer_reader_rejects_missing_consumer_binding_despite_old_file(self):
        self.initialize()

        def mutate(manifest, files):
            manifest["inherited_bindings"] = [row for row in manifest["inherited_bindings"]
                                               if row["path"] != self.base.attachment_name]
            del files[self.base.attachment_name]
        self.seal_invalid_test_version(mutate)
        self.assertTrue((self.root / self.base.attachment_name).exists())
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            delta.load_editorial_version_inputs(self.root, self.store)

    def test_public_pointer_reader_rejects_old_hash_on_unchanged_shared_asset_item(self):
        self.initialize()
        old = self.originals[self.base.attachment_name]

        def mutate(manifest, files):
            name = "data/editorial/effective-items.json"
            document = json.loads(files[name])
            unchanged = document["items"][1]
            lock = next(row for row in unchanged["bindings"] if row["path"] == self.base.attachment_name)
            lock.update(sha256=delta._sha(old), bytes=len(old))
            files[name] = delta._encoded(document)
        self.seal_invalid_test_version(mutate)
        with self.assertRaisesRegex(pipeline.PipelineError, "shared attachment version"):
            delta.load_editorial_version_inputs(self.root, self.store)

    def test_unbound_carrier_cannot_be_installed_despite_matching_physical_file_and_hash(self):
        name = "data/unbound-carrier.jsonl"
        self.base.write(name, self.originals[self.base.attachment_name])
        self.carriers[0]["asset"] = name
        self.sign_legacy()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.initialize()
        self.assert_no_pointer()

    def test_original_baseline_or_legacy_payload_drift_prevents_pointer(self):
        for name in (self.base.attachment_name, self.old_producer["output_path"],
                     self.field_ref["path"], self.carrier_ref["path"]):
            path = self.root / name
            raw = path.read_bytes()
            with self.subTest(name=name):
                path.write_bytes(raw + b"drift")
                with self.assertRaises(delta.EditorialDeltaError):
                    self.initialize()
                self.assert_no_pointer()
                path.write_bytes(raw)

    def test_missing_reviewed_tsv_lock_or_stale_before_cannot_be_substituted_from_live_files(self):
        self.sign_legacy(table_lock=False)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "no reviewed input lock"):
            self.initialize()
        self.assert_no_pointer()
        self.fields[0]["before"] = ["not the exact accepted condition"]
        self.sign_legacy()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
            self.initialize()
        self.assert_no_pointer()

    def test_staged_current_asset_drift_is_detected_by_pointer_and_consumer(self):
        self.initialize()
        _, view, bindings = self.pointer_view()
        # Populate the pin first: verify must still catch a later storage drift.
        view.read_bytes(self.base.attachment_name)
        path = self.root / bindings[self.base.attachment_name]["storage_path"]
        path.write_bytes(path.read_bytes() + b"drift")
        with self.assertRaises(delta.EditorialDeltaError):
            delta.read_editorial_pointer(self.root, self.store)
        with self.assertRaises(delta.EditorialDeltaError):
            delta.load_editorial_version_inputs(self.root, self.store)
        with self.assertRaises(delta.EditorialDeltaError):
            self.consume(view)

    def test_two_packages_rebase_distinct_original_rows_and_preserve_first_and_history(self):
        fields, carriers = self.second_rows()
        chain = self.separate_chain(fields, carriers)
        history = {path.relative_to(self.root).as_posix(): path.read_bytes()
                   for path in self.root.rglob("*") if path.is_file()}
        first = self.initialize()
        first_pointer = first["pointer"]
        first_inputs = delta.load_editorial_version_inputs(self.root, self.store)["inputs"]
        first_files = self.publication_bytes()
        result = self.advance(chain, first_pointer)
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        manifest = reopened["publication"]["manifest"]
        self.assertNotEqual(result["version_id"], first["version_id"])
        self.assertEqual(manifest["parent_manifest_sha256"], first_pointer["manifest_ref"]["manifest_sha256"])
        self.assertEqual(manifest["baseline_version_id"], first_pointer["manifest"]["baseline_version_id"])
        self.assertEqual(manifest["legacy_review_chains"], [self.chain.locks, chain.locks])
        self.assertEqual(manifest["scope_item_ids"], [self.item_id, fields[0]["item_id"]])
        self.assertEqual(manifest["transported_operations"], 6)
        self.assertEqual(result["transported_operations"], 3)
        inputs, view = reopened["inputs"], reopened["current_view"]
        self.assertEqual(inputs["errors"], [])
        effective, first_effective = inputs["effective_items"], first_inputs["effective_items"]
        self.assertEqual(effective["inherited_package_responsibilities"],
                         first_effective["inherited_package_responsibilities"])
        self.assertEqual(effective["items"][0]["item_record"], first_effective["items"][0]["item_record"])
        self.assertEqual(effective["items"][1]["item_record"]["conditions"], fields[0]["after"])
        self.assertEqual(effective["local_successors"][0], first_effective["local_successors"][0])
        self.assertEqual(effective["local_successors"][1]["recorded_task_ids"], list(chain.IDS))
        self.assertEqual(len(effective["local_successors"]), 2)
        entities = {row["entity_id"]: row for row in inputs["termbase"]["entities"]}
        self.assertEqual(entities["ENT-ISOLATED"]["description"], "Refined description.")
        self.assertEqual(entities["ENT-SECOND"]["description"], "Second refined description.")
        self.assertEqual(view.read_jsonl(self.base.attachment_name), [
            {**self.base.attachment_document, "current_cultural_transfer_successor": self.carriers[0]["after"]},
            {**self.second_carrier_document, "current_cultural_transfer_successor": carriers[0]["after"]},
        ])
        raw = view.read_bytes(self.base.attachment_name)
        for item in effective["items"]:
            lock = next(row for row in item["bindings"] if row["path"] == self.base.attachment_name)
            self.assertEqual((lock["sha256"], lock["bytes"]), (delta._sha(raw), len(raw)))
        for name, raw in history.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)
        for name, raw in first_files.items():
            if name != "current.json":
                self.assertEqual((self.store / name).read_bytes(), raw, name)
        self.assertFalse((self.store / "current.lock").exists())
        self.assertFalse(result["formal_installation"])

    def test_replaying_either_chain_keeps_current_pointer_and_creates_no_version(self):
        fields, carriers = self.second_rows()
        second = self.separate_chain(fields, carriers)
        first = self.initialize()
        latest = self.advance(second, first["pointer"])
        before = self.publication_bytes()
        for chain in (self.chain, second):
            with self.subTest(chain=chain.IDS[0]):
                result = self.advance(chain, latest["pointer"])
                self.assertTrue(result["already_applied"])
                self.assertEqual(result["transported_operations"], 0)
                self.assertEqual(result["pointer"], latest["pointer"])
                self.assertEqual(result["version_id"], latest["version_id"])
                self.assertEqual(self.publication_bytes(), before)

    def test_frozen_replay_checks_exact_chain_without_reading_original_paths_or_writing(self):
        self.initialize()
        target = self.root / "build/frozen-replay"
        delta.freeze_editorial_version(self.root, self.store, target)
        frozen = delta.load_editorial_version_inputs(self.root, target)
        before = {path.relative_to(target).as_posix(): path.read_bytes()
                  for path in target.rglob("*") if path.is_file()}
        original_store = self.publication_bytes()
        read_bytes = Path.read_bytes

        def only_frozen_store(path):
            self.assertTrue(path.is_relative_to(target), f"unexpected old physical read: {path}")
            return read_bytes(path)

        with mock.patch.object(Path, "read_bytes", only_frozen_store), \
                mock.patch.object(delta, "read_legacy_locked_review_chain",
                                  wraps=delta.read_legacy_locked_review_chain) as read_chain, \
                mock.patch.object(delta, "stage_editorial_version", side_effect=AssertionError("replay must not stage")), \
                mock.patch.object(delta, "commit_editorial_pointer", side_effect=AssertionError("replay must not commit")):
            result = delta.advance_reviewed_editorial_version(
                self.root, target, *self.chain.locks,
                expected_pointer_sha256=frozen["publication"]["pointer_sha256"])
        read_chain.assert_called_once()
        self.assertIsInstance(read_chain.call_args.kwargs["evidence_view"], delta.PinnedEditorialView)
        self.assertTrue(result["already_applied"])
        self.assertEqual(result["transported_operations"], 0)
        self.assertEqual(result["pointer"], frozen["publication"])
        self.assertEqual(result["version_id"], frozen["version_id"])
        for flag in ("formal_installation", "default_consumers_switched", "new_literary_adjudication"):
            self.assertIs(result[flag], False)
        self.assertEqual(before, {path.relative_to(target).as_posix(): path.read_bytes()
                                  for path in target.rglob("*") if path.is_file()})
        self.assertEqual(original_store, self.publication_bytes())

    def test_frozen_replay_rejects_damaged_or_missing_evidence_without_live_fallback(self):
        self.initialize()
        target = self.root / "build/damaged-frozen-replay"
        delta.freeze_editorial_version(self.root, self.store, target)
        frozen = delta.load_editorial_version_inputs(self.root, target)
        lock = self.chain.locks[0]
        binding = next(row for row in frozen["publication"]["manifest"]["review_evidence"]
                       if row["path"] == lock["path"])
        physical = self.root / binding["storage_path"]
        original = physical.read_bytes()
        # The intact original must never rescue a broken frozen copy.
        self.assertEqual(delta._sha((self.root / lock["path"]).read_bytes()), lock["sha256"])
        original_store = self.publication_bytes()
        for damage in ("changed", "missing"):
            with self.subTest(damage=damage):
                try:
                    if damage == "changed":
                        physical.write_bytes(original + b"damaged frozen evidence")
                    else:
                        physical.unlink()
                    before = {path.relative_to(target).as_posix(): path.read_bytes()
                              for path in target.rglob("*") if path.is_file()}
                    with self.assertRaises(delta.EditorialDeltaError):
                        delta.advance_reviewed_editorial_version(
                            self.root, target, *self.chain.locks,
                            expected_pointer_sha256=frozen["publication"]["pointer_sha256"])
                    self.assertEqual(before, {path.relative_to(target).as_posix(): path.read_bytes()
                                              for path in target.rglob("*") if path.is_file()})
                    self.assertEqual(original_store, self.publication_bytes())
                finally:
                    physical.write_bytes(original)

    def test_stale_pointer_rejects_even_previously_applied_chain_without_new_version(self):
        fields, carriers = self.second_rows()
        second = self.separate_chain(fields, carriers)
        first = self.initialize()
        self.advance(second, first["pointer"])
        before = self.publication_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap conflict"):
            self.advance(second, first["pointer"])
        self.assertEqual(self.publication_bytes(), before)

    def test_changed_item_tsv_or_carrier_target_cannot_overwrite_first_package(self):
        first = self.initialize()
        before = self.publication_bytes()
        second_fields, _ = self.second_rows()
        cases = [
            ("item", [copy.deepcopy(self.fields[0])], [], "current item differs"),
            ("tsv", [copy.deepcopy(self.fields[1])], [], "TSV target row changed"),
            ("carrier", [second_fields[0]], [{**self.carriers[0], "item_id": second_fields[0]["item_id"]}],
             "carrier target row changed"),
        ]
        for label, fields, carriers, message in cases:
            with self.subTest(target=label):
                # A different, real locked chain is not the same-chain replay.
                fields[0]["after"] = (["Conflicting new conditions."] if label != "tsv"
                                      else "Conflicting description.")
                chain = self.separate_chain(fields, carriers, label=f"conflict_{label}")
                with self.assertRaisesRegex(delta.EditorialDeltaError, message):
                    self.advance(chain, first["pointer"])
                self.assertEqual(self.publication_bytes(), before)

    def test_pure_item_only_initialization_and_continuation_need_no_tsv_or_carrier_delta(self):
        first_chain = self.separate_chain(self.fields[:1], [], label="item_only_first")
        second_fields, _ = self.second_rows()
        second_chain = self.separate_chain(second_fields[:1], [], label="item_only_second")
        first = delta.initialize_reviewed_editorial_version(self.root, self.store, *first_chain.locks)
        result = self.advance(second_chain, first["pointer"])
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual({row["path"] for row in result["pointer"]["logical_bindings"]},
                         {"data/editorial/effective-items.json"})
        self.assertEqual(result["transported_operations"], 1)
        self.assertEqual(result["pointer"]["manifest"]["transported_operations"], 2)
        records = reopened["inputs"]["effective_items"]["items"]
        self.assertEqual(records[0]["item_record"]["conditions"], self.after_conditions)
        self.assertEqual(records[1]["item_record"]["conditions"], second_fields[0]["after"])
        for name in (self.table_path, self.base.attachment_name):
            self.assertEqual(reopened["current_view"].read_bytes(name), self.originals[name])
        self.assertEqual(len(reopened["inputs"]["effective_items"]["local_successors"]), 2)

    def test_unhandled_active_output_never_publishes_a_partial_initial_or_next_package(self):
        fields, carriers = self.second_rows()
        chain = self.separate_chain(fields, carriers, label="unhandled", extra_outputs={
            "additional-active-successors.jsonl": delta._encoded({
                "item_id": fields[0]["item_id"], "current_meaning": "This active change must not disappear."}) + b"\n",
        })
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unhandled locked successor payload"):
            delta.initialize_reviewed_editorial_version(self.root, self.store, *chain.locks)
        self.assert_no_pointer()
        first = self.initialize()
        before = self.publication_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unhandled locked successor payload"):
            self.advance(chain, first["pointer"])
        self.assertEqual(self.publication_bytes(), before)

    def test_item_only_next_package_keeps_previous_generated_table_and_carrier_binding(self):
        first = self.initialize()
        first_pointer, first_view, first_bindings = self.pointer_view()
        fields, _ = self.second_rows()
        chain = self.separate_chain(fields[:1], [], label="item_only_after_full")
        result = self.advance(chain, first_pointer)
        _, view, bindings = self.pointer_view()
        for name in (self.table_path, self.base.attachment_name):
            self.assertEqual(bindings[name], first_bindings[name])
            self.assertEqual(view.read_bytes(name), first_view.read_bytes(name))
            self.assertNotEqual(view.read_bytes(name), self.originals[name])
        self.assertEqual({row["path"] for row in result["pointer"]["logical_bindings"]},
                         {"data/editorial/effective-items.json"})
        effective = delta.load_editorial_version_inputs(self.root, self.store)["inputs"]["effective_items"]
        first_effective = first_view.read_json("data/editorial/effective-items.json")
        self.assertEqual(effective["items"][0], first_effective["items"][0])
        self.assertEqual(effective["local_successors"][0], first_effective["local_successors"][0])
        self.assertEqual(result["pointer"]["manifest"]["parent_manifest_sha256"],
                         first["pointer"]["manifest_ref"]["manifest_sha256"])

    def test_exact_current_use_and_complete_support_payload_reach_current_consumers(self):
        original = self.originals[self.base.attachment_name]
        after = {
            **self.base.attachment_document["current_projection"],
            "reason": "Full revised local rationale; not a name-only replacement.",
            "conditions": ["only when addressed", "retain uncertainty in quoted speech"],
        }
        use = {
            "item_id": self.item_id, "current_asset": self.base.attachment_name,
            "current_line_1_based": 1, "raw_record_sha256": delta._sha(original.splitlines()[0]),
            "source_key_sha256": self.base.attachment_document["association"]["source_key_sha256"],
            "operations": [{"op": "replace", "pointer": "/current_projection",
                            "before": self.base.attachment_document["current_projection"], "after": after}],
            "reviewed_reason": "Keep this complete original packet metadata, too.",
        }
        support = {
            "records": [{"item_id": self.item_id, "reason": "完整的构式说明，不是摘要。",
                         "conditions": {"voice": "character", "when": ["address", "quoted belief"]},
                         "exceptions": ["No narrator endorsement.", "No doctrinal identity claim."],
                         "source_evidence": {"text": "完整中文上下文", "uncertainty": None}}],
            "inheritance_limits": {"unchanged": ["original responsibility", "all unstated exceptions"]},
        }
        use_raw = (json.dumps(use, ensure_ascii=False, separators=(", ", ": ")) + "\r\n").encode()
        support_raw = (json.dumps(support, ensure_ascii=False, indent=2) + "\r\n").encode()
        extras = {"current-use-deltas.jsonl": use_raw, "source-bound-constructions.json": support_raw}
        chain = self.separate_chain(self.fields[:1], [], label="exact_use_initial", extra_outputs=extras)
        locked = delta.read_legacy_locked_review_chain(self.root, *chain.locks)
        payload = delta.read_effective_legacy_payload(locked)
        self.assertEqual(payload["current_use_rows"], [use])
        self.assertEqual(payload["support_payloads"][0]["payload"], support)
        self.assertNotIn("local_use_key", use)

        result = delta.initialize_reviewed_editorial_version(self.root, self.store, *chain.locks)
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        current = reopened["current_view"]
        records = current.read_jsonl(self.base.attachment_name)
        self.assertEqual(records[0], {**self.base.attachment_document, "current_projection": after})
        self.assertEqual(records[1], self.second_carrier_document)
        self.assertEqual(current.read_bytes(self.base.attachment_name).splitlines(keepends=True)[1],
                         original.splitlines(keepends=True)[1])
        self.assertEqual(reopened["evidence_view"].read_bytes(self.base.attachment_name), original)
        successor = reopened["inputs"]["effective_items"]["local_successors"][0]
        self.assertNotIn("supplemental", successor)
        consumed = reopened["inputs"]["local_successor_payloads"]
        self.assertEqual(len(consumed), 1)
        by_name = {Path(row["path"]).name: row for row in consumed[0]["current_payloads"]}
        self.assertEqual(set(by_name), set(extras))
        self.assertEqual(by_name["current-use-deltas.jsonl"]["content"], [use])
        self.assertEqual(by_name["source-bound-constructions.json"]["content"], support)
        self.assertEqual(by_name["source-bound-constructions.json"]["kind"], "support_payloads")
        for name, raw in extras.items():
            ref = by_name[name]
            self.assertEqual((ref["sha256"], ref["bytes"]), (delta._sha(raw), len(raw)))
            self.assertEqual(current.read_bytes(ref["path"]), raw)
            self.assertEqual((self.root / ref["path"]).read_bytes(), raw)
        self.assertEqual(result["transported_operations"], 2)
        self.assertFalse(result["formal_installation"])
        self.assertFalse(reopened["inputs"]["formal_acceptance"])
        self.assertFalse(reopened["inputs"]["publishable"])
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_exact_current_use_continuation_preserves_previously_changed_other_line(self):
        first = self.initialize()
        before = delta.load_editorial_version_inputs(self.root, self.store)
        first_raw = before["current_view"].read_bytes(self.base.attachment_name)
        fields, _ = self.second_rows()
        old = self.second_carrier_document["current_projection"]["reason"]
        use = {
            "item_id": fields[0]["item_id"], "current_asset": self.base.attachment_name,
            "current_line_1_based": 2,
            "raw_record_sha256": delta._sha(self.originals[self.base.attachment_name].splitlines()[1]),
            "source_key_sha256": self.second_carrier_document["association"]["source_key_sha256"],
            "operations": [{"op": "replace", "pointer": "/current_projection/reason",
                            "before": old, "after": "Complete second reviewed interpretation."}],
        }
        support = {"records": [{"item_id": fields[0]["item_id"], "disposition": "retain exact prior conditions",
                                "full_conditions": self.second_carrier_document["current_projection"]}]}
        extras = {"current-use-deltas.jsonl": delta._encoded(use) + b"\n",
                  "actual-use-inheritance.json": delta._encoded(support) + b"\n"}
        chain = self.separate_chain(fields[:1], [], label="exact_use_next", extra_outputs=extras)
        result = self.advance(chain, first["pointer"])
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        current = reopened["current_view"]
        rows = current.read_jsonl(self.base.attachment_name)
        self.assertEqual(current.read_bytes(self.base.attachment_name).splitlines(keepends=True)[0],
                         first_raw.splitlines(keepends=True)[0])
        self.assertEqual(rows[1], {**self.second_carrier_document, "current_projection": {
            **self.second_carrier_document["current_projection"], "reason": use["operations"][0]["after"]}})
        self.assertEqual(reopened["inputs"]["effective_items"]["items"][0]["item_record"],
                         before["inputs"]["effective_items"]["items"][0]["item_record"])
        payloads = reopened["inputs"]["local_successor_payloads"][-1]["current_payloads"]
        by_name = {Path(row["path"]).name: row for row in payloads}
        self.assertEqual(by_name["actual-use-inheritance.json"]["content"], support)
        self.assertEqual(by_name["current-use-deltas.jsonl"]["content"], [use])
        for name, raw in extras.items():
            self.assertEqual(current.read_bytes(by_name[name]["path"]), raw)
            self.assertEqual((self.root / by_name[name]["path"]).read_bytes(), raw)
        self.assertEqual(result["pointer"]["manifest"]["parent_manifest_sha256"],
                         first["pointer"]["manifest_ref"]["manifest_sha256"])
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_exact_current_use_wrong_before_cannot_move_pointer_or_partially_publish_support(self):
        first = self.initialize()
        published = self.publication_bytes()
        fields, _ = self.second_rows()
        use = {
            "item_id": fields[0]["item_id"], "current_asset": self.base.attachment_name,
            "current_line_1_based": 2,
            "raw_record_sha256": delta._sha(self.originals[self.base.attachment_name].splitlines()[1]),
            "source_key_sha256": self.second_carrier_document["association"]["source_key_sha256"],
            "operations": [{"op": "replace", "pointer": "/current_projection/reason",
                            "before": "Not the reviewed predecessor.", "after": "Must not be installed."}],
        }
        chain = self.separate_chain(fields[:1], [], label="exact_use_stale", extra_outputs={
            "current-use-deltas.jsonl": delta._encoded(use) + b"\n",
            "current-literary-fragments.json": delta._encoded({
                "records": [{"item_id": fields[0]["item_id"], "full_text": "Must stay unpublished."}]}),
        })
        with self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
            self.advance(chain, first["pointer"])
        self.assertEqual(delta.read_editorial_pointer(self.root, self.store), first["pointer"])
        self.assertEqual(self.publication_bytes(), published)
        self.assertFalse((self.store / "current.lock").exists())
        self.assertFalse(list((self.root / "build").glob(".editorial-assembly-*")))
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)


    def test_legacy_null_means_add_only_for_exactly_locked_absent_object_member(self):
        # Re-sign only the synthetic baseline to include a real JSON null;
        # the absent sibling remains absent in that same original P document.
        self.base.package_document["item_records"][0]["nullable_note"] = None
        self.base.sync_package()
        self.base.sync_project()
        self.old_producer = copy.deepcopy(self.base.package["producer"])
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}
        common = {"item_id": self.item_id, "document": self.old_producer["output_path"],
                  "document_sha256": self.old_producer["output_sha256"], "before": None}
        absent = {**common, "pointer": "/item_records/0/absent_note",
                  "after": {"reason": "Full inherited reasoning.", "conditions": ["character speech only"]}}
        nullable = {**common, "pointer": "/item_records/0/nullable_note",
                    "after": "Replace the original JSON null, not an absent key."}
        cases = [
            ("array_end", {**common, "pointer": "/item_records/0/conditions/1", "after": "Not an append."},
             "existing value"),
            ("wrong_before", {**common, "pointer": "/item_records/0/voice", "after": "Not the original null."},
             "before mismatch"),
            ("wrong_hash", {**absent, "document_sha256": "F" * 64}, "exact reviewed predecessor"),
        ]
        for label, row, message in cases:
            with self.subTest(rejected=label):
                chain = self.separate_chain([row], [], label=f"legacy_null_{label}")
                with self.assertRaisesRegex(delta.EditorialDeltaError, message):
                    delta.initialize_reviewed_editorial_version(self.root, self.store, *chain.locks)
                self.assert_no_pointer()
                for name, raw in self.originals.items():
                    self.assertEqual((self.root / name).read_bytes(), raw)

        chain = self.separate_chain([absent, nullable], [], label="legacy_null_valid")
        locked = delta.read_legacy_locked_review_chain(self.root, *chain.locks)
        fields = next(ref["path"] for ref in locked["producer_outputs"]
                      if Path(ref["path"]).name == "exact-field-deltas.jsonl")
        original_fields = (self.root / fields).read_bytes()
        self.assertEqual(delta.read_effective_legacy_payload(locked)["field_rows"], [absent, nullable])
        result = delta.initialize_reviewed_editorial_version(self.root, self.store, *chain.locks)
        reopened = delta.load_editorial_version_inputs(self.root, self.store)
        effective = reopened["inputs"]["effective_items"]
        item = effective["items"][0]["item_record"]
        self.assertEqual(item, {**self.base.package_document["item_records"][0],
                                "absent_note": absent["after"], "nullable_note": nullable["after"]})
        changes = {row["pointer"]: row for row in effective["local_successors"][0]["item_changes"]}
        self.assertIs(changes["/absent_note"]["before_is_absent"], True)
        self.assertFalse(changes["/nullable_note"].get("before_is_absent", False))
        self.assertIsNone(changes["/nullable_note"]["before"])
        self.assertEqual((self.root / fields).read_bytes(), original_fields)
        self.assertEqual(reopened["evidence_view"].read_bytes(self.old_producer["output_path"]),
                         self.originals[self.old_producer["output_path"]])
        self.assertEqual(effective["items"][1]["item_record"], self.base.package_document["item_records"][1])
        self.assertFalse(result["formal_installation"])
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
