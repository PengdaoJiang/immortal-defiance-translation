"""Exact declared-report transport, not new literary approval."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from tests import test_editorial_effective_version as fixture


class DeclaredReadingEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.report = "build/locked-readable-report.md"
        self.report_raw = b"Complete already-locked reading conditions.\n"
        ref = self.fx.base.write(self.report, self.report_raw)
        self.fx.base.package_document["report"] = ref
        self.unlocked = "build/unlocked-additional-description.md"
        self.fx.base.write(self.unlocked, b"Unbound supplemental prose, not original evidence.\n")
        self.fx.base.package_document["current_C_report"] = {"path": self.unlocked}
        # Sign the synthetic primary through the fixture's actual receipt
        # helpers before initialization; no accepted boolean is injected.
        self.fx.base.sync_package()
        self.fx.base.sync_controls()
        self.fx.base.sync_project()
        self.fx.old_producer = copy.deepcopy(self.fx.base.package["producer"])
        self.fx.fields[0]["document_sha256"] = self.fx.old_producer["output_sha256"]
        self.fx.sign_legacy()
        self.initial = self.fx.initialize()

    def supplement(self, ids=None, pointer=None):
        return delta.bind_declared_reading_evidence(
            self.root, self.store, ids or [self.fx.item_id],
            expected_pointer_sha256=pointer or self.initial["pointer"]["pointer_sha256"])

    def test_exact_declared_report_is_sealed_without_changing_current_literature(self):
        before = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertNotIn(self.report, before["evidence_view"].paths)
        files = self.fx.publication_bytes()
        original_read = Path.read_bytes
        def guarded(path):
            self.assertNotEqual(path.resolve(), (self.root / self.unlocked).resolve())
            return original_read(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            result = self.supplement()
        after = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(result["added_paths"], [self.report])
        self.assertEqual([row["reference"] for row in result["unbound_report_references"]],
                         [{"path": self.unlocked}])
        self.assertNotIn(self.unlocked, after["evidence_view"].paths)
        self.assertEqual(after["version_id"], before["version_id"])
        self.assertEqual(after["inputs"], before["inputs"])
        self.assertEqual(after["evidence_view"].read_bytes(self.report), self.report_raw)
        self.assertNotEqual(after["publication"]["pointer_sha256"], before["publication"]["pointer_sha256"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["new_literary_adjudication"])
        for name, raw in files.items():
            if name != "current.json":
                self.assertEqual((self.store / name).read_bytes(), raw)
        # Ordinary reads use the sealed bytes, not the original location.
        (self.root / self.report).write_bytes(b"Changed external file.\n")
        self.assertEqual(after["evidence_view"].read_bytes(self.report), self.report_raw)
        stable = self.fx.publication_bytes()
        repeated = self.supplement(pointer=result["pointer"]["pointer_sha256"])
        self.assertTrue(repeated["already_bound"])
        self.assertEqual(self.fx.publication_bytes(), stable)

    def test_changed_report_rejects_before_any_version_or_pointer_write(self):
        (self.root / self.report).write_bytes(b"Not the locked report.\n")
        before = self.fx.publication_bytes()
        with self.assertRaises(delta.EditorialDeltaError):
            self.supplement()
        self.assertEqual(self.fx.publication_bytes(), before)

    def test_unknown_scope_and_stale_pointer_reject_without_writes(self):
        before = self.fx.publication_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unknown current items"):
            self.supplement(ids=["NOM-UNKNOWN"])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap"):
            self.supplement(pointer="A" * 64)
        self.assertEqual(self.fx.publication_bytes(), before)

    def test_commit_diagnostics_are_returned_without_rereading_a_later_pointer(self):
        commit = delta.commit_editorial_pointer
        def noted(*args, **kwargs):
            result = commit(*args, **kwargs)
            result["lock_cleanup_error"] = "Synthetic committed-but-cleanup diagnostic"
            return result
        with mock.patch.object(delta, "commit_editorial_pointer", noted):
            result = self.supplement()
        self.assertEqual(result["pointer"]["lock_cleanup_error"], "Synthetic committed-but-cleanup diagnostic")

    def test_cas_conflict_can_retry_exact_orphaned_payload_without_overwrite(self):
        original_commit = delta.commit_editorial_pointer
        def competitor(root, store, staged, *, expected_pointer_sha256):
            parent = delta.read_editorial_pointer(root, store)
            manifest = copy.deepcopy(parent["manifest"])
            manifest.pop("files")
            manifest.pop("file_layout", None)
            current = delta.load_editorial_version_inputs(root, store)["current_view"]
            manifest["inherited_bindings"] = [
                {"path": name, "storage_path": path, "sha256": sha}
                for name, (path, sha) in current._entries.items()]
            manifest["synthetic_concurrent_marker"] = True
            other = delta.stage_editorial_version(root, store, manifest, {})
            original_commit(root, store, other, expected_pointer_sha256=expected_pointer_sha256)
            return original_commit(root, store, staged, expected_pointer_sha256=expected_pointer_sha256)
        with mock.patch.object(delta, "commit_editorial_pointer", competitor):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap"):
                self.supplement()
        intervening = delta.read_editorial_pointer(self.root, self.store)
        preserved = self.fx.publication_bytes()
        result = self.supplement(pointer=intervening["pointer_sha256"])
        self.assertFalse(result["already_bound"])
        for name, raw in preserved.items():
            if name != "current.json":
                self.assertEqual((self.store / name).read_bytes(), raw)

    def test_reusable_staging_rejects_damaged_bytes_instead_of_overwriting(self):
        ref = delta.stage_editorial_version(self.root, self.store, {}, {"report": self.report_raw})
        sealed = delta._read_editorial_version(self.root, self.store, ref)
        target = self.root / sealed["logical_bindings"][0]["storage_path"]
        target.write_bytes(b"damaged")
        with self.assertRaises(delta.EditorialDeltaError):
            delta.stage_editorial_version(self.root, self.store, {}, {"report": self.report_raw}, reuse_existing=True)
        self.assertEqual(target.read_bytes(), b"damaged")


if __name__ == "__main__":
    unittest.main()
