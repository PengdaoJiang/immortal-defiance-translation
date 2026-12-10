"""Current controls select their evidence; explicit audits retain exact history."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p, restore_master
from tests.receipt_helpers import ReceiptWorkspace


class MaintenanceCommandTests(unittest.TestCase):
    def test_default_checks_or_refreshes_this_checkout_without_stage_evidence(self):
        with (
            mock.patch.object(p, "_resolve_editorial_store", side_effect=AssertionError("old store")),
            mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("historical receipts")),
            mock.patch.object(p, "_command_doctor_full_stage", side_effect=AssertionError("historical checks")),
            mock.patch.object(p, "_command_master_full_stage", side_effect=AssertionError("historical packaging")),
            mock.patch.object(restore_master, "main", return_value=0) as render,
        ):
            self.assertEqual(p.main(["doctor"]), 0)
            self.assertEqual(p.main(["master"]), 0)
        self.assertEqual(render.call_args_list, [
            mock.call(["--repository", str(p.ROOT), "--check"]),
            mock.call(["--repository", str(p.ROOT)]),
        ])

    def test_full_stage_is_explicit_and_keeps_the_historical_checker(self):
        with (
            mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("old receipt differs")) as history,
            mock.patch.object(restore_master, "main", side_effect=AssertionError("wrong checker")),
            mock.patch.object(p, "load_config", return_value={}),
            redirect_stdout(io.StringIO()) as output,
        ):
            # The other historical readers can fail in this incomplete fixture.
            self.assertEqual(p.main(["doctor", "--full-stage"]), 2)
        history.assert_called()
        self.assertIn("[FAIL] codex-task-receipts: old receipt differs", output.getvalue())

    def test_history_options_do_not_implicitly_enable_full_stage(self):
        for option in ("--m3-evidence-commit", "--m3-record-bundle", "--m3-judgment-view"):
            with (
                self.subTest(option=option),
                mock.patch.object(p, "_command_doctor_full_stage", side_effect=AssertionError("historical checks")),
                mock.patch.object(restore_master, "main", side_effect=AssertionError("wrong checker")),
                redirect_stderr(io.StringIO()) as errors,
            ):
                self.assertEqual(p.main(["doctor", option, "example"]), 2)
                self.assertIn("require doctor --full-stage", errors.getvalue())
        with (
            mock.patch.object(restore_master, "main", side_effect=AssertionError("unexpected refresh")),
            redirect_stderr(io.StringIO()) as errors,
        ):
            self.assertEqual(p.main(["master", "--m3-evidence-commit", "example"]), 2)
            self.assertIn("require master --full-stage", errors.getvalue())


class ReceiptFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="remaining-receipts-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        stack = ExitStack()
        self.addCleanup(stack.close)
        original_root = p.ROOT
        for name, value in list(vars(p).items()):
            if isinstance(value, Path) and value.is_absolute() and value.is_relative_to(original_root):
                stack.enter_context(mock.patch.object(p, name, self.root / value.relative_to(original_root)))
        stack.enter_context(mock.patch.object(p, "ROOT", self.root))
        self.workspace = ReceiptWorkspace(p, self.root)
        self.current = self.workspace.add_accepted_chain(
            stage="M3", scope_id="PROJECT", subject_sha256="A" * 64, label="current")
        self.old = self.workspace.add_accepted_chain(
            stage="M2", scope_id="OLD", subject_sha256="B" * 64, label="old")

    def write(self, path, document):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document), encoding="utf-8")

    def remove_old_fixture_outputs(self):
        for row in self.workspace._rows[3:]:
            (self.root / row["output_path"]).unlink()


class ExplicitReceiptSourceTests(ReceiptFixture):
    revision = "2" * 40

    def run_explicit(self, body, revision=None):
        @p._with_m3_receipt_evidence
        def read(*, m3_evidence_commit_oid=None):
            return body()
        return read(m3_evidence_commit_oid=revision or self.revision)

    def test_full_validation_cache_retains_copy_isolation_and_revision_scope(self):
        def body():
            first = p.validate_task_receipts()
            first["errors"].append("caller mutation")
            second = p.validate_task_receipts()
            self.assertTrue(second["valid"])
            self.assertEqual(second["errors"], [])
            self.assertEqual(p._m3_receipt_evidence_revision.get(), self.revision)
        with mock.patch.object(p, "_governance_validate_task_receipts",
                               wraps=p._governance_validate_task_receipts) as validate:
            self.run_explicit(body)
            self.assertEqual(validate.call_count, 1)
            self.run_explicit(lambda: p.validate_task_receipts(), "3" * 40)
            self.assertEqual(validate.call_count, 2)
        self.assertIsNone(p._m3_receipt_evidence_revision.get())

    def test_absent_m3_is_supplied_only_by_explicit_signed_source(self):
        row = self.workspace._rows[0]
        path = self.root / row["output_path"]
        raw = path.read_bytes()
        path.unlink()
        with mock.patch.object(p, "_m3_selected_domain_evidence", return_value=(path, raw)) as git:
            self.assertFalse(p.validate_task_receipts()["valid"])
            git.assert_not_called()
            report = self.run_explicit(lambda: p.validate_task_receipts())
            self.assertTrue(report["valid"], report["errors"])
            git.assert_called_once_with({"path": row["output_path"], "sha256": row["output_sha256"]},
                                        evidence_commit_oid=self.revision)
        self.assertFalse(path.exists())

    def test_present_drift_and_non_m3_missing_never_fall_back_to_git(self):
        path = self.root / self.workspace._rows[0]["output_path"]
        path.write_bytes(path.read_bytes() + b"drift")
        with mock.patch.object(p, "_m3_selected_domain_evidence") as git:
            self.assertFalse(self.run_explicit(lambda: p.validate_task_receipts())["valid"])
            git.assert_not_called()
        (self.root / self.workspace._rows[3]["output_path"]).unlink()
        with mock.patch.object(p, "_m3_selected_domain_evidence") as git:
            with self.assertRaisesRegex(p.PipelineError, "no unique M3 original"):
                self.run_explicit(lambda: p.validate_task_receipts())
            git.assert_not_called()

    def test_registry_and_live_output_changes_after_read_fail_on_scope_exit(self):
        for path in (self.workspace.registry_path, self.root / self.current.dossier_path):
            with self.subTest(path=path):
                original = path.read_bytes()
                def body():
                    self.assertTrue(p.validate_task_receipts()["valid"])
                    path.write_bytes(original + b"changed")
                try:
                    with self.assertRaisesRegex(p.PipelineError, "bytes changed"):
                        self.run_explicit(body)
                finally:
                    path.write_bytes(original)
                self.assertIsNone(p._m3_receipt_evidence_revision.get())

    def test_missing_original_reappearing_after_git_read_is_drift(self):
        path = self.root / self.current.dossier_path
        raw = path.read_bytes()
        path.unlink()
        def body():
            self.assertTrue(p.validate_task_receipts()["valid"])
            path.write_bytes(raw)
        with mock.patch.object(p, "_m3_selected_domain_evidence", return_value=(path, raw)):
            with self.assertRaisesRegex(p.PipelineError, "bytes changed"):
                self.run_explicit(body)

    def test_same_raw_registry_is_used_for_mapping_and_validation(self):
        def body():
            reader = p._m3_receipt_evidence_reader(self.workspace.registry_path)
            before = self.workspace.registry_path.read_bytes()
            self.workspace.registry_path.write_bytes(before + b"changed")
            self.assertEqual(reader("data/governance/task-receipts.tsv"), before)
        with self.assertRaisesRegex(p.PipelineError, "bytes changed"):
            self.run_explicit(body)


class SelectedSnapshotTests(ReceiptFixture):
    report = {"valid": True, "english_naming_complete": True,
              "canonical_promotion_complete": True, "accepted_m3_batches": 1, "m3_batch_total": 1}

    def test_snapshot_reads_only_actual_project_chain(self):
        self.remove_old_fixture_outputs()
        with mock.patch.object(p, "m3_naming_snapshot_document", side_effect=RuntimeError("before writes")) as document:
            with self.assertRaisesRegex(RuntimeError, "before writes"):
                p.capture_m3_naming_snapshot(self.report, "A" * 64)
        self.assertEqual(document.call_args.kwargs["producer_receipt_id"], self.current.producer_receipt_id)

    def test_snapshot_missing_current_output_rejects(self):
        (self.root / self.current.dossier_path).unlink()
        with mock.patch.object(p, "m3_naming_snapshot_document") as document:
            with self.assertRaisesRegex(p.PipelineError, "invalid current PROJECT evidence"):
                p.capture_m3_naming_snapshot(self.report, "A" * 64)
        document.assert_not_called()

    def test_snapshot_and_preflight_reject_registry_change_between_selection_reads(self):
        original = p._validate_document_receipts
        count = 0
        def changed(document, receipt_path=None):
            nonlocal count
            result = original(document, receipt_path)
            count += 1
            if count == 1:
                self.workspace.add_accepted_chain(stage="M3", scope_id="PROJECT",
                    subject_sha256="C" * 64, label="added")
            return result
        with mock.patch.object(p, "_validate_document_receipts", side_effect=changed):
            with self.assertRaisesRegex(p.PipelineError, "registry changed"):
                p.capture_m3_naming_snapshot(self.report, "A" * 64)
        # Restore only fixture rows; do not modify the project registry.
        self.workspace._rows[:] = self.workspace._rows[:6]
        self.workspace._write_registry()
        count = 0
        with mock.patch.object(p, "_validate_document_receipts", side_effect=changed), \
             mock.patch.object(p, "_current_corpus_for_assembly", return_value=(None,) * 5 + ("A" * 64,)), \
             mock.patch.object(p, "validate_nomenclature", return_value=self.report), \
             mock.patch.object(p, "validate_m2_nomenclature_snapshot", return_value={"complete": True}), \
             mock.patch.object(p, "load_json", return_value={}):
            with self.assertRaisesRegex(p.PipelineError, "registry changed"):
                p._preflight_m3_project_receipts(self.workspace.registry_path)

    def test_snapshot_command_inherits_current_m2_guard(self):
        args = p.build_parser().parse_args(["m3-snapshot-capture", "--m3-evidence-commit", "2" * 40])
        with mock.patch.object(p, "_current_corpus_for_assembly", return_value=(None,) * 5 + ("A" * 64,)), \
             mock.patch.object(p, "load_json", return_value={}), \
             mock.patch.object(p, "_m2_external_route", return_value=True), \
             mock.patch.object(p, "validate_nomenclature", side_effect=RuntimeError("read-only boundary")) as naming:
            with self.assertRaisesRegex(RuntimeError, "read-only boundary"):
                args.func(args)
        self.assertTrue(naming.call_args.kwargs["inherit_current_m2"])
        self.assertEqual(naming.call_args.kwargs["m3_evidence_commit_oid"], "2" * 40)


class UnstartedControlTests(ReceiptFixture):
    def document(self):
        return {"schema_version": 1, "status": "not-started", "source_critical_sha256": None,
                "translation_snapshot_sha256": None, "producer_receipt_id": None,
                "review_receipt_id": None, "adjudication_receipt_id": None,
                "dossier_path": None, "updated_at": None, "notes": "not authorized"}

    def test_unstarted_delivery_controls_do_not_require_old_outputs_or_confer_acceptance(self):
        self.remove_old_fixture_outputs()
        for path in (p.FULL_DRAFT_APPROVAL_PATH, p.BILINGUAL_EDIT_APPROVAL_PATH, p.BOOK_MASTER_APPROVAL_PATH):
            self.write(path, self.document())
            result = p.validate_delivery_approval(path, entry_authorized=False,
                machine_evidence_complete=False, critical_sha256="A" * 64, translation_snapshot="B" * 64)
            self.assertTrue(result["valid"], result["errors"])
            self.assertFalse(result["complete"])
        document = self.document()
        document.update(self.current.artifact_fields())
        self.write(p.FULL_DRAFT_APPROVAL_PATH, document)
        result = p.validate_delivery_approval(p.FULL_DRAFT_APPROVAL_PATH, entry_authorized=False,
            machine_evidence_complete=False, critical_sha256="A" * 64, translation_snapshot="B" * 64)
        self.assertFalse(result["valid"])
        self.assertIn("must not contain acceptance evidence", "\n".join(result["errors"]))

    def test_unstarted_final_qa_does_not_open_any_old_outputs(self):
        self.remove_old_fixture_outputs()
        self.write(p.FINAL_QA_PATH, {**self.document(), "checks": []})
        self.write(p.LOCAL_MASTER_CHECKSUMS_PATH, {"schema_version": 1, "status": "not-started",
            "source_critical_sha256": None, "translation_snapshot_sha256": None,
            "files": [], "tree_sha256": None, "generated_at": None, "notes": "not authorized"})
        result = p.validate_local_master_artifacts(corpus=None, entry_authorized=False,
            critical_sha256="A" * 64, translation_snapshot="B" * 64, translation_issues={})
        self.assertTrue(result["valid"], result["errors"])
        self.assertFalse(result["complete"])


class ReadOnlyStatusTests(unittest.TestCase):
    def test_stale_or_missing_reports_never_trigger_implicit_global_build(self):
        for command in ("gate", "milestones"):
            args = p.build_parser().parse_args([command])
            out = io.StringIO()
            with mock.patch.object(p, "load_config", return_value={"build_dir": "build"}), \
                 mock.patch.object(p, "build_is_fresh", return_value=False), \
                 mock.patch.object(p, "run_build") as build, mock.patch.object(p, "load_json") as report, \
                 redirect_stdout(out):
                self.assertEqual(args.func(args), 2)
            build.assert_not_called()
            report.assert_not_called()
            self.assertIn("NOT CURRENT", out.getvalue())
            self.assertIn("--refresh", out.getvalue())

    def test_isolated_status_rejects_refresh_before_any_production(self):
        for command in ("gate", "milestones"):
            args = p.build_parser().parse_args([command, "--editorial-store", "data/test", "--refresh"])
            with mock.patch.object(p, "run_build") as build, \
                 mock.patch.object(p, "_command_editorial_current_status") as isolated:
                with self.assertRaisesRegex(p.PipelineError, "isolated"):
                    args.func(args)
            build.assert_not_called()
            isolated.assert_not_called()


if __name__ == "__main__":
    unittest.main()
