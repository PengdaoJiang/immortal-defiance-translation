from __future__ import annotations

import ast
import copy
import json
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest import mock


ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as successor


def _fixture_class():
    source = (ROOT / "tests/test_m2_external_route.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.ClassDef) and item.name == "ExternalFixture"
    )
    namespace = {
        "p": p,
        "Path": Path,
        "json": json,
        "TASKS": [
            "11111111-1111-1111-1111-111111111111",
            "22222222-2222-2222-2222-222222222222",
            "33333333-3333-3333-3333-333333333333",
        ],
    }
    module = ast.Module(body=[node], type_ignores=[])
    exec(compile(module, str(ROOT / "tests/test_m2_external_route.py"), "exec"), namespace)
    return namespace["ExternalFixture"]


ExternalFixture = _fixture_class()


def _candidate_milestone_function():
    path = JOB / "candidate/after/novel_pipeline.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef)
        and item.name == "compute_pretranslation_milestones"
    )
    namespace = dict(p.__dict__)
    module = ast.Module(body=[node], type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace[node.name]


CANDIDATE_COMPUTE_MILESTONES = _candidate_milestone_function()


class StageViewDiagnosticTests(unittest.TestCase):
    def setUp(self):
        scratch = JOB / "test-work"
        scratch.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.fx = ExternalFixture(Path(self.temp.name))
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.fx.add_external()
        self.fx.tables["chinese-origins"][0]["evidence_receipt_id"] = "RCP-20261003-0010"
        self.fx.sync()

        values = {
            "ROOT": self.fx.root,
            "NOMENCLATURE_DIR": self.fx.nom,
            "NOMENCLATURE_MANIFEST_PATH": self.fx.nom / "manifest.json",
            "M2_EXTERNAL_INPUT_LOCKS": tuple(self.fx.locks),
            "M2_EXTERNAL_TP_COUNT": 1,
            "M2_EXTERNAL_TP_CRITICAL": self.fx.critical,
            "TASK_RECEIPTS_PATH": self.fx.registry,
            "M2_NOMENCLATURE_SNAPSHOT_PATH": self.fx.snapshot,
            "RESEARCH_SOURCES_PATH": self.fx.sources,
            "TERMBASE_DIR": self.fx.terms,
            "ISSUE_SCOPES_PATH": self.fx.root / "data/editorial/issue-scopes.tsv",
            "GATE_PATH": self.fx.root / "gate.json",
        }
        for key, value in values.items():
            self.stack.enter_context(mock.patch.object(p, key, value))
        self.stack.enter_context(mock.patch.object(p._pipeline_governance, "ROOT", self.fx.root))
        self.fx.write(self.fx.root / "gate.json", {})
        self.accepted_decisions = {
            key: True
            for key in (
                "local_source_structure_policy_accepted",
                "target_language_confirmed",
                "intended_use_confirmed",
                "full_text_alignment_completed",
                "chinese_nomenclature_research_completed",
                "english_naming_system_approved",
                "pilot_translation_approved",
                "style_guide_frozen",
            )
        }

    def _accept_project_and_get_views(self):
        initial = self.fx.validate()
        self.fx.project(initial)
        accepted = self.fx.validate()
        self.assertTrue(accepted["valid"], accepted["errors"])
        self.assertTrue(accepted["chinese_research_complete"])
        self.assertEqual(
            self.fx.tables["chinese-origins"][0]["evidence_receipt_id"],
            "RCP-20261003-0010",
        )
        self.assertTrue(
            p.validate_m2_nomenclature_snapshot(
                accepted,
                self.fx.critical,
                snapshot_path=self.fx.snapshot,
                receipt_path=self.fx.registry,
            )["complete"]
        )
        with (
            mock.patch.object(p, "validate_editorial_decisions", return_value=self.accepted_decisions),
            mock.patch.object(
                p,
                "validate_gate_artifact_locks",
                return_value={"verified": self.accepted_decisions, "states": {}},
            ),
        ):
            self.assertTrue(p._m2_external_english_permission(self.fx.snapshot, self.fx.registry))
            full = p.validate_nomenclature(
                self.fx.corpus,
                self.fx.critical,
                nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources,
                receipt_path=self.fx.registry,
                termbase_dir=self.fx.terms,
                required_seed_forms=set(),
                m2_snapshot_path=self.fx.snapshot,
            )
            chinese = p.validate_nomenclature(
                self.fx.corpus,
                self.fx.critical,
                nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources,
                receipt_path=self.fx.registry,
                termbase_dir=self.fx.terms,
                required_seed_forms=set(),
                m2_snapshot_path=self.fx.snapshot,
                _chinese_only=True,
            )
        return full, chinese

    def test_post_acceptance_english_error_does_not_break_m2_but_blocks_m3(self):
        full, chinese = self._accept_project_and_get_views()
        self.assertTrue(full["valid"], full["errors"])
        self.assertTrue(chinese["valid"], chinese["errors"])
        self.assertTrue(chinese["chinese_research_complete"])

        # One synthetic malformed M3-only source row, with no candidate name text.
        bad_english = {
            field: "" for field in p.NOMENCLATURE_TABLE_SCHEMAS["english-precedents"]
        }
        bad_english.update(
            precedent_id="ENPR-000001",
            item_id="NOM-000001",
            status="synthetic-invalid-status",
            notes="SYNTHETIC FIXTURE ONLY",
        )
        self.fx.tables["english-precedents"] = [bad_english]
        self.fx.sync()

        with (
            mock.patch.object(p, "validate_editorial_decisions", return_value=self.accepted_decisions),
            mock.patch.object(
                p,
                "validate_gate_artifact_locks",
                return_value={"verified": self.accepted_decisions, "states": {}},
            ),
        ):
            full = p.validate_nomenclature(
                self.fx.corpus,
                self.fx.critical,
                nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources,
                receipt_path=self.fx.registry,
                termbase_dir=self.fx.terms,
                required_seed_forms=set(),
                m2_snapshot_path=self.fx.snapshot,
            )
            chinese = p.validate_nomenclature(
                self.fx.corpus,
                self.fx.critical,
                nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources,
                receipt_path=self.fx.registry,
                termbase_dir=self.fx.terms,
                required_seed_forms=set(),
                m2_snapshot_path=self.fx.snapshot,
                _chinese_only=True,
            )

        self.assertFalse(full["valid"])
        self.assertFalse(full["chinese_research_complete"])
        self.assertTrue(any("english-precedents" in error for error in full["errors"]))
        self.assertTrue(chinese["valid"], chinese["errors"])
        self.assertTrue(chinese["chinese_research_complete"])
        self.assertEqual(full["chinese_projection_sha256"], chinese["chinese_projection_sha256"])

        full_snapshot = p.validate_m2_nomenclature_snapshot(
            full,
            self.fx.critical,
            snapshot_path=self.fx.snapshot,
            receipt_path=self.fx.registry,
        )
        chinese_snapshot = p.validate_m2_nomenclature_snapshot(
            chinese,
            self.fx.critical,
            snapshot_path=self.fx.snapshot,
            receipt_path=self.fx.registry,
        )
        self.assertFalse(full_snapshot["complete"])
        self.assertTrue(chinese_snapshot["complete"], chinese_snapshot["errors"])

        config = p.load_config()
        contract = p.load_json(p.MILESTONE_CONTRACT_PATH)
        alignment = {"valid": True, "complete_for_translation": True, "final_scope_count": 1, "scope_total": 1, "reviewed_scope_count": 1}
        audit_base = {
            "source": {"sha256": config["expected_source"]["sha256"]},
            "critical": {"quote_balance": 0, "unicode_anomalies": {}, "body_lines_with_four_ascii_spaces": 0},
            "structure": {
                "volumes": config["expected_structure"]["volumes"],
                "source_units": config["expected_structure"]["source_units"],
                "coverage": {
                    "missing_declared_numbers_after_range_expansion": [],
                    "repeated_declared_numbers_after_range_expansion": config["expected_structure"]["repeated_declared_numbers"],
                },
            },
            "search_index": {"valid": True},
            "termbase": {"valid": True},
            "task_receipts": {"valid": True, "m0_project_chain": {"valid": True}},
            "chinese_alignment": alignment,
            "nomenclature": full,
            "m2_nomenclature_snapshot": chinese_snapshot,
            "m3_naming_snapshot": {"valid": True, "complete": False, "has_work": False},
        }
        with (
            mock.patch.object(p, "load_json", return_value={}),
            mock.patch.object(p, "load_config", return_value=config),
            mock.patch.object(p, "validate_editorial_decisions", return_value=self.accepted_decisions),
            mock.patch.object(
                p,
                "validate_gate_artifact_locks",
                return_value={"verified": self.accepted_decisions, "states": {}},
            ),
        ):
            before_rows = p.compute_pretranslation_milestones(
                audit_base,
                contract,
                {"valid": True},
            )["rows"]
            candidate_audit = {**audit_base, "m2_nomenclature": chinese}
            candidate_globals = CANDIDATE_COMPUTE_MILESTONES.__globals__
            candidate_globals["load_json"] = p.load_json
            candidate_globals["load_config"] = p.load_config
            candidate_globals["validate_editorial_decisions"] = p.validate_editorial_decisions
            candidate_globals["validate_gate_artifact_locks"] = p.validate_gate_artifact_locks
            after_rows = CANDIDATE_COMPUTE_MILESTONES(
                candidate_audit,
                contract,
                {"valid": True},
            )["rows"]

        self.assertNotEqual(before_rows["M2"]["state"], "accepted")
        self.assertEqual(after_rows["M2"]["state"], "accepted")
        self.assertFalse(after_rows["M3"]["machine_checks"]["nomenclature_ledger_valid"])
        self.assertNotEqual(after_rows["M3"]["state"], "accepted")

    def _require_m3(self, alignment=None):
        accepted_decisions = self.accepted_decisions
        with (
            mock.patch.object(
                p,
                "_current_corpus_for_assembly",
                return_value=(None, None, None, None, self.fx.corpus, self.fx.critical),
            ),
            mock.patch.object(p, "validate_editorial_decisions", return_value=accepted_decisions),
            mock.patch.object(
                p,
                "validate_gate_artifact_locks",
                return_value={"verified": accepted_decisions, "states": {}},
            ),
            mock.patch.object(successor, "m0_external_route_compatibility", return_value={"valid": True}),
            mock.patch.object(
                p,
                "validate_chinese_alignment",
                return_value=alignment or {"valid": True, "complete_for_translation": True},
            ),
            mock.patch.object(p, "load_config", return_value={}),
        ):
            return p.require_m2_external_acceptance_for_m3(self.fx.snapshot)

    def test_m3_entry_still_rejects_chinese_change_invalid_receipt_and_snapshot_drift(self):
        full, chinese = self._accept_project_and_get_views()
        self.assertTrue(chinese["valid"], chinese["errors"])
        admitted = self._require_m3()
        self.assertTrue(admitted["valid"], admitted["errors"])

        with self.assertRaises(p.PipelineError):
            self._require_m3({"valid": False, "complete_for_translation": False})

        original_text = self.fx.corpus.paragraphs[0].zh_critical
        self.fx.corpus.paragraphs[0].zh_critical = original_text + "改"
        with self.assertRaises(p.PipelineError):
            self._require_m3()
        self.fx.corpus.paragraphs[0].zh_critical = original_text

        adjudication = next(row for row in self.fx.receipts if row["role"] == "adjudicator")
        adjudication["status"] = "completed"
        self.fx.sync()
        with self.assertRaises(p.PipelineError):
            self._require_m3()

        adjudication["status"] = "accepted"
        self.fx.sync()
        snapshot = json.loads(self.fx.snapshot.read_text(encoding="utf-8"))
        snapshot["chinese_projection_sha256"] = "F" * 64
        self.fx.write(self.fx.snapshot, snapshot)
        with self.assertRaises(p.PipelineError):
            self._require_m3()


if __name__ == "__main__":
    unittest.main(verbosity=2)
