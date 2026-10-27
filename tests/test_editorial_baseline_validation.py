"""Literary inheritance and default construction gates, isolated from real data."""
from __future__ import annotations

from contextlib import ExitStack
import inspect
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as pipeline


class EditorialBaselineValidationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="editorial-baseline-offline-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.multiple(
            pipeline, ROOT=self.root,
            GATE_PATH=self.root / "data/editorial/gate.json",
            MILESTONE_CONTRACT_PATH=self.root / "data/editorial/milestones.json",
            TRANSLATION_VOLUME_PLAN_PATH=self.root / "data/editorial/translation-volume-plan.tsv",
        ))
        self.lines = ["源字"]
        self.records = [pipeline.LineRecord(1, "源字", "源字")]
        self.critical = pipeline.sha256_bytes("源字\r\n".encode("utf-8"))
        self.corpus = pipeline.Corpus([], [mock.sentinel.unit], [mock.sentinel.paragraph], [], {})
        self.config = {"build_dir": "build", "expected_source": {"sha256": "source"},
                       "expected_structure": {"volumes": 0, "source_units": 1,
                                              "repeated_declared_numbers": []}}
        decisions = [
            ["local_source_structure_policy_accepted", "target_language_confirmed", "intended_use_confirmed"],
            ["full_text_alignment_completed"], ["chinese_nomenclature_research_completed"],
            ["english_naming_system_approved"], ["pilot_translation_approved", "style_guide_frozen"],
        ]
        self.contract = {"plan_id": "isolated", "milestones": [
            {"milestone_id": f"M{index}", "title_zh": f"阶段{index}",
             "machine_profile": "fixture", "depends_on": [f"M{index - 1}"] if index else [],
             "decision_names": names}
            for index, names in enumerate(decisions)
        ]}
        self.volume_plan = {"valid": True, "rows": [], "errors": []}
        self.alignment = {"valid": True, "complete_for_translation": True,
                          "reviewed_scope_count": 1, "final_scope_count": 1, "scope_total": 1,
                          "scopes": [{"scope_id": "original-full-report"}], "errors": []}
        self.naming = {"valid": True, "english_work_started": True,
                       "english_naming_complete": True, "approved_renderings": 1,
                       "active_item_count": 1, "warnings": [], "errors": []}
        self.chinese = {"valid": True, "chinese_research_complete": True,
                        "inventory_coverage": {"complete": True, "final_scope_count": 1,
                                               "scope_total": 1, "reviewed_scope_count": 1}, "errors": []}
        self.m2_snapshot = {"valid": True, "complete": True, "status": "captured", "has_work": True}
        self.m3_snapshot = {"valid": True, "complete": True, "status": "captured", "has_work": True}
        self.pilot = {"valid": True, "complete": True, "status": "approved", "has_work": True,
                      "required_categories": ["fixture"], "approved_categories": ["fixture"]}
        self.style = {"valid": True, "complete": True, "status": "frozen", "has_work": True}
        self.receipts = {"valid": True, "receipt_count": 3, "accepted_chains": 1,
                         "errors": [], "by_id": {"fixture": {"task_id": "original"}}}
        self.audit = {
            "source": {"sha256": "source"},
            "critical": {"sha256": self.critical, "quote_balance": 0,
                         "unicode_anomalies": {}, "body_lines_with_four_ascii_spaces": 0},
            "structure": {"volumes": 0, "source_units": 1,
                          "coverage": {"missing_declared_numbers_after_range_expansion": [],
                                       "repeated_declared_numbers_after_range_expansion": []}},
        }
        results = {
            "load_config": self.config, "validate_baseline_manifest": {"fixture": "manifest"},
            "read_and_validate_baseline": (b"source", "源字", self.lines, self.audit["source"]),
            "apply_patches": (self.records, []), "segment_corpus": self.corpus,
            "validate_milestone_contract": self.contract, "validate_translation_volume_plan": self.volume_plan,
            "build_audit": self.audit, "validate_termbase": {"valid": True, "foundation_valid": True},
            "validate_task_receipts": self.receipts, "m0_foundation_subject_sha256": "foundation",
            "resolve_m0_foundation_chain": {"valid": True}, "validate_chinese_alignment": self.alignment,
            "validate_nomenclature": None, "validate_m2_nomenclature_snapshot": self.m2_snapshot,
            "validate_m3_naming_snapshot": self.m3_snapshot,
            "validate_pilot_approval": self.pilot, "validate_style_freeze": self.style,
            "_canonical_m2_snapshot_is_reopened": False,
        }
        self.calls = {}
        self.trace = mock.Mock()
        for name, value in results.items():
            self.calls[name] = self.stack.enter_context(mock.patch.object(pipeline, name, return_value=value))
            self.trace.attach_mock(self.calls[name], name)
        self.calls["validate_nomenclature"].side_effect = [self.naming, self.chinese]
        # These are the actual legacy composition functions, not supplied reports
        # or callbacks. Their gate file, required path sets and hashes are real.
        for name in ("compute_pretranslation_milestones", "evaluate_gate"):
            self.calls[name] = self.stack.enter_context(mock.patch.object(pipeline, name, wraps=getattr(pipeline, name)))
        self.gate = {"schema_version": 1,
                     "editorial_decisions": {name: True for name in pipeline.REQUIRED_EDITORIAL_DECISIONS},
                     "artifact_locks": {}, "notes": "isolated fixture"}
        for paths in pipeline.DECISION_REQUIRED_LOCK_PATHS.values():
            for logical in paths:
                path = self.root / logical
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"locked isolated fixture")
        for decision, paths in pipeline.DECISION_REQUIRED_LOCK_PATHS.items():
            self.gate["artifact_locks"][decision] = [
                {"path": path, "sha256": pipeline.sha256_bytes((self.root / path).read_bytes())}
                for path in sorted(paths)
            ]
        self.write_gate()
        for name in ("run_build", "create_sqlite_index", "ensure_corpus_search_index",
                     "inspect_search_index", "build_input_fingerprint", "corpus_search_input_fingerprint",
                     "write_json", "write_jsonl", "atomic_write_text", "atomic_write_bytes",
                     "_atomic_replace_file_set", "validate_translation_units", "evaluate_milestones"):
            self.calls[name] = self.stack.enter_context(mock.patch.object(
                pipeline, name, side_effect=AssertionError(f"read-only M0-M4 validation must not call {name}")))

    def write_gate(self):
        pipeline.GATE_PATH.write_text(json.dumps(self.gate), encoding="utf-8")

    def validate(self):
        # All fixtures are prepared before entering the read-only operation.
        with mock.patch.object(Path, "write_bytes", side_effect=AssertionError("write_bytes")), \
                mock.patch.object(Path, "write_text", side_effect=AssertionError("write_text")), \
                mock.patch.object(Path, "mkdir", side_effect=AssertionError("mkdir")):
            return pipeline.validate_editorial_legacy_baseline()

    def test_fixed_sequence_uses_actual_reports_and_gate_without_writes(self):
        result = self.validate()
        self.assertTrue(result["valid"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["accepted"])
        self.assertEqual(result["purpose"], "legacy-literary-migration")
        self.assertEqual(result["acceptance_kind"], "inherited-literary-only")
        self.assertFalse(result["construction_authorized"])
        self.assertEqual(result["blockers"], [])
        self.assertEqual(result["critical_sha256"], self.critical)
        self.assertEqual(set(result["stage_states"].values()), {"accepted"})
        self.assertIs(result["audit"]["chinese_alignment"], self.alignment)
        self.assertIs(result["receipt_registry"], self.receipts)
        self.assertIs(result["milestone_contract"], self.contract)
        self.assertIs(result["translation_volume_plan"], self.volume_plan)
        self.calls["validate_nomenclature"].assert_has_calls([
            mock.call(self.corpus, self.critical), mock.call(self.corpus, self.critical, _chinese_only=True)])
        self.calls["validate_m2_nomenclature_snapshot"].assert_called_once_with(self.chinese, self.critical)
        self.calls["validate_m3_naming_snapshot"].assert_called_once_with(self.naming, self.critical)
        self.calls["validate_pilot_approval"].assert_called_once_with(self.corpus, self.critical, entry_authorized=True)
        self.calls["validate_style_freeze"].assert_called_once_with(entry_authorized=True, pilot_report=self.pilot)
        self.calls["inspect_search_index"].assert_not_called()
        self.calls["build_input_fingerprint"].assert_not_called()
        names = [call[0] for call in self.trace.mock_calls]
        expected_order = [
            "load_config", "validate_baseline_manifest",
            "read_and_validate_baseline", "apply_patches", "segment_corpus",
            "validate_milestone_contract", "validate_translation_volume_plan", "build_audit",
            "validate_termbase", "validate_task_receipts", "resolve_m0_foundation_chain",
            "m0_foundation_subject_sha256", "validate_chinese_alignment",
            "validate_nomenclature", "validate_nomenclature",
            "validate_m2_nomenclature_snapshot", "validate_m3_naming_snapshot",
        ]
        self.assertEqual(names[:len(expected_order)], expected_order)
        self.assertEqual(self.calls["compute_pretranslation_milestones"].call_count, 2)
        self.assertTrue(all(call.kwargs["purpose"] == "legacy-literary-migration"
                            for call in self.calls["compute_pretranslation_milestones"].call_args_list))
        self.calls["evaluate_gate"].assert_not_called()
        self.assertEqual(result["gate_evidence"]["decisions"], self.gate["editorial_decisions"])

    def test_external_reports_booleans_and_callbacks_cannot_be_injected(self):
        self.assertEqual(len(inspect.signature(pipeline.validate_editorial_legacy_baseline).parameters), 0)
        for kwargs in ({"reports": {}}, {"accepted": True}, {"validator": lambda: True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(TypeError):
                pipeline.validate_editorial_legacy_baseline(**kwargs)
        self.calls["load_config"].assert_not_called()

    def test_valid_not_started_reports_do_not_certify_a_baseline(self):
        self.alignment.update(complete_for_translation=False, reviewed_scope_count=0, final_scope_count=0)
        self.naming.update(english_work_started=False, english_naming_complete=False, approved_renderings=0)
        self.chinese["chinese_research_complete"] = False
        self.chinese["inventory_coverage"].update(complete=False, final_scope_count=0, reviewed_scope_count=0)
        for report in (self.m2_snapshot, self.m3_snapshot, self.pilot, self.style):
            report.update(status="not-started", complete=False, has_work=False)
        result = self.validate()
        self.assertTrue(result["valid"])
        self.assertFalse(result["complete"])
        self.assertFalse(result["accepted"])
        self.assertFalse(result["stage_accepted"]["M4"])
        self.assertIn("completion:M1", result["blockers"])
        self.assertIn("machine:all_scopes_final", result["stage_blockers"]["M1"])
        self.calls["validate_pilot_approval"].assert_called_once_with(self.corpus, self.critical, entry_authorized=False)

    def test_complete_reports_without_gate_acceptance_are_not_accepted(self):
        self.gate["editorial_decisions"]["style_guide_frozen"] = False
        self.write_gate()
        result = self.validate()
        self.assertTrue(result["valid"])
        self.assertTrue(result["complete"])
        self.assertEqual(result["stage_states"]["M4"], "awaiting_acceptance")
        self.assertFalse(result["accepted"])
        self.assertIn("decision:style_guide_frozen", result["stage_blockers"]["M4"])
        self.assertIn("decision:style_guide_frozen", result["blockers"])

    def test_real_gate_hash_drift_is_not_hidden_by_valid_reports(self):
        (self.root / "docs/editorial/translation-style-guide.md").write_bytes(b"drift")
        result = self.validate()
        self.assertEqual(result["stage_states"]["M4"], "stale")
        self.assertFalse(result["accepted"])
        self.assertIn("artifact_lock:style_guide_frozen", result["blockers"])
        self.assertEqual(result["gate_evidence"]["artifact_locks"]["states"]["style_guide_frozen"], "drifted")

    def test_migration_never_requires_or_checks_rebuildable_index(self):
        self.assertFalse((self.root / "build/corpus.sqlite3").exists())
        result = self.validate()
        self.assertTrue(result["accepted"])
        self.assertNotIn("search_index", result["audit"])
        self.assertNotIn("search_index_verified", result["pretranslation"]["rows"]["M0"]["machine_checks"])
        self.calls["create_sqlite_index"].assert_not_called()
        self.calls["inspect_search_index"].assert_not_called()
        self.calls["build_input_fingerprint"].assert_not_called()

    def test_default_construction_still_requires_index_and_keeps_original_output(self):
        result = self.validate()
        # Feeding a migration result to the default gate does not authorize it.
        default = pipeline.compute_pretranslation_milestones(
            result["audit"], self.contract, self.volume_plan,
            pilot_report=self.pilot, style_report=self.style)
        self.assertFalse(default["rows"]["M0"]["machine_checks"]["search_index_verified"])
        self.assertNotEqual(default["rows"]["M4"]["state"], "accepted")
        self.assertFalse(pipeline.evaluate_gate(result["audit"], default)["ready_for_full_translation"])
        self.assertEqual(set(default), {"rows", "decisions", "artifact_locks"})
        result["audit"]["search_index"] = {"valid": True}
        default = pipeline.compute_pretranslation_milestones(
            result["audit"], self.contract, self.volume_plan,
            pilot_report=self.pilot, style_report=self.style)
        explicit = pipeline.compute_pretranslation_milestones(
            result["audit"], self.contract, self.volume_plan,
            pilot_report=self.pilot, style_report=self.style, purpose="construction")
        self.assertEqual(default, explicit)
        self.assertEqual(default["rows"]["M4"]["state"], "accepted")
        self.assertTrue(pipeline.evaluate_gate(result["audit"], default)["ready_for_full_translation"])

    def test_verification_purpose_is_a_closed_set_not_a_skip_list(self):
        for purpose in ("skip-anything", "", None, False):
            with self.subTest(purpose=purpose), self.assertRaisesRegex(pipeline.PipelineError, "Unsupported"):
                pipeline.compute_pretranslation_milestones({}, self.contract, self.volume_plan, purpose=purpose)
        with self.assertRaises(TypeError):
            pipeline.compute_pretranslation_milestones({}, self.contract, self.volume_plan,
                                                       skip_checks=["search_index_verified"])

    def test_receipt_failure_and_invalid_m0_chain_prevent_acceptance(self):
        self.receipts.update(valid=False, errors=["receipt lock failed"])
        self.calls["resolve_m0_foundation_chain"].return_value = {"valid": False, "errors": ["M0 chain failed"]}
        result = self.validate()
        self.assertFalse(result["valid"])
        self.assertFalse(result["accepted"])
        self.assertIn("task_receipts", result["errors"])
        self.assertIn("foundation_machine_checks", result["errors"])

    def test_unaccepted_chinese_gate_rejects_premature_english_work(self):
        self.gate["editorial_decisions"]["chinese_nomenclature_research_completed"] = False
        self.write_gate()
        result = self.validate()
        self.assertFalse(result["valid"])
        self.assertFalse(result["accepted"])
        self.assertIn("English N2-N4 records are forbidden", self.naming["errors"][0])
        self.calls["validate_pilot_approval"].assert_called_once_with(self.corpus, self.critical, entry_authorized=False)

    def test_reopened_chinese_snapshot_only_retains_historical_english_not_acceptance(self):
        self.gate["editorial_decisions"]["chinese_nomenclature_research_completed"] = False
        self.write_gate()
        self.calls["_canonical_m2_snapshot_is_reopened"].return_value = True
        result = self.validate()
        self.assertTrue(result["valid"])
        self.assertFalse(result["complete"])
        self.assertFalse(result["accepted"])
        self.assertIn(pipeline.M2_REOPENED_ENGLISH_HISTORY_WARNING, self.naming["warnings"])

    def test_report_does_not_claim_complete_frozen_capture_or_build_readiness(self):
        result = self.validate()
        self.assertTrue(result["accepted"])
        self.assertFalse(result["frozen_read_set_verified"])
        self.assertFalse(result["construction_authorized"])
        self.assertEqual(result["full_build_readiness"], "not-evaluated")
        self.assertNotIn("input_fingerprint", result)
        self.assertNotIn("legacy_inputs_unchanged", result["validation_checks"])
        self.assertNotIn("gate", result)

    def test_bad_source_or_patch_anchor_stops_before_editorial_checks(self):
        self.calls["apply_patches"].side_effect = pipeline.PipelineError("exact anchor mismatch")
        with self.assertRaisesRegex(pipeline.PipelineError, "exact anchor mismatch"):
            self.validate()
        self.calls["validate_termbase"].assert_not_called()
        self.calls["validate_pilot_approval"].assert_not_called()

    def test_invalid_volume_plan_stops_before_heavy_validators(self):
        self.volume_plan.update(valid=False, errors=["bad plan"])
        with self.assertRaisesRegex(pipeline.PipelineError, "bad plan") as caught:
            self.validate()
        self.assertIs(caught.exception.report, self.volume_plan)
        self.calls["validate_nomenclature"].assert_not_called()


if __name__ == "__main__":
    unittest.main()
