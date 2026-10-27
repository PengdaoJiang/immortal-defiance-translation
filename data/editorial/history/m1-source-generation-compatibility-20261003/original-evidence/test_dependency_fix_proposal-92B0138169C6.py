"""Proposed focused regression tests; defaults to this job's frozen candidate.

Run: python -B test_dependency_fix_proposal.py -v
For adoption, point M1_DEPENDENCY_TEST_ROOT at a repository or source fixture.
No build, acceptance, source edit, or registry write is performed by these tests.
"""
from __future__ import annotations

import copy
import csv
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock


JOB = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("M1_DEPENDENCY_TEST_ROOT", str(JOB / "isolated")))
sys.path.insert(0, str(ROOT))
SPEC = importlib.util.spec_from_file_location(
    "dependency_fix_pipeline", ROOT / "scripts" / "novel_pipeline.py"
)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class DependencyFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = pipeline.load_config()
        _, cls.text, cls.lines, cls.stats = pipeline.read_and_validate_baseline(cls.config)
        cls.records, cls.patch_log = pipeline.apply_patches(cls.lines, cls.config)
        cls.corpus = pipeline.segment_corpus(cls.records, cls.lines, cls.config)
        cls.report = cls.validate(cls.records)
        critical_text = "\r\n".join(record.text for record in cls.records) + "\r\n"
        cls.audit = pipeline.build_audit(
            cls.stats, critical_text.encode("utf-8"), critical_text,
            cls.corpus, cls.patch_log,
        )

    @classmethod
    def validate(cls, records=None, termbase_dir=None) -> dict:
        return pipeline.validate_termbase(
            cls.config, cls.corpus, cls.text, cls.lines,
            cls.records if records is None else records,
            termbase_dir=pipeline.TERMBASE_DIR if termbase_dir is None else termbase_dir,
        )

    def test_real_candidate_keeps_the_obsolete_name_error(self) -> None:
        self.assertFalse(self.report["valid"])
        self.assertTrue(self.report["foundation_valid"], self.report["foundation_errors"])
        self.assertEqual(self.report["foundation_errors"], [])
        self.assertEqual(len(self.report["critical_anchor_errors"]), 1)
        self.assertIn("'夜无忧'", self.report["critical_anchor_errors"][0])
        self.assertIn("SU-000899", self.report["critical_anchor_errors"][0])
        self.assertEqual(self.report["errors"], self.report["critical_anchor_errors"])
        self.assertEqual(self.report["candidate_frequency"]["diplomatic_counts_matching"], 100)

    def test_existing_canonical_alias_and_variant_anchors_stay_strict(self) -> None:
        unit_by_id = {unit.source_unit_id: unit for unit in self.corpus.units}
        targets = [("王林", "SU-000001")]
        for table, field, unit_field in (
            ("aliases", "zh_alias", "valid_from_unit"),
            ("term-variants", "zh_variant", "first_source_unit"),
        ):
            with (pipeline.TERMBASE_DIR / f"{table}.tsv").open(encoding="utf-8", newline="") as handle:
                row = next(csv.DictReader(handle, delimiter="\t"))
            targets.append((row[field], row[unit_field]))
        records = []
        for record in self.records:
            text = record.text
            for surface, unit_id in targets:
                unit = unit_by_id[unit_id]
                if unit.source_line_start <= record.source_line <= unit.source_line_end:
                    text = text.replace(surface, "测试替位")
            records.append(replace(record, text=text))
        report = self.validate(records)
        self.assertFalse(report["valid"])
        self.assertTrue(report["foundation_valid"], report["foundation_errors"])
        joined = "\n".join(report["critical_anchor_errors"])
        for table in ("entities", "aliases", "term-variants"):
            self.assertIn(f"data/termbase/{table}.tsv:", joined)
        for message in report["critical_anchor_errors"]:
            self.assertIn(message, report["errors"])

    def test_diplomatic_count_foreign_key_and_empty_file_fail_foundation(self) -> None:
        fixtures = (
            ("candidates.tsv", "王林\tentity\tperson\t62464", "王林\tentity\tperson\t62465", "immutable diplomatic count"),
            ("relations.tsv", "ENT-0012\tSU-000106", "ENT-9999\tSU-000106", "unknown object_entity_id"),
            ("entities.tsv", None, "", "table is empty"),
        )
        for name, before, after, expected_error in fixtures:
            with self.subTest(name=name), tempfile.TemporaryDirectory(dir=ROOT) as temporary:
                termbase_dir = Path(temporary) / "termbase"
                shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
                path = termbase_dir / name
                original = path.read_text(encoding="utf-8")
                if before is not None:
                    self.assertIn(before, original)
                path.write_text(after if before is None else original.replace(before, after, 1), encoding="utf-8")
                report = self.validate(termbase_dir=termbase_dir)
            self.assertFalse(report["valid"])
            self.assertFalse(report["foundation_valid"])
            self.assertIn(expected_error, "\n".join(report["foundation_errors"]))
            for message in report["foundation_errors"]:
                self.assertIn(message, report["errors"])

    def test_m0_is_independent_and_m3_and_gate_keep_the_full_failure(self) -> None:
        contract = pipeline.validate_milestone_contract()
        decisions = {name: True for name in pipeline.load_json(pipeline.GATE_PATH)["editorial_decisions"]}
        locks = {"verified": decisions.copy(), "states": {name: "verified" for name in decisions}}
        audit = copy.deepcopy(self.audit)
        audit.update({
            "termbase": self.report,
            "search_index": {"valid": True},
            "task_receipts": {"valid": True, "m0_project_chain": {"valid": True}},
            "chinese_alignment": {"valid": True, "complete_for_translation": True},
            "nomenclature": {
                "valid": True, "english_work_started": True, "english_naming_complete": True,
                "chinese_research_complete": True, "inventory_coverage": {"complete": True},
            },
            "m2_nomenclature_snapshot": {"valid": True, "complete": True},
            "m3_naming_snapshot": {"valid": True, "complete": True},
        })
        # Synthetic true dependencies isolate the term check; they confer no acceptance.
        with mock.patch.object(pipeline, "validate_editorial_decisions", return_value=decisions), \
             mock.patch.object(pipeline, "validate_gate_artifact_locks", return_value=locks):
            report = pipeline.compute_pretranslation_milestones(audit, contract, {"valid": True})
            gate = pipeline.evaluate_gate(audit)
        self.assertEqual(report["rows"]["M0"]["state"], "accepted")
        self.assertEqual(report["rows"]["M1"]["state"], "accepted")
        self.assertFalse(report["rows"]["M3"]["machine_checks"]["termbase_valid"])
        self.assertNotEqual(report["rows"]["M3"]["state"], "accepted")
        self.assertIn("machine:termbase_valid", report["rows"]["M3"]["blockers"])
        self.assertFalse(gate["ready_for_full_translation"])
        self.assertIn("termbase_valid", gate["blockers"])
        corrupt = copy.deepcopy(audit)
        corrupt["termbase"] = dict(self.report, foundation_valid=False)
        with mock.patch.object(pipeline, "validate_editorial_decisions", return_value=decisions), \
             mock.patch.object(pipeline, "validate_gate_artifact_locks", return_value=locks):
            invalid = pipeline.compute_pretranslation_milestones(corrupt, contract, {"valid": True})
        self.assertNotEqual(invalid["rows"]["M0"]["state"], "accepted")
        self.assertIn("dependency_not_accepted:M0", invalid["rows"]["M1"]["blockers"])

    def test_foundation_subject_is_unchanged_by_reporting_split(self) -> None:
        before = pipeline.m0_foundation_subject_sha256(self.audit)
        after = copy.deepcopy(self.audit)
        after["termbase"] = self.report
        self.assertEqual(before, pipeline.m0_foundation_subject_sha256(after))


if __name__ == "__main__":
    unittest.main()
