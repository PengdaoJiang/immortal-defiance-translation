from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.receipt_helpers import ReceiptWorkspace


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class NumeralTests(unittest.TestCase):
    def test_chinese_numerals(self) -> None:
        cases = {
            "一": 1,
            "十": 10,
            "十一": 11,
            "二十": 20,
            "一百四十一": 141,
            "二千零八十八": 2088,
            "2088": 2088,
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(pipeline.parse_numeral(source), expected)

    def test_range_heading(self) -> None:
        self.assertEqual(
            pipeline.parse_chapter_heading("第五十二章-第六十一章"),
            (52, 61, ""),
        )

    def test_normal_headings(self) -> None:
        self.assertEqual(
            pipeline.parse_chapter_heading("第1746章 三魂归位！"),
            (1746, 1746, "三魂归位！"),
        )
        self.assertEqual(
            pipeline.parse_volume_heading("第十三卷 灯火阑珊"),
            (13, "灯火阑珊"),
        )


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = pipeline.load_config()
        _, _, cls.lines, _ = pipeline.read_and_validate_baseline(cls.config)
        cls.records, cls.patch_log = pipeline.apply_patches(cls.lines, cls.config)
        cls.corpus = pipeline.segment_corpus(cls.records, cls.lines, cls.config)

    def test_locked_source_structure(self) -> None:
        self.assertEqual(len(self.corpus.volumes), 13)
        self.assertEqual(len(self.corpus.units), 2079)
        self.assertEqual(self.corpus.units[-1].declared_end, 2088)
        self.assertEqual(
            self.corpus.coverage["missing_declared_numbers_after_range_expansion"],
            [],
        )
        self.assertEqual(
            self.corpus.coverage["repeated_declared_numbers_after_range_expansion"],
            [717, 1362, 1373, 1389, 1455, 1740],
        )
        self.assertEqual(
            self.corpus.coverage["structure_signature_sha256"],
            self.config["expected_structure"]["structure_signature_sha256"],
        )

    def test_range_units_are_not_invented(self) -> None:
        ranges = [
            (unit.declared_start, unit.declared_end)
            for unit in self.corpus.units
            if unit.heading_kind == "range"
        ]
        self.assertEqual(ranges, [(52, 61), (64, 70)])

    def test_front_matter_is_explicit_and_no_nonblank_record_escapes(self) -> None:
        self.assertEqual(len(self.corpus.paratext_paragraphs), 10)
        self.assertEqual(
            [paragraph.source_line for paragraph in self.corpus.paratext_paragraphs],
            [1, 2, 5, 6, 7, 8, 9, 10, 11, 12],
        )
        self.assertEqual(self.corpus.coverage["unassigned_nonblank_records"], 0)

    def test_known_repairs(self) -> None:
        critical = "\n".join(record.text for record in self.records)
        for repaired_form in (
            "一摸一样",
            "罗云星域",
            "不醒人事",
            "如雷灌耳",
            "重伤频死",
            "不知觉得",
        ):
            with self.subTest(repaired_form=repaired_form):
                self.assertNotIn(repaired_form, critical)
        self.assertEqual(critical.count("“"), critical.count("”"))
        self.assertIn("第556章 扭转乾坤（1）", critical)
        self.assertIn("第1689章 两弓之力！！", critical)

    def test_patch_ledger_count(self) -> None:
        patch_doc = json.loads(
            (ROOT / self.config["patches_path"]).read_text(encoding="utf-8")
        )
        approved = [p for p in patch_doc["patches"] if p["status"] == "approved"]
        self.assertEqual(len(self.patch_log), len(approved))

    def test_empty_translation_workspace_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            report = pipeline.validate_translation_units(
                self.corpus, translation_dir=temp / "units", status_path=temp / "status.tsv"
            )
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["translation_files"], 0)

    def test_translation_schema_is_valid_json(self) -> None:
        schema = json.loads(
            (ROOT / "schemas" / "translation-unit.schema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        metadata_schema = json.loads(
            (ROOT / "schemas" / "metadata-translation.schema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            metadata_schema["properties"]["metadata_translation_id"]["const"],
            "META-EN-0001",
        )
        for legacy_field in (
            "producer_receipt_id",
            "review_receipt_id",
            "adjudication_receipt_id",
            "dossier_path",
        ):
            self.assertNotIn(legacy_field, schema["properties"])
            self.assertNotIn(legacy_field, metadata_schema["properties"])
        work_package_schema = json.loads(
            (ROOT / "schemas" / "translation-work-packages.schema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(work_package_schema["properties"]["schema_version"]["const"], 1)

    def test_metadata_source_covers_front_matter_and_volume_headings(self) -> None:
        source = pipeline.build_metadata_source(self.corpus)
        self.assertEqual(len(source["items"]), 23)
        self.assertEqual(source["items"][0]["source_id"], "PT-000001-P0001")
        self.assertEqual(
            sum(item["kind"] == "volume-heading" for item in source["items"]),
            13,
        )
        with tempfile.TemporaryDirectory() as temporary:
            report = pipeline.validate_metadata_translation(
                source, translation_path=Path(temporary) / "metadata.json"
            )
        self.assertTrue(report["valid"])
        self.assertFalse(report["present"])

    def test_work_package_scope_and_receipt_cap_are_derived_from_the_plan(self) -> None:
        volume_plan = pipeline.validate_translation_volume_plan(self.corpus)
        metadata_source = pipeline.build_metadata_source(self.corpus)
        scopes = pipeline.translation_work_package_scopes(volume_plan, metadata_source)
        expected_packages = len(volume_plan["rows"]) + 1
        self.assertEqual(len(scopes), expected_packages)
        self.assertEqual(scopes[-1]["scope_id"], "TR-META")
        self.assertEqual(
            pipeline.translation_receipt_upper_bound(len(scopes)),
            {
                "m5_package_producers": expected_packages,
                "m6_package_three_task_chains": expected_packages * 3,
                "m5_m6_project_acceptance_chains": 6,
                "total": expected_packages * 4 + 6,
            },
        )

    def test_metadata_validator_rejects_incomplete_approved_delivery(self) -> None:
        source = pipeline.build_metadata_source(self.corpus)
        document = {
            "schema_version": 1,
            "metadata_translation_id": "META-EN-0001",
            "source_metadata_sha256": source["source_metadata_sha256"],
            "status": "approved",
            "segments": [
                {
                    "target_segment_id": "META-EN-T0001",
                    "source_ids": [source["items"][-1]["source_id"]],
                    "en": "placeholder",
                    "notes": 7,
                }
            ],
            "notes": "",
        }
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            path = temporary_path / "metadata.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            report = pipeline.validate_metadata_translation(
                source, translation_path=path
            )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("omits", joined)
        self.assertIn("notes must be a string", joined)

    def test_translation_validator_rejects_schema_and_review_bypasses(self) -> None:
        unit = self.corpus.units[0]
        paragraph_ids = [
            paragraph.paragraph_id
            for paragraph in self.corpus.paragraphs
            if paragraph.source_unit_id == unit.source_unit_id
        ]
        segments = [
            {
                "target_segment_id": f"{unit.source_unit_id}-T{index:04d}",
                "source_paragraph_ids": [paragraph_id],
                "en": "placeholder",
            }
            for index, paragraph_id in enumerate(reversed(paragraph_ids), start=1)
        ]
        segments[0]["target_segment_id"] = "not-a-valid-id"
        segments[1].pop("en")
        segments[1]["notes"] = 7
        document = {
            "schema_version": 1,
            "source_unit_id": unit.source_unit_id,
            "source_critical_sha256": unit.critical_sha256,
            "status": "approved",
            "chapter_title_en": "Synthetic chapter title",
            "notes": "",
            "segments": segments,
            "unexpected": True,
        }
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            units_path = temporary_path / "units"
            units_path.mkdir()
            (units_path / f"{unit.source_unit_id}.json").write_text(
                json.dumps(document), encoding="utf-8"
            )
            status_path = temporary_path / "status.tsv"
            status_path.write_text(
                "source_unit_id\tvolume_id\tdeclared_chapter\ttranslation_status\t"
                "source_critical_sha256\tupdated_at\tnotes\n"
                f"{unit.source_unit_id}\t{unit.volume_id}\t{unit.declared_start}\t"
                f"approved\t{unit.critical_sha256}\t2026-08-08T00:00:00+08:00\t\n",
                encoding="utf-8",
            )
            report = pipeline.validate_translation_units(
                self.corpus,
                translation_dir=units_path,
                status_path=status_path,
            )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("additional top-level properties", joined)
        self.assertIn("target_segment_id must be", joined)
        self.assertIn("source alignment moves backward", joined)
        self.assertIn("missing required properties ['en']", joined)
        self.assertIn("notes must be a string", joined)

    def test_approved_unit_does_not_require_a_micro_receipt_chain(self) -> None:
        unit = self.corpus.units[0]
        paragraph_ids = [
            paragraph.paragraph_id
            for paragraph in self.corpus.paragraphs
            if paragraph.source_unit_id == unit.source_unit_id
        ]
        document = {
            "schema_version": 1,
            "source_unit_id": unit.source_unit_id,
            "source_critical_sha256": unit.critical_sha256,
            "status": "approved",
            "chapter_title_en": "Synthetic chapter title",
            "notes": "",
            "segments": [
                {
                    "target_segment_id": f"{unit.source_unit_id}-T0001",
                    "source_paragraph_ids": paragraph_ids,
                    "en": "A complete but unreviewed synthetic translation.",
                    "notes": "",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            units_path = temporary_path / "units"
            units_path.mkdir()
            (units_path / f"{unit.source_unit_id}.json").write_text(
                json.dumps(document), encoding="utf-8"
            )
            status_path = temporary_path / "status.tsv"
            status_path.write_text(
                "\t".join(
                    (
                        "source_unit_id",
                        "volume_id",
                        "declared_chapter",
                        "translation_status",
                        "source_critical_sha256",
                        "updated_at",
                        "notes",
                    )
                )
                + "\n"
                + "\t".join(
                    (
                        unit.source_unit_id,
                        unit.volume_id,
                        str(unit.declared_start),
                        "approved",
                        unit.critical_sha256,
                        "2026-08-09T00:00:00Z",
                        "",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            report = pipeline.validate_translation_units(
                self.corpus,
                translation_dir=units_path,
                status_path=status_path,
            )
        self.assertTrue(report["valid"], report["errors"])
        self.assertNotIn("receipt_chain_accepted", report["files"][0])

    def test_translation_validator_rejects_legacy_micro_receipt_fields(self) -> None:
        unit = self.corpus.units[0]
        paragraph_ids = [
            paragraph.paragraph_id
            for paragraph in self.corpus.paragraphs
            if paragraph.source_unit_id == unit.source_unit_id
        ]
        document = {
            "schema_version": 1,
            "source_unit_id": unit.source_unit_id,
            "source_critical_sha256": unit.critical_sha256,
            "status": "approved",
            "producer_receipt_id": "RCP-20260827-9001",
            "review_receipt_id": "RCP-20260827-9002",
            "adjudication_receipt_id": "RCP-20260827-9003",
            "dossier_path": "data/editorial/legacy-unit.producer.md",
            "chapter_title_en": "Synthetic chapter title",
            "notes": "",
            "segments": [
                {
                    "target_segment_id": f"{unit.source_unit_id}-T0001",
                    "source_paragraph_ids": paragraph_ids,
                    "en": "A complete synthetic translation.",
                    "notes": "",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            units_path = temporary_path / "units"
            units_path.mkdir()
            unit_path = units_path / f"{unit.source_unit_id}.json"
            unit_path.write_text(json.dumps(document), encoding="utf-8")
            status_path = temporary_path / "status.tsv"
            status_path.write_text(
                "\t".join(
                    (
                        "source_unit_id",
                        "volume_id",
                        "declared_chapter",
                        "translation_status",
                        "source_critical_sha256",
                        "updated_at",
                        "notes",
                    )
                )
                + "\n"
                + "\t".join(
                    (
                        unit.source_unit_id,
                        unit.volume_id,
                        str(unit.declared_start),
                        "approved",
                        unit.critical_sha256,
                        "2026-08-09T00:00:00Z",
                        "",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            report = pipeline.validate_translation_units(
                self.corpus,
                translation_dir=units_path,
                status_path=status_path,
            )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("additional top-level properties", joined)
        self.assertIn("producer_receipt_id", joined)
        self.assertIn("dossier_path", joined)

    def test_m6_chain_governs_a_continuous_package_not_each_unit(self) -> None:
        corpus = pipeline.Corpus(
            volumes=[], units=[], paragraphs=[], paratext_paragraphs=[], coverage={}
        )
        volume_plan = {
            "rows": [
                {
                    "checkpoint_id": "TR-V01",
                    "volume_id": "V01",
                    "source_unit_ids": ["SU-000001"],
                }
            ]
        }
        metadata_source = {"items": [{"source_id": "META-SOURCE-1"}]}
        translation_report = {
            "files": [
                {
                    "source_unit_id": "SU-000001",
                    "status": "approved",
                    "complete_source_coverage": True,
                    "empty_english_segments": 0,
                    "title_translated": True,
                }
            ]
        }
        metadata_report = {
            "present": True,
            "status": "approved",
            "complete_source_coverage": True,
            "empty_english_segments": 0,
        }
        unit_document = {
            "schema_version": 1,
            "source_unit_id": "SU-000001",
            "source_critical_sha256": "A" * 64,
            "status": "approved",
            "segments": [
                {
                    "target_segment_id": "SU-000001-T0001",
                    "source_paragraph_ids": ["SU-000001-P0001"],
                    "en": "A package-governed line.",
                }
            ],
        }
        metadata_document = {
            "schema_version": 1,
            "metadata_translation_id": "META-EN-0001",
            "source_metadata_sha256": "B" * 64,
            "status": "approved",
            "segments": [
                {
                    "target_segment_id": "META-EN-T0001",
                    "source_ids": ["META-SOURCE-1"],
                    "en": "Metadata.",
                }
            ],
        }
        scopes = pipeline.translation_work_package_scopes(
            volume_plan, metadata_source
        )
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            units_path = temp / "translation" / "en" / "units"
            metadata_path = temp / "translation" / "en" / "metadata.json"
            package_path = temp / "data" / "editorial" / "translation-work-packages.json"
            units_path.mkdir(parents=True)
            metadata_path.parent.mkdir(parents=True, exist_ok=True)
            package_path.parent.mkdir(parents=True, exist_ok=True)
            unit_path = units_path / "SU-000001.json"
            unit_path.write_text(json.dumps(unit_document), encoding="utf-8")
            metadata_path.write_text(json.dumps(metadata_document), encoding="utf-8")
            receipts = ReceiptWorkspace(pipeline, temp)

            def stage_records(
                scope: dict[str, object], target: dict[str, object], label: str
            ) -> tuple[dict[str, object], dict[str, object]]:
                m5_receipt = receipts.add_producer(
                    stage="M5",
                    scope_id=str(scope["scope_id"]),
                    subject_sha256=pipeline.translation_work_package_subject_sha256(
                        milestone_id="M5", scope=scope, documents=[target]
                    ),
                    label=f"{label}_m5",
                )
                m6_chain = receipts.add_accepted_chain(
                    stage="M6",
                    scope_id=str(scope["scope_id"]),
                    subject_sha256=pipeline.translation_work_package_subject_sha256(
                        milestone_id="M6", scope=scope, documents=[target]
                    ),
                    label=f"{label}_m6",
                )
                return (
                    {
                        "status": "produced",
                        **m5_receipt.artifact_fields(),
                        "updated_at": "2026-08-09T00:00:00Z",
                        "notes": "",
                    },
                    {
                        "status": "approved",
                        **m6_chain.artifact_fields(),
                        "updated_at": "2026-08-09T00:02:00Z",
                        "notes": "",
                    },
                )

            unit_m5, unit_m6 = stage_records(scopes[0], unit_document, "volume")
            meta_m5, meta_m6 = stage_records(
                scopes[1], metadata_document, "metadata"
            )
            package_path.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "packages": [
                            {
                                "scope_id": "TR-V01",
                                "kind": "volume",
                                "m5": unit_m5,
                                "m6": unit_m6,
                                "notes": "",
                            },
                            {
                                "scope_id": "TR-META",
                                "kind": "metadata",
                                "m5": meta_m5,
                                "m6": meta_m6,
                                "notes": "",
                            },
                        ],
                        "notes": "synthetic package acceptance",
                    }
                ),
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(
                    pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                ),
            ):
                accepted = pipeline.validate_translation_work_packages(
                    corpus,
                    volume_plan,
                    metadata_source,
                    translation_report,
                    metadata_report,
                    path=package_path,
                    translation_dir=units_path,
                    metadata_path=metadata_path,
                    m5_historical=True,
                )
                changed = json.loads(unit_path.read_text(encoding="utf-8"))
                changed["segments"][0]["en"] = "Changed after package acceptance."
                unit_path.write_text(json.dumps(changed), encoding="utf-8")
                drifted = pipeline.validate_translation_work_packages(
                    corpus,
                    volume_plan,
                    metadata_source,
                    translation_report,
                    metadata_report,
                    path=package_path,
                    translation_dir=units_path,
                    metadata_path=metadata_path,
                    m5_historical=True,
                )
        self.assertTrue(accepted["valid"], accepted["errors"])
        self.assertTrue(accepted["m5_complete"])
        self.assertTrue(accepted["m6_complete"])
        self.assertFalse(drifted["valid"])
        self.assertIn(
            "subject_sha256 does not match the governed payload",
            "\n".join(drifted["errors"]),
        )

    def test_gate_decisions_cannot_be_deleted_or_stringified(self) -> None:
        with self.assertRaises(pipeline.PipelineError):
            pipeline.validate_editorial_decisions({"editorial_decisions": {}})
        invalid = {
            name: False for name in pipeline.REQUIRED_EDITORIAL_DECISIONS
        }
        invalid["intended_use_confirmed"] = "false"
        with self.assertRaises(pipeline.PipelineError):
            pipeline.validate_editorial_decisions(
                {"editorial_decisions": invalid}
            )

    def test_historical_gate_decision_is_bound_to_its_own_artifact(self) -> None:
        decision = "intended_use_confirmed"
        decisions = {name: name == decision for name in pipeline.REQUIRED_EDITORIAL_DECISIONS}
        locks = {name: [] for name in decisions}
        name = "data/editorial/use-scope.json"
        original = b'{"scope":"fixture"}'
        locks[decision] = [{"path": name, "sha256": pipeline.sha256_bytes(original)}]
        gate = {"editorial_decisions": decisions, "artifact_locks": locks}
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(pipeline, "ROOT", Path(temporary)):
            artifact = pipeline.ROOT / name
            artifact.parent.mkdir(parents=True)
            artifact.write_bytes(original)
            self.assertTrue(pipeline.validate_gate_artifact_locks(gate, decisions)["verified"][decision])
            artifact.write_bytes(b'{}')
            self.assertFalse(pipeline.validate_gate_artifact_locks(gate, decisions)["verified"][decision])

    def test_gate_decisions_require_semantically_relevant_artifact_locks(self) -> None:
        gate = pipeline.load_json(pipeline.GATE_PATH)
        gate["editorial_decisions"]["full_text_alignment_completed"] = True
        project_hash = pipeline.sha256_bytes(pipeline.CONFIG_PATH.read_bytes())
        gate["artifact_locks"]["full_text_alignment_completed"] = [
            {"path": "project.json", "sha256": project_hash}
        ]
        decisions = pipeline.validate_editorial_decisions(gate)
        locks = pipeline.validate_gate_artifact_locks(gate, decisions)
        self.assertFalse(locks["verified"]["full_text_alignment_completed"])
        self.assertIn(
            "required semantic artifact is not locked",
            str(locks["details"]["full_text_alignment_completed"]),
        )


if __name__ == "__main__":
    unittest.main()
