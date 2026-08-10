from __future__ import annotations

import argparse
import copy
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tests.receipt_helpers import ReceiptWorkspace


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline_milestones", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class MilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = pipeline.load_config()
        _, _, lines, _ = pipeline.read_and_validate_baseline(config)
        records, _ = pipeline.apply_patches(lines, config)
        cls.corpus = pipeline.segment_corpus(records, lines, config)
        critical_text = "\r\n".join(record.text for record in records) + "\r\n"
        cls.critical_sha256 = pipeline.sha256_bytes(critical_text.encode("utf-8"))

    def test_current_states_and_gate_roundtrip_remain_fresh(self) -> None:
        pipeline.run_build(quiet=True)
        report = pipeline.load_json(ROOT / "build" / "reports" / "milestones.json")
        states = {
            row["milestone_id"]: row["state"] for row in report["milestones"]
        }
        self.assertEqual(states["M0"], "accepted")
        self.assertEqual(states["M1"], "accepted")
        self.assertEqual(states["M2"], "accepted")
        self.assertEqual(states["M3"], "not_started")
        self.assertTrue(
            all(states[key] == "blocked" for key in ("M4", "M5", "M6", "M7"))
        )
        config = pipeline.load_config()
        self.assertTrue(pipeline.build_is_fresh(config))
        with contextlib.redirect_stdout(io.StringIO()):
            exit_code = pipeline.command_gate(argparse.Namespace())
        self.assertEqual(exit_code, 1)
        self.assertTrue(pipeline.build_is_fresh(config))

    def _m0_subject_fixture(
        self, temporary: Path
    ) -> tuple[dict[str, object], dict[str, object], dict[str, Path]]:
        config = copy.deepcopy(pipeline.load_config())
        config_path = temporary / "project.json"
        use_scope_path = temporary / "data" / "editorial" / "use-scope.json"
        policy_path = temporary / "docs" / "editorial" / "source-policy.md"
        governance_path = temporary / "docs" / "editorial" / "codex-governance.md"
        schema_path = temporary / "data" / "governance" / "schema.md"
        milestones_path = temporary / "data" / "editorial" / "milestones.json"
        volume_plan_path = temporary / "data" / "translation" / "volume-plan.tsv"
        paths = {
            "config": config_path,
            "use_scope": use_scope_path,
            "policy": policy_path,
            "governance": governance_path,
            "schema": schema_path,
            "milestones": milestones_path,
            "volume_plan": volume_plan_path,
        }
        for path in paths.values():
            path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(config), encoding="utf-8")
        use_scope_path.write_text('{"scope":"private"}', encoding="utf-8")
        for label, path in paths.items():
            if label not in {"config", "use_scope"}:
                path.write_text(f"{label} contract\n", encoding="utf-8")
        volume_plan_path.write_text(
            "checkpoint_id\tvolume_id\tfirst_source_unit\tlast_source_unit\t"
            "expected_units\texpected_paragraphs\tzh_characters_reference\t"
            "delivery_order\n"
            "TR-V01\tV01\tSU-000001\tSU-000002\t2\t10\t500\t1\n"
            "TR-V02\tV02\tSU-000003\tSU-000004\t2\t10\t500\t2\n",
            encoding="utf-8",
        )
        audit: dict[str, object] = {
            "source": {
                "sha256": "A" * 64,
                "bytes": 1000,
                "physical_lines": 100,
                "crlf_count": 100,
            },
            "critical": {"sha256": "B" * 64},
            "structure": {
                "volumes": 2,
                "source_units": 4,
                "paragraphs": 20,
                "paratext_paragraphs": 1,
                "volume_unit_counts": {"V01": 2, "V02": 2},
                "range_units": [
                    {
                        "source_unit_id": "SU-000002",
                        "declared_range": [2, 3],
                        "source_line": 20,
                        "paragraphs": 5,
                        "characters": 500,
                    }
                ],
                "repeated_number_units": [
                    {
                        "source_unit_id": "SU-000004",
                        "declared_number": 4,
                        "occurrence": 2,
                        "source_line": 80,
                        "title_zh": "原题",
                    }
                ],
                "missing_title_units": [],
                "coverage": {
                    "first_declared_chapter": 1,
                    "last_declared_chapter": 4,
                    "missing_declared_numbers_after_range_expansion": [],
                    "repeated_declared_numbers_after_range_expansion": [4],
                    "out_of_range_declared_numbers": [],
                    "logical_number_slots_counting_ranges_and_repeats": 5,
                    "unique_declared_numbers": 4,
                    "structure_signature_sha256": "C" * 64,
                    "topology_signature_sha256": "D" * 64,
                    "classified_nonblank_records": 99,
                    "unassigned_nonblank_records": 0,
                },
            },
        }
        return config, audit, paths

    def _m0_subject_from_fixture(
        self,
        temporary: Path,
        audit: dict[str, object],
        paths: dict[str, Path],
    ) -> str:
        with (
            mock.patch.object(pipeline, "ROOT", temporary),
            mock.patch.object(pipeline, "CONFIG_PATH", paths["config"]),
            mock.patch.object(
                pipeline, "MILESTONE_CONTRACT_PATH", paths["milestones"]
            ),
            mock.patch.object(
                pipeline, "TRANSLATION_VOLUME_PLAN_PATH", paths["volume_plan"]
            ),
        ):
            return pipeline.m0_foundation_subject_sha256(audit)

    def test_m0_subject_ignores_m1_writing_level_changes(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary_name:
            temporary = Path(temporary_name)
            config, audit, paths = self._m0_subject_fixture(temporary)
            initial = self._m0_subject_from_fixture(temporary, audit, paths)
            changed = copy.deepcopy(audit)
            changed["critical"]["sha256"] = "D" * 64
            changed["structure"]["paragraphs"] = 22
            changed["structure"]["paratext_paragraphs"] = 2
            changed["structure"]["range_units"][0]["paragraphs"] = 7
            changed["structure"]["range_units"][0]["characters"] = 700
            changed["structure"]["repeated_number_units"][0]["title_zh"] = "修订题"
            changed["structure"]["missing_title_units"] = [
                {"source_unit_id": "SU-000001"}
            ]
            changed["structure"]["coverage"]["structure_signature_sha256"] = (
                "E" * 64
            )
            changed["structure"]["coverage"]["classified_nonblank_records"] = 101
            self.assertEqual(
                initial,
                self._m0_subject_from_fixture(temporary, changed, paths),
            )
            changed_config = copy.deepcopy(config)
            changed_config["expected_structure"]["structure_signature_sha256"] = (
                "F" * 64
            )
            paths["config"].write_text(
                json.dumps(changed_config), encoding="utf-8"
            )
            self.assertEqual(
                initial,
                self._m0_subject_from_fixture(temporary, audit, paths),
            )
            volume_plan = paths["volume_plan"].read_text(encoding="utf-8")
            paths["volume_plan"].write_text(
                volume_plan.replace("\t500\t1", "\t501\t1"),
                encoding="utf-8",
            )
            self.assertEqual(
                initial,
                self._m0_subject_from_fixture(temporary, audit, paths),
            )

    def test_m0_ordered_topology_signature_ignores_wording_only(self) -> None:
        volumes = copy.deepcopy(self.corpus.volumes[:1])
        units = copy.deepcopy(
            [unit for unit in self.corpus.units if unit.volume_id == volumes[0].volume_id]
        )
        initial = pipeline.structure_topology_signature(volumes, units)
        volumes[0].title_zh = "修订卷名"
        volumes[0].heading_critical = "修订后的卷题"
        units[0].title_zh = "修订章名"
        units[0].heading_critical = "修订后的章题"
        units[0].source_anchor_sha256 = "0" * 64
        self.assertEqual(
            initial, pipeline.structure_topology_signature(volumes, units)
        )
        units[0].source_line_start += 1
        self.assertNotEqual(
            initial, pipeline.structure_topology_signature(volumes, units)
        )

    def test_m0_subject_drifts_for_baseline_topology_and_contract_changes(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary_name:
            temporary = Path(temporary_name)
            config, audit, paths = self._m0_subject_fixture(temporary)
            initial = self._m0_subject_from_fixture(temporary, audit, paths)

            audit_changes = {
                "baseline hash": ("source", "sha256", "F" * 64),
                "baseline size": ("source", "bytes", 1001),
                "baseline lines": ("source", "physical_lines", 101),
                "actual topology": ("structure", "source_units", 5),
            }
            for label, (section, field, value) in audit_changes.items():
                changed = copy.deepcopy(audit)
                changed[section][field] = value
                with self.subTest(label=label):
                    self.assertNotEqual(
                        initial,
                        self._m0_subject_from_fixture(temporary, changed, paths),
                    )

            changed = copy.deepcopy(audit)
            changed["structure"]["coverage"]["topology_signature_sha256"] = (
                "0" * 64
            )
            self.assertNotEqual(
                initial,
                self._m0_subject_from_fixture(temporary, changed, paths),
            )

            changed_config = copy.deepcopy(config)
            changed_config["expected_structure"]["source_units"] += 1
            paths["config"].write_text(
                json.dumps(changed_config), encoding="utf-8"
            )
            self.assertNotEqual(
                initial, self._m0_subject_from_fixture(temporary, audit, paths)
            )
            paths["config"].write_text(json.dumps(config), encoding="utf-8")

            changed_config = copy.deepcopy(config)
            changed_config["expected_source"]["bytes"] += 1
            paths["config"].write_text(
                json.dumps(changed_config), encoding="utf-8"
            )
            self.assertNotEqual(
                initial, self._m0_subject_from_fixture(temporary, audit, paths)
            )
            paths["config"].write_text(json.dumps(config), encoding="utf-8")

            for label in (
                "use_scope",
                "policy",
                "governance",
                "schema",
                "milestones",
                "volume_plan",
            ):
                path = paths[label]
                original = path.read_text(encoding="utf-8")
                changed_content = (
                    '{"scope":"private","changed":true}'
                    if label == "use_scope"
                    else original + "changed\n"
                )
                path.write_text(changed_content, encoding="utf-8")
                with self.subTest(contract=label):
                    self.assertNotEqual(
                        initial,
                        self._m0_subject_from_fixture(temporary, audit, paths),
                    )
                path.write_text(original, encoding="utf-8")

    def test_contract_rejects_hand_written_milestone_state(self) -> None:
        document = pipeline.load_json(pipeline.MILESTONE_CONTRACT_PATH)
        document["milestones"][0]["state"] = "accepted"
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            path = Path(temporary) / "milestones.json"
            path.write_text(
                json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(pipeline.PipelineError, "keys mismatch"):
                pipeline.validate_milestone_contract(path)

    def test_m2_snapshot_ignores_english_only_progress_but_not_projection_drift(self) -> None:
        projection = "A" * 64
        report = {
            "chinese_research_complete": True,
            "chinese_projection_sha256": projection,
            "item_count": 1,
            "inventory_coverage": {"scope_total": 2093},
            "english_work_started": False,
            "english_naming_complete": False,
        }
        document = {
            "schema_version": 1,
            "status": "captured",
            "source_critical_sha256": self.critical_sha256,
            "chinese_projection_sha256": projection,
            "scope_count": 2093,
            "item_count": 1,
            "producer_receipt_id": None,
            "review_receipt_id": None,
            "adjudication_receipt_id": None,
            "dossier_path": None,
            "captured_at": "2026-08-08T00:00:00+08:00",
            "notes": "Chinese-only projection.",
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            receipts = ReceiptWorkspace(pipeline, temp)
            chain = receipts.add_accepted_chain(
                stage="M2",
                scope_id="PROJECT",
                subject_sha256=pipeline.governed_subject_sha256(document),
                label="m2_snapshot",
            )
            document.update(chain.artifact_fields())
            path = temp / "m2.json"
            path.write_text(
                json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(
                    pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                ),
                mock.patch.object(pipeline, "M2_NOMENCLATURE_SNAPSHOT_PATH", path),
            ):
                initial = pipeline.validate_m2_nomenclature_snapshot(
                    report, self.critical_sha256
                )
                self.assertTrue(initial["complete"], initial["errors"])
                english_progress = {
                    **report,
                    "english_work_started": True,
                    "english_naming_complete": True,
                }
                after_english = pipeline.validate_m2_nomenclature_snapshot(
                    english_progress, self.critical_sha256
                )
                self.assertTrue(after_english["complete"], after_english["errors"])
                changed_chinese = {**report, "chinese_projection_sha256": "B" * 64}
                drifted = pipeline.validate_m2_nomenclature_snapshot(
                    changed_chinese, self.critical_sha256
                )
                self.assertFalse(drifted["complete"])
                self.assertIn("projection has drifted", "\n".join(drifted["errors"]))

    def test_formal_translation_is_rejected_before_m4(self) -> None:
        unit = self.corpus.units[0]
        paragraphs = [
            paragraph
            for paragraph in self.corpus.paragraphs
            if paragraph.source_unit_id == unit.source_unit_id
        ]
        document = {
            "schema_version": 1,
            "source_unit_id": unit.source_unit_id,
            "source_critical_sha256": unit.critical_sha256,
            "status": "draft",
            "producer_receipt_id": None,
            "review_receipt_id": None,
            "adjudication_receipt_id": None,
            "dossier_path": None,
            "chapter_title_en": "Test title" if unit.title_zh else "",
            "notes": "",
            "segments": [
                {
                    "target_segment_id": f"{unit.source_unit_id}-T{index:04d}",
                    "source_paragraph_ids": [paragraph.paragraph_id],
                    "en": "Test translation.",
                }
                for index, paragraph in enumerate(paragraphs, start=1)
            ],
        }
        declared = (
            str(unit.declared_start)
            if unit.declared_start == unit.declared_end
            else f"{unit.declared_start}-{unit.declared_end}"
        )
        if unit.declared_occurrence > 1:
            declared += f"#{unit.declared_occurrence}"
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            receipts = ReceiptWorkspace(pipeline, temp)
            unit_chain = receipts.add_accepted_chain(
                stage="M5",
                scope_id=unit.source_unit_id,
                subject_sha256=pipeline.governed_subject_sha256(document),
                label="premature_unit_draft",
            )
            document.update(unit_chain.producer_fields())
            units = temp / "units"
            units.mkdir()
            (units / f"{unit.source_unit_id}.json").write_text(
                json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            status_path = temp / "status.tsv"
            status_path.write_text(
                "\t".join(
                    (
                        "source_unit_id",
                        "volume_id",
                        "declared_chapter",
                        "translation_status",
                        "source_critical_sha256",
                        "producer_receipt_id",
                        "review_receipt_id",
                        "adjudication_receipt_id",
                        "dossier_path",
                        "updated_at",
                        "notes",
                    )
                )
                + "\n"
                + "\t".join(
                    (
                        unit.source_unit_id,
                        unit.volume_id,
                        declared,
                        "draft",
                        unit.critical_sha256,
                        unit_chain.producer_receipt_id,
                        "",
                        "",
                        unit_chain.dossier_path,
                        "",
                        "",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            metadata_source = pipeline.build_metadata_source(self.corpus)
            metadata_path = temp / "metadata.json"
            metadata_document = {
                "schema_version": 1,
                "metadata_translation_id": "META-EN-0001",
                "source_metadata_sha256": metadata_source[
                    "source_metadata_sha256"
                ],
                "status": "draft",
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "segments": [
                    {
                        "target_segment_id": "META-EN-T0001",
                        "source_ids": [
                            item["source_id"]
                            for item in metadata_source["items"]
                        ],
                        "en": "Complete metadata translation.",
                    }
                ],
                "notes": "",
            }
            metadata_chain = receipts.add_accepted_chain(
                stage="M5",
                scope_id="META-EN-0001",
                subject_sha256=pipeline.governed_subject_sha256(
                    metadata_document
                ),
                label="premature_metadata_draft",
            )
            metadata_document.update(metadata_chain.producer_fields())
            metadata_path.write_text(
                json.dumps(
                    metadata_document,
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(
                    pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                ),
            ):
                report = pipeline.validate_translation_units(
                    self.corpus,
                    translation_dir=units,
                    status_path=status_path,
                    pilot_entry_authorized=True,
                    formal_entry_authorized=False,
                )
                metadata_report = pipeline.validate_metadata_translation(
                    metadata_source,
                    translation_path=metadata_path,
                    pilot_entry_authorized=True,
                    formal_entry_authorized=False,
                )
            self.assertFalse(report["valid"])
            self.assertIn(
                "formal translation is forbidden before M4 acceptance",
                "\n".join(report["errors"]),
            )
            self.assertFalse(metadata_report["valid"])
            self.assertIn(
                "formal translation is forbidden before M4 acceptance",
                "\n".join(metadata_report["errors"]),
            )

    def test_locked_pilot_snapshot_text_drift_makes_m4_stale(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            path = Path(temporary) / "pilot-snapshot.json"
            path.write_text('{"en":"First approved wording."}\n', encoding="utf-8")
            relative = path.relative_to(ROOT).as_posix()
            document = {
                "artifact_locks": {
                    "pilot_translation_approved": [
                        {
                            "path": relative,
                            "sha256": pipeline.sha256_bytes(path.read_bytes()),
                        }
                    ]
                }
            }
            decisions = {"pilot_translation_approved": True}
            first = pipeline._validate_artifact_locks(
                document,
                decisions,
                decision_names=("pilot_translation_approved",),
                required_paths={"pilot_translation_approved": {relative}},
                document_label="test-pilot.json",
            )
            definition = {
                "milestone_id": "M4",
                "title_zh": "test",
                "depends_on": [],
                "decision_names": ["pilot_translation_approved"],
                "machine_profile": "test",
            }
            accepted = pipeline._milestone_row(
                definition,
                machine_checks={"pilot_complete": True},
                progress={"current": 1, "total": 1, "unit": "sample"},
                dependency_rows={},
                decisions=decisions,
                artifact_locks=first,
                has_work=True,
            )
            self.assertEqual(accepted["state"], "accepted")
            path.write_text('{"en":"Changed after approval."}\n', encoding="utf-8")
            drift = pipeline._validate_artifact_locks(
                document,
                decisions,
                decision_names=("pilot_translation_approved",),
                required_paths={"pilot_translation_approved": {relative}},
                document_label="test-pilot.json",
            )
            stale = pipeline._milestone_row(
                definition,
                machine_checks={"pilot_complete": True},
                progress={"current": 1, "total": 1, "unit": "sample"},
                dependency_rows={},
                decisions=decisions,
                artifact_locks=drift,
                has_work=True,
            )
            self.assertEqual(stale["state"], "stale")

    def test_partial_valid_m4_acceptance_is_not_misreported_as_stale(self) -> None:
        definition = {
            "milestone_id": "M4",
            "title_zh": "test",
            "depends_on": [],
            "decision_names": [
                "pilot_translation_approved",
                "style_guide_frozen",
            ],
            "machine_profile": "test",
        }
        row = pipeline._milestone_row(
            definition,
            machine_checks={"pilot": True, "style": True},
            progress={"current": 7, "total": 7, "unit": "samples"},
            dependency_rows={},
            decisions={
                "pilot_translation_approved": True,
                "style_guide_frozen": False,
            },
            artifact_locks={
                "verified": {
                    "pilot_translation_approved": True,
                    "style_guide_frozen": True,
                },
                "states": {
                    "pilot_translation_approved": "verified",
                    "style_guide_frozen": "inactive",
                },
            },
            has_work=True,
        )
        self.assertEqual(row["state"], "awaiting_acceptance")

    def test_accepted_target_snapshot_is_historical_not_the_mutable_next_stage(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            status_path = temp / "data" / "alignment" / "status.tsv"
            issues_path = temp / "data" / "editorial" / "translation-issues.tsv"
            metadata_path = temp / "translation" / "en" / "metadata.json"
            translation_dir = temp / "translation" / "en" / "units"
            archive_path = temp / "build" / "stage-snapshots" / "M5-full-draft.zip"
            status_path.parent.mkdir(parents=True)
            issues_path.parent.mkdir(parents=True)
            translation_dir.mkdir(parents=True)
            volume = pipeline.Volume(
                volume_id="V01",
                ordinal=1,
                declared_number=1,
                title_zh="卷题",
                heading_critical="第一卷 卷题",
                heading_diplomatic="第一卷 卷题",
                source_line=1,
                record_index=0,
                unit_count=1,
            )
            unit_hash = "D" * 64
            unit = pipeline.SourceUnit(
                source_unit_id="SU-000001",
                ordinal=1,
                volume_id="V01",
                volume_number=1,
                volume_title_zh="卷题",
                declared_start=1,
                declared_end=1,
                declared_occurrence=1,
                heading_kind="chapter",
                title_zh="章题",
                heading_critical="第一章 章题",
                heading_diplomatic="第一章 章题",
                source_line_start=2,
                source_line_end=3,
                paragraph_count=1,
                character_count=2,
                source_anchor_sha256="E" * 64,
                critical_sha256=unit_hash,
                flags=[],
            )
            paragraph = pipeline.Paragraph(
                paragraph_id="SU-000001-P0001",
                source_unit_id="SU-000001",
                ordinal=1,
                source_line=3,
                zh_diplomatic="正文",
                zh_critical="正文",
                diplomatic_sha256=pipeline.sha256_text("正文"),
                critical_sha256=pipeline.sha256_text("正文"),
                patch_ids=[],
            )
            paratext = pipeline.Paragraph(
                paragraph_id="PT-000001-P0001",
                source_unit_id="PT-000001",
                ordinal=1,
                source_line=0,
                zh_diplomatic="书名",
                zh_critical="书名",
                diplomatic_sha256=pipeline.sha256_text("书名"),
                critical_sha256=pipeline.sha256_text("书名"),
                patch_ids=[],
            )
            corpus = pipeline.Corpus(
                volumes=[volume],
                units=[unit],
                paragraphs=[paragraph],
                paratext_paragraphs=[paratext],
                coverage={},
            )
            receipts = ReceiptWorkspace(pipeline, temp)
            unit_document = {
                "schema_version": 1,
                "source_unit_id": "SU-000001",
                "source_critical_sha256": unit_hash,
                "status": "draft",
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "chapter_title_en": "Chapter Title",
                "notes": "",
                "segments": [
                    {
                        "target_segment_id": "SU-000001-T0001",
                        "source_paragraph_ids": ["SU-000001-P0001"],
                        "en": "Body.",
                        "notes": "",
                    }
                ],
            }
            unit_chain = receipts.add_accepted_chain(
                stage="M5",
                scope_id="SU-000001",
                subject_sha256=pipeline.governed_subject_sha256(unit_document),
                label="historical_m5_unit",
            )
            unit_document.update(unit_chain.producer_fields())
            metadata_source = pipeline.build_metadata_source(corpus)
            metadata_document = {
                "schema_version": 1,
                "metadata_translation_id": "META-EN-0001",
                "source_metadata_sha256": metadata_source[
                    "source_metadata_sha256"
                ],
                "status": "draft",
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "segments": [
                    {
                        "target_segment_id": "META-EN-T0001",
                        "source_ids": ["PT-000001-P0001"],
                        "en": "Book Title",
                    },
                    {
                        "target_segment_id": "META-EN-T0002",
                        "source_ids": ["V01-H"],
                        "en": "Volume Title",
                    },
                ],
                "notes": "",
            }
            metadata_chain = receipts.add_accepted_chain(
                stage="M5",
                scope_id="META-EN-0001",
                subject_sha256=pipeline.governed_subject_sha256(
                    metadata_document
                ),
                label="historical_m5_metadata",
            )
            metadata_document.update(metadata_chain.producer_fields())
            status_path.write_text(
                "source_unit_id\tvolume_id\tdeclared_chapter\ttranslation_status\t"
                "source_critical_sha256\tproducer_receipt_id\treview_receipt_id\t"
                "adjudication_receipt_id\tdossier_path\tupdated_at\tnotes\n"
                f"SU-000001\tV01\t1\tdraft\t{unit_hash}\t"
                f"{unit_chain.producer_receipt_id}\t\t\t"
                f"{unit_chain.dossier_path}\t2026-08-08T00:00:00+08:00\t\n",
                encoding="utf-8",
            )
            issues_path.write_text(
                "\t".join(pipeline.TRANSLATION_ISSUE_HEADER) + "\n",
                encoding="utf-8",
            )
            unit_path = translation_dir / "SU-000001.json"
            unit_path.write_text(
                json.dumps(
                    unit_document,
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            metadata_path.write_text(
                json.dumps(
                    metadata_document,
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            snapshot_path = temp / "snapshot.json"
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(pipeline, "ALIGNMENT_STATUS_PATH", status_path),
                mock.patch.object(pipeline, "TRANSLATION_ISSUES_PATH", issues_path),
                mock.patch.object(pipeline, "METADATA_TRANSLATION_PATH", metadata_path),
                mock.patch.object(pipeline, "TRANSLATION_DIR", translation_dir),
                mock.patch.object(pipeline, "M5_TARGET_ARCHIVE_PATH", archive_path),
                mock.patch.object(
                    pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                ),
            ):
                translation_report = pipeline.validate_translation_units(
                    corpus,
                    translation_dir=translation_dir,
                    status_path=status_path,
                )
                metadata_report = pipeline.validate_metadata_translation(
                    metadata_source, translation_path=metadata_path
                )
                translation_report["metadata"] = metadata_report
                translation_report["valid"] = bool(
                    translation_report["valid"] and metadata_report["valid"]
                )
                issue_report = pipeline.validate_translation_issues(
                    corpus,
                    issues_path=issues_path,
                    translation_dir=translation_dir,
                    metadata_path=metadata_path,
                )
                facts = pipeline._stage_machine_facts(
                    quality_profile="full-draft-v1",
                    corpus=corpus,
                    translation_report=translation_report,
                    metadata_report=metadata_report,
                    translation_issues=issue_report,
                )
                self.assertTrue(all(facts.values()), facts)
                entries = pipeline._target_tree_entries(corpus)
                pipeline._write_deterministic_target_archive(archive_path, entries)
                document = {
                    "schema_version": 1,
                    "milestone_id": "M5",
                    "quality_profile": "full-draft-v1",
                    "status": "frozen",
                    "source_critical_sha256": "A" * 64,
                    "upstream_acceptance_digest": "C" * 64,
                    "translation_snapshot_sha256": pipeline._target_tree_digest(
                        entries
                    ),
                    "archive_path": archive_path.relative_to(temp).as_posix(),
                    "archive_sha256": pipeline.sha256_bytes(archive_path.read_bytes()),
                    "file_count": 4,
                    "files": entries,
                    "machine_facts": facts,
                    "captured_at": "2026-08-08T00:00:00+08:00",
                    "notes": "frozen before editing",
                }
                snapshot_path.write_text(
                    json.dumps(document, indent=2) + "\n", encoding="utf-8"
                )
                before = pipeline.validate_target_stage_snapshot(
                    snapshot_path,
                    milestone_id="M5",
                    quality_profile="full-draft-v1",
                    corpus=corpus,
                    critical_sha256="A" * 64,
                    upstream_acceptance_digest="C" * 64,
                    current_machine_facts=facts,
                    historical_acceptance=False,
                )
                self.assertTrue(before["complete"], before["errors"])
                changed = json.loads(unit_path.read_text(encoding="utf-8"))
                changed["segments"][0]["en"] = "Body edited in M6."
                unit_path.write_text(
                    json.dumps(changed, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                preaccept = pipeline.validate_target_stage_snapshot(
                    snapshot_path,
                    milestone_id="M5",
                    quality_profile="full-draft-v1",
                    corpus=corpus,
                    critical_sha256="A" * 64,
                    upstream_acceptance_digest="C" * 64,
                    current_machine_facts=facts,
                    historical_acceptance=False,
                )
                self.assertFalse(preaccept["complete"])
                historical = pipeline.validate_target_stage_snapshot(
                    snapshot_path,
                    milestone_id="M5",
                    quality_profile="full-draft-v1",
                    corpus=corpus,
                    critical_sha256="A" * 64,
                    upstream_acceptance_digest="C" * 64,
                    current_machine_facts=facts,
                    historical_acceptance=True,
                )
                self.assertTrue(historical["complete"], historical["errors"])

    def test_arbitrary_checksummed_file_cannot_satisfy_m7(self) -> None:
        source_hash = "A" * 64
        snapshot_hash = "B" * 64
        required_checks = (
            "source-critical-identity",
            "translation-snapshot-identity",
            "unit-and-metadata-coverage",
            "bilingual-approval",
            "no-high-severity-target-blockers",
            "rebuild-verification",
        )
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            receipts = ReceiptWorkspace(pipeline, temp)
            final_qa_document = {
                "schema_version": 1,
                "status": "approved",
                "source_critical_sha256": source_hash,
                "translation_snapshot_sha256": snapshot_hash,
                "checks": [
                    {
                        "check_id": check_id,
                        "passed": True,
                        "evidence": "synthetic evidence",
                    }
                    for check_id in required_checks
                ],
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "updated_at": "2026-08-08T00:00:00+08:00",
                "notes": "",
            }
            qa_chain = receipts.add_accepted_chain(
                stage="M7",
                scope_id="MASTER",
                subject_sha256=pipeline.governed_subject_sha256(
                    final_qa_document
                ),
                label="final_qa",
            )
            final_qa_document.update(qa_chain.artifact_fields())
            final_qa_path = temp / "final-qa.json"
            final_qa_path.write_text(
                json.dumps(
                    final_qa_document,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            for relative in ("fake.txt", "build/master/fake.txt"):
                with self.subTest(relative=relative):
                    root = temp / relative
                    root.parent.mkdir(parents=True, exist_ok=True)
                    root.write_text("not a book master", encoding="utf-8")
                    entry = {
                        "path": relative,
                        "sha256": pipeline.sha256_bytes(root.read_bytes()),
                    }
                    tree_hash = pipeline.sha256_text(
                        json.dumps(
                            [entry],
                            ensure_ascii=False,
                            sort_keys=True,
                            separators=(",", ":"),
                        )
                    )
                    checksum_path = temp / "checksums.json"
                    checksum_path.write_text(
                        json.dumps(
                            {
                                "schema_version": 1,
                                "status": "frozen",
                                "source_critical_sha256": source_hash,
                                "translation_snapshot_sha256": snapshot_hash,
                                "files": [entry],
                                "tree_sha256": tree_hash,
                                "generated_at": "2026-08-08T00:00:00+08:00",
                                "notes": "",
                            },
                            indent=2,
                        )
                        + "\n",
                        encoding="utf-8",
                    )
                    with (
                        mock.patch.object(pipeline, "ROOT", temp),
                        mock.patch.object(
                            pipeline, "LOCAL_MASTER_CHECKSUMS_PATH", checksum_path
                        ),
                        mock.patch.object(pipeline, "FINAL_QA_PATH", final_qa_path),
                        mock.patch.object(
                            pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                        ),
                    ):
                        report = pipeline.validate_local_master_artifacts(
                            corpus=self.corpus,
                            entry_authorized=True,
                            critical_sha256=source_hash,
                            translation_snapshot=snapshot_hash,
                            translation_issues={
                                "valid": True,
                                "unresolved_high_severity_count": 0,
                            },
                        )
                    self.assertFalse(report["complete"])
                    self.assertTrue(report["errors"])
            for relative in pipeline.LOCAL_MASTER_REQUIRED_PATHS:
                path = temp / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fabricated canonical artifact", encoding="utf-8")
            master_files = [
                {
                    "path": path.relative_to(temp).as_posix(),
                    "sha256": pipeline.sha256_bytes(path.read_bytes()),
                }
                for path in sorted((temp / "build" / "master").rglob("*"))
                if path.is_file()
            ]
            checksum_path = temp / "canonical-checksums.json"
            checksum_path.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "status": "frozen",
                        "source_critical_sha256": source_hash,
                        "translation_snapshot_sha256": snapshot_hash,
                        "files": master_files,
                        "tree_sha256": pipeline.sha256_text(
                            json.dumps(
                                master_files,
                                ensure_ascii=False,
                                sort_keys=True,
                                separators=(",", ":"),
                            )
                        ),
                        "generated_at": "2026-08-08T00:00:00+08:00",
                        "notes": "",
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(pipeline, "LOCAL_MASTER_CHECKSUMS_PATH", checksum_path),
                mock.patch.object(pipeline, "FINAL_QA_PATH", final_qa_path),
                mock.patch.object(
                    pipeline, "TASK_RECEIPTS_PATH", receipts.registry_path
                ),
            ):
                report = pipeline.validate_local_master_artifacts(
                    corpus=self.corpus,
                    entry_authorized=True,
                    critical_sha256=source_hash,
                    translation_snapshot=snapshot_hash,
                    translation_issues={
                        "valid": True,
                        "unresolved_high_severity_count": 0,
                    },
                )
            self.assertFalse(report["complete"])
            self.assertTrue(
                any("canonical local master" in error for error in report["errors"]),
                report["errors"],
            )

    def test_historical_stage_cannot_bootstrap_from_claimed_machine_facts(self) -> None:
        corpus = pipeline.Corpus(
            volumes=[], units=[], paragraphs=[], paratext_paragraphs=[], coverage={}
        )
        facts = {
            "translation_qa_valid": True,
            "translation_issue_ledger_valid": True,
            "all_source_units_have_complete_drafts": True,
            "metadata_draft_complete": True,
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            status_path = temp / "data" / "alignment" / "status.tsv"
            issues_path = temp / "data" / "editorial" / "translation-issues.tsv"
            metadata_path = temp / "translation" / "en" / "metadata.json"
            translation_dir = temp / "translation" / "en" / "units"
            archive_path = temp / "build" / "stage-snapshots" / "M5-full-draft.zip"
            for path in (status_path, issues_path, metadata_path):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fabricated", encoding="utf-8")
            translation_dir.mkdir(parents=True, exist_ok=True)
            snapshot_path = temp / "snapshot.json"
            with (
                mock.patch.object(pipeline, "ROOT", temp),
                mock.patch.object(pipeline, "ALIGNMENT_STATUS_PATH", status_path),
                mock.patch.object(pipeline, "TRANSLATION_ISSUES_PATH", issues_path),
                mock.patch.object(pipeline, "METADATA_TRANSLATION_PATH", metadata_path),
                mock.patch.object(pipeline, "TRANSLATION_DIR", translation_dir),
                mock.patch.object(pipeline, "M5_TARGET_ARCHIVE_PATH", archive_path),
            ):
                entries = pipeline._target_tree_entries(corpus)
                pipeline._write_deterministic_target_archive(archive_path, entries)
                snapshot_path.write_text(
                    json.dumps(
                        {
                            "schema_version": 1,
                            "milestone_id": "M5",
                            "quality_profile": "full-draft-v1",
                            "status": "frozen",
                            "source_critical_sha256": "A" * 64,
                            "upstream_acceptance_digest": "B" * 64,
                            "translation_snapshot_sha256": pipeline._target_tree_digest(
                                entries
                            ),
                            "archive_path": archive_path.relative_to(temp).as_posix(),
                            "archive_sha256": pipeline.sha256_bytes(
                                archive_path.read_bytes()
                            ),
                            "file_count": len(entries),
                            "files": entries,
                            "machine_facts": facts,
                            "captured_at": "2026-08-08T00:00:00+08:00",
                            "notes": "fabricated historical claim",
                        },
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
                report = pipeline.validate_target_stage_snapshot(
                    snapshot_path,
                    milestone_id="M5",
                    quality_profile="full-draft-v1",
                    corpus=corpus,
                    critical_sha256="A" * 64,
                    upstream_acceptance_digest="B" * 64,
                    current_machine_facts={key: False for key in facts},
                    historical_acceptance=True,
                )
            self.assertFalse(report["complete"])
            self.assertIn("cannot be replayed", "\n".join(report["errors"]))

    def test_open_high_severity_translation_issue_is_a_machine_blocker(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            issues_path = temp / "translation-issues.tsv"
            issues_path.write_text(
                "\t".join(pipeline.TRANSLATION_ISSUE_HEADER)
                + "\n"
                + "TGT-000001\tbook\tBOOK\thigh\tcontinuity\topen\t"
                "A recurring image is inconsistent.\t/root/test_issue_reviewer\t\t"
                "2026-08-08T00:00:00+08:00\twhole-book review\n",
                encoding="utf-8",
            )
            report = pipeline.validate_translation_issues(
                self.corpus,
                issues_path=issues_path,
                translation_dir=temp / "units",
                metadata_path=temp / "metadata.json",
            )
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["unresolved_high_severity_count"], 1)

    def test_any_extra_master_file_changes_the_input_fingerprint(self) -> None:
        config = pipeline.load_config()
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            with mock.patch.object(pipeline, "ROOT", temp):
                before = pipeline.build_input_fingerprint(config)
                extra = temp / "build" / "master" / "undeclared.txt"
                extra.parent.mkdir(parents=True)
                extra.write_text("extra", encoding="utf-8")
                after = pipeline.build_input_fingerprint(config)
        self.assertNotEqual(before, after)


if __name__ == "__main__":
    unittest.main()
