"""Offline build-order and failure-diagnostic regressions; no real build/install."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "scripts.novel_pipeline_preflight", ROOT / "scripts" / "novel_pipeline.py"
)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class BuildPreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="pipeline-preflight-offline-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.patch(pipeline, "ROOT", self.root)
        # Hash consumers must not require (or create) real generated artifacts.
        self.patch(Path, "read_bytes", return_value=b"fixture")
        self.config = {"build_dir": "build"}
        self.lines = ["fixture"]
        self.records = [pipeline.LineRecord(1, "fixture", "fixture")]
        self.corpus = pipeline.Corpus([], [], [], [], {})
        self.contract = {"plan_id": "fixture-plan"}
        self.volume_plan = {"valid": True, "rows": [], "errors": []}
        self.naming = {
            "valid": True,
            "item_count": 1,
            "english_work_started": True,
            "english_naming_complete": True,
            "warnings": [],
            "errors": [],
        }
        self.chinese_naming = {"valid": True, "chinese_research_complete": True}
        self.pretranslation = {
            "rows": {
                stage: {"state": "accepted"} for stage in ("M1", "M2", "M3", "M4")
            }
        }
        self.audit = {
            "generated_at": "fixture-time",
            "source": {"sha256": "baseline"},
            "critical": {"sha256": "critical"},
        }
        results = {
            "load_config": self.config,
            "validate_baseline_manifest": {},
            "build_input_fingerprint": "fingerprint",
            "corpus_search_input_fingerprint": "corpus-fingerprint",
            "read_and_validate_baseline": (b"fixture", "fixture", self.lines, {}),
            "apply_patches": (self.records, []),
            "segment_corpus": self.corpus,
            "validate_milestone_contract": self.contract,
            "validate_translation_volume_plan": self.volume_plan,
            "validate_termbase": {"valid": True, "legacy_candidate_audit": {}},
            "build_audit": self.audit,
            "validate_task_receipts": {
                "valid": True, "receipt_count": 0, "accepted_chains": 0, "errors": []
            },
            "m0_foundation_subject_sha256": "foundation",
            "resolve_m0_foundation_chain": {"valid": True},
            "validate_chinese_alignment": {
                "valid": True, "final_scope_count": 0, "scope_total": 0, "scopes": []
            },
            "validate_nomenclature": None,
            "validate_m2_nomenclature_snapshot": {"valid": True, "complete": True},
            "validate_m3_naming_snapshot": {"valid": True, "complete": True},
            "build_metadata_source": {"items": []},
            "chinese_alignment_scopes": [],
            "inspect_search_index": {"valid": True},
            "compute_pretranslation_milestones": self.pretranslation,
            "validate_pilot_approval": {"valid": True, "complete": True},
            "validate_style_freeze": {"valid": True, "complete": True},
            "validate_translation_units": {"valid": True},
            "validate_metadata_translation": {"valid": True},
            "validate_delivery_gate": {
                "decisions": {"full_draft_accepted": False},
                "artifact_locks": {"verified": {"full_draft_accepted": False}},
            },
            "validate_translation_work_packages": {"valid": True},
            "validate_translation_issues": {"valid": True},
            "evaluate_milestones": {
                "formal_translation_entry_authorized": True,
                "project_complete": False,
                "milestones": [],
            },
            "evaluate_gate": {"ready_for_full_translation": True, "blockers": []},
        }
        self.before_preflight = tuple(results)[:7]
        self.writers = (
            "write_json", "write_jsonl", "atomic_write_text", "atomic_write_bytes",
            "create_sqlite_index",
        )
        formatters = (
            "termbase_audit_markdown", "chinese_alignment_template",
            "nomenclature_seed_template", "n0_inventory_template", "audit_markdown",
            "chinese_alignment_markdown", "nomenclature_markdown", "milestones_markdown",
        )
        self.calls = {}
        self.trace = mock.Mock()
        for name, result in results.items():
            self.calls[name] = self.patch(pipeline, name, return_value=result)
        self.calls["validate_nomenclature"].side_effect = [self.naming, self.chinese_naming]
        for name in self.writers + formatters:
            self.calls[name] = self.patch(pipeline, name, return_value="")
        for name, call in self.calls.items():
            self.trace.attach_mock(call, name)

    def patch(self, target, name, *args, **kwargs):
        patcher = mock.patch.object(target, name, *args, **kwargs)
        result = patcher.start()
        self.addCleanup(patcher.stop)
        return result

    def assert_no_downstream_work(self) -> None:
        allowed = self.before_preflight + (
            "validate_milestone_contract", "validate_translation_volume_plan",
        )
        for name, call in self.calls.items():
            if name not in allowed:
                with self.subTest(unexpected_downstream_call=name):
                    call.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_invalid_contract_stops_before_volume_plan_heavy_checks_or_writes(self) -> None:
        failure = pipeline.PipelineError("milestones.json schema_version must be 1")
        self.calls["validate_milestone_contract"].side_effect = failure
        with self.assertRaises(pipeline.PipelineError) as raised:
            pipeline.run_build(quiet=True)
        self.assertIs(raised.exception, failure)
        self.calls["segment_corpus"].assert_called_once_with(
            self.records, self.lines, self.config
        )
        self.calls["validate_milestone_contract"].assert_called_once_with()
        self.calls["validate_translation_volume_plan"].assert_not_called()
        self.assert_no_downstream_work()

    def test_invalid_volume_plan_stops_without_heavy_checks_or_generated_writes(self) -> None:
        errors = [f"translation-volume-plan.tsv:{index}: fixture drift" for index in range(7)]
        report = {"valid": False, "rows": [], "errors": errors}
        self.calls["validate_translation_volume_plan"].return_value = report
        with self.assertRaises(pipeline.PipelineError) as raised:
            pipeline.run_build(quiet=True)
        self.assertEqual(
            str(raised.exception),
            "Translation volume plan validation failed: " + "; ".join(errors[:5]),
        )
        self.assertIs(raised.exception.report, report)
        self.calls["validate_milestone_contract"].assert_called_once_with()
        self.calls["validate_translation_volume_plan"].assert_called_once_with(self.corpus)
        self.assertEqual(
            [call[0] for call in self.trace.mock_calls],
            [*self.before_preflight, "validate_milestone_contract", "validate_translation_volume_plan"],
        )
        self.assert_no_downstream_work()

    def test_valid_preflight_runs_original_validation_and_reuses_checked_results(self) -> None:
        audit, corpus = pipeline.run_build(quiet=True)
        self.assertIs(audit, self.audit)
        self.assertIs(corpus, self.corpus)
        self.calls["validate_milestone_contract"].assert_called_once_with()
        self.calls["validate_translation_volume_plan"].assert_called_once_with(self.corpus)
        names = [call[0] for call in self.trace.mock_calls]
        for name in ("validate_termbase", *self.writers):
            self.assertLess(names.index("validate_translation_volume_plan"), names.index(name))
        self.assertEqual(
            self.calls["validate_nomenclature"].call_args_list,
            [mock.call(self.corpus, "critical"), mock.call(self.corpus, "critical", _chinese_only=True)],
        )
        for name in (
            "validate_termbase", "validate_task_receipts", "validate_chinese_alignment",
            "validate_m2_nomenclature_snapshot", "validate_m3_naming_snapshot",
            "inspect_search_index", "validate_pilot_approval", "validate_style_freeze",
            "validate_translation_units", "validate_metadata_translation",
            "validate_delivery_gate", "validate_translation_work_packages",
            "validate_translation_issues", "evaluate_milestones", "evaluate_gate",
        ):
            with self.subTest(original_validation=name):
                self.calls[name].assert_called_once()
        for call in self.calls["compute_pretranslation_milestones"].call_args_list:
            self.assertIs(call.args[1], self.contract)
            self.assertIs(call.args[2], self.volume_plan)
        self.calls["validate_pilot_approval"].assert_called_once_with(
            self.corpus, "critical", entry_authorized=True
        )
        self.calls["validate_translation_units"].assert_called_once_with(
            self.corpus, pilot_entry_authorized=True, formal_entry_authorized=True
        )
        self.assertEqual(audit["milestone_contract"]["plan_id"], self.contract["plan_id"])
        self.assertTrue(audit["translation_volume_plan"]["valid"])
        self.assertIs(audit["nomenclature"], self.naming)
        self.assertIs(audit["m2_nomenclature"], self.chinese_naming)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_build_cli_retains_full_volume_report_and_failure_exit(self) -> None:
        report = {"valid": False, "rows": [], "errors": [f"错误 {i}" for i in range(9)]}
        self.calls["validate_translation_volume_plan"].return_value = report
        stdout, stderr = io.StringIO(), io.StringIO()
        # These diagnostic fixtures mock file bytes globally. Keep unrelated
        # project-source selection outside this error-reporting test scope.
        with mock.patch.object(pipeline, "_resolve_editorial_store", return_value=None), redirect_stdout(stdout), redirect_stderr(stderr):
            result = pipeline.main(["build"])
        self.assertEqual(result, 2)
        self.assertEqual(stdout.getvalue(), "")
        summary, diagnostic = stderr.getvalue().splitlines()
        self.assertEqual(
            summary, "ERROR: Translation volume plan validation failed: "
            + "; ".join(report["errors"][:5]),
        )
        self.assertEqual(json.loads(diagnostic), report)
        self.assert_no_downstream_work()

    def test_plain_pipeline_error_keeps_legacy_cli_output(self) -> None:
        self.calls["validate_milestone_contract"].side_effect = pipeline.PipelineError("fixture")
        stderr = io.StringIO()
        with mock.patch.object(pipeline, "_resolve_editorial_store", return_value=None), redirect_stderr(stderr):
            self.assertEqual(pipeline.main(["build"]), 2)
        self.assertEqual(stderr.getvalue(), "ERROR: fixture\n")
        self.assert_no_downstream_work()


class M3CandidateDiagnosticTests(unittest.TestCase):
    def test_failed_candidate_emits_full_report_without_formal_install(self) -> None:
        # Exercise the real failure branch with only mocked data/validation.
        report = {
            "valid": False,
            "english_naming_complete": False,
            "canonical_promotion_complete": False,
            "accepted_m3_batches": 0,
            "m3_batch_total": 0,
            "errors": [f"候选错误 {index}" for index in range(53)],
            "warnings": ["fixture warning"],
        }
        with tempfile.TemporaryDirectory(prefix="m3-diagnostic-offline-") as temporary:
            root = Path(temporary)
            corpus = pipeline.Corpus([], [], [], [], {})
            current = {"chinese_projection_sha256": "frozen"}
            stdout, stderr = io.StringIO(), io.StringIO()
            with (
                mock.patch.object(pipeline, "_resolve_editorial_store", return_value=None),
                mock.patch.object(pipeline, "_current_corpus_for_assembly",
                                  return_value=({}, "", [], [], corpus, "critical")),
                mock.patch.object(pipeline, "validate_nomenclature", side_effect=[current, report]),
                mock.patch.object(pipeline, "validate_m2_nomenclature_snapshot",
                                  return_value={"valid": True, "complete": True}),
                mock.patch.object(pipeline, "load_json",
                                  return_value={"chinese_projection_sha256": "frozen"}),
                mock.patch.object(Path, "read_bytes", return_value=b"frozen"),
                mock.patch.object(pipeline, "_prepare_m3_receipt_merge", return_value=("", [])),
                mock.patch.object(pipeline, "_temporary_receipt_registry",
                                  return_value=root / "mock-registry.tsv"),
                mock.patch.object(pipeline, "validate_task_receipts",
                                  return_value={"valid": True, "by_id": {}}),
                mock.patch.object(pipeline, "_validate_m3_accepted_scope_uniqueness"),
                mock.patch.object(pipeline, "_load_nomenclature_table", return_value=[]),
                mock.patch.object(pipeline, "_unique_nomenclature_ids", return_value={}),
                mock.patch.object(pipeline, "m3_n2n4_batches", return_value=[]),
                mock.patch.object(pipeline, "validate_termbase", return_value={"valid": True}),
                mock.patch.object(pipeline, "_atomic_replace_file_set") as install,
                redirect_stdout(stdout), redirect_stderr(stderr),
            ):
                result = pipeline.main(["m3-assemble", "--candidate-root", str(root)])
            self.assertEqual(result, 2)
            install.assert_not_called()
            self.assertEqual(list(root.iterdir()), [])
            self.assertEqual(stdout.getvalue(), "")
            summary, diagnostic = stderr.getvalue().splitlines()
            self.assertEqual(
                summary, "ERROR: M3 candidate failed complete N2-N4 validation: "
                + "; ".join(report["errors"][:16]),
            )
            self.assertEqual(json.loads(diagnostic), report)
            self.assertEqual(len(json.loads(diagnostic)["errors"]), 53)


if __name__ == "__main__":
    unittest.main()
