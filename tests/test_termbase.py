from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = ROOT
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
sys.path.insert(0, str(WORKSPACE_ROOT))
TEST_AREA = ROOT / "build/test-g-termbase"
TEST_AREA.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(TEST_AREA)
SPEC = importlib.util.spec_from_file_location("novel_pipeline_termbase_tests", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)
pipeline.ROOT = WORKSPACE_ROOT
pipeline.CONFIG_PATH = WORKSPACE_ROOT / "project.json"
pipeline.TASK_RECEIPTS_PATH = WORKSPACE_ROOT / "data/governance/task-receipts.tsv"
pipeline.TERMBASE_DIR = WORKSPACE_ROOT / "data/termbase"
pipeline.TERMBASE_MANIFEST_PATH = pipeline.TERMBASE_DIR / "corpus-manifest.json"
pipeline.NOMENCLATURE_DIR = WORKSPACE_ROOT / "data/nomenclature"
pipeline.NOMENCLATURE_MANIFEST_PATH = pipeline.NOMENCLATURE_DIR / "manifest.json"
pipeline.N0_INVENTORY_COVERAGE_PATH = pipeline.NOMENCLATURE_DIR / "n0-inventory-coverage.tsv"
pipeline.M2_SEED_OBLIGATIONS_PATH = pipeline.NOMENCLATURE_DIR / "m2-seed-obligations.tsv"
pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH = (
    WORKSPACE_ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
)
pipeline.M3_NAMING_SNAPSHOT_PATH = (
    WORKSPACE_ROOT / "data/editorial/m3-english-naming-snapshot.json"
)
pipeline.RESEARCH_SOURCES_PATH = WORKSPACE_ROOT / "data/research/sources.tsv"
pipeline.ISSUE_SCOPES_PATH = WORKSPACE_ROOT / "data/editorial/issue-scopes.tsv"
pipeline.GATE_PATH = WORKSPACE_ROOT / "data/editorial/gate.json"
pipeline.DELIVERY_GATE_PATH = WORKSPACE_ROOT / "data/editorial/delivery-gate.json"


class TermbaseValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = pipeline.load_config()
        _, cls.diplomatic_text, cls.lines, _ = pipeline.read_and_validate_baseline(
            cls.config
        )
        cls.records, _ = pipeline.apply_patches(cls.lines, cls.config)
        cls.corpus = pipeline.segment_corpus(cls.records, cls.lines, cls.config)

    def validate(self, termbase_dir: Path | None = None) -> dict:
        return pipeline.validate_termbase(
            self.config,
            self.corpus,
            self.diplomatic_text,
            self.lines,
            self.records,
            termbase_dir=termbase_dir or pipeline.TERMBASE_DIR,
        )

    def test_current_five_table_report_has_no_legacy_candidate_audit(self) -> None:
        report = self.validate()
        self.assertEqual(
            set(pipeline.TERMBASE_TABLE_SCHEMAS),
            {"entities", "terms", "aliases", "relations", "term-variants"},
        )
        self.assertEqual(set(report["tables"]), set(pipeline.TERMBASE_TABLE_SCHEMAS))
        self.assertEqual(
            report["legacy_candidate_audit"], "retired-not-revalidated"
        )
        audit = pipeline.termbase_audit_markdown(report)
        self.assertIn("retired; not revalidated", audit)
        self.assertNotIn("Promoted candidates", audit)
        self.assertFalse(any("candidate" in error for error in report["errors"]))

    def test_missing_or_drifted_legacy_candidate_files_are_not_consumed(self) -> None:
        baseline = self.validate()
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            missing_dir = Path(temporary) / "missing"
            shutil.copytree(pipeline.TERMBASE_DIR, missing_dir)
            for name in ("candidates.tsv", "candidate-links.tsv", "corpus-manifest.json"):
                (missing_dir / name).unlink()
            missing_report = self.validate(missing_dir)
        self.assertEqual(missing_report["valid"], baseline["valid"])
        self.assertEqual(missing_report["errors"], baseline["errors"])
        self.assertEqual(
            missing_report["legacy_candidate_audit"], "retired-not-revalidated"
        )

        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            drifted_dir = Path(temporary) / "drifted"
            shutil.copytree(pipeline.TERMBASE_DIR, drifted_dir)
            (drifted_dir / "candidates.tsv").write_text(
                "historical English and count bytes deliberately changed\n",
                encoding="utf-8",
            )
            (drifted_dir / "candidate-links.tsv").write_text(
                "historical link notes deliberately changed\n", encoding="utf-8"
            )
            (drifted_dir / "corpus-manifest.json").write_text(
                "not a current manifest\n", encoding="utf-8"
            )
            drifted_report = self.validate(drifted_dir)
        self.assertEqual(drifted_report["valid"], baseline["valid"])
        self.assertEqual(drifted_report["errors"], baseline["errors"])

    def test_historical_files_do_not_change_current_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            receipt_path = Path(temporary) / "receipts.tsv"
            receipt_path.write_text("\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n", encoding="utf-8")
            prior_root = pipeline.ROOT
            prior_term = pipeline.TERMBASE_DIR
            prior_receipts = pipeline.TASK_RECEIPTS_PATH
            try:
                pipeline.ROOT = ROOT
                pipeline.TERMBASE_DIR = termbase_dir
                pipeline.TASK_RECEIPTS_PATH = receipt_path
                with mock.patch.object(pipeline, "load_json", return_value={}):
                    before = pipeline.build_input_fingerprint(self.config)
                (termbase_dir / "candidates.tsv").write_text("changed count\n", encoding="utf-8")
                (termbase_dir / "candidate-links.tsv").write_text("changed notes\n", encoding="utf-8")
                (termbase_dir / "corpus-manifest.json").write_text("{}\n", encoding="utf-8")
                with mock.patch.object(pipeline, "load_json", return_value={}):
                    after = pipeline.build_input_fingerprint(self.config)
            finally:
                pipeline.ROOT = prior_root
                pipeline.TERMBASE_DIR = prior_term
                pipeline.TASK_RECEIPTS_PATH = prior_receipts
        self.assertEqual(before, after)

    def test_relation_foreign_keys_are_enforced(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "relations.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("ENT-0012\tSU-000106", "ENT-9999\tSU-000106", 1),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("unknown object_entity_id 'ENT-9999'", "\n".join(report["errors"]))

    def test_relation_reversed_validity_interval_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "relations.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "REL-0001\tENT-0001\tassumed_identity\tENT-0012\tSU-000106\t\tapproved",
                    "REL-0001\tENT-0001\tassumed_identity\tENT-0012\tSU-000106\tSU-000001\tapproved",
                    1,
                ),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("valid_to_unit precedes valid_from_unit", "\n".join(report["errors"]))

    def test_relation_source_names_remain_anchored(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "relations.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "REL-0001\tENT-0001\tassumed_identity\tENT-0012\tSU-000106",
                    "REL-0001\tENT-0001\tassumed_identity\tENT-0012\tSU-000001",
                    1,
                ),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("relation names", "\n".join(report["errors"]))

    def test_alias_unknown_owner_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "aliases.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "ALIAS-0001\tENT-0001\tnickname",
                    "ALIAS-0001\tENT-9999\tnickname",
                    1,
                ),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("unknown entity_id 'ENT-9999'", "\n".join(report["errors"]))

    def test_alias_reversed_validity_interval_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "aliases.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "ALIAS-0001\tENT-0001\tnickname\t铁柱\tIron Pillar\tSU-000001\t\tapproved",
                    "ALIAS-0001\tENT-0001\tnickname\t铁柱\tIron Pillar\tSU-000106\tSU-000001\tapproved",
                    1,
                ),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("valid_to_unit precedes valid_from_unit", "\n".join(report["errors"]))

    def test_alias_first_anchor_remains_a_hard_constraint(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "aliases.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("铁柱\tIron Pillar", "无锚词形\tIron Pillar", 1),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn("alias '无锚词形' does not occur", "\n".join(report["errors"]))

    def test_canonical_chinese_surface_is_a_concept_level_multimap(self) -> None:
        baseline = self.validate()
        with tempfile.TemporaryDirectory() as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "terms.tsv"
            with path.open("a", encoding="utf-8", newline="") as handle:
                handle.write(
                    "TERM-9999\t修真\txiuzhen\tcultivation-concept\t"
                    "self-cultivation\t\tprovisional\tSU-000002\t"
                    "A deliberately distinct concept sharing the same Chinese surface.\t"
                    "Concept-level homograph fixture.\tMust remain a separate owner.\n"
                )
            report = self.validate(termbase_dir)
        self.assertEqual(report["errors"], baseline["errors"])

    def test_canonical_first_anchor_uses_current_critical_text(self) -> None:
        first_unit = next(
            unit for unit in self.corpus.units if unit.source_unit_id == "SU-000001"
        )
        drifted_records = [
            replace(record, text=record.text.replace("王林", "某人"))
            if first_unit.source_line_start
            <= record.source_line
            <= first_unit.source_line_end
            else record
            for record in self.records
        ]
        report = pipeline.validate_termbase(
            self.config,
            self.corpus,
            self.diplomatic_text,
            self.lines,
            drifted_records,
            termbase_dir=pipeline.TERMBASE_DIR,
        )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("does not occur in recorded first unit SU-000001", joined)
        self.assertIn("夜无忧", joined)
        self.assertEqual(report["legacy_candidate_audit"], "retired-not-revalidated")


if __name__ == "__main__":
    unittest.main()
