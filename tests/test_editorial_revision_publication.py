"""New revisions over a real isolated baseline; no mocked literary acceptance.

All identities, receipts and judgments here are synthetic temporary fixtures.
The tests prove transport/closure contracts, not the quality of those judgments.
"""
from __future__ import annotations

import copy
import csv
import io
import os
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_effective_version as version_fixture


class EditorialRevisionPublicationTests(unittest.TestCase):
    APPLICABILITY_LIMIT = (
        "New applicability limit: use this rendering only in explicitly attributed hearsay; "
        "never transfer it to an omniscient narrator assertion.")

    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.item_id = self.fx.item_id
        self.asset = self.fx.base.attachment_name
        self.naming_table = "data/nomenclature/name-analysis.tsv"
        header = pipeline.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]
        self.naming_rows = [
            {"name_analysis_id": f"NAME-{index:06d}", "item_id": f"NOM-{index:06d}",
             "structure_type": "surname-given-name", "status": "approved",
             "notes": f"Full original name analysis {index}; retain speaker and disclosure limits."}
            for index in (1, 2)]
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\r\n")
        writer.writerow(header)
        writer.writerows([row.get(field, "") for field in header] for row in self.naming_rows)
        table_ref = self.fx.base.write(self.naming_table, stream.getvalue().encode())
        for locks in (self.fx.base.formal, self.fx.base.manifest["formal_projection_locks"]):
            next(row for row in locks if row["path"] == self.naming_table).update(table_ref)
        # The older fixture intentionally had no key-domain declaration. Give
        # each temporary object its own exact domain, then genuinely re-sign it.
        for item, key in zip(self.fx.base.package_document["item_records"], ("A" * 64, "B" * 64)):
            item["actual_uses"]["source_key_sha256s"] = [key]
        self.fx.base.sync_package()
        self.fx.base.sync_controls()
        self.fx.base.sync_project()
        self.fx.old_producer = copy.deepcopy(self.fx.base.package["producer"])
        self.fx.fields[0]["document_sha256"] = self.fx.old_producer["output_sha256"]
        self.fx.sign_legacy()
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}
        self.fx.initialize()
        # New registry generations must not mutate the accepted baseline's
        # evidence. Exercise the same self-contained baseline as the real store.
        frozen_store = self.root / "build/frozen-revision-baseline"
        delta.freeze_editorial_version(self.root, self.store, frozen_store)
        self.store = frozen_store
        self.initial = self.load()
        self.sequence = 0

    def load(self):
        return delta.load_editorial_version_inputs(self.root, self.store)

    def item(self, loaded, item_id=None):
        return next(row for row in loaded["inputs"]["effective_items"]["items"]
                    if row["item_id"] == (item_id or self.item_id))

    def revision(self, loaded=None, *, operations=(), table_change=None, mutate=None,
                 stage="M3", scope_id=None, payload=None, input_paths=None, lock_publication=True,
                 input_items=None, mutate_input=None):
        """Sign a full current baseline, exact edits and explicit use-domain disposition."""
        loaded = self.load() if loaded is None else loaded
        self.sequence += 1
        prefix = f"data/editorial/revisions/isolated-{self.sequence}"
        selected, view = self.item(loaded), loaded["current_view"]
        domains = {}
        for selected_use in pipeline.select_effective_item_uses(view, selected):
            domains.setdefault(selected_use["current_asset"], []).append(
                selected_use["record"]["association"]["source_key_sha256"])
        consumers = [{"item_id": self.item_id, "current_asset": name,
                      "current_asset_sha256": delta._sha(view.read_bytes(name)),
                      "source_key_sha256s": keys, "operations": copy.deepcopy(list(operations))}
                     for name, keys in sorted(domains.items())]
        files = {"data/editorial/effective-items.json", *(ref["path"] for ref in selected["bindings"])}
        if input_items is not None:
            files.remove("data/editorial/effective-items.json")
            files.update(ref["path"] for item_id in input_items for ref in self.item(loaded, item_id)["bindings"])
        if table_change is not None:
            consumers.append(copy.deepcopy(table_change))
            files.add(table_change["table"])
        if input_paths is not None:
            files = set(input_paths)
        locks = [{"path": name, "sha256": delta._sha(view.read_bytes(name))} for name in sorted(files)]
        input_document = {"version_id": loaded["version_id"], "files": locks}
        if input_items is not None:
            input_document["items"] = {item_id: delta._sha(delta._encoded(self.item(loaded, item_id)))
                                       for item_id in input_items}
        if mutate_input:
            mutate_input(input_document)
        input_ref = self.fx.base.write_json(prefix + "/input.json", input_document)
        before = copy.deepcopy(selected["item_record"]["conditions"])
        conditions = {
            "reason": "Complete synthetic local reasoning, not a name-only update.",
            "voice": "quoted character, not omniscient narrator",
            "conditions": ["only when addressed", {"uncertainty": "the speaker may be wrong"}],
            "exceptions": ["Never transfer to another same-shaped object."],
            "inheritance": "All unmodified object content and original responsibility remain.",
        }
        document = {
            "schema": "editorial-revision-v1", "stage": stage, "scope_id": scope_id or self.item_id,
            "input_manifest": input_ref, "evidence_files": [input_ref, *locks],
            "payload": {
                "baseline": {"version_id": loaded["version_id"],
                             "items": {self.item_id: copy.deepcopy(selected["item_record"])}},
                "changes": [{"record_key": self.item_id, "pointer": "/conditions", "before": before,
                             "after": [*before, f"Exact new local limitation {self.sequence}."]}],
                "conditions": conditions, "consumers": consumers,
            },
            "producer_receipt_id": "pending", "review_receipt_id": "pending",
            "adjudication_receipt_id": "pending", "dossier_path": "pending",
        }
        if payload is not None:
            document["payload"] = copy.deepcopy(payload)
        if lock_publication:
            document["evidence_files"].append(self.publication_evidence(loaded))
        if mutate:
            mutate(document)
        conditions = document["payload"]["conditions"]
        subject = delta.revision_subject_sha256(document)
        workspace = self.fx.base.workspace
        chain = workspace.add_accepted_chain(stage=stage, scope_id=document["scope_id"],
                                             subject_sha256=subject, label=f"revision-{self.sequence}")
        ids = (chain.producer_receipt_id, chain.review_receipt_id, chain.adjudication_receipt_id)
        report_refs, report_bytes = [], {}
        previous_hash = input_ref["sha256"]
        for role, receipt_id in zip(("producer", "counter-reviewer", "adjudicator"), ids):
            receipt = next(row for row in workspace._rows if row["receipt_id"] == receipt_id)
            report = {"subject_sha256": subject, "role": role, "conditions": copy.deepcopy(conditions),
                      "reason": f"Full synthetic {role} reasoning, with explicit scope and limitations.",
                      "disposition": "accepted" if role == "adjudicator" else "completed",
                      "payload_examined": copy.deepcopy(document["payload"])}
            name = f"{prefix}/{role}.json"
            ref = self.fx.base.write_json(name, report)
            receipt.update(input_sha256=previous_hash, output_path=name, output_sha256=ref["sha256"])
            previous_hash = ref["sha256"]
            report_refs.append(ref)
            report_bytes[name] = (self.root / name).read_bytes()
        document.update(producer_receipt_id=ids[0], review_receipt_id=ids[1],
                        adjudication_receipt_id=ids[2], dossier_path=report_refs[0]["path"])
        self.assertEqual(delta.revision_subject_sha256(document), subject)
        workspace._write_registry()
        reference = self.fx.base.write_json(prefix + "/revision.json", document)
        return {"path": self.root / reference["path"], "document": document, "reports": report_refs,
                "report_bytes": report_bytes, "ids": ids, "input": input_document,
                "pointer": loaded["publication"]["pointer_sha256"]}

    @staticmethod
    def publication_evidence(loaded):
        ref = loaded["publication"]["manifest_ref"]
        return {"path": ref["manifest_path"], "sha256": ref["manifest_sha256"]}

    def conditions_only_revision(self, loaded):
        def mutate(document):
            change = document["payload"]["changes"][0]
            change["after"] = copy.deepcopy(change["before"])
            document["payload"]["conditions"]["conditions"].append(self.APPLICABILITY_LIMIT)
        return self.revision(loaded, mutate=mutate)

    def advance(self, revision, *, pointer=None):
        return delta.advance_editorial_revision(
            self.root, self.store, revision["path"],
            expected_pointer_sha256=revision["pointer"] if pointer is None else pointer)

    def assert_sources_unchanged(self):
        for name, raw in self.originals.items():
            if name != "data/governance/task-receipts.tsv":
                self.assertEqual((self.root / name).read_bytes(), raw, name)

    def assert_rejected_without_pointer_change(self, revision, *, pointer=None, pattern=None):
        path = self.store / "current.json"
        before = path.read_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, pattern or ".+"):
            self.advance(revision, pointer=pointer)
        self.assertEqual(path.read_bytes(), before)
        self.assert_sources_unchanged()

    def test_fixture_registers_real_independent_chain_with_complete_current_input_locks(self):
        revision = self.revision()
        bindings = [{"path": name, "storage_path": storage, "sha256": digest}
                    for name, (storage, digest) in self.initial["current_view"]._entries.items()]
        names = [revision["path"].relative_to(self.root).as_posix(),
                 revision["document"]["input_manifest"]["path"], "data/governance/task-receipts.tsv",
                 self.publication_evidence(self.initial)["path"],
                 *(ref["path"] for ref in revision["reports"])]
        bindings.extend({"path": name, "storage_path": name, "sha256": delta._sha((self.root / name).read_bytes())}
                        for name in names)
        chain = delta.read_revision_chain(self.root, revision["path"],
                                         evidence_view=delta.PinnedEditorialView(self.root, bindings))
        self.assertEqual(chain["document"], revision["document"])
        self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
        self.assertFalse(chain["formal_acceptance"])
        self.assertEqual(len(revision["document"]["payload"]["consumers"]), 1)
        self.assertEqual(revision["document"]["payload"]["consumers"][0]["source_key_sha256s"], ["A" * 64])
        publication = self.publication_evidence(self.initial)
        self.assertIn(publication, revision["document"]["evidence_files"])
        self.assertNotIn(publication["path"], {ref["path"] for ref in revision["input"]["files"]})
        locked = [ref for ref in chain["bindings"] if ref["path"] == publication["path"]]
        self.assertEqual(len(locked), 1)
        self.assertEqual(locked[0]["sha256"], publication["sha256"])
        self.assertEqual(chain["evidence_view"].read_bytes(publication["path"]),
                         (self.root / publication["path"]).read_bytes())

    def test_presigned_disjoint_item_bindings_can_advance_without_resigning(self):
        first = self.revision(self.initial, input_items=[self.item_id])
        second_id = next(row["item_id"] for row in self.initial["inputs"]["effective_items"]["items"]
                         if row["item_id"] != self.item_id)
        original_id = self.item_id
        try:
            self.item_id = second_id
            second = self.revision(self.initial, input_items=[self.item_id])
        finally:
            self.item_id = original_id
        protected = {self.root / "data/governance/task-receipts.tsv"}
        for revision in (first, second):
            protected.update((revision["path"], self.root / revision["document"]["input_manifest"]["path"]))
            protected.update(self.root / ref["path"] for ref in revision["reports"])
        original_documents = {path: path.read_bytes() for path in protected}
        self.advance(first)
        middle = self.load()
        self.assertEqual(self.item(middle, second_id), self.item(self.initial, second_id))
        self.assertEqual(middle["current_view"].read_bytes(self.asset), self.initial["current_view"].read_bytes(self.asset))
        self.advance(second, pointer=middle["publication"]["pointer_sha256"])
        final = self.load()
        for item_id, revision in ((original_id, first), (second_id, second)):
            self.assertEqual(self.item(final, item_id)["item_record"]["conditions"],
                             revision["document"]["payload"]["changes"][0]["after"])
            self.assertEqual(revision["path"].read_bytes(), original_documents[revision["path"]])
            self.assertNotIn("data/editorial/effective-items.json", {ref["path"] for ref in revision["input"]["files"]})
        native = [entry["chain"] for entry in delta.read_current_successor_chains(final)
                  if entry["kind"] == "editorial-revision-v1"]
        for chain, revision in zip(native, (first, second)):
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for report in chain["reports"]:
                self.assertEqual(report["text"].encode(), revision["report_bytes"][report["path"]])
        for path, raw in original_documents.items():
            self.assertEqual(path.read_bytes(), raw, path)
        self.assert_sources_unchanged()

    def test_item_lock_protocol_rejects_invalid_ids_hashes_markers_and_missing_inputs(self):
        second = "NOM-000002"
        cases = [
            ("empty", lambda row: row.update(items={}), "item locks"),
            ("missing-write", lambda row: row.update(items={second: delta._sha(delta._encoded(self.item(self.initial, second)))}), "item locks"),
            ("bad-id", lambda row: row["items"].update({"../NOM-000001": "A" * 64}), "item locks"),
            ("unknown-id", lambda row: row["items"].update({"NOM-999999": "A" * 64}), "unknown/ambiguous"),
            ("wrong-hash", lambda row: row["items"].update({self.item_id: "0" * 64}), "complete item binding"),
            ("another-item-hash", lambda row: row["items"].update({self.item_id: delta._sha(delta._encoded(self.item(self.initial, second)))}), "complete item binding"),
            ("malformed-hash", lambda row: row["items"].update({self.item_id: "not-a-hash"}), "item locks"),
            ("unknown-marker", lambda row: row.update(item_locks=row.pop("items")), "version/files"),
            ("missing-attachment", lambda row: row.update(files=[]), "omits a current object/attachment"),
        ]
        for label, mutate, pattern in cases:
            with self.subTest(label=label):
                revision = self.revision(self.initial, input_items=[self.item_id], mutate_input=mutate)
                self.assert_rejected_without_pointer_change(revision, pattern=pattern)
        unlocked = self.revision(self.initial, input_items=[self.item_id], lock_publication=False)
        self.assert_rejected_without_pointer_change(unlocked, pattern="exact reviewed publication")
        # Removing the opt-in marker does not silently waive the old whole-file contract.
        old = self.revision(self.initial, input_items=[self.item_id],
                            mutate_input=lambda row: row.pop("items"))
        self.assert_rejected_without_pointer_change(old, pattern="omits a current object/attachment")

    def test_item_locks_preserve_explicit_whole_file_locks(self):
        first = self.revision(self.initial, input_items=[self.item_id])
        original_id = self.item_id
        try:
            self.item_id = "NOM-000002"
            locked = self.revision(self.initial, input_items=[self.item_id],
                input_paths=["data/editorial/effective-items.json", self.asset])
            old = self.revision(self.initial)
        finally:
            self.item_id = original_id
        self.advance(first)
        current = self.load()
        for revision in (locked, old):
            self.assert_rejected_without_pointer_change(revision,
                pointer=current["publication"]["pointer_sha256"], pattern="current input differs")

    def test_item_locks_reject_same_item_changes_and_read_only_dependency_limits(self):
        def condition_only(document):
            change = document["payload"]["changes"][0]
            change["after"] = copy.deepcopy(change["before"])
            document["payload"]["conditions"]["conditions"].append(self.APPLICABILITY_LIMIT)
        first = self.revision(self.initial, input_items=[self.item_id], mutate=condition_only)
        same = self.revision(self.initial, input_items=[self.item_id])
        original_id = self.item_id
        try:
            self.item_id = "NOM-000002"
            dependent = self.revision(self.initial, input_items=[self.item_id, original_id])
            independent = self.revision(self.initial, input_items=[self.item_id])
        finally:
            self.item_id = original_id
        self.advance(first)
        current = self.load()
        self.assertEqual(self.item(current), self.item(self.initial))
        self.assertEqual(current["version_id"], self.initial["version_id"])
        for revision in (same, dependent):
            self.assert_rejected_without_pointer_change(revision,
                pointer=current["publication"]["pointer_sha256"], pattern="applicable literary responsibility")
        self.advance(independent, pointer=current["publication"]["pointer_sha256"])

    def test_item_locks_inherit_unchanged_read_only_items_but_not_shared_attachment_drift(self):
        valid = self.revision(self.initial, input_items=[self.item_id, "NOM-000002"])
        stale = self.revision(self.initial, input_items=[self.item_id])
        self.advance(valid)
        current = self.load()
        self.assert_rejected_without_pointer_change(stale,
            pointer=current["publication"]["pointer_sha256"], pattern="applicable literary responsibility")
        self.assertEqual(self.item(current, "NOM-000002"), self.item(self.initial, "NOM-000002"))
        raw = current["current_view"].read_bytes(self.asset)
        old_reason = delta._json(raw.splitlines()[0])["current_projection"]["reason"]
        first = self.revision(current, input_items=[self.item_id], operations=[{
            "source_key_sha256": "A" * 64, "pointer": "/current_projection/reason",
            "before": old_reason, "after": "A new exact current local reason."}])
        original_id = self.item_id
        try:
            self.item_id = "NOM-000002"
            second = self.revision(current, input_items=[self.item_id])
        finally:
            self.item_id = original_id
        self.advance(first)
        changed = self.load()
        self.assertEqual(self.item(changed, "NOM-000002")["item_record"],
                         self.item(current, "NOM-000002")["item_record"])
        self.assert_rejected_without_pointer_change(second,
            pointer=changed["publication"]["pointer_sha256"], pattern="current input differs")

    def test_item_locks_track_noop_legacy_limits_only_for_their_actual_scope(self):
        unrelated = self.revision(self.initial, input_items=[self.item_id])
        original_id = self.item_id
        try:
            self.item_id = "NOM-000002"
            related = self.revision(self.initial, input_items=[self.item_id])
        finally:
            self.item_id = original_id
        original = self.fx.base.package_document["item_records"][1]
        fields = [{"item_id": "NOM-000002", "document": self.fx.old_producer["output_path"],
            "document_sha256": self.fx.old_producer["output_sha256"], "pointer": "/item_records/1/conditions",
            "before": original["conditions"], "after": original["conditions"]}]
        legacy = self.fx.separate_chain(fields, [], label="noop_limits")
        report = legacy.role_files["a"][1]
        raw = (self.root / report["path"]).read_bytes() + self.APPLICABILITY_LIMIT.encode()
        report.update(self.fx.base.write(report["path"], raw), bytes=len(raw))
        lock = copy.deepcopy(legacy.documents["a-lock"])
        lock["files"] = [report if ref["path"] == report["path"] else ref for ref in lock["files"]]
        legacy.locks[2] = self.fx.base.write_json(legacy.locks[2]["path"], lock)
        delta.advance_reviewed_editorial_version(self.root, self.store, *legacy.locks,
            expected_pointer_sha256=self.initial["publication"]["pointer_sha256"])
        current = self.load()
        for item_id in (original_id, "NOM-000002"):
            self.assertEqual(self.item(current, item_id), self.item(self.initial, item_id))
        self.assertEqual(current["current_view"].read_bytes(self.asset), self.initial["current_view"].read_bytes(self.asset))
        self.assert_rejected_without_pointer_change(related,
            pointer=current["publication"]["pointer_sha256"], pattern="applicable literary responsibility")
        self.advance(unrelated, pointer=current["publication"]["pointer_sha256"])
        final = self.load()
        legacy_chain = [entry["chain"] for entry in delta.read_current_successor_chains(final)
                        if entry["kind"] == "legacy"][-1]
        self.assertEqual(legacy_chain["scope"], ["NOM-000002"])
        self.assertIn(self.APPLICABILITY_LIMIT,
                      legacy_chain["evidence_view"].read_text(legacy_chain["reports"][2]["path"]))

    def test_item_locks_reject_new_style_limits_even_without_current_byte_changes(self):
        guide = pipeline.read_current_style_inputs(self.initial)["documents"][0]
        name, text = guide["path"], guide["text"]
        self.assertEqual(self.initial["current_view"].read_bytes(name), text.encode())
        payload = {
            "baseline": {"version_id": self.initial["version_id"], "items": {},
                         "documents": {name: {"sha256": delta._sha(text.encode()), "content": text}}},
            "changes": [{"document": name, "before": text, "after": text}], "consumers": [],
            "conditions": {"voice": "character", "limitation": self.APPLICABILITY_LIMIT},
        }
        paths = ["data/editorial/effective-items.json", name, "data/editorial/style-freeze.json"]
        first = self.revision(self.initial, stage="M4", scope_id="M4-STYLE-LIMITS", payload=payload,
                              input_paths=paths)
        second = self.revision(self.initial, input_items=[self.item_id])
        self.advance(first)
        current = self.load()
        self.assertEqual(current["version_id"], self.initial["version_id"])
        self.assertEqual(self.item(current), self.item(self.initial))
        self.assert_rejected_without_pointer_change(second,
            pointer=current["publication"]["pointer_sha256"], pattern="applicable literary responsibility")
        # This opt-in contract is not silently extended to document-only M4.
        unsupported = self.revision(current, stage="M4", scope_id="M4-STYLE-LIMITS", payload={
            **payload, "baseline": {**payload["baseline"], "version_id": current["version_id"]}},
            input_paths=paths, input_items=[self.item_id])
        self.assert_rejected_without_pointer_change(unsupported, pattern="item locks")

    def test_presigned_revision_rejects_new_same_item_applicability_without_value_change(self):
        self.assert_presigned_applicability_rejected(lock_publication=False)

    def test_presigned_revision_with_old_manifest_rejects_new_same_item_applicability(self):
        self.assert_presigned_applicability_rejected(lock_publication=True)

    def assert_presigned_applicability_rejected(self, *, lock_publication):
        first = self.conditions_only_revision(self.initial)
        second = self.revision(self.initial, lock_publication=lock_publication)
        self.assertEqual(self.publication_evidence(self.initial) in second["document"]["evidence_files"],
                         lock_publication)
        names = {"data/governance/task-receipts.tsv"}
        for revision in (first, second):
            names.update((revision["path"].relative_to(self.root).as_posix(),
                          revision["document"]["input_manifest"]["path"]))
            names.update(ref["path"] for ref in revision["reports"])
        originals = {name: (self.root / name).read_bytes() for name in names}

        self.advance(first)
        current = self.load()
        self.assertEqual(current["version_id"], self.initial["version_id"])
        self.assertNotEqual(current["publication"]["pointer_sha256"],
                            self.initial["publication"]["pointer_sha256"])
        self.assertEqual(set(current["current_view"].paths), set(self.initial["current_view"].paths))
        for name in self.initial["current_view"].paths:
            self.assertEqual(current["current_view"].read_bytes(name),
                             self.initial["current_view"].read_bytes(name), name)
        native = [entry["chain"] for entry in delta.read_current_successor_chains(current)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 1)
        self.assertEqual(native[0]["document"], first["document"])
        self.assertEqual(len(set(native[0]["recorded_task_ids"])), 3)
        for report in native[0]["reports"]:
            self.assertIn(self.APPLICABILITY_LIMIT,
                          delta._json(report["text"].encode())["conditions"]["conditions"])
        for name, raw in originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)

        # Unchanged current bytes do not prove unchanged applicability. B was
        # reviewed before A's new same-item limitation, so a fresh CAS token is
        # not sufficient authority to publish the original B.
        self.assert_rejected_without_pointer_change(
            second, pointer=current["publication"]["pointer_sha256"])
        for name, raw in originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)

    def test_revision_after_condition_publication_locks_exact_new_context(self):
        first = self.conditions_only_revision(self.initial)
        self.advance(first)
        current = self.load()
        self.assertEqual(current["version_id"], self.initial["version_id"])
        second = self.revision(current, mutate=lambda document:
                               document["payload"]["conditions"]["conditions"].append(self.APPLICABILITY_LIMIT))
        publication = self.publication_evidence(current)
        self.assertIn(publication, second["document"]["evidence_files"])
        self.assertNotIn(self.publication_evidence(self.initial), second["document"]["evidence_files"])
        original = second["path"].read_bytes()
        registry = (self.root / "data/governance/task-receipts.tsv").read_bytes()
        self.advance(second)
        final = self.load()
        self.assertEqual(second["path"].read_bytes(), original)
        self.assertEqual((self.root / "data/governance/task-receipts.tsv").read_bytes(), registry)
        responsibilities = [entry["chain"] for entry in delta.read_current_successor_chains(final)
                            if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(responsibilities), 2)
        for actual, revision in zip(responsibilities, (first, second)):
            self.assertEqual(actual["document"], revision["document"])
            self.assertIn(self.APPLICABILITY_LIMIT, actual["document"]["payload"]["conditions"]["conditions"])
            self.assertEqual(len(set(actual["recorded_task_ids"])), 3)
            self.assertEqual(len(actual["reports"]), 3)
            for report in actual["reports"]:
                self.assertEqual(report["text"].encode(), revision["report_bytes"][report["path"]])
        self.assert_sources_unchanged()

    def test_revision_rejects_manifest_from_another_publication_branch(self):
        other_store = self.root / "build/other-publication-branch"
        delta.freeze_editorial_version(self.root, self.store, other_store)
        other = delta.load_editorial_version_inputs(self.root, other_store)
        self.assertEqual(other["version_id"], self.initial["version_id"])
        foreign = self.publication_evidence(other)
        self.assertNotEqual(foreign, self.publication_evidence(self.initial))
        variants = {
            "canonical foreign reference": foreign,
            "lowercase hash directory": {
                **foreign, "path": foreign["path"].replace(foreign["sha256"], foreign["sha256"].lower())},
            "lowercase declared hash": {**foreign, "sha256": foreign["sha256"].lower()},
            "mixed-case Versions": {**foreign, "path": foreign["path"].replace("/versions/", "/Versions/")},
            "mixed-case Manifest": {**foreign, "path": foreign["path"].replace("/manifest.json", "/Manifest.json")},
        }
        canonical = self.root / foreign["path"]
        for label, reference in variants.items():
            with self.subTest(label=label):
                if os.name == "nt":
                    # These are real aliases of the same existing Windows file,
                    # not missing-file errors masquerading as ancestry rejection.
                    self.assertTrue((self.root / reference["path"]).samefile(canonical))
                revision = self.revision(self.initial, lock_publication=False,
                                         mutate=lambda document: document["evidence_files"].append(reference))
                self.assert_rejected_without_pointer_change(revision)

    def test_revision_rejects_same_store_uncommitted_publication_manifest(self):
        first = self.conditions_only_revision(self.initial)
        self.advance(first)
        current = self.load()
        pointer = (self.store / "current.json").read_bytes()
        manifest = copy.deepcopy(current["publication"]["manifest"])
        manifest.pop("files")
        manifest.pop("file_layout", None)
        inherited = {row["path"]: row for row in manifest["inherited_bindings"]}
        inherited.update({row["path"]: row for row in current["publication"]["logical_bindings"]})
        manifest["inherited_bindings"] = list(inherited.values())
        manifest["parent_manifest_sha256"] = current["publication"]["manifest_ref"]["manifest_sha256"]
        # A sealed child is real, hash-valid and content-identical, but has never
        # been committed. It is not an ancestor of the still-current pointer.
        staged = delta.stage_editorial_version(self.root, self.store, manifest, {})
        detached = delta._read_editorial_version(self.root, self.store, staged)
        detached_view = delta.PinnedEditorialView(
            self.root, [*detached["manifest"]["inherited_bindings"], *detached["logical_bindings"]])
        detached_view.verify()
        self.assertEqual(detached_view.version_id, current["version_id"])
        self.assertNotEqual(staged, current["publication"]["manifest_ref"])
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)
        reference = {"path": staged["manifest_path"], "sha256": staged["manifest_sha256"]}
        revision = self.revision(current, lock_publication=False,
                                 mutate=lambda document: document["evidence_files"].append(reference))
        self.assert_rejected_without_pointer_change(revision, pattern="ancestor")
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)

    def test_revision_rejects_multiple_publication_manifests(self):
        first = self.conditions_only_revision(self.initial)
        self.advance(first)
        current = self.load()
        old = self.publication_evidence(self.initial)
        revision = self.revision(current, mutate=lambda document: document["evidence_files"].append(old))
        self.assertIn(old, revision["document"]["evidence_files"])
        self.assertIn(self.publication_evidence(current), revision["document"]["evidence_files"])
        self.assert_rejected_without_pointer_change(revision)

    def test_same_item_two_revisions_use_current_before_and_preserve_other_content_and_responsibility(self):
        original_items = self.initial["inputs"]["effective_items"]
        first = self.revision(self.initial)
        self.advance(first)
        middle = self.load()
        second = self.revision(middle)
        self.assertEqual(second["document"]["payload"]["changes"][0]["before"],
                         first["document"]["payload"]["changes"][0]["after"])
        self.assertNotEqual(second["document"]["payload"]["changes"][0]["before"], self.fx.before_conditions)
        self.advance(second)
        final = self.load()
        expected = copy.deepcopy(self.item(self.initial)["item_record"])
        expected["conditions"] = second["document"]["payload"]["changes"][0]["after"]
        self.assertEqual(self.item(final)["item_record"], expected)
        self.assertEqual(self.item(final, "NOM-000002"), self.item(self.initial, "NOM-000002"))
        self.assertEqual(final["inputs"]["effective_items"]["inherited_package_responsibilities"],
                         original_items["inherited_package_responsibilities"])
        self.assertEqual(final["inputs"]["effective_items"]["local_successors"][:len(original_items["local_successors"])],
                         original_items["local_successors"])
        entries = delta.read_current_successor_chains(final)
        native = [entry["chain"] for entry in entries if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 2)
        for revision, chain in zip((first, second), native):
            self.assertEqual(chain["document"], revision["document"])
            frozen = chain["evidence_view"]
            self.assertEqual(frozen.read_json(revision["path"].relative_to(self.root).as_posix()), revision["document"])
            self.assertEqual(chain["document"]["payload"]["conditions"], revision["document"]["payload"]["conditions"])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(frozen.read_bytes(name), raw)
                self.assertEqual(next(report["text"] for report in chain["reports"] if report["path"] == name), raw.decode())
        self.assertNotEqual(native[0]["registry_ref"]["sha256"], native[1]["registry_ref"]["sha256"])
        self.assertEqual(final["current_view"].read_bytes(self.asset), self.initial["current_view"].read_bytes(self.asset))
        self.assert_sources_unchanged()

    def test_shared_asset_one_line_changes_other_line_bytes_and_all_item_bindings_survive(self):
        raw = self.initial["current_view"].read_bytes(self.asset)
        before = pipeline.select_effective_item_uses(self.initial["current_view"], self.item(self.initial))[0]["record"]
        operation = {"source_key_sha256": "A" * 64, "pointer": "/current_projection/reason",
                     "before": before["current_projection"]["reason"],
                     "after": "Full revised reason; original voice, uncertainty and exceptions still apply."}
        revision = self.revision(operations=[operation])
        self.advance(revision)
        final = self.load()
        current = final["current_view"].read_bytes(self.asset)
        self.assertEqual(current.splitlines(keepends=True)[1:], raw.splitlines(keepends=True)[1:])
        expected = copy.deepcopy(before)
        expected["current_projection"]["reason"] = operation["after"]
        self.assertEqual(delta._json(current.splitlines()[0]), expected)
        for item in final["inputs"]["effective_items"]["items"]:
            binding = next(ref for ref in item["bindings"] if ref["path"] == self.asset)
            self.assertEqual((binding["sha256"], binding["bytes"]), (delta._sha(current), len(current)))
        self.assertEqual(self.item(final, "NOM-000002")["item_record"],
                         self.item(self.initial, "NOM-000002")["item_record"])
        self.assert_sources_unchanged()

    def test_wrong_before_and_missing_consumer_fail_even_with_valid_signed_chain(self):
        mutations = [(lambda doc: doc["payload"]["changes"][0].update(before=["not current"]), "before mismatch"),
                     (lambda doc: doc["payload"].update(consumers=[]), "omits an actual current consumer domain")]
        for mutate, pattern in mutations:
            with self.subTest(mutate=mutate):
                self.assert_rejected_without_pointer_change(self.revision(mutate=mutate), pattern=pattern)

    def test_stale_pointer_and_missing_review_cannot_advance(self):
        revision = self.revision()
        self.assert_rejected_without_pointer_change(revision, pointer="0" * 64, pattern="compare-and-swap")
        workspace = self.fx.base.workspace
        workspace._rows = [row for row in workspace._rows if row["receipt_id"] != revision["ids"][1]]
        workspace._write_registry()
        self.assert_rejected_without_pointer_change(revision, pattern="receipt.*unknown")

    def test_exact_owned_nomenclature_table_consumer_changes_only_declared_field(self):
        name = self.naming_table
        raw = self.initial["current_view"].read_bytes(name)
        rows = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
        change = {"item_id": self.item_id, "table": name, "row_key": {"name_analysis_id": "NAME-000001"},
                  "field": "notes", "before": rows[0]["notes"],
                  "after": "Revised local basis; preserve character voice and disclosure limits.",
                  "table_sha256": delta._sha(raw)}
        self.advance(self.revision(table_change=change))
        final = self.load()
        current = list(csv.DictReader(io.StringIO(final["current_view"].read_bytes(name).decode()), delimiter="\t"))
        expected = copy.deepcopy(rows)
        expected[0]["notes"] = change["after"]
        self.assertEqual(current, expected)
        self.assert_sources_unchanged()

    def test_unowned_termbase_row_is_not_an_authorized_nomenclature_consumer(self):
        name = self.fx.table_path
        raw = self.initial["current_view"].read_bytes(name)
        rows = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
        change = {"item_id": self.item_id, "table": name, "row_key": {"entity_id": "ENT-ISOLATED"},
                  "field": "description", "before": rows[0]["description"],
                  "after": "An exact reviewed current description.", "table_sha256": delta._sha(raw)}
        self.assert_rejected_without_pointer_change(self.revision(table_change=change),
                                               pattern="current termbase mirror owner/row relation")

    def test_two_revision_generations_freeze_with_independent_full_chain_evidence(self):
        first = self.revision()
        self.advance(first)
        second = self.revision()
        self.advance(second)
        before = self.load()
        source_pointer = (self.store / "current.json").read_bytes()
        destination = self.root / "build/two-generation-independent-freeze"
        delta.freeze_editorial_version(self.root, self.store, destination)
        self.assertEqual((self.store / "current.json").read_bytes(), source_pointer)

        for revision in (first, second):
            for name in revision["report_bytes"]:
                (self.root / name).write_bytes(b"Corrupted original report: must not be read.\n")
        (self.root / "data/governance/task-receipts.tsv").write_bytes(b"Corrupted live registry.\n")
        read_bytes = Path.read_bytes

        def reject_old_store(path):
            self.assertFalse(path.resolve().is_relative_to(self.store.resolve()),
                             f"frozen successor read its former store: {path}")
            return read_bytes(path)

        with mock.patch.object(Path, "read_bytes", reject_old_store):
            frozen = delta.load_editorial_version_inputs(self.root, destination)
            entries = delta.read_current_successor_chains(frozen)
        self.assertEqual(frozen["version_id"], before["version_id"])
        self.assertEqual(frozen["inputs"]["effective_items"], before["inputs"]["effective_items"])
        native = [entry["chain"] for entry in entries if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 2)
        for revision, chain in zip((first, second), native):
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(chain["document"]["payload"]["conditions"],
                             revision["document"]["payload"]["conditions"])
            for storage, _ in chain["evidence_view"]._entries.values():
                self.assertTrue((self.root / storage).resolve().is_relative_to(destination.resolve()))
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(chain["evidence_view"].read_bytes(name), raw)
                self.assertEqual(next(report["text"] for report in chain["reports"] if report["path"] == name), raw.decode())
        self.assertEqual((self.store / "current.json").read_bytes(), source_pointer)

    def test_commit_failure_preserves_pointer_and_same_revision_retry_recovers(self):
        revision = self.revision()
        pointer = self.store / "current.json"
        before = pointer.read_bytes()
        with mock.patch.object(delta, "commit_editorial_pointer", side_effect=OSError("injected pointer commit failure")) as commit:
            with self.assertRaisesRegex(OSError, "injected pointer commit failure"):
                self.advance(revision)
        commit.assert_called_once()
        self.assertEqual(pointer.read_bytes(), before)
        self.assertEqual(self.load()["version_id"], self.initial["version_id"])
        self.assert_sources_unchanged()

        # Keep the sealed orphaned version in place: recovery must reuse or
        # verify it, not rely on deleting output or manufacturing another input.
        self.advance(revision)
        final = self.load()
        self.assertNotEqual(pointer.read_bytes(), before)
        self.assertEqual(self.item(final)["item_record"]["conditions"],
                         revision["document"]["payload"]["changes"][0]["after"])
        native = [entry for entry in delta.read_current_successor_chains(final)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 1)
        self.assertEqual(native[0]["chain"]["document"], revision["document"])
        committed = pointer.read_bytes()
        repeated = self.advance(revision)  # Original request token after a lost acknowledgement.
        self.assertTrue(repeated["already_applied"])
        self.assertEqual(repeated["transported_operations"], 0)
        self.assertEqual(pointer.read_bytes(), committed)
        self.assert_sources_unchanged()

    def test_damaged_previous_native_report_cannot_advance_or_change_pointer(self):
        first = self.revision()
        self.advance(first)
        loaded = self.load()
        second = self.revision(loaded)
        entry = loaded["publication"]["manifest"]["revision_chains"][0]
        report = first["reports"][0]
        binding = next(row for row in entry["bindings"] if row["path"] == report["path"])
        frozen_report = self.root / binding["storage_path"]
        self.assertNotEqual(frozen_report, self.root / report["path"])
        frozen_report.write_bytes(b"Corrupted prior frozen producer report.\n")

        # The live original still matches its receipt. It must not rescue the
        # damaged already-published generation, or let a successor hide it.
        self.assertEqual((self.root / report["path"]).read_bytes(), first["report_bytes"][report["path"]])
        self.assert_rejected_without_pointer_change(second, pattern="binding changed")

    def test_explicit_replace_and_add_use_operations_preserve_exact_semantics(self):
        variants = (
            {"pointer": "/current_projection/reason", "op": "replace",
             "after": "Complete revised local reason; retain the original conditions."},
            {"pointer": "/current_projection/additional_local_limit", "op": "add",
             "before_is_absent": True,
             "after": "A complete explicitly reviewed extra limitation, not a new owner."},
        )
        for variant in variants:
            with self.subTest(operation=variant["op"]):
                loaded = self.load()
                original = loaded["current_view"].read_bytes(self.asset)
                before = pipeline.select_effective_item_uses(loaded["current_view"], self.item(loaded))[0]["record"]
                field = variant["pointer"].rsplit("/", 1)[1]
                operation = {"source_key_sha256": "A" * 64,
                             "before": before["current_projection"].get(field), **variant}
                revision = self.revision(loaded, operations=[operation])
                self.advance(revision)
                current = self.load()["current_view"].read_bytes(self.asset)
                expected = copy.deepcopy(before)
                expected["current_projection"][field] = operation["after"]
                self.assertEqual(delta._json(current.splitlines()[0]), expected)
                self.assertEqual(current.splitlines(keepends=True)[1:], original.splitlines(keepends=True)[1:])
                self.assert_sources_unchanged()

    def test_new_or_replaced_use_owner_cannot_bypass_relation_boundary(self):
        operation = {"source_key_sha256": "A" * 64,
                     "pointer": "/current_projection/associated_item_ids", "before": None,
                     "after": ["NOM-999999"], "before_is_absent": True}
        with self.subTest(change="add previously absent owner"):
            self.assert_rejected_without_pointer_change(self.revision(operations=[operation]))

        # Build another genuinely locked baseline with existing owner IDs.
        # Intercept only synthetic fixture creation before it signs its chain;
        # no validator or acceptance result is replaced by this setup hook.
        fixture_type = version_fixture.baseline_fixture.EditorialBaselineInheritanceTests
        original_write = fixture_type.write

        def write_with_existing_owners(fixture, name, raw):
            if name == fixture.attachment_name:
                rows = [delta._json(line) for line in raw.splitlines() if line.strip()]
                for row in rows:
                    key = row["association"]["source_key_sha256"]
                    row["current_projection"]["associated_item_ids"] = [
                        "NOM-000001" if key == "A" * 64 else "NOM-000002"]
                raw = b"".join(delta._encoded(row) + b"\n" for row in rows)
            return original_write(fixture, name, raw)

        owned = EditorialRevisionPublicationTests(methodName="runTest")
        with mock.patch.object(fixture_type, "write", write_with_existing_owners):
            owned.setUp()
        self.addCleanup(owned.doCleanups)
        record = pipeline.select_effective_item_uses(owned.initial["current_view"], owned.item(owned.initial))[0]["record"]
        projection = record["current_projection"]
        self.assertEqual(projection["associated_item_ids"], [owned.item_id])
        replacements = (
            {"pointer": "/current_projection/associated_item_ids",
             "before": projection["associated_item_ids"], "after": ["NOM-999999"]},
            {"pointer": "/current_projection", "before": projection,
             "after": {**projection, "associated_item_ids": ["NOM-999999"]}},
        )
        for replacement in replacements:
            with self.subTest(change=replacement["pointer"]):
                operation = {"source_key_sha256": "A" * 64, **replacement}
                owned.assert_rejected_without_pointer_change(owned.revision(operations=[operation]))


if __name__ == "__main__":
    unittest.main()
