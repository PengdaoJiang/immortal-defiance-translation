"""Receipt appends validate incoming chains, not every historical output.

All writes and Git commits below belong only to disposable fixture directories.
"""
from contextlib import redirect_stdout
import copy
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class ReceiptAppendScopeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="receipt-append-fixture-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        patcher = mock.patch.object(p, "ROOT", p.Path(self.root))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.work = ReceiptWorkspace(p, self.root)
        self.old = self.work.add_accepted_chain(
            stage="M2", scope_id="OLD", subject_sha256="A" * 64, label="unrelated")
        self.current = self.work.add_accepted_chain(
            stage="M5", scope_id="TR-V01", subject_sha256="B" * 64, label="incoming")
        self.all_rows = copy.deepcopy(self.work._rows)
        self.candidate = self.root / "incoming.tsv"
        self.split(3)

    def split(self, count):
        self.work._rows = copy.deepcopy(self.all_rows[:count])
        self.work._write_registry()
        self.candidate.write_bytes((p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.all_rows[count:])).encode('utf-8'))

    def append(self, **options):
        with mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full-history replay")):
            return p.assemble_task_receipts(self.candidate, registry_path=self.work.registry_path, **options)

    def git_revision(self, path):
        env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
        def git(*args):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-c", "core.autocrlf=false", "-C", str(self.root), *args], env=env, check=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
        git("init", "-q")
        git("add", path.relative_to(self.root).as_posix())
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "original")
        return git("rev-parse", "HEAD")

    def m3_ancestor(self):
        for row in self.all_rows[3:]:
            row["stage"] = "M3"
        self.split(4)  # Only C/A arrive; their P is an actual registered ancestor.
        path = self.root / self.current.dossier_path
        revision = self.git_revision(path)
        path.unlink()
        return path, revision

    def test_unrelated_missing_history_does_not_block_or_gain_output_coverage(self):
        old_paths = {self.root / row["output_path"] for row in self.all_rows[:3]}
        for path in old_paths:
            path.unlink()
        original_read = Path.read_bytes
        def read(path):
            if path in old_paths:
                self.fail("unrelated historical output opened")
            return original_read(path)
        with mock.patch.object(Path, "read_bytes", read):
            report = self.append()
        self.assertTrue(report["valid"])
        self.assertEqual(report["receipt_count"], 6)
        self.assertEqual(report["output_scope"], "selected")
        self.assertEqual(set(report["validated_output_receipt_ids"]),
                         {row["receipt_id"] for row in self.all_rows[3:]})
        self.assertEqual(p.validate_receipt_chain(report, **self.current.artifact_fields(),
            stage="M5", scope_id="TR-V01", subject_sha256="B" * 64), [])
        self.assertIn("not validated", "\n".join(p.validate_receipt_chain(report,
            **self.old.artifact_fields(), stage="M2", scope_id="OLD", subject_sha256="A" * 64)))
        self.assertEqual(self.work.registry_path.read_text(encoding="utf-8"),
                         p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.all_rows))

    def test_review_ancestors_are_read_even_when_not_in_the_incoming_rows(self):
        self.split(4)
        report = self.append()
        self.assertEqual(set(report["validated_output_receipt_ids"]),
                         {row["receipt_id"] for row in self.all_rows[3:]})
        self.assertEqual(set(report["requested_output_receipt_ids"]),
                         {row["receipt_id"] for row in self.all_rows[3:]})

    def test_selected_tampering_and_missing_ancestor_reject_before_writer(self):
        self.split(4)
        path = self.root / self.current.dossier_path
        before = self.work.registry_path.read_bytes()
        for raw in (b"changed producer", None):
            if raw is None:
                path.unlink()
            else:
                path.write_bytes(raw)
            with mock.patch.object(p, "_install_receipt_registry") as writer:
                with self.assertRaisesRegex(p.PipelineError, "Combined receipt candidate"):
                    self.append()
                writer.assert_not_called()
            self.assertEqual(self.work.registry_path.read_bytes(), before)

    def test_global_structure_and_incoming_identity_scope_and_chain_remain_checked(self):
        original = copy.deepcopy(self.all_rows)
        cases = [(0, "task_id", "invented person"), (4, "task_id", "invented person"),
                 (4, "scope_id", "WRONG"), (4, "input_sha256", "C" * 64),
                 (4, "review_of_receipt_id", "RCP-20260809-9999"),
                 (4, "receipt_id", original[3]["receipt_id"])]
        for index, field, value in cases:
            with self.subTest(index=index, field=field):
                self.all_rows = copy.deepcopy(original)
                self.all_rows[index][field] = value
                self.split(3)
                before = self.work.registry_path.read_bytes()
                with mock.patch.object(p, "_install_receipt_registry") as writer:
                    with self.assertRaises(p.PipelineError):
                        self.append()
                    writer.assert_not_called()
                self.assertEqual(self.work.registry_path.read_bytes(), before)

    def test_registration_does_not_substitute_for_independent_literary_acceptance(self):
        self.all_rows[5]["task_id"] = self.all_rows[3]["task_id"]
        self.split(3)
        report = self.append()  # Existing generic contract: append, not stage acceptance.
        errors = p.validate_receipt_chain(report, **self.current.artifact_fields(),
            stage="M5", scope_id="TR-V01", subject_sha256="B" * 64)
        self.assertIn("distinct Codex tasks", "\n".join(errors))

    def test_concurrent_registry_change_rejects_without_overwriting_it(self):
        original = p._validate_document_receipts
        def read(document, receipt_path=None, **options):
            report = original(document, receipt_path, **options)
            if document:
                self.work.registry_path.write_bytes(b"concurrent append\n")
            return report
        with mock.patch.object(p, "_validate_document_receipts", side_effect=read), \
             mock.patch.object(p, "_install_receipt_registry") as writer:
            with self.assertRaisesRegex(p.PipelineError, "changed during preflight"):
                self.append()
            writer.assert_not_called()
        self.assertEqual(self.work.registry_path.read_bytes(), b"concurrent append\n")

    def test_existing_atomic_writer_rolls_back_failed_post_write_verification(self):
        before = self.work.registry_path.read_bytes()
        atomic = p._atomic_replace_file_set
        def replace(payloads, *, verify):
            def reject():
                verify()
                raise p.PipelineError("fixture post-write failure")
            return atomic(payloads, verify=reject)
        with mock.patch.object(p, "_atomic_replace_file_set", side_effect=replace):
            with self.assertRaisesRegex(p.PipelineError, "fixture post-write failure"):
                self.append()
        self.assertEqual(self.work.registry_path.read_bytes(), before)

    def test_read_scope_exit_detects_selected_output_drift_before_writer(self):
        before = self.work.registry_path.read_bytes()
        selected = p._pipeline_governance.validate_selected_task_receipts
        path = self.root / self.all_rows[4]["output_path"]
        def read(*args, **kwargs):
            report = selected(*args, **kwargs)
            if report["validated_output_receipt_ids"]:
                path.write_bytes(path.read_bytes() + b"drift after selected read")
            return report
        with mock.patch.object(p._pipeline_governance, "validate_selected_task_receipts", side_effect=read), \
             mock.patch.object(p, "_install_receipt_registry") as writer:
            with self.assertRaisesRegex(p.PipelineError, "bytes changed"):
                self.append(m3_evidence_commit_oid="2" * 40)
            writer.assert_not_called()
        self.assertEqual(self.work.registry_path.read_bytes(), before)

    def test_explicit_git_supplies_only_required_m3_ancestor_and_ends_before_writer(self):
        path, revision = self.m3_ancestor()
        before = self.work.registry_path.read_bytes()
        with self.assertRaises(p.PipelineError):
            self.append()
        self.assertEqual(self.work.registry_path.read_bytes(), before)
        install = p._install_receipt_registry
        def write(*args, **kwargs):
            self.assertIsNone(p._m3_receipt_evidence_revision.get())
            self.assertIsNone(p._pipeline_governance._active_receipt_context())
            return install(*args, **kwargs)
        with mock.patch.object(p, "_install_receipt_registry", side_effect=write) as writer:
            report = self.append(m3_evidence_commit_oid=revision)
        self.assertTrue(report["valid"])
        writer.assert_called_once()
        self.assertFalse(path.exists())

    def test_explicit_git_never_hides_live_drift_or_uses_a_wrong_revision(self):
        path, revision = self.m3_ancestor()
        before = self.work.registry_path.read_bytes()
        for chosen in ("HEAD", "0" * 40):
            with self.subTest(revision=chosen), self.assertRaises(p.PipelineError):
                self.append(m3_evidence_commit_oid=chosen)
        path.write_bytes(b"existing but drifted")
        with self.assertRaises(p.PipelineError):
            self.append(m3_evidence_commit_oid=revision)
        self.assertEqual(self.work.registry_path.read_bytes(), before)

    def test_explicit_git_does_not_replace_missing_non_m3_ancestor(self):
        self.split(4)
        path = self.root / self.current.dossier_path
        revision = self.git_revision(path)
        path.unlink()
        with self.assertRaisesRegex(p.PipelineError, "no unique M3 original"):
            self.append(m3_evidence_commit_oid=revision)

    def test_git_ancestor_must_match_the_actual_registry_byte_lock(self):
        _, revision = self.m3_ancestor()
        self.all_rows[3]["output_sha256"] = self.all_rows[4]["input_sha256"] = "C" * 64
        self.split(4)
        with mock.patch.object(p, "_install_receipt_registry") as writer:
            with self.assertRaisesRegex(p.PipelineError, "Git evidence binding changed"):
                self.append(m3_evidence_commit_oid=revision)
            writer.assert_not_called()


class ReceiptAppendCliTests(unittest.TestCase):
    def test_cli_forwards_only_an_explicit_revision(self):
        for revision in (None, "2" * 40):
            command = ["receipts-assemble", "--candidate", "incoming.tsv"]
            if revision:
                command += ["--m3-evidence-commit", revision]
            args = p.build_parser().parse_args(command)
            output = io.StringIO()
            with mock.patch.object(p, "assemble_task_receipts", return_value={"receipt_count": 6, "accepted_chains": 2,
                    "validated_output_receipt_ids": ["P", "C", "A"]}) as append, redirect_stdout(output):
                self.assertEqual(args.func(args), 0)
            append.assert_called_once_with(p.Path("incoming.tsv"),
                **({"m3_evidence_commit_oid": revision} if revision else {}))
            self.assertIn("3 incoming/ancestor outputs byte-checked", output.getvalue())
            self.assertIn("not a full-history audit", output.getvalue())


if __name__ == "__main__":
    unittest.main()
