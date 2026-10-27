"""Pure limited M4 projection and real frozen responsibility, not literary QA."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from tests import test_editorial_delta as revision_fixture
from tests import test_editorial_effective_version as version_fixture


PILOT = "data/editorial/pilot-approval.json"
GUIDE = "docs/editorial/translation-style-guide.md"
TASTE = "docs/editorial/taste-profile.md"


class RevisionM4ShapeTests(unittest.TestCase):
    def setUp(self):
        self.pilot = {"status": "approved", "subject_sha256": "historical-only", "samples": [
            {"sample_id": "PILOT-001", "notes": "Original full note.",
             "source_segments": [{"paragraph_id": "SU-1-P1", "zh": "原文"}],
             "target_segments": [{"paragraph_id": "SU-1-P1", "en": "Original English."}],
             "conditions": ["Keep the speaker's uncertainty."]},
            {"sample_id": "PILOT-002", "notes": "Untouched sample.", "target_segments": []}]}
        self.guide = "标题\r\nFirst complete condition.\r\nSecond complete condition.\r\nEnd\r\n"

    def document(self, *, stage="M4", items=None, documents=None, changes=None):
        baseline = {"version_id": "A" * 64, "items": {} if items is None else items}
        if documents is not None:
            baseline["documents"] = documents
        return {"schema": "editorial-revision-v1", "stage": stage, "scope_id": "M4-ISOLATED",
                "input_manifest": {"path": "data/input.json", "sha256": "B" * 64}, "evidence_files": [],
                "payload": {"baseline": baseline, "changes": changes or [],
                            "conditions": {"voice": "Uncertainty is unchanged."}, "consumers": []},
                "producer_receipt_id": "P", "review_receipt_id": "C", "adjudication_receipt_id": "A",
                "dossier_path": "data/p.json"}

    def doc_ref(self, content):
        raw = content.encode("utf-8") if isinstance(content, str) else delta._encoded(content)
        return {"sha256": delta._sha(raw), "content": copy.deepcopy(content)}

    def pilot_change(self, **overrides):
        return {"document": PILOT, "pointer": "/samples/0/target_segments/0/en",
                "before": "Original English.", "after": "Revised English.", **overrides}

    def style_document(self):
        return self.document(documents={GUIDE: self.doc_ref(self.guide)}, changes=[
            {"document": GUIDE, "before": "First complete condition.", "after": "Revised complete condition."}])

    def test_existing_item_only_shape_and_mixed_m4_partition_are_independent_copies(self):
        item = {"item_id": "NOM-1", "conditions": ["old full condition"]}
        change = {"record_key": "NOM-1", "pointer": "/conditions",
                  "before": item["conditions"], "after": ["new full condition"]}
        for stage in ("M2", "M3", "M4"):
            document = self.document(stage=stage, items={"NOM-1": item}, changes=[change])
            self.assertEqual(delta.validate_revision_application_shape(document),
                             {"item_changes": [change], "document_changes": {}})
        document = self.document(items={"NOM-1": item}, documents={PILOT: self.doc_ref(self.pilot)},
                                 changes=[self.pilot_change(), change])
        original = copy.deepcopy(document)
        result = delta.validate_revision_application_shape(document)
        self.assertEqual(result, {"item_changes": [change], "document_changes": {PILOT: [self.pilot_change()]}})
        result["item_changes"][0]["after"].append("caller mutation")
        result["document_changes"][PILOT][0]["after"] = "caller mutation"
        self.assertEqual(document, original)

    def test_document_only_scope_and_all_three_documents_are_supported(self):
        changes = [self.pilot_change(),
                   {"document": GUIDE, "before": "First complete condition.", "after": "Guide change."},
                   {"document": TASTE, "before": "Taste original.", "after": "Taste change."}]
        document = self.document(documents={PILOT: self.doc_ref(self.pilot), GUIDE: self.doc_ref(self.guide),
                                            TASTE: self.doc_ref("Taste original.\r\n")}, changes=changes)
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("pure helper read a file")), \
                mock.patch.object(Path, "write_bytes", side_effect=AssertionError("pure helper wrote a file")):
            result = delta.validate_revision_application_shape(document)
        self.assertEqual(result["item_changes"], [])
        self.assertEqual(set(result["document_changes"]), {PILOT, GUIDE, TASTE})
        self.assertNotIn("accepted", result)

    def test_baseline_empty_unknown_malformed_hash_content_and_non_m4_reject(self):
        for defect in ("empty", "missing-items", "extra-key", "bad-version", "bad-items", "bad-documents",
                       "unknown-document", "bad-hash", "extra-ref-key", "wrong-content", "non-m4", "invalid-text"):
            document = self.style_document()
            baseline = document["payload"]["baseline"]
            if defect == "empty": baseline.update(items={}, documents={})
            elif defect == "missing-items": baseline.pop("items")
            elif defect == "extra-key": baseline["accepted"] = True
            elif defect == "bad-version": baseline["version_id"] = "not-a-version"
            elif defect == "bad-items": baseline["items"] = []
            elif defect == "bad-documents": baseline["documents"] = []
            elif defect == "unknown-document": baseline["documents"] = {"AGENTS.md": self.doc_ref(self.guide)}
            elif defect == "bad-hash": baseline["documents"][GUIDE]["sha256"] = "F" * 63
            elif defect == "extra-ref-key": baseline["documents"][GUIDE]["accepted"] = True
            elif defect == "wrong-content": baseline["documents"][GUIDE]["content"] = {}
            elif defect == "non-m4": document["stage"] = "M3"
            else: baseline["documents"][GUIDE]["content"] = "\ud800"
            with self.subTest(defect=defect), self.assertRaises(delta.EditorialDeltaError):
                delta.validate_revision_application_shape(document)

    def test_changes_cover_exact_declared_scope_and_reject_unknown_item_shapes(self):
        item_change = {"record_key": "NOM-1", "pointer": "/note", "before": "old", "after": "new"}
        for defect in ("missing-item", "missing-document", "undeclared-item", "undeclared-document",
                       "both-targets", "no-target", "unknown-item-field", "invalid-item-operation"):
            document = self.style_document()
            document["payload"]["baseline"]["items"] = {"NOM-1": {"note": "old"}}
            document["payload"]["changes"].append(copy.deepcopy(item_change))
            changes = document["payload"]["changes"]
            if defect == "missing-item": changes.pop()
            elif defect == "missing-document": changes.pop(0)
            elif defect == "undeclared-item": changes[1]["record_key"] = "NOM-2"
            elif defect == "undeclared-document": changes[0]["document"] = TASTE
            elif defect == "both-targets": changes[1]["document"] = GUIDE
            elif defect == "no-target": changes[1].pop("record_key")
            elif defect == "unknown-item-field": changes[1]["reason"] = "Opaque extension"
            else: changes[1]["op"] = "remove"
            with self.subTest(defect=defect), self.assertRaises(delta.EditorialDeltaError):
                delta.validate_revision_application_shape(document)

    def test_pilot_exact_replacements_preserve_ids_conditions_source_and_other_samples(self):
        changes = [self.pilot_change(), self.pilot_change(pointer="/samples/0/notes",
                   before="Original full note.", after="Revised full note, with its conditions.")]
        original = copy.deepcopy(self.pilot)
        expected = copy.deepcopy(self.pilot)
        expected["samples"][0]["notes"] = changes[1]["after"]
        expected["samples"][0]["target_segments"][0]["en"] = changes[0]["after"]
        result = delta.project_revision_document(PILOT, self.pilot, changes)
        self.assertEqual(result, expected)
        result["samples"][0]["conditions"].clear()
        self.assertEqual(self.pilot, original)

    def test_pilot_unsupported_locations_types_add_identity_and_duplicate_reject(self):
        variants = [self.pilot_change(pointer=pointer) for pointer in (
            "/samples/0/sample_id", "/samples/0/source_segments/0/zh", "/samples/0",
            "/samples/0/target_segments", "/samples/00/notes", "/samples/-1/notes",
            "/samples/9/notes", "/status")]
        variants.extend((self.pilot_change(op="replace"), self.pilot_change(before_is_absent=True),
                         self.pilot_change(before="wrong"), self.pilot_change(after={}),
                         self.pilot_change(path=PILOT)))
        for row in variants:
            with self.subTest(row=row), self.assertRaises(delta.EditorialDeltaError):
                delta.project_revision_document(PILOT, self.pilot, [row])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "overlapping"):
            delta.project_revision_document(PILOT, self.pilot, [self.pilot_change(), self.pilot_change()])
        broken = copy.deepcopy(self.pilot)
        broken["samples"] = {"0": broken["samples"][0]}
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_revision_document(PILOT, broken, [self.pilot_change()])

    def test_style_simultaneous_fragments_do_not_rewrite_new_text_or_normalize_bytes(self):
        changes = [{"document": GUIDE, "before": "First complete condition.", "after": "Second complete condition."},
                   {"document": GUIDE, "before": "Second complete condition.", "after": "Final condition."}]
        expected = "标题\r\nSecond complete condition.\r\nFinal condition.\r\nEnd\r\n"
        for rows in (changes, list(reversed(changes))):
            self.assertEqual(delta.project_revision_document(GUIDE, self.guide, rows).encode(), expected.encode())
        self.assertTrue(self.guide.startswith("标题\r\nFirst"))

    def test_style_missing_empty_nonunique_and_overlapping_original_spans_reject(self):
        for content, befores in (("abc", [""]), ("abc", ["missing"]), ("ababa", ["aba"]),
                                 ("abcde", ["abc", "cde"]), ("abcde", ["abc", "abc"])):
            changes = [{"document": GUIDE, "before": before, "after": "new"} for before in befores]
            with self.subTest(content=content, befores=befores), self.assertRaises(delta.EditorialDeltaError):
                delta.project_revision_document(GUIDE, content, changes)
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_revision_document(GUIDE, self.guide, [{"document": GUIDE, "before": "First",
                                                                 "after": "New", "pointer": "/text"}])


class RevisionM4FrozenSuccessorTests(unittest.TestCase):
    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.fx.initialize()
        self.root = self.fx.root
        self.store = self.root / "build/frozen-m4-shape"
        delta.freeze_editorial_version(self.root, self.fx.store, self.store)
        self.fx.store = self.store
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def seal(self, *, mixed=False, bad_item_changes=False, empty_legacy=False):
        fx = revision_fixture.EditorialDeltaTests(methodName="runTest")
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        document, rows, path = fx.revision_fixture(stage="M4")
        current = self.loaded["current_view"]
        text = current.read_text(GUIDE)
        effective = current.read_json("data/editorial/effective-items.json")
        item = effective["items"][0]
        item_id = item["item_id"]
        document["payload"]["baseline"] = {"version_id": current.version_id,
            "items": {item_id: copy.deepcopy(item["item_record"])} if mixed else {},
            "documents": {GUIDE: {"sha256": delta._sha(text.encode()), "content": text}}}
        document_change = {"document": GUIDE, "before": text, "after": "Complete reviewed guide condition.\n"}
        item_changes = [{"record_key": item_id, "pointer": "/conditions",
                         "before": item["item_record"]["conditions"], "after": ["Complete revised condition."]}] if mixed else []
        document["payload"]["changes"] = [document_change, *item_changes]
        document["payload"]["conditions"] = {"scope": "Whole condition remains readable; not a new stage acceptance."}
        subject = delta.revision_subject_sha256(document)
        for index, row in enumerate(rows):
            raw = delta._encoded({"subject_sha256": subject, "role": row["role"],
                                  "complete_conditions": document["payload"]["conditions"]})
            fx.put(row["output_path"], raw)
            row["output_sha256"] = delta._sha(raw)
            if index:
                row["input_sha256"] = rows[index - 1]["output_sha256"]
        fx.write_revision_registry(rows)
        fx.put(path.relative_to(fx.root).as_posix(), document)
        chain = delta.read_revision_chain(fx.root, path)
        bindings = []
        for index, ref in enumerate(chain["bindings"]):
            storage = f"build/frozen-m4-responsibility/{index}.blob"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(chain["evidence_view"].read_bytes(ref["path"]))
            bindings.append({**ref, "storage_path": storage})
        successor = {"scope": [item_id] if mixed else [],
                     "review_chain": {"kind": "editorial-revision-v1", **chain["revision_ref"]},
                     "item_changes": [document_change, *item_changes] if bad_item_changes else item_changes}
        if empty_legacy:
            effective["local_successors"][0]["scope"] = []
        effective["local_successors"].append(successor)

        def mutate(manifest, files):
            manifest["revision_chains"] = [{"revision": chain["revision_ref"], "bindings": bindings}]
            files["data/editorial/effective-items.json"] = delta._encoded(effective)
        self.fx.seal_invalid_test_version(mutate)  # Mechanical fixture, not a publication/acceptance claim.
        publication, view, _ = self.fx.pointer_view()
        return {"publication": publication, "version_id": view.version_id, "current_view": view,
                "evidence_view": self.loaded["evidence_view"]}, document

    def test_document_only_native_empty_scope_reads_complete_frozen_chain_without_live_files(self):
        loaded, document = self.seal()
        original_read = Path.read_bytes

        def frozen_only(path):
            self.assertTrue(path.is_relative_to(self.store)
                            or path.is_relative_to(self.root / "build/frozen-m4-responsibility"), path)
            return original_read(path)
        with mock.patch.object(Path, "read_bytes", frozen_only):
            chains = delta.read_current_successor_chains(loaded)
        self.assertEqual([entry["kind"] for entry in chains], ["legacy", "editorial-revision-v1"])
        self.assertEqual(chains[1]["successor"]["scope"], [])
        self.assertEqual(chains[1]["successor"]["item_changes"], [])
        self.assertEqual(chains[1]["chain"]["document"], document)
        self.assertEqual(len(set(chains[1]["chain"]["recorded_task_ids"])), 3)
        self.assertFalse(chains[1]["chain"]["formal_acceptance"])

    def test_mixed_native_only_records_item_changes_and_legacy_scope_stays_required(self):
        loaded, document = self.seal(mixed=True)
        chains = delta.read_current_successor_chains(loaded)
        self.assertEqual(chains[1]["successor"]["item_changes"], document["payload"]["changes"][1:])
        loaded, _ = self.seal(mixed=True, bad_item_changes=True)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "item_changes"):
            delta.read_current_successor_chains(loaded)
        loaded, _ = self.seal(empty_legacy=True)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "nonempty item scope"):
            delta.read_current_successor_chains(loaded)


class RevisionM4LegacyOrderingTests(unittest.TestCase):
    def test_first_legacy_principles_cannot_be_inserted_before_native_style(self):
        from tests import test_editorial_revision_m4 as m4_fixture

        fixture = m4_fixture.M4StyleRevisionTests(methodName="runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        # Begin with the original accepted guide, before the optional legacy
        # principle migration. Present archival evidence alone is not guidance.
        version = fixture.fixture.fx
        version.store = fixture.store
        version.seal_invalid_test_version(lambda manifest, files: manifest.pop("document_principles"))
        initial = fixture.load()
        revision = fixture.style_revision(initial, fixture.guide,
            "Keep this complete shared condition.", "Keep this exact reviewed local condition and its exception.")
        fixture.advance(revision)
        current = fixture.load()
        before = {path: path.read_bytes() for path in fixture.store.rglob("*") if path.is_file()}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "principles cannot be inserted"):
            delta.bind_document_principles(fixture.root, fixture.store, *fixture.fixture.rules.refs,
                expected_pointer_sha256=current["publication"]["pointer_sha256"])
        self.assertEqual(before, {path: path.read_bytes() for path in fixture.store.rglob("*") if path.is_file()})

    def test_new_legacy_pilot_after_native_rejects_even_equal_after_but_exact_replay_survives(self):
        from tests import test_editorial_revision_m4 as m4_fixture

        fixture = m4_fixture.M4PilotRevisionTests(methodName="runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        revision = fixture.pilot_revision(fixture.initial, 'He said, "I had been told that only he knew."')
        fixture.advance(revision)
        loaded = fixture.load()
        proposal = copy.deepcopy(fixture.fixture.proposal)
        proposal["operations"][0]["after"] = revision["document"]["payload"]["changes"][0]["after"]
        current = loaded["current_view"].read_json(fixture.PILOT)
        for row in proposal["operations"]:
            tokens = delta._tokens(row["pointer"])
            self.assertEqual(delta._member(delta._parent(current, tokens), tokens[-1]), row["after"])

        # This is another real locked chain, not the already-applied lock set.
        # Its final pilot values equal current, but inserting its historical
        # interpretation before the native chain would change that chain's before.
        version = fixture.fixture.version
        fields, carriers = version.second_rows()
        chain = version.separate_chain(fields, carriers, label="late_pilot",
            extra_outputs={"m4-impact-proposal.json": delta._encoded(proposal)})
        pointer = loaded["publication"]["pointer_sha256"]
        before = {path: path.read_bytes() for path in fixture.store.rglob("*") if path.is_file()}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "legacy pilot proposal cannot follow"):
            delta.advance_reviewed_editorial_version(fixture.root, fixture.store, *chain.locks,
                                                    expected_pointer_sha256=pointer)
        self.assertEqual(before, {path: path.read_bytes() for path in fixture.store.rglob("*") if path.is_file()})

        old_locks = loaded["publication"]["manifest"]["legacy_review_chains"][-1]
        result = delta.advance_reviewed_editorial_version(fixture.root, fixture.store, *old_locks,
                                                         expected_pointer_sha256=pointer)
        self.assertTrue(result["already_applied"])
        self.assertEqual(result["transported_operations"], 0)
        self.assertEqual(result["version_id"], loaded["version_id"])
        self.assertEqual(before, {path: path.read_bytes() for path in fixture.store.rglob("*") if path.is_file()})


if __name__ == "__main__":
    unittest.main()
