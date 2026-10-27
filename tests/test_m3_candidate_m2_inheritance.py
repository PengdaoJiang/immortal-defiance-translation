"""M3 candidate Chinese inheritance: real fixture guard, no old N1 replay."""
import copy
import json
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests import test_m2_current_inheritance as fixture_module


class M3CandidateM2InheritanceTests(unittest.TestCase):
    def setUp(self):
        self.validate = p.validate_nomenclature
        receipt_reader = p.validate_task_receipts
        self.fixture = fixture_module.CurrentM2InheritanceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.context = self.fixture.context
        self.context.enter_context(mock.patch.object(p, "validate_nomenclature", self.validate))
        self.context.enter_context(mock.patch.object(p, "validate_task_receipts", receipt_reader))
        self.guard = self.context.enter_context(mock.patch.object(
            p, "require_m2_external_acceptance_for_m3", wraps=p.require_m2_external_acceptance_for_m3))
        for name in ("validate_m2_external_screening", "validate_m2_n1_batch_artifacts",
                     "_m2_external_accepted_name_view", "_m2_external_english_permission"):
            self.context.enter_context(mock.patch.object(p, name, side_effect=AssertionError("old M2 tree replayed")))
        self.candidate = self.root / "candidate/nomenclature"
        self.tables = {name: copy.deepcopy(self.fixture.tables.get(name, []))
                       for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        for name in self.tables:
            self.write_table(name)
        self.manifest = copy.deepcopy(self.fixture.manifest)
        self.write_manifest()
        self.sources = self.root / "candidate/research/sources.tsv"
        self.fixture.put(self.sources, p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [self.fixture.source]).encode())
        termbase = self.root / "candidate/termbase"
        for name, header in p.TERMBASE_TABLE_SCHEMAS.items():
            self.fixture.put(termbase / (name + ".tsv"), p._tsv_rows_text(header, []).encode())
        for variable, name in ((None, "issues.tsv"), ("ISSUE_SCOPES_PATH", "issue-scopes.tsv")):
            path = self.root / "data/editorial" / name
            self.fixture.put(path, b"issue_id\n")
            if variable:
                self.context.enter_context(mock.patch.object(p, variable, p.Path(path)))
        self.corpus = SimpleNamespace(paratext_paragraphs=[], paragraphs=[], units=[], volumes=[])

    def write_table(self, name):
        self.fixture.put(self.candidate / (name + ".tsv"),
                         p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS[name], self.tables[name]).encode())

    def write_manifest(self):
        self.fixture.put(self.candidate / "manifest.json", json.dumps(self.manifest).encode())

    def run_candidate(self, **options):
        return self.validate(self.corpus, self.fixture.critical,
                             nomenclature_dir=p.Path(self.candidate),
                             research_sources_path=p.Path(self.sources),
                             termbase_dir=p.Path(self.root / "candidate/termbase"),
                             inherit_current_m2=True, **options)

    def test_real_guard_once_no_historical_replay_or_invented_n1_counts(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.run_candidate()
        self.assertEqual(self.guard.call_count, 1)
        self.assertEqual(result["m2_validation_scope"], "accepted-current-m2-inheritance")
        self.assertFalse(result["m2_historical_research_revalidated"])
        self.assertNotIn("accepted_m2_dossiers", result)
        self.assertNotIn("external_satisfied_inputs", result["external_screening"])
        # The guard fixture deliberately has incomplete ordinary table fields.
        # Inheritance cannot turn that unrelated candidate QA into success.
        self.assertFalse(result["valid"])
        self.assertTrue(result["errors"])
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()})
        self.assertFalse((self.root / "build").exists())

    def test_changed_chinese_even_subject_excluded_notes_cannot_inherit(self):
        for table, field in (("items", "notes"), ("name-analysis", "literal_elements"),
                             ("chinese-origins", "evidence_receipt_id"), ("forms", "zh_form")):
            before = copy.deepcopy(self.tables[table])
            self.tables[table][0][field] = "unaccepted Chinese change"
            self.write_table(table)
            with self.subTest(table=table, field=field), self.assertRaises(p.PipelineError):
                self.run_candidate()
            self.tables[table] = before
            self.write_table(table)

    def test_chinese_membership_and_retirement_cannot_change(self):
        self.tables["items"][0]["research_status"] = "deprecated"
        self.write_table("items")
        with self.assertRaisesRegex(p.PipelineError, "status changed"):
            self.run_candidate()
        self.tables["items"] = []
        self.write_table("items")
        with self.assertRaisesRegex(p.PipelineError, "membership changed"):
            self.run_candidate()

    def test_m3_owned_columns_can_advance_without_approving_m3(self):
        self.tables["items"][0].update(canonical_owner_id="ENT-0001", research_status="approved")
        self.tables["name-analysis"][0].update(pinyin_form="Jia", recommended_strategy="pinyin", status="approved",
                                              review_receipt_id="RCP-20261025-9999")
        self.write_table("items")
        self.write_table("name-analysis")
        result = self.run_candidate()
        self.assertEqual(result["m2_validation_scope"], "accepted-current-m2-inheritance")
        self.assertFalse(result["english_naming_complete"])
        self.assertFalse(result["valid"])

    def test_changed_shared_source_or_manifest_cannot_inherit(self):
        source = {**self.fixture.source, "title": "changed Chinese source"}
        self.fixture.put(self.sources, p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [source]).encode())
        with self.assertRaisesRegex(p.PipelineError, "source metadata"):
            self.run_candidate()
        self.fixture.put(self.sources, p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [self.fixture.source]).encode())
        self.manifest["screening_evidence"] = {**self.manifest["screening_evidence"], "sha256": "F" * 64}
        self.write_manifest()
        with self.assertRaisesRegex(p.PipelineError, "M2 manifest"):
            self.run_candidate()

    def test_actual_guard_failure_and_chinese_successor_mode_never_bypass(self):
        self.fixture.decisions["full_text_alignment_completed"] = False
        with self.assertRaisesRegex(p.PipelineError, "gate locks"):
            self.run_candidate()
        self.fixture.decisions["full_text_alignment_completed"] = True
        with self.assertRaisesRegex(p.PipelineError, "only an English M3"):
            self.run_candidate(_chinese_only=True)

    def test_current_m2_dependency_drift_after_guard_is_not_inherited(self):
        original_batches = p.m3_n2n4_batches
        changed = False

        def change_after_guard(*args, **kwargs):
            nonlocal changed
            if not changed:
                path = self.root / "data/nomenclature/forms.tsv"
                path.write_bytes(path.read_bytes() + b"\n")
                changed = True
            return original_batches(*args, **kwargs)

        with mock.patch.object(p, "m3_n2n4_batches", side_effect=change_after_guard):
            with self.assertRaisesRegex(p.PipelineError, "Inherited M2 changed"):
                self.run_candidate()
        self.assertEqual(self.guard.call_count, 1)


if __name__ == "__main__":
    unittest.main()
