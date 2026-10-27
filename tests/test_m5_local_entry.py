"""Saved-draft mechanical QA is not a local production or acceptance gate."""

from __future__ import annotations

import ast
import inspect
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts import novel_pipeline as pipeline


class SavedM5DraftValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.units = self.root / "translation" / "en" / "units"
        self.units.mkdir(parents=True)
        self.status = self.root / "status.tsv"
        self.unit = SimpleNamespace(
            source_unit_id="SU-000218", critical_sha256="A" * 64,
            title_zh="标题", volume_id="V04", declared_start=233,
            declared_end=233, declared_occurrence=1,
        )
        self.paragraphs = [
            SimpleNamespace(
                source_unit_id=self.unit.source_unit_id,
                paragraph_id=f"SU-000218-P{number:04d}", ordinal=number,
            )
            for number in (1, 2)
        ]
        self.corpus = SimpleNamespace(units=[self.unit], paragraphs=self.paragraphs)
        self.document = {
            "schema_version": 1, "source_unit_id": self.unit.source_unit_id,
            "source_critical_sha256": self.unit.critical_sha256,
            "status": "draft", "chapter_title_en": "Title", "notes": "",
            "segments": [
                {
                    "target_segment_id": f"SU-000218-T{number:04d}",
                    "source_paragraph_ids": [paragraph.paragraph_id],
                    "en": f"Saved draft sentence {number}.",
                }
                for number, paragraph in enumerate(self.paragraphs, start=1)
            ],
        }
        self.write_document()

    def write_document(self) -> None:
        self.unit_path = self.units / f"{self.unit.source_unit_id}.json"
        self.unit_path.write_text(
            json.dumps(self.document, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        header = (
            "source_unit_id", "volume_id", "declared_chapter", "translation_status",
            "source_critical_sha256", "updated_at", "notes",
        )
        row = (
            self.unit.source_unit_id, self.unit.volume_id, "233",
            self.document["status"], self.document["source_critical_sha256"], "", "",
        )
        self.status.write_text(
            "\t".join(header) + "\n" + "\t".join(row) + "\n", encoding="utf-8"
        )

    def validate(self, **kwargs: object) -> dict[str, object]:
        return pipeline.validate_translation_units(
            self.corpus, translation_dir=self.units, status_path=self.status,
            formal_entry_authorized=False, **kwargs,
        )

    def assert_validation_not_authorization(self, report: dict[str, object]) -> None:
        self.assertIs(report["validation_only"], True)
        self.assertIs(report["entry_authorized"], False)
        self.assertIs(report["production_authorized"], False)

    def test_default_still_rejects_formal_draft_without_m4(self) -> None:
        report = self.validate()
        self.assertFalse(report["valid"])
        self.assertIn("before M4 acceptance", "\n".join(report["errors"]))

    def test_explicit_saved_draft_check_does_not_reinterpret_stale_m4(self) -> None:
        before = self.unit_path.read_bytes()
        report = self.validate(validation_only=True)
        self.assertTrue(report["valid"], report["errors"])
        self.assert_validation_not_authorization(report)
        self.assertEqual(before, self.unit_path.read_bytes())
        self.assertEqual(report["status_counts"], {"draft": 1})

    def test_validation_only_does_not_create_an_absent_translation_directory(self) -> None:
        absent = self.root / "absent" / "units"
        report = pipeline.validate_translation_units(
            self.corpus, translation_dir=absent,
            status_path=self.root / "absent-status.tsv",
            formal_entry_authorized=False, validation_only=True,
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["translation_files"], 0)
        self.assert_validation_not_authorization(report)
        self.assertFalse(absent.parent.exists())

    def test_true_source_change_still_fails(self) -> None:
        self.unit.critical_sha256 = "B" * 64
        report = self.validate(validation_only=True)
        self.assertFalse(report["valid"])
        self.assertIn("stale source hash", "\n".join(report["errors"]))
        self.assert_validation_not_authorization(report)

    def test_unknown_paragraph_still_fails(self) -> None:
        self.document["segments"][0]["source_paragraph_ids"] = ["SU-000218-P9999"]
        self.write_document()
        report = self.validate(validation_only=True)
        self.assertFalse(report["valid"])
        self.assert_validation_not_authorization(report)

    def test_backward_alignment_still_fails(self) -> None:
        self.document["segments"].reverse()
        self.write_document()
        report = self.validate(validation_only=True)
        self.assertFalse(report["valid"])
        self.assertIn("moves backward", "\n".join(report["errors"]))

    def test_partial_draft_remains_partial_not_approved(self) -> None:
        self.document["segments"].pop()
        self.write_document()
        report = self.validate(validation_only=True)
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["files"][0]["complete_source_coverage"])
        self.assertIn("partial draft", "\n".join(report["warnings"]))
        self.assertEqual(report["status_counts"], {"draft": 1})
        self.assert_validation_not_authorization(report)

    def test_review_and_approved_do_not_inherit_draft_exception(self) -> None:
        for status in ("review", "approved"):
            with self.subTest(status=status):
                self.document["status"] = status
                self.write_document()
                report = self.validate(validation_only=True)
                self.assertFalse(report["valid"])
                self.assertIn("before M4 acceptance", "\n".join(report["errors"]))
                self.assert_validation_not_authorization(report)

    def test_pilot_entry_still_checked(self) -> None:
        self.document["status"] = "pilot-draft"
        self.write_document()
        report = self.validate(validation_only=True, pilot_entry_authorized=False)
        self.assertFalse(report["valid"])
        self.assertIn("before M3 acceptance", "\n".join(report["errors"]))

    def test_new_or_revised_text_cannot_gain_production_permission(self) -> None:
        # Mechanical validity is deliberately not proof of historical authority
        # or naming readiness, even when new text happens to satisfy the schema.
        self.document["segments"][0]["en"] = "Newly changed wording."
        self.document["notes"] = "Naming change not yet resolved."
        self.write_document()
        report = self.validate(validation_only=True)
        self.assertTrue(report["valid"], report["errors"])
        self.assert_validation_not_authorization(report)
        self.assertFalse(self.validate()["valid"])

    def test_saved_checks_do_not_change_pending_holds_or_global_stage(self) -> None:
        pending = {"M4": "stale", "SU-000219": "hold", "SU-000220": "hold",
                   "SU-000221": "hold", "new_production": "not-proven"}
        control = self.root / "existing-pause.json"
        control.write_text(json.dumps(pending), encoding="utf-8")
        before = control.read_bytes()
        report = self.validate(validation_only=True)
        self.assert_validation_not_authorization(report)
        self.assertEqual(before, control.read_bytes())
        self.assertEqual(json.loads(control.read_bytes()), pending)
        self.assertEqual([p.name for p in self.units.iterdir()], ["SU-000218.json"])

    def test_unknown_status_and_status_ledger_mismatch_still_fail(self) -> None:
        self.document["status"] = "ready"
        self.write_document()
        report = self.validate(validation_only=True)
        self.assertFalse(report["valid"])
        self.assertIn("invalid status", "\n".join(report["errors"]))
        self.document["status"] = "draft"
        self.write_document()
        self.status.write_text(
            self.status.read_text(encoding="utf-8").replace("\tdraft\t", "\treview\t"),
            encoding="utf-8",
        )
        report = self.validate(validation_only=True)
        self.assertFalse(report["valid"])
        self.assertIn("status disagrees", "\n".join(report["errors"]))

    def test_run_build_explicitly_selects_saved_validation_without_changing_gate(self) -> None:
        # Wiring assertion avoids rebuilding the actual novel or writing build/.
        tree = ast.parse(inspect.getsource(pipeline.run_build))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name)
                 and node.func.id == "validate_translation_units"]
        self.assertEqual(len(calls), 1)
        options = {item.arg: item.value for item in calls[0].keywords}
        self.assertIs(options["validation_only"].value, True)
        self.assertEqual(options["formal_entry_authorized"].id, "formal_entry_authorized")
        gate_assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                            and any(isinstance(target, ast.Name)
                                    and target.id == "formal_entry_authorized"
                                    for target in node.targets)]
        self.assertEqual(len(gate_assignments), 1)
        self.assertIn("pretranslation", ast.unparse(gate_assignments[0].value))
        self.assertIn("'M4'", ast.unparse(gate_assignments[0].value))
        self.assertIn("'accepted'", ast.unparse(gate_assignments[0].value))


if __name__ == "__main__":
    unittest.main()
