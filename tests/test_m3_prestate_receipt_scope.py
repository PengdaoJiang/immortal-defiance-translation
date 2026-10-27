"""Only current M2 receipt outputs are hot for a same-source M3 prestate."""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class ReachedSignedInputs(Exception):
    pass


class M3PrestateReceiptScopeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-prestate-receipts-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.workspace = ReceiptWorkspace(p, self.root)
        self.snapshot_path = self.root / "data/editorial/m2-snapshot.json"
        self.snapshot_path.parent.mkdir(parents=True)
        self.prior_path = self.root / "data/editorial/prior.json"
        self.prior_path.write_text(json.dumps({
            "status": "captured", "source_critical_sha256": "A" * 64}), encoding="utf-8")
        self.snapshot = {
            "schema_version": 2, "status": "captured", "source_critical_sha256": "A" * 64,
            "prior_snapshot": {"path": self.prior_path.relative_to(self.root).as_posix(),
                               "sha256": p.sha256_bytes(self.prior_path.read_bytes())},
        }
        self.chain = self.workspace.add_accepted_chain(stage="M2", scope_id="PROJECT",
            subject_sha256=p.governed_subject_sha256(self.snapshot), label="current")
        self.old = self.workspace.add_accepted_chain(stage="M3", scope_id="PROJECT",
            subject_sha256="B" * 64, label="old")
        self.rows = self.workspace._rows
        for row in self.rows[3:]:
            row["status"] = "superseded"
        self.snapshot.update(self.chain.artifact_fields())
        self.producer = self.root / "data/editorial/producer.json"
        self.snapshot["dossier_path"] = self.producer.relative_to(self.root).as_posix()
        self.write_current()
        for name, value in (('ROOT', self.root), ('TASK_RECEIPTS_PATH', self.workspace.registry_path),
                            ('M2_NOMENCLATURE_SNAPSHOT_PATH', self.snapshot_path)):
            self.stack.enter_context(mock.patch.object(p, name, value))

    def write_current(self):
        self.snapshot_path.write_text(json.dumps(self.snapshot), encoding="utf-8")
        self.producer.write_text(json.dumps({
            "subject_sha256": p.governed_subject_sha256(self.snapshot),
            "candidate_root": "data/editorial/candidate",
        }), encoding="utf-8")
        self.rows[0]["output_path"] = self.producer.relative_to(self.root).as_posix()
        self.rows[0]["output_sha256"] = p.sha256_bytes(self.producer.read_bytes())
        self.rows[1]["input_sha256"] = self.rows[0]["output_sha256"]
        self.workspace._write_registry()

    def run_to_signed_inputs(self):
        with mock.patch.object(p, "_m2_signed_successor_inputs", side_effect=ReachedSignedInputs) as signed:
            with self.assertRaises(ReachedSignedInputs):
                p._m3_post_m2_successor_prestate(predecessor_commit_oid="a" * 40)
        self.assertEqual(signed.call_args.kwargs, {"predecessor_commit_oid": "a" * 40})

    def test_same_source_real_chain_ignores_closed_output_files(self):
        for row in self.rows[3:]:
            (self.root / row["output_path"]).unlink()
        with mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full read")), \
                mock.patch.object(p._pipeline_governance, "validate_selected_task_receipts",
                    wraps=p._pipeline_governance.validate_selected_task_receipts) as selected:
            self.run_to_signed_inputs()
        self.assertEqual(selected.call_args.args[0], [self.snapshot[key] for key in
            ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")])
        self.assertTrue(selected.call_args.kwargs["include_review_ancestors"])

    def test_current_missing_drift_identity_and_subject_reject_without_full_retry(self):
        with mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full retry")), \
                mock.patch.object(p, "_m2_signed_successor_inputs") as signed:
            for mode in ("missing", "drift", "identity", "subject", "absent-id"):
                with self.subTest(mode=mode):
                    review = self.root / self.rows[1]["output_path"]
                    raw = review.read_bytes()
                    identity = self.rows[2]["task_id"]
                    before = dict(self.snapshot)
                    if mode == "missing":
                        review.unlink()
                    elif mode == "drift":
                        review.write_bytes(raw + b"drift")
                    elif mode == "identity":
                        self.rows[2]["task_id"] = self.rows[0]["task_id"]
                        self.workspace._write_registry()
                    else:
                        if mode == "subject":
                            self.snapshot["chinese_projection_sha256"] = "C" * 64
                        else:
                            del self.snapshot["review_receipt_id"]
                        self.snapshot_path.write_text(json.dumps(self.snapshot), encoding="utf-8")
                    with self.assertRaises(p.PipelineError):
                        p._m3_post_m2_successor_prestate()
                    signed.assert_not_called()
                    review.write_bytes(raw)
                    self.rows[2]["task_id"] = identity
                    self.snapshot = before
                    self.write_current()

    def test_cross_source_keeps_full_evidence_route_not_a_failed_check_fallback(self):
        self.snapshot["source_critical_sha256"] = "C" * 64
        self.write_current()
        with mock.patch.object(p, "validate_task_receipts", wraps=p.validate_task_receipts) as full, \
                mock.patch.object(p._pipeline_governance, "validate_selected_task_receipts",
                    side_effect=AssertionError("cross-source narrowed")):
            self.run_to_signed_inputs()
        full.assert_called_once_with()

    def test_prior_binding_drift_rejects_before_either_receipt_route(self):
        self.prior_path.write_bytes(b"changed prior")
        with mock.patch.object(p, "validate_task_receipts") as full, \
                mock.patch.object(p._pipeline_governance, "validate_selected_task_receipts") as selected:
            with self.assertRaises(p.PipelineError):
                p._m3_post_m2_successor_prestate()
        full.assert_not_called()
        selected.assert_not_called()


if __name__ == "__main__":
    unittest.main()
