from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts import novel_pipeline as pipeline


class VolumePlanGateProjectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.relative_path = "data/editorial/translation-volume-plan.tsv"
        self.path = self.root / self.relative_path
        self.path.parent.mkdir(parents=True)
        self.row = ["TR-V01", "V01", "SU-000001", "SU-000002", "2", "4", "500", "1"]
        self.write_plan(self.row)
        for name, value in (
            ("ROOT", self.root),
            ("TRANSLATION_VOLUME_PLAN_PATH", self.path),
        ):
            patcher = mock.patch.object(pipeline, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.decision = "local_source_structure_policy_accepted"
        self.lock = {
            "path": self.relative_path,
            "sha256": pipeline.translation_volume_plan_contract_sha256(),
            "projection": pipeline.TRANSLATION_VOLUME_PLAN_CONTRACT_PROJECTION,
        }

    def write_plan(self, row: list[str]) -> None:
        self.path.write_text(
            "\t".join(pipeline.TRANSLATION_VOLUME_PLAN_HEADER)
            + "\n"
            + "\t".join(row)
            + "\n",
            encoding="utf-8",
        )

    def validate(self, lock: dict | None = None, *, decision: str | None = None) -> dict:
        decision = decision or self.decision
        return pipeline._validate_artifact_locks(
            {"artifact_locks": {decision: [lock or self.lock]}},
            {decision: True},
            decision_names=(decision,),
            required_paths={decision: {self.relative_path}},
            document_label="gate.json",
        )

    def test_statistics_refresh_preserves_contract_lock(self) -> None:
        self.assertTrue(self.validate()["verified"][self.decision])
        updated = self.row.copy()
        updated[6] = "505"
        self.write_plan(updated)
        self.assertEqual(
            self.lock["sha256"], pipeline.translation_volume_plan_contract_sha256()
        )
        result = self.validate()
        self.assertTrue(result["verified"][self.decision])
        self.assertEqual(
            result["details"][self.decision][0]["projection"], self.lock["projection"]
        )

    def test_every_stable_coverage_field_remains_locked(self) -> None:
        for index, field in enumerate(pipeline.TRANSLATION_VOLUME_PLAN_HEADER):
            if field == "zh_characters_reference":
                continue
            with self.subTest(field=field):
                updated = self.row.copy()
                updated[index] += "-changed"
                self.write_plan(updated)
                self.assertFalse(self.validate()["verified"][self.decision])
        self.write_plan(self.row)

    def test_unknown_projection_wrong_path_and_wrong_group_are_rejected(self) -> None:
        for changes, decision in (
            ({"projection": "ignore-all-changes"}, self.decision),
            ({"projection": None}, self.decision),
            ({"path": "docs/editorial/source-policy.md"}, self.decision),
            ({}, "full_text_alignment_completed"),
        ):
            with self.subTest(changes=changes, decision=decision):
                lock = {**self.lock, **changes}
                with self.assertRaisesRegex(pipeline.PipelineError, "unsupported projection"):
                    self.validate(lock, decision=decision)

    def test_ordinary_policy_files_still_use_byte_locks(self) -> None:
        policy = self.root / "docs/editorial/source-policy.md"
        policy.parent.mkdir(parents=True)
        policy.write_text("Original source policy.\n", encoding="utf-8")
        lock = {
            "path": policy.relative_to(self.root).as_posix(),
            "sha256": pipeline.sha256_bytes(policy.read_bytes()),
        }
        self.relative_path = lock["path"]
        self.assertTrue(self.validate(lock)["verified"][self.decision])
        policy.write_text("Changed source policy.\n", encoding="utf-8")
        self.assertFalse(self.validate(lock)["verified"][self.decision])

    def test_legacy_byte_lock_is_not_silently_reinterpreted(self) -> None:
        lock = {"path": self.relative_path, "sha256": pipeline.sha256_bytes(self.path.read_bytes())}
        self.assertTrue(self.validate(lock)["verified"][self.decision])
        updated = self.row.copy()
        updated[6] = "505"
        self.write_plan(updated)
        self.assertFalse(self.validate(lock)["verified"][self.decision])

    def test_projection_does_not_hide_schema_changes(self) -> None:
        self.path.write_text("wrong\theader\n", encoding="utf-8")
        with self.assertRaisesRegex(pipeline.PipelineError, "contract schema mismatch"):
            self.validate()

    def test_workload_totals_are_still_checked_against_the_corpus(self) -> None:
        corpus = SimpleNamespace(
            units=[
                SimpleNamespace(source_unit_id="SU-000001", volume_id="V01", character_count=250),
                SimpleNamespace(source_unit_id="SU-000002", volume_id="V01", character_count=255),
            ],
            paragraphs=[
                SimpleNamespace(source_unit_id=unit_id)
                for unit_id in ("SU-000001", "SU-000001", "SU-000002", "SU-000002")
            ],
        )
        report = pipeline.validate_translation_volume_plan(corpus)
        self.assertFalse(report["valid"])
        self.assertTrue(any("zh_characters_reference expected 505" in error for error in report["errors"]))


if __name__ == "__main__":
    unittest.main()
