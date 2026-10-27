from __future__ import annotations

import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from tests.receipt_helpers import ReceiptWorkspace


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline_milestones", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)

FIXTURE_PILOT_CATEGORIES = (
    "normal-narrative",
    "combat-spatial",
    "cultivation-exposition",
    "poetic-philosophical",
    "classical-ritual",
    "dialogue",
    "name-types",
)


class TargetArchiveStorageTests(unittest.TestCase):
    def test_target_archives_and_delivery_locks_use_editorial_history(self) -> None:
        stages = (
            ("M5_TARGET_ARCHIVE_PATH", "full_draft_accepted", "M5-full-draft.zip"),
            (
                "M6_TARGET_ARCHIVE_PATH",
                "bilingual_edit_approved",
                "M6-bilingual-approved.zip",
            ),
        )
        for attribute, decision, filename in stages:
            with self.subTest(stage=attribute):
                relative = getattr(pipeline, attribute).relative_to(pipeline.ROOT)
                self.assertEqual(
                    relative.as_posix(), f"data/editorial/history/{filename}"
                )
                self.assertIn(
                    relative.as_posix(), pipeline.DELIVERY_REQUIRED_LOCK_PATHS[decision]
                )
                self.assertFalse(
                    any(
                        path.startswith("build/")
                        for path in pipeline.DELIVERY_REQUIRED_LOCK_PATHS[decision]
                    )
                )
                with tempfile.TemporaryDirectory() as temporary:
                    temp = Path(temporary)
                    source = temp / "translation" / "en" / "fixture.json"
                    source.parent.mkdir(parents=True)
                    source.write_bytes(b'{"fixture": true}\n')
                    archive = temp / relative
                    with mock.patch.object(pipeline, "ROOT", temp):
                        pipeline._write_deterministic_target_archive(
                            archive,
                            [{"path": source.relative_to(temp).as_posix()}],
                        )
                    with pipeline.zipfile.ZipFile(archive, "r") as frozen:
                        self.assertEqual(
                            frozen.read("translation/en/fixture.json"),
                            source.read_bytes(),
                        )
                    self.assertFalse((temp / "build").exists())


class MilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = pipeline.load_config()
        _, _, lines, _ = pipeline.read_and_validate_baseline(config)
        records, _ = pipeline.apply_patches(lines, config)
        cls.corpus = pipeline.segment_corpus(records, lines, config)
        critical_text = "\r\n".join(record.text for record in records) + "\r\n"
        cls.critical_sha256 = pipeline.sha256_bytes(critical_text.encode("utf-8"))

    def _approved_pilot_fixture(self) -> dict[str, object]:
        paragraphs_by_unit: dict[str, list[object]] = {}
        for paragraph in self.corpus.paragraphs:
            paragraphs_by_unit.setdefault(paragraph.source_unit_id, []).append(
                paragraph
            )
        required_segment_counts = (2,) * len(FIXTURE_PILOT_CATEGORIES)
        units = []
        used_unit_ids: set[str] = set()
        for required_count in required_segment_counts:
            unit = next(
                candidate
                for candidate in self.corpus.units
                if candidate.source_unit_id not in used_unit_ids
                and len(paragraphs_by_unit.get(candidate.source_unit_id, []))
                >= required_count
            )
            units.append(unit)
            used_unit_ids.add(unit.source_unit_id)
        self.assertEqual(len(units), len(FIXTURE_PILOT_CATEGORIES))
        samples: list[dict[str, object]] = []
        for index, (category, unit, segment_count) in enumerate(
            zip(
                FIXTURE_PILOT_CATEGORIES,
                units,
                required_segment_counts,
                strict=True,
            ),
            start=1,
        ):
            paragraphs = paragraphs_by_unit[unit.source_unit_id][:segment_count]
            samples.append(
                {
                    "sample_id": f"PILOT-{index:03d}",
                    "category": category,
                    "source_unit_id": unit.source_unit_id,
                    "source_paragraph_ids": [
                        paragraph.paragraph_id for paragraph in paragraphs
                    ],
                    "source_unit_critical_sha256": unit.critical_sha256,
                    "target_segments": [
                        {
                            "target_segment_id": (
                                f"{unit.source_unit_id}-T{target_index:04d}"
                            ),
                            "source_paragraph_ids": [paragraph.paragraph_id],
                            "en": (
                                f"Approved representative snapshot {index}, "
                                f"segment {target_index}."
                            ),
                        }
                        for target_index, paragraph in enumerate(paragraphs, start=1)
                    ],
                    "status": "approved",
                    "notes": "Fixture member of the governed pilot collection.",
                }
            )
        return {
            "schema_version": 1,
            "status": "approved",
            "source_critical_sha256": self.critical_sha256,
            "nomenclature_manifest_sha256": pipeline.sha256_bytes(
                b'{"fixture":true}\n'
            ),
            "style_guide_sha256": pipeline.sha256_bytes(
                b"# Fixture translation style guide\n"
            ),
            "required_categories": list(FIXTURE_PILOT_CATEGORIES),
            "samples": samples,
            "producer_receipt_id": "RCP-20260827-8021",
            "review_receipt_id": "RCP-20260827-8022",
            "adjudication_receipt_id": "RCP-20260827-8023",
            "dossier_path": "data/editorial/pilots/PROJECT-M4-PILOT.producer.md",
            "updated_at": "2026-08-27T00:00:00Z",
            "notes": "Fixture for a control-declared representative pilot matrix.",
        }

    def _validate_pilot_fixture(
        self, document: dict[str, object]
    ) -> dict[str, object]:
        accepted_receipts = {
            "valid": True,
            "producer_receipt_present": True,
            "review_receipt_present": True,
            "adjudication_receipt_present": True,
            "receipt_chain_accepted": True,
            "errors": [],
        }
        adjudication_ids = [document["adjudication_receipt_id"]]
        receipt_registry = {
            "valid": True,
            "errors": [],
            "by_id": {
                receipt_id: {
                    "_created_at_datetime": datetime(
                        2026, 8, 27, 0, 0, tzinfo=timezone.utc
                    )
                }
                for receipt_id in adjudication_ids
            },
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            fixture_root = Path(temporary)
            path = fixture_root / "pilot-approval.json"
            manifest_path = fixture_root / "data" / "nomenclature" / "manifest.json"
            guide_path = (
                fixture_root
                / "docs"
                / "editorial"
                / "translation-style-guide.md"
            )
            manifest_path.parent.mkdir(parents=True)
            guide_path.parent.mkdir(parents=True)
            manifest_path.write_bytes(b'{"fixture":true}\n')
            guide_path.write_bytes(b"# Fixture translation style guide\n")
            path.write_text(
                json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(
                    pipeline,
                    "validate_task_receipts",
                    return_value=receipt_registry,
                ),
                mock.patch.object(
                    pipeline,
                    "validate_codex_artifact_receipts",
                    return_value=accepted_receipts,
                ),
                mock.patch.object(pipeline, "ROOT", fixture_root),
                mock.patch.object(
                    pipeline, "NOMENCLATURE_MANIFEST_PATH", manifest_path
                ),
            ):
                return pipeline.validate_pilot_approval(
                    self.corpus,
                    self.critical_sha256,
                    entry_authorized=True,
                    path=path,
                )

    def test_approved_pilot_uses_control_declared_minimum_coverage(self) -> None:
        valid_document = self._approved_pilot_fixture()
        self.assertTrue(self._validate_pilot_fixture(valid_document)["complete"])

        reordered = copy.deepcopy(valid_document)
        reordered["samples"].reverse()  # type: ignore[union-attr]
        for index, sample in enumerate(reordered["samples"], start=1):  # type: ignore[union-attr]
            sample["sample_id"] = f"PILOT-{700 + index:03d}"
        self.assertTrue(self._validate_pilot_fixture(reordered)["complete"])

        repeated_category = copy.deepcopy(valid_document)
        repeated_category["required_categories"] = list(
            FIXTURE_PILOT_CATEGORIES[:-1]
        )
        repeated_category["samples"][-1]["category"] = (  # type: ignore[index]
            FIXTURE_PILOT_CATEGORIES[0]
        )
        self.assertTrue(self._validate_pilot_fixture(repeated_category)["complete"])

        missing_category = copy.deepcopy(valid_document)
        missing_category["samples"][-1]["category"] = (  # type: ignore[index]
            FIXTURE_PILOT_CATEGORIES[0]
        )
        missing_report = self._validate_pilot_fixture(missing_category)
        self.assertFalse(missing_report["valid"])
        self.assertIn(
            "approved sample for every declared required category",
            "\n".join(missing_report["errors"]),
        )

    def test_pilot_target_source_coverage_requires_exact_equality(self) -> None:
        document = self._approved_pilot_fixture()
        sample = document["samples"][0]  # type: ignore[index]
        del sample["target_segments"][-1]  # type: ignore[index]
        report = self._validate_pilot_fixture(document)
        self.assertFalse(report["valid"])
        self.assertIn(
            "target snapshot source coverage must exactly equal the pilot source paragraph set",
            "\n".join(report["errors"]),
        )

    def test_pilot_unknown_and_cross_sample_sources_still_fail(self) -> None:
        unknown = self._approved_pilot_fixture()
        unknown_sample = unknown["samples"][0]  # type: ignore[index]
        unknown_sample["target_segments"][-1]["source_paragraph_ids"] = [  # type: ignore[index]
            "SU-999999-P0001"
        ]
        unknown_report = self._validate_pilot_fixture(unknown)
        self.assertFalse(unknown_report["valid"])
        self.assertIn("unknown source paragraphs", "\n".join(unknown_report["errors"]))

        cross_sample = self._approved_pilot_fixture()
        first_sample = cross_sample["samples"][0]  # type: ignore[index]
        second_sample = cross_sample["samples"][1]  # type: ignore[index]
        other_sample_source = second_sample["source_paragraph_ids"][0]  # type: ignore[index]
        first_sample["target_segments"][0]["source_paragraph_ids"] = [  # type: ignore[index]
            other_sample_source
        ]
        cross_sample_report = self._validate_pilot_fixture(cross_sample)
        self.assertFalse(cross_sample_report["valid"])
        self.assertIn(
            "source paragraphs belong to another pilot sample",
            "\n".join(cross_sample_report["errors"]),
        )

    def test_approved_pilot_allows_literary_segment_merging(self) -> None:
        document = self._approved_pilot_fixture()
        sample = document["samples"][0]  # type: ignore[index]
        first, second = sample["target_segments"][:2]
        first["source_paragraph_ids"].extend(second["source_paragraph_ids"])
        first["en"] = f"{first['en']} {second['en']}"
        del sample["target_segments"][1]
        report = self._validate_pilot_fixture(document)
        self.assertTrue(report["complete"])
        self.assertEqual(report["target_segment_count"], 13)

    def test_approved_pilot_allows_literary_segment_splitting(self) -> None:
        document = self._approved_pilot_fixture()
        sample = document["samples"][0]  # type: ignore[index]
        first = sample["target_segments"][0]  # type: ignore[index]
        source_unit_id = sample["source_unit_id"]  # type: ignore[index]
        sample["target_segments"].insert(  # type: ignore[union-attr]
            1,
            {
                "target_segment_id": f"{source_unit_id}-T9000",
                "source_paragraph_ids": list(first["source_paragraph_ids"]),
                "en": "A second target sentence carries the same source paragraph.",
            },
        )
        report = self._validate_pilot_fixture(document)
        self.assertTrue(report["complete"], report["errors"])
        self.assertEqual(report["target_segment_count"], 15)

    def test_pilot_source_mapping_must_remain_ordered_and_nonbacktracking(self) -> None:
        reversed_within_segment = self._approved_pilot_fixture()
        sample = reversed_within_segment["samples"][0]  # type: ignore[index]
        first, second = sample["target_segments"][:2]  # type: ignore[index]
        first["source_paragraph_ids"].extend(second["source_paragraph_ids"])
        first["source_paragraph_ids"].reverse()
        del sample["target_segments"][1]  # type: ignore[index]
        reversed_report = self._validate_pilot_fixture(reversed_within_segment)
        self.assertFalse(reversed_report["valid"])
        self.assertIn(
            "source_paragraph_ids are out of source order",
            "\n".join(reversed_report["errors"]),
        )

        backward = self._approved_pilot_fixture()
        backward_sample = backward["samples"][0]  # type: ignore[index]
        backward_sample["target_segments"].reverse()  # type: ignore[union-attr]
        backward_report = self._validate_pilot_fixture(backward)
        self.assertFalse(backward_report["valid"])
        self.assertIn(
            "source alignment moves backward across target segments",
            "\n".join(backward_report["errors"]),
        )

    def test_pilot_schema_validates_structure_without_freezing_the_matrix(self) -> None:
        schema = json.loads(
            (ROOT / "schemas" / "pilot-approval.schema.json").read_text(
                encoding="utf-8"
            )
        )
        category_declaration = schema["properties"]["required_categories"]
        self.assertEqual(category_declaration["type"], "array")
        self.assertEqual(category_declaration["minItems"], 1)
        self.assertTrue(category_declaration["uniqueItems"])
        self.assertNotIn("const", category_declaration)

        sample_category = schema["$defs"]["sample"]["properties"]["category"]
        self.assertEqual(sample_category["type"], "string")
        self.assertNotIn("enum", sample_category)
        sample_properties = schema["$defs"]["sample"]["properties"]
        for governance_field in (
            "producer_receipt_id",
            "review_receipt_id",
            "adjudication_receipt_id",
            "dossier_path",
        ):
            self.assertNotIn(governance_field, sample_properties)
        segment_source_ids = sample_properties["target_segments"]["items"][
            "properties"
        ]["source_paragraph_ids"]
        self.assertTrue(segment_source_ids["uniqueItems"])
        self.assertIn("one-to-many", segment_source_ids["description"])

        approved_samples = schema["allOf"][1]["then"]["properties"]["samples"]
        self.assertEqual(approved_samples["minItems"], 1)
        self.assertNotIn("maxItems", approved_samples)
        self.assertNotIn("prefixItems", approved_samples)

    def test_m4_control_timestamps_must_follow_adjudication(self) -> None:
        pilot = self._approved_pilot_fixture()
        pilot["updated_at"] = "2026-08-26T23:59:59Z"
        pilot_report = self._validate_pilot_fixture(pilot)
        self.assertFalse(pilot_report["valid"])
        self.assertIn(
            "predates its accepted adjudication", "\n".join(pilot_report["errors"])
        )

        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            fixture_root = Path(temporary)
            paths = {
                "pilot_approval_sha256": fixture_root / "pilot-approval.json",
                "nomenclature_manifest_sha256": fixture_root / "manifest.json",
                "termbase_manifest_sha256": fixture_root / "termbase-manifest.json",
                "style_guide_sha256": fixture_root
                / "docs"
                / "editorial"
                / "translation-style-guide.md",
                "taste_profile_sha256": fixture_root
                / "docs"
                / "editorial"
                / "taste-profile.md",
            }
            for path in paths.values():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"fixture: {path.name}\n", encoding="utf-8")
            style_path = fixture_root / "style-freeze.json"
            style = {
                "schema_version": 1,
                "status": "frozen",
                **{
                    field_name: pipeline.sha256_bytes(path.read_bytes())
                    for field_name, path in paths.items()
                },
                "producer_receipt_id": "RCP-20260827-8024",
                "review_receipt_id": "RCP-20260827-8025",
                "adjudication_receipt_id": "RCP-20260827-8026",
                "dossier_path": "data/editorial/pilots/PROJECT-M4-STYLE.producer.md",
                "updated_at": "2026-08-26T23:59:59Z",
                "notes": "Frozen fixture.",
            }
            style_path.write_text(json.dumps(style), encoding="utf-8")
            receipt_registry = {
                "valid": True,
                "errors": [],
                "by_id": {
                    "RCP-20260827-8026": {
                        "_created_at_datetime": datetime(
                            2026, 8, 27, 0, 0, tzinfo=timezone.utc
                        )
                    }
                },
            }
            accepted_receipts = {
                "producer_receipt_present": True,
                "review_receipt_present": True,
                "adjudication_receipt_present": True,
                "receipt_chain_accepted": True,
                "errors": [],
            }
            with (
                mock.patch.object(
                    pipeline, "validate_task_receipts", return_value=receipt_registry
                ),
                mock.patch.object(
                    pipeline,
                    "validate_codex_artifact_receipts",
                    return_value=accepted_receipts,
                ),
                mock.patch.object(pipeline, "PILOT_APPROVAL_PATH", paths["pilot_approval_sha256"]),
                mock.patch.object(
                    pipeline,
                    "NOMENCLATURE_MANIFEST_PATH",
                    paths["nomenclature_manifest_sha256"],
                ),
                mock.patch.object(
                    pipeline,
                    "TERMBASE_MANIFEST_PATH",
                    paths["termbase_manifest_sha256"],
                ),
                mock.patch.object(pipeline, "ROOT", fixture_root),
            ):
                style_report = pipeline.validate_style_freeze(
                    entry_authorized=True,
                    pilot_report={"complete": True},
                    path=style_path,
                )
            self.assertFalse(style_report["valid"])
            self.assertIn(
                "frozen style updated_at predates its accepted adjudication",
                "\n".join(style_report["errors"]),
            )

    def test_m4_receipt_assembler_allows_history_around_current_chains(self) -> None:
        pilot = self._approved_pilot_fixture()
        style = {
            "producer_receipt_id": "RCP-20260827-8024",
            "review_receipt_id": "RCP-20260827-8025",
            "adjudication_receipt_id": "RCP-20260827-8026",
        }
        current_ids = pipeline._m4_control_receipt_ids(pilot, style)
        self.assertEqual(len(current_ids), 6)
        historical_id = "RCP-20260827-8999"
        candidate_rows = [
            {"receipt_id": receipt_id}
            for receipt_id in [*sorted(current_ids), historical_id]
        ]
        combined_report = {
            "valid": True,
            "by_id": {
                **{receipt_id: {} for receipt_id in current_ids},
                historical_id: {
                    "stage": "M4",
                    "status": "superseded",
                },
            },
            "errors": [],
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            fixture_root = Path(temporary)
            registry_path = fixture_root / "task-receipts.tsv"
            registry_path.write_bytes(b"official registry\n")
            temporary_registry = fixture_root / "temporary-receipts.tsv"
            temporary_registry.write_text("combined registry\n", encoding="utf-8")
            with (
                mock.patch.object(
                    pipeline,
                    "_prepare_task_receipt_merge",
                    return_value=(
                        "combined registry\n",
                        candidate_rows,
                        pipeline.sha256_bytes(b"official registry\n"),
                    ),
                ),
                mock.patch.object(
                    pipeline,
                    "_temporary_receipt_registry",
                    return_value=temporary_registry,
                ),
                mock.patch.object(
                    pipeline, "_validate_document_receipts", return_value=combined_report
                ) as selected_receipts,
                mock.patch.object(
                    pipeline,
                    "load_json",
                    side_effect=lambda path: (
                        pilot if path == pipeline.PILOT_APPROVAL_PATH else style
                    ),
                ),
                mock.patch.object(
                    pipeline,
                    "_current_corpus_for_assembly",
                    return_value=(
                        None,
                        None,
                        None,
                        None,
                        self.corpus,
                        self.critical_sha256,
                    ),
                ),
                mock.patch.object(
                    pipeline, "validate_nomenclature", return_value={"valid": True}
                ),
                mock.patch.object(
                    pipeline, "_m4_entry_is_authorized", return_value=True
                ),
                mock.patch.object(
                    pipeline,
                    "validate_pilot_approval",
                    return_value={"complete": True, "errors": []},
                ),
                mock.patch.object(
                    pipeline,
                    "validate_style_freeze",
                    return_value={"complete": True, "errors": []},
                ),
                mock.patch.object(pipeline, "_install_receipt_registry", wraps=pipeline._install_receipt_registry) as registry_write,
            ):
                report = pipeline.assemble_m4_task_receipts(
                    fixture_root / "candidate.tsv", registry_path=registry_path
                )
            self.assertIs(report, combined_report)
            selected_receipts.assert_called_once_with(
                [candidate_rows, pilot, style], temporary_registry
            )
            registry_write.assert_called_once_with(registry_path, "combined registry\n", None)

    def test_m4_receipt_assembler_requires_every_current_reference(self) -> None:
        pilot = self._approved_pilot_fixture()
        style = {
            "producer_receipt_id": "RCP-20260827-8024",
            "review_receipt_id": "RCP-20260827-8025",
            "adjudication_receipt_id": "RCP-20260827-8026",
        }
        current_ids = pipeline._m4_control_receipt_ids(pilot, style)
        missing_id = sorted(current_ids)[0]
        combined_report = {
            "valid": True,
            "by_id": {
                receipt_id: {}
                for receipt_id in current_ids
                if receipt_id != missing_id
            },
            "errors": [],
        }
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", delete=False, dir=ROOT
        ) as handle:
            temporary_registry = Path(handle.name)
        try:
            with (
                mock.patch.object(
                    pipeline,
                    "_prepare_task_receipt_merge",
                    return_value=(
                        "combined registry\n",
                        [],
                        pipeline.sha256_bytes(b"official registry\n"),
                    ),
                ),
                mock.patch.object(
                    pipeline,
                    "_temporary_receipt_registry",
                    return_value=temporary_registry,
                ),
                mock.patch.object(
                    pipeline, "_validate_document_receipts", return_value=combined_report
                ) as selected_receipts,
                mock.patch.object(
                    pipeline,
                    "load_json",
                    side_effect=lambda path: (
                        pilot if path == pipeline.PILOT_APPROVAL_PATH else style
                    ),
                ),
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "missing current control references",
                ):
                    pipeline.assemble_m4_task_receipts(
                        ROOT / "unused-candidate.tsv"
                    )
                selected_receipts.assert_called_once_with(
                    [[], pilot, style], temporary_registry
                )
        finally:
            temporary_registry.unlink(missing_ok=True)

    def test_m4_receipt_assembler_aborts_if_official_registry_drifts(self) -> None:
        pilot = self._approved_pilot_fixture()
        style = {
            "producer_receipt_id": "RCP-20260827-8024",
            "review_receipt_id": "RCP-20260827-8025",
            "adjudication_receipt_id": "RCP-20260827-8026",
        }
        expected_ids = pipeline._m4_control_receipt_ids(pilot, style)
        candidate_rows = [{"receipt_id": receipt_id} for receipt_id in expected_ids]
        combined_report = {
            "valid": True,
            "by_id": {receipt_id: {} for receipt_id in expected_ids},
            "errors": [],
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            fixture_root = Path(temporary)
            registry_path = fixture_root / "task-receipts.tsv"
            registry_path.write_bytes(b"official registry\n")
            temporary_registry = fixture_root / "temporary-receipts.tsv"
            temporary_registry.write_text("combined registry\n", encoding="utf-8")

            def drift_registry(**_: object) -> dict[str, object]:
                registry_path.write_bytes(b"concurrent append\n")
                return {"complete": True, "errors": []}

            with (
                mock.patch.object(
                    pipeline,
                    "_prepare_task_receipt_merge",
                    return_value=(
                        "combined registry\n",
                        candidate_rows,
                        pipeline.sha256_bytes(b"official registry\n"),
                    ),
                ),
                mock.patch.object(
                    pipeline,
                    "_temporary_receipt_registry",
                    return_value=temporary_registry,
                ),
                mock.patch.object(
                    pipeline, "_validate_document_receipts", return_value=combined_report
                ) as selected_receipts,
                mock.patch.object(
                    pipeline,
                    "load_json",
                    side_effect=lambda path: (
                        pilot if path == pipeline.PILOT_APPROVAL_PATH else style
                    ),
                ),
                mock.patch.object(
                    pipeline,
                    "_current_corpus_for_assembly",
                    return_value=(None, None, None, None, self.corpus, self.critical_sha256),
                ),
                mock.patch.object(
                    pipeline,
                    "validate_nomenclature",
                    return_value={"valid": True},
                ),
                mock.patch.object(
                    pipeline, "_m4_entry_is_authorized", return_value=True
                ),
                mock.patch.object(
                    pipeline,
                    "validate_pilot_approval",
                    return_value={"complete": True, "errors": []},
                ),
                mock.patch.object(
                    pipeline, "validate_style_freeze", side_effect=drift_registry
                ),
                mock.patch.object(pipeline, "atomic_write_text") as atomic_write,
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "changed during M4 preflight",
                ):
                    pipeline.assemble_m4_task_receipts(
                        fixture_root / "candidate.tsv", registry_path=registry_path
                    )
            atomic_write.assert_not_called()
            selected_receipts.assert_called_once_with(
                [candidate_rows, pilot, style], temporary_registry
            )
            self.assertEqual(registry_path.read_bytes(), b"concurrent append\n")

    def test_generic_receipt_merge_is_exposed_without_a_stage_contract(self) -> None:
        args = pipeline.build_parser().parse_args(
            ["receipts-assemble", "--candidate", "history.tsv"]
        )
        self.assertIs(args.func, pipeline.command_receipts_assemble)
        self.assertEqual(args.candidate, Path("history.tsv"))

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
                    else original.replace("SU-000002", "SU-000003")
                    if label == "volume_plan"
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
            "captured_at": "2026-08-09T00:02:00Z",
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
            metadata_path.write_text(
                json.dumps(
                    metadata_document,
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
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
            work_packages_path = (
                temp / "data" / "editorial" / "translation-work-packages.json"
            )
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
            metadata_source = pipeline.build_metadata_source(corpus)
            metadata_document = {
                "schema_version": 1,
                "metadata_translation_id": "META-EN-0001",
                "source_metadata_sha256": metadata_source[
                    "source_metadata_sha256"
                ],
                "status": "draft",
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
            volume_plan = {
                "rows": [
                    {
                        "checkpoint_id": "TR-V01",
                        "volume_id": "V01",
                        "source_unit_ids": ["SU-000001"],
                    }
                ]
            }
            scopes = pipeline.translation_work_package_scopes(
                volume_plan, metadata_source
            )
            unit_producer = receipts.add_producer(
                stage="M5",
                scope_id="TR-V01",
                subject_sha256=pipeline.translation_work_package_subject_sha256(
                    milestone_id="M5", scope=scopes[0], documents=[unit_document]
                ),
                label="historical_m5_volume",
            )
            metadata_producer = receipts.add_producer(
                stage="M5",
                scope_id="TR-META",
                subject_sha256=pipeline.translation_work_package_subject_sha256(
                    milestone_id="M5",
                    scope=scopes[1],
                    documents=[metadata_document],
                ),
                label="historical_m5_metadata",
            )
            blank_m6 = {
                "status": "not-started",
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "updated_at": None,
                "notes": "",
            }
            work_packages_path.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "packages": [
                            {
                                "scope_id": "TR-V01",
                                "kind": "volume",
                                "m5": {
                                    "status": "produced",
                                    **unit_producer.artifact_fields(),
                                    "updated_at": "2026-08-08T00:00:00+08:00",
                                    "notes": "",
                                },
                                "m6": blank_m6,
                                "notes": "",
                            },
                            {
                                "scope_id": "TR-META",
                                "kind": "metadata",
                                "m5": {
                                    "status": "produced",
                                    **metadata_producer.artifact_fields(),
                                    "updated_at": "2026-08-08T00:00:00+08:00",
                                    "notes": "",
                                },
                                "m6": blank_m6,
                                "notes": "",
                            },
                        ],
                        "notes": "synthetic package control",
                    },
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            status_path.write_text(
                "source_unit_id\tvolume_id\tdeclared_chapter\ttranslation_status\t"
                "source_critical_sha256\tupdated_at\tnotes\n"
                f"SU-000001\tV01\t1\tdraft\t{unit_hash}\t"
                "2026-08-08T00:00:00+08:00\t\n",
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
                package_report = pipeline.validate_translation_work_packages(
                    corpus,
                    volume_plan,
                    metadata_source,
                    translation_report,
                    metadata_report,
                    path=work_packages_path,
                    translation_dir=translation_dir,
                    metadata_path=metadata_path,
                )
                translation_report["metadata"] = metadata_report
                translation_report["work_packages"] = package_report
                translation_report["valid"] = bool(
                    translation_report["valid"]
                    and metadata_report["valid"]
                    and package_report["valid"]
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
                    "file_count": len(entries),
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
                    volume_plan=volume_plan,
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
                    volume_plan=volume_plan,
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
                    volume_plan=volume_plan,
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
            work_packages_path = (
                temp / "data" / "editorial" / "translation-work-packages.json"
            )
            metadata_path = temp / "translation" / "en" / "metadata.json"
            translation_dir = temp / "translation" / "en" / "units"
            archive_path = temp / "build" / "stage-snapshots" / "M5-full-draft.zip"
            for path in (
                status_path,
                issues_path,
                work_packages_path,
                metadata_path,
            ):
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

    def test_translation_issue_owner_requires_canonical_codex_task_id(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            temp = Path(temporary)
            issues_path = temp / "translation-issues.tsv"
            issues_path.write_text(
                "\t".join(pipeline.TRANSLATION_ISSUE_HEADER)
                + "\n"
                + "TGT-000001\tbook\tBOOK\tmedium\tstyle\topen\t"
                "Voice drift.\tlead editor\t\t"
                "2026-08-08T00:00:00+08:00\tfixture\n",
                encoding="utf-8",
            )
            report = pipeline.validate_translation_issues(
                self.corpus,
                issues_path=issues_path,
                translation_dir=temp / "units",
                metadata_path=temp / "metadata.json",
            )
        self.assertFalse(report["valid"])
        self.assertIn(
            "owner_task_id must be a canonical Codex task path or runtime UUID",
            "\n".join(report["errors"]),
        )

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
