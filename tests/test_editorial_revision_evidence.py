"""Exact revision responsibility reads over real temporary receipt fixtures."""
from __future__ import annotations

from collections import Counter
import copy
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from tests import test_editorial_delta as revision_fixture


class RevisionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.fx = revision_fixture.EditorialDeltaTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        self.document, self.receipts, self.path = self.fx.revision_fixture()
        self.subject = delta.revision_subject_sha256(self.document)
        for number, receipt in enumerate(self.receipts):
            raw = json.dumps({
                "subject_sha256": self.subject,
                "reason": f"Complete role {number} reasoning; not a shortened verdict.",
                "conditions": ["Only reported speech; preserve uncertainty.", "不得推作叙述者的全知断言。"],
            }, ensure_ascii=False, indent=2).replace("\n", "\r\n").encode("utf-8")
            self.fx.put(receipt["output_path"], raw)
            receipt["output_sha256"] = delta._sha(raw)
            if number:
                receipt["input_sha256"] = self.receipts[number - 1]["output_sha256"]
        self.fx.write_revision_registry(self.receipts)
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}

    def frozen(self, *, omit=()):
        bindings = []
        for number, (name, raw) in enumerate(sorted(self.originals.items())):
            if name in omit:
                continue
            storage = f"build/frozen-evidence/{number}.blob"
            self.fx.put(storage, raw)
            bindings.append({"path": name, "storage_path": storage, "sha256": delta._sha(raw)})
        return delta.PinnedEditorialView(self.root, bindings)

    def test_complete_same_byte_reports_read_set_and_no_writes(self):
        reads, original_read = Counter(), Path.read_bytes

        def counted(path):
            reads[path.relative_to(self.root).as_posix()] += 1
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", counted):
            result = delta.read_revision_chain(self.root, self.path)
        self.assertEqual(result["document"], self.document)
        self.assertEqual(result["input_manifest"], self.originals[self.document["input_manifest"]["path"]])
        self.assertEqual(result["receipts"], self.receipts)
        self.assertEqual(result["recorded_task_ids"], [row["task_id"] for row in self.receipts])
        self.assertEqual(result["subject_sha256"], self.subject)
        self.assertEqual(result["registry_ref"]["sha256"],
                         delta._sha(self.originals["data/governance/task-receipts.tsv"]))
        self.assertEqual(set(result["evidence_view"].paths), set(self.originals))
        # One cached read feeds hash/UTF-8/subject/report, followed by one exact
        # end-of-read verification, not separate governance/report snapshots.
        self.assertEqual(reads, Counter({name: 2 for name in self.originals}))
        for report, receipt in zip(result["reports"], self.receipts):
            raw = self.originals[receipt["output_path"]]
            self.assertEqual(report["text"].encode("utf-8"), raw)
            self.assertEqual((report["sha256"], report["bytes"]), (delta._sha(raw), len(raw)))
            self.assertEqual(report["receipt_id"], receipt["receipt_id"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual({path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}, self.originals)

    def test_frozen_read_uses_only_bound_storage_and_returns_only_actual_read_set(self):
        frozen = self.frozen()
        bindings = [{"path": name, "storage_path": storage, "sha256": digest}
                    for name, (storage, digest) in frozen._entries.items()]
        extra = self.fx.put("build/frozen-evidence/unused.blob", b"Unrelated archive")
        bindings.append({"path": "docs/unrelated.md", "storage_path": extra.relative_to(self.root).as_posix(),
                         "sha256": delta._sha(extra.read_bytes())})
        frozen = delta.PinnedEditorialView(self.root, bindings)
        allowed = {self.root / row["storage_path"] for row in bindings}
        original_read = Path.read_bytes

        def guarded(path):
            self.assertIn(path, allowed, f"unexpected original path read: {path}")
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", guarded):
            result = delta.read_revision_chain(self.root, self.path, evidence_view=frozen)
            result["evidence_view"].verify()
        self.assertEqual(result["document"], self.document)
        self.assertEqual(set(result["evidence_view"].paths), set(self.originals))
        self.assertEqual(result["bindings"], [row for row in bindings if row["path"] != "docs/unrelated.md"])

    def test_missing_frozen_members_never_fall_back_to_original_files(self):
        for name in ("data/governance/task-receipts.tsv", self.receipts[0]["output_path"],
                     self.path.relative_to(self.root).as_posix(), "data/editorial/baseline.json"):
            frozen = self.frozen(omit={name})
            with self.subTest(missing=name), self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                delta.read_revision_chain(self.root, self.path, evidence_view=frozen)

    def test_mutating_returned_objects_does_not_change_pinned_bytes_or_later_reads(self):
        frozen = self.frozen()
        result = delta.read_revision_chain(self.root, self.path, evidence_view=frozen)
        result["document"]["payload"]["conditions"].clear()
        result["input_manifest_ref"]["sha256"] = "F" * 64
        result["receipts"][0]["status"] = "accepted"
        result["reports"][0]["text"] = "Caller replacement"
        result["bindings"][0]["sha256"] = "F" * 64
        result["registry_ref"]["sha256"] = "F" * 64
        self.assertEqual(result["evidence_view"].read_json(self.path), self.document)
        again = delta.read_revision_chain(self.root, self.path, evidence_view=frozen)
        self.assertEqual(again["document"], self.document)
        self.assertEqual(again["receipts"], self.receipts)
        self.assertEqual(again["reports"][0]["text"].encode(), self.originals[self.receipts[0]["output_path"]])

    def test_registry_and_each_role_byte_drift_reject_even_when_stat_is_unchanged(self):
        validate = delta._governance.validate_receipt_chain
        original_stat = Path.stat
        for frozen_mode in (False, True):
            for name in ["data/governance/task-receipts.tsv", *[row["output_path"] for row in self.receipts]]:
                frozen = self.frozen() if frozen_mode else None
                target = self.root / (frozen._entries[name][0] if frozen else name)
                original = target.read_bytes()
                stat = original_stat(target)

                def drift(*args, **kwargs):
                    errors = validate(*args, **kwargs)
                    marker = b"accepted" if "receipts" in name else b"Complete"
                    replacement = b"rejected" if "receipts" in name else b"Tampered"
                    self.assertIn(marker, original)
                    target.write_bytes(original.replace(marker, replacement, 1))
                    return errors

                def fixed_stat(path, *args, **kwargs):
                    return stat if path == target else original_stat(path, *args, **kwargs)

                with self.subTest(frozen=frozen_mode, path=name):
                    try:
                        with mock.patch.object(delta._governance, "validate_receipt_chain", side_effect=drift), \
                                mock.patch.object(Path, "stat", fixed_stat):
                            with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                                delta.read_revision_chain(self.root, self.path, evidence_view=frozen)
                    finally:
                        target.write_bytes(original)

    def test_frozen_staging_dossier_is_still_rejected(self):
        receipt = self.receipts[1]
        raw = self.originals[receipt["output_path"]]
        receipt["output_path"] = "data/editorial/staging/review.json"
        self.fx.put(receipt["output_path"], raw)
        self.fx.write_revision_registry(self.receipts)
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "staging"):
            delta.read_revision_chain(self.root, self.path, evidence_view=self.frozen())

    def test_summary_calls_the_same_core_once_and_keeps_diagnostics(self):
        with mock.patch.object(delta, "read_revision_chain", wraps=delta.read_revision_chain) as reader, \
                mock.patch.object(delta._governance, "validate_selected_task_receipts",
                                  wraps=delta._governance.validate_selected_task_receipts) as governance:
            result = delta.validate_revision_chain(self.root, self.path)
        self.assertTrue(result["chain_accepted"], result["errors"])
        self.assertFalse(result["publishable"])
        self.assertEqual(reader.call_count, 1)
        self.assertEqual(governance.call_count, 1)
        changed = copy.deepcopy(self.document)
        changed["payload"]["conditions"]["voice"] = "Wrong supplied condition"
        self.fx.put(self.path.relative_to(self.root), changed)
        rejected = delta.validate_revision_chain(self.root, self.path)
        self.assertFalse(rejected["chain_accepted"])
        self.assertEqual(rejected["subject_sha256"], delta.revision_subject_sha256(changed))
        self.assertEqual(rejected["revision_sha256"], delta._sha(self.path.read_bytes()))
        self.assertTrue(any("subject_sha256" in error for error in rejected["errors"]))


if __name__ == "__main__":
    unittest.main()
