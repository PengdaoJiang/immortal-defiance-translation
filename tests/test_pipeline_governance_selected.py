"""Selected output reads retain whole-registry structure and exact coverage."""
from __future__ import annotations

from collections import Counter
import copy
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import pipeline_governance as governance
from tests.receipt_helpers import ReceiptWorkspace


class SelectedReceiptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="selected-receipts-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.workspace = ReceiptWorkspace(SimpleNamespace(
            sha256_bytes=governance._sha256_bytes,
            TASK_RECEIPT_HEADER=governance.TASK_RECEIPT_HEADER,
        ), self.root)
        self.selected = self.workspace.add_accepted_chain(
            stage="M2", scope_id="PROJECT", subject_sha256="A" * 64, label="selected")
        self.other = self.workspace.add_accepted_chain(
            stage="M3", scope_id="PROJECT", subject_sha256="B" * 64, label="unselected")
        self.registry = self.workspace.registry_path
        self.rows = self.workspace._rows

    def ids(self, chain):
        return (chain.producer_receipt_id, chain.review_receipt_id, chain.adjudication_receipt_id)

    def selected_report(self, ids=None):
        return governance.validate_selected_task_receipts(
            self.ids(self.selected) if ids is None else ids,
            self.registry, workspace_root=self.root,
        )

    def full_report(self):
        return governance.validate_task_receipts(self.registry, workspace_root=self.root)

    def chain_errors(self, report, chain=None, **overrides):
        chain = chain or self.selected
        args = {**chain.artifact_fields(), "stage": "M2" if chain == self.selected else "M3",
                "scope_id": "PROJECT", "subject_sha256": "A" * 64 if chain == self.selected else "B" * 64}
        return governance.validate_receipt_chain(report, **{**args, **overrides})

    def test_reads_only_selected_outputs_once_and_marks_coverage(self):
        counts = Counter()
        original = Path.read_bytes

        def counted(path):
            counts[path] += 1
            return original(path)

        with mock.patch.object(Path, "read_bytes", counted), mock.patch.object(
            Path, "read_text", side_effect=AssertionError("separate text read")
        ):
            report = self.selected_report()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["output_scope"], "selected")
        self.assertEqual(report["validated_output_receipt_ids"], sorted(self.ids(self.selected)))
        self.assertEqual(report["registry_sha256"], governance._sha256_bytes(self.registry.read_bytes()))
        self.assertEqual(report["receipt_count"], 6)
        self.assertEqual(counts, Counter({self.registry: 1, **{
            self.root / row["output_path"]: 1 for row in self.rows[:3]
        }}))
        self.assertNotIn("_subject_sha256", report["by_id"][self.other.producer_receipt_id])
        self.assertEqual(self.chain_errors(report), [])

    def test_unselected_missing_outputs_do_not_imply_full_validation(self):
        for row in self.rows[3:]:
            (self.root / row["output_path"]).unlink()
        report = self.selected_report()
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(self.full_report()["valid"])
        self.assertEqual(self.chain_errors(report), [])
        self.assertIn("not validated", "\n".join(self.chain_errors(report, self.other)))
        artifact = governance.validate_codex_artifact_receipts(
            self.other.artifact_fields(), report, stage="M3", scope_id="PROJECT",
            acceptance_required=True, subject_sha256="B" * 64,
        )
        self.assertFalse(artifact["receipt_chain_accepted"])

    def test_all_receipt_consumers_reject_uncovered_outputs(self):
        report = self.selected_report()
        checks = (
            governance.validate_producer_receipt(report, producer_receipt_id=self.other.producer_receipt_id,
                stage="M3", scope_id="PROJECT", dossier_path=self.other.dossier_path),
            governance.validate_task_receipt_role(report, receipt_id=self.other.review_receipt_id,
                role="counter-reviewer", stage="M3", scope_id="PROJECT", allowed_statuses={"completed"}),
            governance.validate_adjudication_receipt(report,
                adjudication_receipt_id=self.other.adjudication_receipt_id, stage="M3", scope_id="PROJECT"),
            governance.resolve_accepted_receipt_scope(report, stage="M3", scope_id="PROJECT")["errors"],
        )
        for errors in checks:
            self.assertIn("not validated", "\n".join(errors))
        partial = self.selected_report((self.selected.producer_receipt_id,))
        self.assertTrue(partial["valid"], partial["errors"])
        self.assertIn("not validated", "\n".join(self.chain_errors(partial)))

    def test_default_report_shape_and_full_output_checks_are_unchanged(self):
        report = self.full_report()
        self.assertEqual(set(report), {"valid", "receipt_count", "accepted_chains", "by_id", "errors"})
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(self.chain_errors(report, self.other), [])
        (self.root / self.rows[3]["output_path"]).write_bytes(b"changed")
        self.assertFalse(self.full_report()["valid"])

    def test_unselected_registry_structure_is_not_skipped(self):
        original = copy.deepcopy(self.rows)
        changes = (
            (3, "task_id", "invented person", "canonical"),
            (3, "stage", "M9", "canonical milestone"),
            (3, "scope_id", "", "scope_id is required"),
            (3, "output_path", "../escape.md", "escapes"),
            (3, "output_path", self.rows[0]["output_path"], "already owned"),
            (3, "output_sha256", "bad", "invalid output_sha256"),
            (3, "created_at", "2999-01-01T00:00:00Z", "future"),
            (3, "context_policy", "blind-review", "full or isolated"),
            (4, "review_of_receipt_id", "RCP-20260809-9999", "reviews unknown"),
            (4, "review_of_receipt_id", self.other.adjudication_receipt_id, "wrong role"),
            (4, "scope_id", "OTHER", "changes stage or scope"),
            (4, "input_sha256", "0" * 64, "breaks the chain"),
            (4, "created_at", "2026-08-08T00:00:00Z", "predates"),
            (4, "status", "stale", "lifecycle status"),
            (5, "context_policy", "blind-review", "reconcile with full-context"),
        )
        for index, field, value, message in changes:
            with self.subTest(field=field, message=message):
                self.rows[:] = copy.deepcopy(original)
                self.rows[index][field] = value
                self.workspace._write_registry()
                report = self.selected_report()
                self.assertFalse(report["valid"])
                self.assertIn(message, "\n".join(report["errors"]))

    def test_duplicate_ids_and_review_forks_anywhere_still_reject(self):
        original = copy.deepcopy(self.rows)
        self.rows.append(dict(self.rows[3]))
        self.workspace._write_registry()
        self.assertIn("duplicate receipt_id", "\n".join(self.selected_report()["errors"]))
        self.rows[:] = original
        self.rows.append({**self.rows[4], "receipt_id": "RCP-20260809-9998",
                          "output_path": "data/unused-second-review.md"})
        self.workspace._write_registry()
        report = self.selected_report()
        self.assertFalse(report["valid"])
        self.assertIn("multiple downstream review children", "\n".join(report["errors"]))
        self.assertIn("validation is invalid", "\n".join(governance.validate_producer_receipt(
            report, producer_receipt_id=self.selected.producer_receipt_id,
            stage="M2", scope_id="PROJECT", dossier_path=self.selected.dossier_path,
        )))

    def test_selected_chain_identity_scope_subject_and_status_still_enforced(self):
        report = self.selected_report()
        for overrides, message in (({"stage": "M3"}, "stage or scope"),
                                   ({"scope_id": "OTHER"}, "stage or scope"),
                                   ({"subject_sha256": "B" * 64}, "governed payload")):
            self.assertIn(message, "\n".join(self.chain_errors(report, **overrides)))
        self.rows[2]["task_id"] = self.rows[0]["task_id"]
        self.workspace._write_registry()
        self.assertIn("distinct Codex tasks", "\n".join(self.chain_errors(self.selected_report())))
        self.rows[2]["status"] = "rework-required"
        self.workspace._write_registry()
        self.assertIn("disposition must be accepted", "\n".join(self.chain_errors(self.selected_report())))

    def test_selected_byte_drift_every_role_rejects_and_is_not_cached(self):
        for row in self.rows[:3]:
            with self.subTest(role=row["role"]):
                path = self.root / row["output_path"]
                before = path.read_bytes()
                self.assertTrue(self.selected_report()["valid"])
                path.write_bytes(before + b"drift")
                report = self.selected_report()
                self.assertFalse(report["valid"])
                self.assertNotIn(row["receipt_id"], report["validated_output_receipt_ids"])
                path.write_bytes(before)

    def test_selected_readability_and_duplicate_subject_checks_are_preserved(self):
        original = copy.deepcopy(self.rows)
        path = self.root / self.rows[0]["output_path"]
        before = path.read_bytes()
        for raw, message in ((b"\xff", "readable UTF-8"), (b" \n", "must not be empty"),
                             (f"subject_sha256: {'A' * 64}\nsubject_sha256: {'A' * 64}\n".encode(),
                              "exactly one subject_sha256")):
            path.write_bytes(raw)
            digest = governance._sha256_bytes(raw)
            self.rows[0]["output_sha256"] = self.rows[1]["input_sha256"] = digest
            self.workspace._write_registry()
            report = self.selected_report()
            self.assertFalse(report["valid"])
            self.assertIn(message, "\n".join(report["errors"]))
        path.write_bytes(before)
        self.rows[:] = original
        self.workspace._write_registry()

    def test_empty_unknown_and_malformed_selection_never_validate_a_chain(self):
        empty = self.selected_report(())
        self.assertTrue(empty["valid"], empty["errors"])
        self.assertEqual(empty["validated_output_receipt_ids"], [])
        self.assertTrue(self.chain_errors(empty))
        unknown = self.selected_report(("RCP-20260809-9999",))
        self.assertFalse(unknown["valid"])
        self.assertIn("selected receipt ID is unknown", "\n".join(unknown["errors"]))
        for value in ("RCP-20260809-0001", [True], ["invalid"]):
            with self.assertRaises(ValueError):
                self.selected_report(value)

    def test_registry_digest_describes_the_bytes_actually_parsed_not_a_second_read(self):
        original = Path.read_bytes
        original_raw = original(self.registry)
        transient_raw = original_raw.replace(b"synthetic producer evidence", b"transient producer evidence", 1)
        reads = 0

        def transient(path):
            nonlocal reads
            if path == self.registry:
                reads += 1
                return transient_raw if reads == 1 else original_raw
            return original(path)

        with mock.patch.object(Path, "read_bytes", transient):
            report = self.selected_report()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(reads, 1)
        self.assertEqual(report["registry_sha256"], governance._sha256_bytes(transient_raw))
        self.assertNotEqual(report["registry_sha256"], governance._sha256_bytes(original_raw))
        self.assertEqual(report["by_id"][self.selected.producer_receipt_id]["notes"], "transient producer evidence")

    def test_context_rechecks_selected_bytes_and_registry_not_unselected_outputs(self):
        with self.assertRaises(governance.ReceiptValidationDriftError):
            with governance.receipt_validation_context():
                self.assertTrue(self.selected_report()["valid"])
                (self.root / self.rows[1]["output_path"]).write_bytes(b"drift")

        # A fresh fixture: a selected result must never enter the full cache.
        self.setUp()
        with governance.receipt_validation_context():
            self.assertTrue(self.selected_report()["valid"])
            (self.root / self.rows[3]["output_path"]).write_bytes(b"unselected drift")
        self.assertFalse(self.full_report()["valid"])
        with self.assertRaises(governance.ReceiptValidationDriftError):
            with governance.receipt_validation_context():
                self.assertTrue(self.selected_report()["valid"])
                self.rows[0]["notes"] = "registry drift"
                self.workspace._write_registry()

    def test_missing_or_wrong_header_report_is_still_explicitly_scoped(self):
        self.registry.write_bytes(b"wrong header\n")
        report = self.selected_report()
        self.assertFalse(report["valid"])
        self.assertEqual(report["output_scope"], "selected")
        self.assertEqual(report["validated_output_receipt_ids"], [])
        self.assertEqual(report["registry_sha256"], governance._sha256_bytes(b"wrong header\n"))
        self.registry.unlink()
        report = self.selected_report()
        self.assertFalse(report["valid"])
        self.assertEqual(report["output_scope"], "selected")
        self.assertIsNone(report["registry_sha256"])


if __name__ == "__main__":
    unittest.main()
