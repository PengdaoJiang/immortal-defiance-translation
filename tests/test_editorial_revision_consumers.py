"""Current consumers over synthetic, genuinely locked revision chains.

The real temporary publisher and receipt readers are used for supported paths.
Malformed-envelope tests isolate reader routing, never assert literary approval.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_literary_inputs as literary_fixture
from tests import test_editorial_current_pilot as pilot_fixture
from tests import test_editorial_revision_publication as publication_fixture
from tests import test_editorial_revision_m4 as m4_fixture


def publisher_for(root, store, version):
    # Reuse the real receipt fixture builder, not another signing implementation.
    fixture = publication_fixture.EditorialRevisionPublicationTests(methodName="runTest")
    fixture.fx, fixture.root, fixture.store = version, root, store
    fixture.fx.store = store
    fixture.item_id, fixture.asset = version.item_id, version.base.attachment_name
    fixture.sequence = 0
    return fixture


class RevisionItemConsumerTests(unittest.TestCase):
    def setUp(self):
        self.fx = literary_fixture.CurrentLiteraryInputsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        self.store = self.root / "build/revision-consumer"
        # New receipts may append to the live registry; the old version must
        # already own its historical registry bytes, as the real migrated store does.
        delta.freeze_editorial_version(self.root, self.fx.store, self.store)
        self.fx.store = self.fx.fx.store = self.store
        self.publisher = publisher_for(self.root, self.store, self.fx.fx.fx)

    def advance(self):
        revision = self.publisher.revision()
        self.publisher.advance(revision)
        return revision

    def test_two_real_revisions_keep_full_roles_conditions_and_same_path_generations(self):
        first, second = self.advance(), self.advance()
        loaded = self.publisher.load()
        pointer = (self.store / "current.json").read_bytes()
        packet = pipeline.read_current_literary_inputs(loaded, [self.publisher.item_id])
        inherited = next(ref for ref in packet["evidence_documents"]
                         if "revision_references" not in ref)
        with mock.patch.object(pipeline, "_read_supported_current_successor_chains",
                               side_effect=AssertionError("exact global evidence needs no successor replay")):
            pipeline.read_current_literary_document(
                loaded, source="evidence", path=inherited["path"], sha256=inherited["sha256"],
                version_id=loaded["version_id"], pointer_sha256=loaded["publication"]["pointer_sha256"])
        revisions = [row["revision_responsibility"] for row in packet["local_successors"]
                     if "revision_responsibility" in row]
        self.assertEqual(len(revisions), 2)
        for actual, original in zip(revisions, (first, second)):
            self.assertEqual(actual["document"], original["document"])
            self.assertEqual(actual["input_manifest"]["text"],
                             (self.root / original["document"]["input_manifest"]["path"]).read_bytes().decode())
            for report in actual["reports"]:
                self.assertEqual(report["text"].encode(), original["report_bytes"][report["path"]])
            self.assertFalse(actual["formal_acceptance"])
        # Two revision generations of one logical file must not overwrite each other.
        registry = [row for row in packet["evidence_documents"]
                    if row["path"] == "data/governance/task-receipts.tsv"]
        self.assertEqual(len(registry), 2)
        self.assertEqual(len({row["sha256"] for row in registry}), 2)
        self.assertTrue(all("text" not in row for row in registry))
        for reference in registry:
            body = pipeline.read_current_literary_document(
                loaded, source="evidence", path=reference["path"], sha256=reference["sha256"],
                version_id=loaded["version_id"], pointer_sha256=loaded["publication"]["pointer_sha256"])
            self.assertEqual(delta._sha(body["document"]["text"].encode()), reference["sha256"])
            self.assertEqual(body["revision_references"], reference["revision_references"])
        identities = [(row["path"], row["sha256"]) for row in packet["evidence_documents"]]
        self.assertEqual(len(identities), len(set(identities)))
        full = pipeline.read_current_literary_inputs(loaded, [self.publisher.item_id], include_document_text=True)
        self.assertEqual(full["local_successors"], packet["local_successors"])
        proof_paths = {"data/editorial/effective-items.json", "data/governance/task-receipts.tsv",
                       self.publisher.asset}
        for result in (packet, full):
            proofs = [ref for ref in result["evidence_documents"] if ref["path"] in proof_paths]
            self.assertEqual({ref["path"] for ref in proofs}, proof_paths)
            self.assertTrue(all("text" not in ref and ref["revision_references"] for ref in proofs))
            self.assertTrue(all(ref["path"] in {row["path"] for row in result["non_inlined_documents"]}
                                for ref in proofs))
            # A revision's baseline is exactly its selected object, not the
            # whole effective-items file or another object's complete record.
            for successor in result["local_successors"]:
                if "revision_responsibility" in successor:
                    payload = successor["revision_responsibility"]["document"]["payload"]
                    self.assertEqual(set(payload["baseline"]["items"]), {self.publisher.item_id})
                    self.assertNotIn("NOM-000002", payload["baseline"]["items"])
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)
        # Complete new responsibility is not assigned to unrelated same-package items.
        unrelated = pipeline.read_current_literary_inputs(loaded, ["NOM-000002"])
        self.assertEqual(unrelated["local_successors"], [])

    def test_current_check_counts_legacy_and_new_chains_separately(self):
        self.advance()
        code, report, errors = self.fx.fx.invoke("editorial-revision-check")
        self.assertEqual(code, 0, errors)
        self.assertEqual(report["coverage"]["historical_local_chains_checked"], 1)
        self.assertEqual(report["coverage"]["revision_chains_checked"], 1)
        self.assertFalse(report["formal_acceptance"])

    def test_missing_revision_frozen_report_has_no_live_fallback(self):
        revision = self.advance()
        name = revision["reports"][1]["path"]
        self.assertTrue((self.root / name).exists())
        def omit(manifest, files):
            entry = manifest["revision_chains"][0]
            entry["bindings"] = [ref for ref in entry["bindings"] if ref["path"] != name]
        self.publisher.fx.seal_invalid_test_version(omit)
        with self.assertRaises(delta.EditorialDeltaError):
            pipeline.read_current_literary_inputs(self.publisher.load(), [self.publisher.item_id])

    def test_unknown_document_and_style_shapes_are_explicitly_unsupported(self):
        self.advance()
        loaded = self.publisher.load()
        original = delta.read_current_successor_chains(loaded)
        mutations = [
            lambda payload: payload["changes"][0].update(document="data/editorial/pilot-approval.json"),
            lambda payload: payload["consumers"].append({"document": "docs/editorial/taste-profile.md", "operations": []}),
            lambda payload: payload["consumers"][0].update(current_asset="data/editorial/pilot-approval.json"),
            lambda payload: payload["consumers"][0].update(unrecognized="not silently ignored"),
        ]
        for mutate in mutations:
            entries = [dict(entry) for entry in original]
            entries[-1]["chain"] = dict(original[-1]["chain"])
            entries[-1]["chain"]["document"] = copy.deepcopy(original[-1]["chain"]["document"])
            mutate(entries[-1]["chain"]["document"]["payload"])
            with self.subTest(mutate=mutate), mock.patch.object(delta, "read_current_successor_chains", return_value=entries):
                with self.assertRaisesRegex(pipeline.PipelineError, "unsupported revision"):
                    pipeline._read_supported_current_successor_chains(loaded)


class RevisionPilotConsumerTests(unittest.TestCase):
    def setUp(self):
        self.fx = pilot_fixture.CurrentPilotInputsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        # Declare the synthetic fixture's exact item/key domains, without a
        # word-form inference or any new pilot operation.
        domains = {}
        view = self.fx.loaded["current_view"]
        for item in self.fx.loaded["inputs"]["effective_items"]["items"]:
            domains[item["item_id"]] = [row["record"]["association"]["source_key_sha256"]
                                      for row in pipeline.select_effective_item_uses(view, item)]
        def declare(manifest, files):
            name = "data/editorial/effective-items.json"
            effective = json.loads(files[name])
            for item in effective["items"]:
                item["item_record"]["actual_uses"]["source_key_sha256s"] = domains[item["item_id"]]
            files[name] = delta._encoded(effective)
        self.fx.version.seal_invalid_test_version(declare)
        self.store = self.root / "build/revision-pilot-consumer"
        delta.freeze_editorial_version(self.root, self.fx.store, self.store)
        self.publisher = publisher_for(self.root, self.store, self.fx.version)

    def test_item_revision_does_not_break_legacy_pilot_and_its_new_conditions_are_visible(self):
        before = pipeline.read_current_pilot_inputs(self.publisher.load(), ["PILOT-001"])
        self.publisher.item_id = before["current_naming_context"][0]["item"]["item_id"]
        revision = self.publisher.revision()
        self.publisher.advance(revision)
        loaded = self.publisher.load()
        after = pipeline.read_current_pilot_inputs(loaded, ["PILOT-001"])
        for field in ("samples", "reviewed_pilot_successors", "change_coverage"):
            self.assertEqual(after[field], before[field])
        scoped = after["current_naming_revision_responsibilities"]
        self.assertEqual(len(scoped), 1)
        self.assertEqual(scoped[0]["responsibility"]["document"], revision["document"])
        self.assertEqual(len(scoped[0]["responsibility"]["reports"]), 3)
        self.assertFalse(after["formal_acceptance"])
        entries = delta.read_current_successor_chains(loaded)
        entries[-1]["chain"]["document"]["payload"]["changes"][0]["document"] = "data/editorial/pilot-approval.json"
        with mock.patch.object(delta, "read_current_successor_chains", return_value=entries):
            with self.assertRaisesRegex(pipeline.PipelineError, "unsupported revision"):
                pipeline.read_current_pilot_inputs(loaded, ["PILOT-001"])


class RevisionM4ConsumerTests(unittest.TestCase):
    def setUp(self):
        self.fx = m4_fixture.M4PilotRevisionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)

    def document(self, loaded, name):
        return pipeline.read_current_literary_document(
            loaded, source="current", path=name,
            sha256=delta._sha(loaded["current_view"].read_bytes(name)), version_id=loaded["version_id"],
            pointer_sha256=loaded["publication"]["pointer_sha256"])

    def test_native_pilot_roles_conditions_and_exact_body_do_not_expand_sample_context(self):
        first = self.fx.pilot_revision(self.fx.initial, 'He said, "I had heard that only he knew."')
        self.fx.advance(first)
        second = self.fx.pilot_revision(self.fx.load(), 'He said, "I had been told that only he knew."',
            mutate=lambda doc: doc["payload"]["baseline"]["documents"][self.fx.PILOT].update(
                sha256=doc["payload"]["baseline"]["documents"][self.fx.PILOT]["sha256"].lower()))
        self.fx.advance(second)
        loaded = self.fx.load()
        packet = pipeline.read_current_pilot_inputs(loaded, ["PILOT-001"])
        self.assertEqual(packet["native_pilot_operations_projected"], 2)
        self.assertEqual(packet["change_coverage"]["explained_fields"], 2)
        for actual, original in zip(packet["native_pilot_successors"], (first, second)):
            self.assertEqual(actual["responsibility"]["document"], original["document"])
            self.assertEqual(len(actual["responsibility"]["reports"]), 3)
        self.assertEqual(len(packet["native_pilot_successors"]), 2)
        with mock.patch.object(pipeline, "_current_pilot_sources", side_effect=AssertionError("no sample expansion")), \
                mock.patch.object(pipeline, "_current_style_context", side_effect=AssertionError("no style expansion")):
            body = self.document(loaded, self.fx.PILOT)
        self.assertEqual(json.loads(body["document"]["text"]), loaded["current_view"].read_json(self.fx.PILOT))
        self.assertFalse(packet["formal_acceptance"])

    def test_item_pilot_and_style_share_native_effective_text_and_reject_unexplained_drift(self):
        initial = pipeline.read_current_style_inputs(self.fx.initial)
        guide = initial["documents"][0]
        revised = guide["text"] + "\nExact new scoped direction; keep all unchanged conditions.\n"
        revision = self.fx.style_revision(self.fx.initial, guide["path"], guide["text"], revised)
        self.fx.advance(revision)
        loaded = self.fx.load()
        style = pipeline.read_current_style_inputs(loaded)
        pilot = pipeline.read_current_pilot_inputs(loaded, ["PILOT-001"])
        item = pipeline.read_current_literary_inputs(loaded, [self.fx.signer.item_id])
        self.assertEqual(style["documents"], pilot["style_context"]["documents"])
        self.assertEqual(style["documents"], item["style_context"]["documents"])
        reference = copy.deepcopy(loaded["publication"]["manifest_ref"])
        expected = {"path": reference["manifest_path"], "sha256": reference["manifest_sha256"]}
        self.assertEqual(delta._sha((self.fx.root / expected["path"]).read_bytes()), expected["sha256"])
        for packet in (item, pilot, style):
            self.assertEqual(packet["publication_manifest"], expected)
            self.assertEqual(packet["pointer_sha256"], loaded["publication"]["pointer_sha256"])
            self.assertIsNot(packet["publication_manifest"], loaded["publication"]["manifest_ref"])
        # A returned lock is a fresh value, not a handle that can alter another
        # packet, the loaded publication or any later actual input read.
        for packet, read_again in (
            (item, lambda: pipeline.read_current_literary_inputs(loaded, [self.fx.signer.item_id])),
            (pilot, lambda: pipeline.read_current_pilot_inputs(loaded, ["PILOT-001"])),
            (style, lambda: pipeline.read_current_style_inputs(loaded)),
        ):
            packet["publication_manifest"].update(path="caller-not-a-publication", sha256="F" * 64)
            self.assertEqual(loaded["publication"]["manifest_ref"], reference)
            self.assertEqual(read_again()["publication_manifest"], expected)
            for other in (item, pilot, style):
                if other is not packet and other["publication_manifest"]["path"] != "caller-not-a-publication":
                    self.assertEqual(other["publication_manifest"], expected)
        self.assertEqual(style["native_style_successors"][0]["responsibility"]["document"], revision["document"])
        self.assertEqual(self.document(loaded, guide["path"])["document"]["text"], revised)
        self.fx.signer.fx.store = self.fx.store
        self.fx.signer.fx.seal_invalid_test_version(
            lambda manifest, files: files.update({guide["path"]: b"Unreviewed later drift.\n"}))
        with self.assertRaisesRegex(pipeline.PipelineError, "materialized current style"):
            pipeline.read_current_style_inputs(self.fx.load())


if __name__ == "__main__":
    unittest.main()
