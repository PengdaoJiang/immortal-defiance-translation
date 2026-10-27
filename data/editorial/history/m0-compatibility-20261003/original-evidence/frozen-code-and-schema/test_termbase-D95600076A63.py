from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline_termbase_tests", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class TermbaseValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = pipeline.load_config()
        _, cls.diplomatic_text, cls.lines, _ = pipeline.read_and_validate_baseline(
            cls.config
        )
        cls.records, _ = pipeline.apply_patches(cls.lines, cls.config)
        cls.corpus = pipeline.segment_corpus(cls.records, cls.lines, cls.config)

    def validate(self, termbase_dir: Path = pipeline.TERMBASE_DIR) -> dict:
        return pipeline.validate_termbase(
            self.config,
            self.corpus,
            self.diplomatic_text,
            self.lines,
            self.records,
            termbase_dir=termbase_dir,
        )

    def test_current_termbase_is_strictly_valid(self) -> None:
        report = self.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["tables"]["candidates"]["rows"], 100)
        self.assertEqual(report["tables"]["candidate-links"]["rows"], 100)
        self.assertEqual(report["promoted_candidates"], 100)
        self.assertEqual(
            report["candidate_frequency"]["diplomatic_counts_matching"], 100
        )
        self.assertTrue(report["count_basis"]["matches_locked_baseline"])

    def test_critical_counts_are_dynamic_and_informational(self) -> None:
        report = self.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(
            report["critical_text"]["count_differences_are_informational"]
        )
        differences = {
            item["candidate_id"]: item
            for item in report["candidate_frequency"]["critical_differences"]
        }
        self.assertEqual(differences["PLACE-0006"]["zh"], "罗天星域")
        self.assertGreater(differences["PLACE-0006"]["current_critical_count"], 420)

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

    def test_diplomatic_frequency_is_a_hard_constraint(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "candidates.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("王林\tentity\tperson\t62464", "王林\tentity\tperson\t62465", 1),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        self.assertIn(
            "does not match immutable diplomatic count 62464",
            "\n".join(report["errors"]),
        )

    def test_candidate_cannot_be_both_canonical_owned_and_unpromoted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            path = termbase_dir / "candidates.tsv"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "\tWang Lin\tpromoted\t",
                    "\tWang Lin\tprovisional\t",
                    1,
                ),
                encoding="utf-8",
            )
            report = self.validate(termbase_dir)
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("unpromoted candidate has a canonical link", joined)
        self.assertIn("canonical-owned Chinese must be promoted", joined)

    def test_canonical_chinese_surface_is_a_concept_level_multimap(self) -> None:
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
        self.assertTrue(report["valid"], report["errors"])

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
        )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("does not occur in recorded first unit SU-000001", joined)
        self.assertEqual(
            report["candidate_frequency"]["diplomatic_counts_matching"], 100
        )


if __name__ == "__main__":
    unittest.main()
