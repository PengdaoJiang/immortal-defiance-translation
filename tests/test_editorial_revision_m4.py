"""M4 revisions with real synthetic P/C/A, full current prose and frozen inputs."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_current_pilot as pilot_fixture
from tests import test_editorial_current_style as style_fixture
from tests import test_editorial_revision_publication as revision_fixture
from tests import test_editorial_effective_version as version_fixture


class _M4FixtureMixin:
    PILOT = "data/editorial/pilot-approval.json"
    STYLE = "data/editorial/style-freeze.json"
    ITEMS = "data/editorial/effective-items.json"

    def adopt(self, fixture, version):
        self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        self.store = self.root / "build/frozen-m4-revision-baseline"
        delta.freeze_editorial_version(self.root, fixture.store, self.store)
        self.signer = revision_fixture.EditorialRevisionPublicationTests(methodName="runTest")
        self.signer.fx, self.signer.root, self.signer.store = version, self.root, self.store
        self.signer.item_id, self.signer.sequence = version.item_id, 0
        self.initial = self.load()
        self.protected = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}

    def load(self):
        return delta.load_editorial_version_inputs(self.root, self.store)

    def revision(self, loaded, documents, changes, *, mutate=None, lock_publication=True):
        files = {self.ITEMS, *documents}
        if self.PILOT in documents:
            files.add("build/zh-critical.txt")
        if any(name != self.PILOT for name in documents):
            files.add(self.STYLE)
        payload = {
            "baseline": {"version_id": loaded["version_id"], "items": {}, "documents": documents},
            "changes": changes, "consumers": [],
            "conditions": {"reason": "Complete synthetic M4 reasoning, not a replacement-only summary.",
                           "voice": "character speech remains hearsay",
                           "limits": ["no added narrator certainty", {"disclosure": "only this source location"}],
                           "exceptions": ["Unchanged sentences and unrelated style conditions inherit."]},
        }
        return self.signer.revision(loaded, stage="M4", scope_id="M4-REVISION", payload=payload,
                                    input_paths=files, mutate=mutate, lock_publication=lock_publication)

    def pilot_revision(self, loaded, after, *, notes=None, mutate=None):
        current = loaded["current_view"].read_json(self.PILOT)
        changes = [{"document": self.PILOT, "pointer": "/samples/0/target_segments/0/en",
                    "before": current["samples"][0]["target_segments"][0]["en"], "after": after}]
        if notes is not None:
            changes.append({"document": self.PILOT, "pointer": "/samples/0/notes",
                            "before": current["samples"][0]["notes"], "after": notes})
        documents = {self.PILOT: {"sha256": delta._sha(loaded["current_view"].read_bytes(self.PILOT)),
                                  "content": current}}
        return self.revision(loaded, documents, changes, mutate=mutate)

    def style_revision(self, loaded, name, before, after, *, mutate=None, lock_publication=True):
        packet = pipeline.read_current_style_inputs(loaded)
        current = next(document for document in packet["documents"] if document["path"] == name)
        documents = {name: {"sha256": delta._sha(current["text"].encode("utf-8")), "content": current["text"]}}
        return self.revision(loaded, documents, [{"document": name, "before": before, "after": after}],
                             mutate=mutate, lock_publication=lock_publication)

    def advance(self, revision, *, pointer=None):
        return self.signer.advance(revision, pointer=pointer)

    def assert_chains(self, loaded, revisions):
        native = [entry["chain"] for entry in delta.read_current_successor_chains(loaded)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), len(revisions))
        for chain, revision in zip(native, revisions):
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(chain["document"]["payload"]["conditions"], revision["document"]["payload"]["conditions"])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(chain["evidence_view"].read_bytes(name), raw)
                self.assertEqual(next(report["text"] for report in chain["reports"] if report["path"] == name), raw.decode())

    def assert_protected(self):
        for name, raw in self.protected.items():
            if name != "data/governance/task-receipts.tsv" and name != (self.store / "current.json").relative_to(self.root).as_posix():
                self.assertEqual((self.root / name).read_bytes(), raw, name)

    def reject(self, revision, pattern, *, pointer=None):
        before = (self.store / "current.json").read_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, pattern):
            self.advance(revision, pointer=pointer)
        self.assertEqual((self.store / "current.json").read_bytes(), before)
        self.assert_protected()

    def signed_material_bytes(self, *revisions):
        """Capture the original chains after all signing and before publication."""
        names = {"data/governance/task-receipts.tsv"}
        for revision in revisions:
            names.add(revision["path"].relative_to(self.root).as_posix())
            names.add(revision["document"]["input_manifest"]["path"])
            names.update(ref["path"] for ref in revision["reports"])
        return {name: (self.root / name).read_bytes() for name in names}

    def assert_signed_materials_unchanged(self, originals, *revisions):
        for name, raw in originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)
        for revision in revisions:
            # The original reviewed view still verifies the original full
            # chain; a rejected stale proposal has not been rewritten/resigned.
            chain = delta._read_revision_against_current(
                {"current_view": self.initial["current_view"]}, revision["path"])
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(delta._json(chain["input_manifest"]), revision["input"])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(chain["evidence_view"].read_bytes(name), raw)


class M4PilotRevisionTests(_M4FixtureMixin, unittest.TestCase):
    def setUp(self):
        self.fixture = pilot_fixture.CurrentPilotInputsTests(methodName="runTest")
        original_setup = version_fixture.EditorialEffectiveVersionTests.setUp

        def with_explicit_use_domains(version):
            # A fixture-construction hook, not a mocked acceptance: declare
            # the two known rows and re-sign before the first publication.
            original_setup(version)
            for item, key in zip(version.base.package_document["item_records"], ("A" * 64, "B" * 64)):
                item["actual_uses"]["source_key_sha256s"] = [key]
            version.base.sync_package()
            version.base.sync_controls()
            version.base.sync_project()
            version.old_producer = copy.deepcopy(version.base.package["producer"])
            version.fields[0]["document_sha256"] = version.old_producer["output_sha256"]
            version.sign_legacy()

        with mock.patch.object(version_fixture.EditorialEffectiveVersionTests, "setUp", with_explicit_use_domains):
            self.fixture.setUp()
        self.adopt(self.fixture, self.fixture.version)

    def test_presigned_pilot_rejects_new_style_conditions_even_when_all_current_bytes_match(self):
        style = pipeline.read_current_style_inputs(self.initial)
        guide = style["documents"][0]
        # This fixture has no unmaterialized principle edits: the no-op really
        # retains every current byte, rather than incidentally installing prose.
        self.assertEqual(self.initial["current_view"].read_bytes(guide["path"]), guide["text"].encode())
        added_condition = {"voice": "retain this new reviewed style limitation in every later literary decision",
                           "limits": ["No extra narrator certainty.", "Do not transfer the local exception."]}
        first = self.style_revision(self.initial, guide["path"], guide["text"], guide["text"],
            mutate=lambda document: document["payload"]["conditions"].update(
                newly_reviewed_style_condition=copy.deepcopy(added_condition)))
        second = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        originals = self.signed_material_bytes(first, second)
        old_manifest = self.initial["publication"]["manifest_ref"]
        self.assertIn({"path": old_manifest["manifest_path"], "sha256": old_manifest["manifest_sha256"]},
                      second["document"]["evidence_files"])
        before = {name: self.initial["current_view"].read_bytes(name) for name in self.initial["current_view"].paths}
        self.advance(first)
        current = self.load()
        self.assertEqual(current["version_id"], self.initial["version_id"])
        self.assertEqual(set(current["current_view"].paths), set(before))
        self.assertEqual({name: current["current_view"].read_bytes(name) for name in before}, before)
        self.assertNotEqual(current["publication"]["manifest_ref"], old_manifest)
        self.assert_chains(current, [first])
        packet = pipeline.read_current_style_inputs(current)
        self.assertEqual(packet["native_style_successors"][0]["responsibility"]["document"]
                         ["payload"]["conditions"]["newly_reviewed_style_condition"], added_condition)
        self.assertEqual(packet["documents"][0]["text"], guide["text"])
        # Use the fresh CAS so this rejects the stale applicable responsibility,
        # not merely the intentionally stale pointer recorded when B was signed.
        self.reject(second, "applicable literary responsibility changed since review",
                    pointer=current["publication"]["pointer_sha256"])
        self.assert_signed_materials_unchanged(originals, first, second)

    def test_presigned_pilot_then_unchanged_item_inputs_inherit_without_resigning(self):
        first = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        second = self.signer.revision(self.initial)
        originals = self.signed_material_bytes(first, second)
        self.assertEqual(first["document"]["payload"]["baseline"]["version_id"],
                         second["document"]["payload"]["baseline"]["version_id"])

        self.advance(first)
        current = self.load()
        self.assertNotEqual(current["version_id"], self.initial["version_id"])
        for ref in second["input"]["files"]:
            raw = current["current_view"].read_bytes(ref["path"])
            self.assertEqual(raw, self.initial["current_view"].read_bytes(ref["path"]), ref["path"])
            self.assertEqual(delta._sha(raw), ref["sha256"], ref["path"])
        self.assertEqual(current["current_view"].read_bytes(self.ITEMS),
                         self.initial["current_view"].read_bytes(self.ITEMS))
        self.assertEqual(self.signer.item(current)["item_record"],
                         self.signer.item(self.initial)["item_record"])
        self.assert_signed_materials_unchanged(originals, first, second)

        # Only the compare-and-swap token advances. B's old baseline, inputs,
        # payload, identity and complete P/C/A remain exactly as first signed.
        self.advance(second, pointer=current["publication"]["pointer_sha256"])
        final = self.load()
        self.assertEqual(final["current_view"].read_bytes(self.PILOT),
                         current["current_view"].read_bytes(self.PILOT))
        self.assertEqual(self.signer.item(final)["item_record"]["conditions"],
                         second["document"]["payload"]["changes"][0]["after"])
        self.assertEqual(final["inputs"]["effective_items"]["local_successors"],
                         self.initial["inputs"]["effective_items"]["local_successors"])
        self.assertEqual(final["inputs"]["effective_items"]["items"][1],
                         self.initial["inputs"]["effective_items"]["items"][1])
        native = final["publication"]["manifest"]["revision_chains"]
        self.assertEqual([entry["successor_source"] for entry in native],
                         ["reviewed-payload", "reviewed-payload"])
        self.assert_chains(final, [first, second])
        pilot_packet = pipeline.read_current_pilot_inputs(final, ["PILOT-001"])
        item_packet = pipeline.read_current_literary_inputs(final, [self.signer.item_id])
        for packet in (pilot_packet, item_packet):
            self.assertEqual(packet["version_id"], final["version_id"])
            self.assertEqual(packet["pointer_sha256"], final["publication"]["pointer_sha256"])
            self.assertFalse(packet["formal_acceptance"])
        self.assertEqual(pilot_packet["samples"][0]["current"],
                         final["current_view"].read_json(self.PILOT)["samples"][0])
        self.assertEqual(item_packet["items"][0]["item"]["item_record"],
                         self.signer.item(final)["item_record"])
        pilot_roles = [row["responsibility"] for row in pilot_packet["native_pilot_successors"]]
        item_roles = [row["revision_responsibility"] for row in item_packet["local_successors"]
                      if "revision_responsibility" in row]
        self.assertEqual((len(pilot_roles), len(item_roles)), (1, 1))
        for responsibility, original in ((pilot_roles[0], first), (item_roles[0], second)):
            self.assertEqual(responsibility["document"], original["document"])
            self.assertEqual(responsibility["input_manifest"]["text"].encode(),
                             originals[original["document"]["input_manifest"]["path"]])
            self.assertEqual(len(set(responsibility["recorded_task_ids"])), 3)
            self.assertEqual(len(responsibility["reports"]), 3)
            for report in responsibility["reports"]:
                self.assertEqual(report["text"].encode(), original["report_bytes"][report["path"]])
        self.assert_signed_materials_unchanged(originals, first, second)
        self.assert_protected()

    def test_presigned_same_item_and_actual_use_change_rejects_without_resigning(self):
        selected = self.signer.item(self.initial)
        use = pipeline.select_effective_item_uses(self.initial["current_view"], selected)[0]
        operation = {
            "source_key_sha256": use["record"]["association"]["source_key_sha256"],
            "pointer": "/current_projection/reason",
            "before": use["record"]["current_projection"]["reason"],
            "after": "A precise new use condition; retain speaker uncertainty and disclosure limits.",
        }
        first = self.signer.revision(self.initial, operations=[operation])
        second = self.signer.revision(self.initial)
        originals = self.signed_material_bytes(first, second)

        self.advance(first)
        current = self.load()
        changed = {ref["path"] for ref in second["input"]["files"]
                   if current["current_view"].read_bytes(ref["path"])
                   != self.initial["current_view"].read_bytes(ref["path"])}
        self.assertEqual(changed, {self.ITEMS, use["current_asset"]})
        self.assertNotEqual(self.signer.item(current)["item_record"]["conditions"],
                            second["document"]["payload"]["baseline"]["items"][self.signer.item_id]["conditions"])
        current_use = pipeline.select_effective_item_uses(current["current_view"], self.signer.item(current))[0]
        self.assertEqual(current_use["record"]["current_projection"]["reason"], operation["after"])
        self.reject(second, "baseline|reviewed bytes", pointer=current["publication"]["pointer_sha256"])
        self.assert_chains(self.load(), [first])
        self.assert_signed_materials_unchanged(originals, first, second)

    def test_presigned_item_with_explicit_pilot_dependency_rejects_changed_reviewed_input(self):
        first = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        selected = self.signer.item(self.initial)
        input_paths = {self.ITEMS, self.PILOT, *(ref["path"] for ref in selected["bindings"])}
        second = self.signer.revision(self.initial, input_paths=input_paths)
        originals = self.signed_material_bytes(first, second)
        self.assertEqual({ref["path"] for ref in second["input"]["files"]}, input_paths)
        self.assertEqual(first["document"]["payload"]["baseline"]["version_id"],
                         second["document"]["payload"]["baseline"]["version_id"])

        self.advance(first)
        current = self.load()
        changed = {ref["path"] for ref in second["input"]["files"]
                   if current["current_view"].read_bytes(ref["path"])
                   != self.initial["current_view"].read_bytes(ref["path"])}
        self.assertEqual(changed, {self.PILOT})
        self.assertEqual(self.signer.item(current)["item_record"],
                         second["document"]["payload"]["baseline"]["items"][self.signer.item_id])
        # The item itself is unchanged, but a file explicitly reviewed by B
        # changed. Independent write locations cannot discard that original lock.
        self.reject(second, "reviewed bytes", pointer=current["publication"]["pointer_sha256"])
        self.assert_chains(self.load(), [first])
        self.assert_signed_materials_unchanged(originals, first, second)

    def test_same_sentence_twice_with_item_revision_between_preserves_source_and_other_content(self):
        before = self.initial["current_view"].read_json(self.PILOT)
        initial_packet = pipeline.read_current_pilot_inputs(self.initial, ["PILOT-001"])
        first = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."',
                                    notes=before["samples"][0]["notes"] + " First precise local clarification.")
        self.advance(first)
        middle = self.load()
        item_revision = self.signer.revision(middle)
        self.advance(item_revision)
        next_loaded = self.load()
        second = self.pilot_revision(next_loaded, 'He said, "I had been told that only he knew."',
                                     notes=before["samples"][0]["notes"] + " Second precise local clarification.")
        self.assertEqual(second["document"]["payload"]["changes"][0]["before"],
                         first["document"]["payload"]["changes"][0]["after"])
        self.advance(second)
        final = self.load()
        expected = copy.deepcopy(before)
        expected["samples"][0]["target_segments"][0]["en"] = second["document"]["payload"]["changes"][0]["after"]
        expected["samples"][0]["notes"] = second["document"]["payload"]["changes"][1]["after"]
        self.assertEqual(final["current_view"].read_json(self.PILOT), expected)
        packet = pipeline.read_current_pilot_inputs(final, ["PILOT-001"])
        self.assertEqual(packet["samples"][0]["current"], expected["samples"][0])
        self.assertEqual(packet["samples"][0]["source_paragraphs"], initial_packet["samples"][0]["source_paragraphs"])
        self.assertEqual(final["current_view"].read_bytes("build/zh-critical.txt"),
                         self.initial["current_view"].read_bytes("build/zh-critical.txt"))
        effective = final["inputs"]["effective_items"]
        self.assertEqual(effective["items"][1], self.initial["inputs"]["effective_items"]["items"][1])
        self.assertEqual(effective["inherited_package_responsibilities"],
                         self.initial["inputs"]["effective_items"]["inherited_package_responsibilities"])
        self.assertEqual(self.signer.item(final)["item_record"]["conditions"],
                         item_revision["document"]["payload"]["changes"][0]["after"])
        self.assert_chains(final, [first, item_revision, second])
        self.assert_protected()

    def test_pilot_only_inherits_unchanged_consumers_without_reparsing_candidate(self):
        revision = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        signed = self.signed_material_bytes(revision)
        baseline_inputs = copy.deepcopy(self.initial["inputs"])
        reads = []
        original_load = pipeline.load_editorial_current_inputs

        def observe(view, **kwargs):
            reads.append(view.version_id)
            return original_load(view, **kwargs)

        with mock.patch.object(pipeline, "load_editorial_current_inputs", side_effect=observe):
            published = self.advance(revision)
        self.assertTrue(reads)
        self.assertEqual(set(reads), {self.initial["version_id"]})
        self.assertNotEqual(published["version_id"], self.initial["version_id"])
        final = self.load()  # Independent normal full parsing still agrees.
        for field, value in baseline_inputs.items():
            if field not in {"pilot_approval", "version_id"}:
                self.assertEqual(final["inputs"][field], value, field)
        expected_pilot = copy.deepcopy(baseline_inputs["pilot_approval"])
        expected_pilot["samples"][0]["target_segments"][0]["en"] = revision["document"]["payload"]["changes"][0]["after"]
        self.assertEqual(final["inputs"]["pilot_approval"], expected_pilot)
        self.assertEqual(final["current_view"]._entries.keys(), self.initial["current_view"]._entries.keys())
        for name, binding in self.initial["current_view"]._entries.items():
            if name != self.PILOT:
                self.assertEqual(final["current_view"]._entries[name], binding, name)
        self.assert_chains(final, [revision])
        self.assert_signed_materials_unchanged(signed, revision)
        self.assert_protected()

    def test_pilot_only_final_unchanged_attachment_drift_still_rejects_without_commit(self):
        revision = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        item = self.signer.item(self.initial)
        logical = item["bindings"][0]["path"]
        self.assertNotEqual(logical, self.PILOT)
        storage, _ = self.initial["current_view"]._entries[logical]
        target = self.root / storage
        original_bytes = target.read_bytes()
        pointer = (self.store / "current.json").read_bytes()
        stage, load = delta.stage_editorial_version, pipeline.load_editorial_current_inputs
        mutations, reads = [], []

        def drift_after_staging(root, store, manifest, files, **kwargs):
            result = stage(root, store, manifest, files, **kwargs)
            if manifest.get("schema") == "editorial-effective-version-v1":
                self.assertFalse(mutations)
                target.write_bytes(original_bytes + b" ")
                mutations.append(True)
            return result

        def observe(view, **kwargs):
            reads.append(view.version_id)
            return load(view, **kwargs)

        try:
            with mock.patch.object(delta, "stage_editorial_version", side_effect=drift_after_staging), \
                    mock.patch.object(pipeline, "load_editorial_current_inputs", side_effect=observe), \
                    mock.patch.object(delta, "commit_editorial_pointer", wraps=delta.commit_editorial_pointer) as commit:
                with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                    self.advance(revision)
            self.assertEqual(mutations, [True])
            self.assertTrue(reads)
            self.assertEqual(set(reads), {self.initial["version_id"]})
            commit.assert_not_called()
            self.assertEqual((self.store / "current.json").read_bytes(), pointer)
        finally:
            target.write_bytes(original_bytes)
        self.assert_chains(self.load(), [])
        self.assert_protected()

    def test_unchanged_manifest_locking_pilot_requires_full_dependency_recheck(self):
        # A deliberately unusual but mechanically valid current dependency:
        # the unchanged nomenclature manifest locks this complete JSON object.
        # Low-level sealing supplies no new M2 acceptance. The real new M4
        # chain below may not silently invalidate this already-readable lock.
        pointer = delta.read_editorial_pointer(self.root, self.store)
        manifest = copy.deepcopy(pointer["manifest"])
        manifest.pop("files")
        manifest.pop("file_layout", None)
        path = "data/nomenclature/manifest.json"
        carrier = self.initial["current_view"].read_json(path)
        carrier["screening_evidence"] = {
            "path": self.PILOT, "sha256": delta._sha(self.initial["current_view"].read_bytes(self.PILOT))}
        staged = delta.stage_editorial_version(self.root, self.store, manifest, {path: delta._encoded(carrier)})
        delta.commit_editorial_pointer(self.root, self.store, staged, pointer["pointer_sha256"])
        self.initial = self.load()
        self.assertEqual(self.initial["inputs"]["m2_screening"], self.initial["inputs"]["pilot_approval"])
        revision = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
        before_pointer = (self.store / "current.json").read_bytes()
        original_load, reads = pipeline.load_editorial_current_inputs, []

        def observe(view, **kwargs):
            reads.append(view.version_id)
            return original_load(view, **kwargs)

        with mock.patch.object(pipeline, "load_editorial_current_inputs", side_effect=observe), \
                mock.patch.object(delta, "commit_editorial_pointer", wraps=delta.commit_editorial_pointer) as commit:
            with self.assertRaisesRegex(pipeline.PipelineError, "M2 screening differs from its manifest lock"):
                self.advance(revision)
        self.assertIn(self.initial["version_id"], reads)
        self.assertTrue(any(version != self.initial["version_id"] for version in reads))
        commit.assert_not_called()
        self.assertEqual((self.store / "current.json").read_bytes(), before_pointer)
        self.assertEqual(self.load()["current_view"].read_json(path), carrier)
        self.assert_protected()

    def test_aliased_item_binding_to_pilot_requires_full_dependency_recheck(self):
        original_items = copy.deepcopy(self.initial["inputs"]["effective_items"])
        pilot_raw = self.initial["current_view"].read_bytes(self.PILOT)
        for alias in (self.PILOT.replace("/", "\\"), "./" + self.PILOT):
            with self.subTest(alias=alias):
                pointer = delta.read_editorial_pointer(self.root, self.store)
                manifest = copy.deepcopy(pointer["manifest"])
                manifest.pop("files")
                manifest.pop("file_layout", None)
                items = copy.deepcopy(original_items)
                items["items"][0]["bindings"].append({
                    "path": alias, "sha256": delta._sha(pilot_raw), "bytes": len(pilot_raw)})
                # The existing reader permits these path spellings. Preserve
                # their exact bytes, and do not invent acceptance for this
                # isolated low-level dependency fixture.
                staged = delta.stage_editorial_version(
                    self.root, self.store, manifest, {self.ITEMS: delta._encoded(items)})
                delta.commit_editorial_pointer(self.root, self.store, staged, pointer["pointer_sha256"])
                self.initial = self.load()
                self.assertEqual(self.initial["current_view"]._logical(alias), self.PILOT)
                self.assertEqual(self.initial["inputs"]["effective_items"], items)
                revision = self.pilot_revision(self.initial, 'He said, "I had heard that only he knew."')
                before_pointer = (self.store / "current.json").read_bytes()
                original_load, reads = pipeline.load_editorial_current_inputs, []

                def observe(view, **kwargs):
                    reads.append(view.version_id)
                    return original_load(view, **kwargs)

                with mock.patch.object(pipeline, "load_editorial_current_inputs", side_effect=observe), \
                        mock.patch.object(delta, "commit_editorial_pointer", wraps=delta.commit_editorial_pointer) as commit:
                    with self.assertRaisesRegex(pipeline.PipelineError, "effective item attachment differs"):
                        self.advance(revision)
                self.assertIn(self.initial["version_id"], reads)
                self.assertTrue(any(version != self.initial["version_id"] for version in reads))
                commit.assert_not_called()
                self.assertEqual((self.store / "current.json").read_bytes(), before_pointer)
                self.assertEqual(self.load()["inputs"]["effective_items"], items)
                self.assert_protected()

    def test_pilot_wrong_before_source_identity_edit_and_stale_pointer_reject(self):
        wrong = self.pilot_revision(self.initial, "A new sentence.", mutate=lambda doc:
                                   doc["payload"]["changes"][0].update(before="Not the current sentence."))
        self.reject(wrong, "before")
        changed_source = self.pilot_revision(self.initial, "SU-999999", mutate=lambda doc:
                                            doc["payload"]["changes"][0].update(
                                                pointer="/samples/0/source_unit_id", before="SU-000001"))
        self.reject(changed_source, "pilot|source|unsupported|allowed")
        stale = self.pilot_revision(self.initial, "A new sentence.")
        self.reject(stale, "compare-and-swap", pointer="0" * 64)

    def test_pilot_and_style_commit_together_and_invalid_style_cannot_publish_half(self):
        loaded = self.initial
        view = loaded["current_view"]
        guide = "docs/editorial/translation-style-guide.md"
        pilot = view.read_json(self.PILOT)
        style = next(row["text"] for row in pipeline.read_current_style_inputs(loaded)["documents"]
                     if row["path"] == guide)
        after_sentence = 'He said, "I was only told that he knew."'
        after_style = style + "\nRetain this exact local speaker condition.\n"
        documents = {
            self.PILOT: {"sha256": delta._sha(view.read_bytes(self.PILOT)), "content": pilot},
            guide: {"sha256": delta._sha(style.encode()), "content": style},
        }
        changes = [{"document": self.PILOT, "pointer": "/samples/0/target_segments/0/en",
                    "before": pilot["samples"][0]["target_segments"][0]["en"], "after": after_sentence},
                   {"document": guide, "before": style, "after": after_style}]
        bad = self.revision(loaded, documents, changes, mutate=lambda doc:
                            doc["payload"]["changes"][1].update(before="No such current style fragment."))
        self.reject(bad, "style|before|occurrence|unique")
        unchanged = self.load()
        for name in documents:
            self.assertEqual(unchanged["current_view"].read_bytes(name), view.read_bytes(name))
        good = self.revision(loaded, documents, changes)
        self.assertTrue({"build/zh-critical.txt", self.STYLE, self.ITEMS, self.PILOT, guide}
                        <= {ref["path"] for ref in good["input"]["files"]})
        reads = []
        original_load = pipeline.load_editorial_current_inputs

        def observe(view, **kwargs):
            reads.append(view.version_id)
            return original_load(view, **kwargs)

        with mock.patch.object(pipeline, "load_editorial_current_inputs", side_effect=observe):
            published = self.advance(good)
        self.assertIn(self.initial["version_id"], reads)
        self.assertIn(published["version_id"], reads)  # Mixed documents retain the full candidate check.
        final = self.load()
        expected = copy.deepcopy(pilot)
        expected["samples"][0]["target_segments"][0]["en"] = after_sentence
        self.assertEqual(final["current_view"].read_json(self.PILOT), expected)
        self.assertEqual(final["current_view"].read_text(guide), after_style)
        self.assertEqual(pipeline.read_current_pilot_inputs(final, ["PILOT-001"])["samples"][0]["current"],
                         expected["samples"][0])
        self.assertEqual(next(row["text"] for row in pipeline.read_current_style_inputs(final)["documents"]
                              if row["path"] == guide), after_style)
        self.assertEqual(final["inputs"]["effective_items"]["items"], loaded["inputs"]["effective_items"]["items"])
        self.assert_chains(final, [good])
        self.assert_protected()


class M4StyleRevisionTests(_M4FixtureMixin, unittest.TestCase):
    def setUp(self):
        self.fixture = style_fixture.CurrentStyleInputsTests(methodName="runTest")
        self.fixture.setUp()
        self.adopt(self.fixture, self.fixture.fx)
        self.guide, self.taste = self.fixture.guide, self.fixture.taste

    def test_unlocked_publication_cannot_infer_principle_history_from_same_content_version(self):
        self.assertIsNotNone(self.initial["publication"]["manifest"].get("document_principles"))
        packet = pipeline.read_current_style_inputs(self.initial)
        current = next(row for row in packet["documents"] if row["path"] == self.guide)
        before = "修订 10; preserve its voice, conditions and exception.\nNo new name approved."
        self.assertIn(before, current["text"])
        revision = self.style_revision(
            self.initial, self.guide, before,
            "Reviewed local direction; preserve unchanged voice, conditions and exceptions.",
            lock_publication=False)
        baseline = revision["document"]["payload"]["baseline"]
        self.assertEqual(baseline["version_id"], self.initial["version_id"])
        self.assertEqual(baseline["documents"][self.guide]["content"], current["text"])
        self.assertEqual(baseline["documents"][self.guide]["sha256"], delta._sha(current["text"].encode()))
        manifest_path = self.initial["publication"]["manifest_ref"]["manifest_path"]
        self.assertNotIn(manifest_path, {ref["path"] for ref in revision["document"]["evidence_files"]})
        originals = self.signed_material_bytes(revision)
        # No intervening publication or content drift exists: complete role
        # receipts alone cannot recover the unspecified principle lineage.
        self.assertEqual(self.load()["version_id"], baseline["version_id"])
        self.reject(revision, "inherited document principles require the exact reviewed publication evidence")
        self.assert_signed_materials_unchanged(originals, revision)

    def test_two_style_revisions_start_from_effective_principles_not_old_physical_text(self):
        initial = pipeline.read_current_style_inputs(self.initial)
        documents = {row["path"]: row for row in initial["documents"]}
        before = "修订 10; preserve its voice, conditions and exception.\nNo new name approved."
        self.assertIn(before, documents[self.guide]["text"])
        first_after = "First reviewed local style direction; preserve uncertainty and all unaffected conditions."
        first = self.style_revision(self.initial, self.guide, before, first_after)
        physical_lock = next(ref["sha256"] for ref in first["input"]["files"] if ref["path"] == self.guide)
        effective_lock = first["document"]["payload"]["baseline"]["documents"][self.guide]["sha256"]
        self.assertNotEqual(physical_lock, effective_lock)
        self.advance(first)
        middle = self.load()
        middle_packet = pipeline.read_current_style_inputs(middle)
        middle_guide = next(row for row in middle_packet["documents"] if row["path"] == self.guide)
        self.assertEqual(middle_guide["text"], documents[self.guide]["text"].replace(before, first_after))
        self.assertEqual(middle["current_view"].read_bytes(self.guide), middle_guide["text"].encode())
        second_after = "Second reviewed local style direction; preserve uncertainty and every unrelated exception."
        second = self.style_revision(middle, self.guide, first_after, second_after)
        self.assertEqual(next(ref["sha256"] for ref in second["input"]["files"] if ref["path"] == self.guide),
                         second["document"]["payload"]["baseline"]["documents"][self.guide]["sha256"])
        self.advance(second)
        final = self.load()
        current = {row["path"]: row for row in pipeline.read_current_style_inputs(final)["documents"]}
        self.assertEqual(current[self.guide]["text"], documents[self.guide]["text"].replace(before, second_after))
        self.assertEqual(current[self.taste]["text"], documents[self.taste]["text"])
        self.assertEqual(final["current_view"].read_bytes(self.taste), self.initial["current_view"].read_bytes(self.taste))
        self.assertEqual(final["inputs"]["effective_items"]["items"], self.initial["inputs"]["effective_items"]["items"])
        self.assertEqual(final["current_view"].read_bytes(self.STYLE), self.initial["current_view"].read_bytes(self.STYLE))
        self.assert_chains(final, [first, second])
        self.assert_protected()

        source_pointer = (self.store / "current.json").read_bytes()
        destination = self.root / "build/refrozen-two-generation-style"
        delta.freeze_editorial_version(self.root, self.store, destination)
        read_bytes = Path.read_bytes

        def reject_old_store(path):
            self.assertFalse(path.resolve().is_relative_to(self.store.resolve()),
                             f"refrozen style read its former store: {path}")
            return read_bytes(path)

        with mock.patch.object(Path, "read_bytes", reject_old_store):
            refrozen = delta.load_editorial_version_inputs(self.root, destination)
            portable = pipeline.read_current_style_inputs(refrozen)
            self.assert_chains(refrozen, [first, second])
        self.assertEqual(refrozen["version_id"], final["version_id"])
        self.assertEqual({row["path"]: row["text"] for row in portable["documents"]},
                         {name: row["text"] for name, row in current.items()})
        self.assertEqual((self.store / "current.json").read_bytes(), source_pointer)
        self.assert_protected()

    def test_style_old_original_before_or_incorrect_effective_baseline_cannot_pass(self):
        old = self.style_revision(self.initial, self.guide, "原句 10; preserve its voice.", "New style.")
        self.reject(old, "before|occurrence|fragment|unique")
        before = "Keep this complete shared condition."
        wrong = self.style_revision(self.initial, self.guide, before, "New bounded condition.", mutate=lambda doc:
                                    doc["payload"]["baseline"]["documents"][self.guide].update(
                                        content=self.initial["current_view"].read_text(self.guide),
                                        sha256=delta._sha(self.initial["current_view"].read_bytes(self.guide))))
        self.reject(wrong, "baseline|effective|current")


if __name__ == "__main__":
    unittest.main()
