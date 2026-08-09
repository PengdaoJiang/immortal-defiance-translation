from __future__ import annotations

import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class NomenclatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = pipeline.load_config()
        _, _, lines, _ = pipeline.read_and_validate_baseline(config)
        records, _ = pipeline.apply_patches(lines, config)
        cls.corpus = pipeline.segment_corpus(records, lines, config)
        critical_text = "\r\n".join(record.text for record in records) + "\r\n"
        cls.critical_sha256 = pipeline.sha256_bytes(critical_text.encode("utf-8"))
        first_attestation = next(
            paragraph
            for paragraph in cls.corpus.paragraphs
            if "修真" in paragraph.zh_critical
        )
        cls.first_source_unit = first_attestation.source_unit_id
        cls.context_anchor = first_attestation.paragraph_id

    def _manifest(self, **updates: object) -> dict[str, object]:
        manifest: dict[str, object] = {
            "schema_version": 1,
            "source_layer": "zh-critical",
            "source_critical_sha256": None,
            "inventory_frozen": False,
            "chinese_research_complete": False,
            "english_naming_complete": False,
            "external_novel_translations": "excluded",
            "notes": "Isolated validator fixture.",
        }
        manifest.update(updates)
        return manifest

    def _item(self, **updates: str) -> dict[str, str]:
        row = {
            "item_id": "NOM-000001",
            "zh_form": "修真",
            "kind": "realm",
            "first_source_unit": self.first_source_unit,
            "context_anchor": self.context_anchor,
            "depth": "A",
            "cultural_density": "high",
            "recurrence_scope": "whole-book",
            "mistranslation_risk": "high",
            "source_status": "clean",
            "research_status": "inventoried",
            "canonical_owner_id": "",
            "notes": "test fixture",
        }
        row.update(updates)
        return row

    def _origin(self, **updates: str) -> dict[str, str]:
        row = {
            "claim_id": "ZHOR-000001",
            "item_id": "NOM-000001",
            "claim_type": "established-sense",
            "lineage": "daoist-philosophical",
            "claim_text": "Chinese-internal cultivation sense.",
            "source_id": "SRC-LOCAL-CLEAN",
            "locator": "仙逆.txt",
            "evidence_excerpt_or_fact": "Attested in the locked Chinese source.",
            "accessed_at": "2026-08-08",
            "evidence_receipt_id": "",
            "status": "supported",
            "notes": "",
        }
        row.update(updates)
        return row

    def _form(self, **updates: str) -> dict[str, str]:
        row = {
            "form_id": "FORM-000001",
            "item_id": "NOM-000001",
            "zh_form": "修真",
            "relation_type": "orthographic-variant",
            "first_source_unit": self.first_source_unit,
            "context_anchor": self.context_anchor,
            "source_status": "clean",
            "notes": "test fixture",
        }
        row.update(updates)
        return row

    def _precedent(self, **updates: str) -> dict[str, str]:
        row = {
            "precedent_id": "ENPR-000001",
            "item_id": "NOM-000001",
            "domain": "sinology",
            "english_form": "cultivation",
            "sense_scope": "generic test sense",
            "source_id": "SRC-LOCAL-CLEAN",
            "locator": "仙逆.txt",
            "evidence_type": "analytical-equivalent",
            "cultural_assumptions": "none",
            "strengths": "clear",
            "risks": "broad",
            "status": "proposed",
            "notes": "",
        }
        row.update(updates)
        return row

    def _rendering(self, **updates: str) -> dict[str, str]:
        row = {
            "rendering_id": "REND-000001",
            "item_id": "NOM-000001",
            "english_form": "Cultivation",
            "strategy": "semantic-calque",
            "register": "literary",
            "semantic_review": "complete",
            "ecological_review": "complete",
            "phonology_review": "complete",
            "morphology_review": "complete",
            "false_association_review": "complete",
            "derivatives": "",
            "status": "proposed",
            "review_receipt_id": "",
            "notes": "",
        }
        row.update(updates)
        return row

    def _name_analysis(self, **updates: str) -> dict[str, str]:
        row = {
            "name_analysis_id": "NAME-000001",
            "item_id": "NOM-000001",
            "structure_type": "han-surname-given",
            "surname_zh": "王",
            "given_name_zh": "林",
            "pinyin_form": "Wang Lin",
            "literal_elements": "forest",
            "allusion_or_resonance": "none established",
            "relationship_scope": "whole book",
            "disclosure_constraint": "none",
            "recommended_strategy": "pinyin",
            "status": "proposed",
            "review_receipt_id": "",
            "notes": "",
        }
        row.update(updates)
        return row

    def _receipt_chain(
        self,
        directory: Path,
        *,
        serial: int,
        stage: str,
        scope_id: str,
        subject_sha256: str,
    ) -> tuple[dict[str, str], list[dict[str, str]]]:
        producer_id = f"RCP-20260809-{serial * 3 - 2:04d}"
        reviewer_id = f"RCP-20260809-{serial * 3 - 1:04d}"
        adjudicator_id = f"RCP-20260809-{serial * 3:04d}"
        stem = f"governance-{serial:04d}-{stage.lower()}"
        producer_path = directory / f"{stem}-producer.md"
        reviewer_path = directory / f"{stem}-counter-review.md"
        adjudicator_path = directory / f"{stem}-adjudication.md"
        producer_path.write_text(
            "\n".join(
                (
                    "# Nomenclature production dossier",
                    f"subject_sha256: `{subject_sha256}`",
                    f"Governed stage and scope: {stage} / {scope_id}",
                    "The producer records the evidence, provenance search, literary "
                    "analysis, and explicit disposition in this locked artifact.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        reviewer_path.write_text(
            "\n".join(
                (
                    "# Isolated nomenclature counter-review",
                    f"Upstream producer receipt: {producer_id}",
                    "The counter-review independently challenges the locked dossier's "
                    "sources, semantic distinctions, and literary reasoning.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        adjudicator_path.write_text(
            "\n".join(
                (
                    "# Nomenclature adjudication",
                    f"Producer receipt: {producer_id}",
                    f"Counter-review receipt: {reviewer_id}",
                    "Disposition: accepted. The adjudicator reconciles both locked "
                    "artifacts and records why the evidence is sufficient.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        output_paths = (
            producer_path.relative_to(ROOT).as_posix(),
            reviewer_path.relative_to(ROOT).as_posix(),
            adjudicator_path.relative_to(ROOT).as_posix(),
        )
        output_hashes = (
            pipeline.sha256_bytes(producer_path.read_bytes()),
            pipeline.sha256_bytes(reviewer_path.read_bytes()),
            pipeline.sha256_bytes(adjudicator_path.read_bytes()),
        )
        receipts = [
            {
                "receipt_id": producer_id,
                "task_id": f"/root/nomenclature_{serial:04d}_producer",
                "role": "producer",
                "stage": stage,
                "scope_id": scope_id,
                "input_sha256": "A" * 64,
                "output_path": output_paths[0],
                "output_sha256": output_hashes[0],
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": "2026-08-09T00:00:00Z",
                "notes": "fixture producer",
            },
            {
                "receipt_id": reviewer_id,
                "task_id": f"/root/nomenclature_{serial:04d}_counter_review",
                "role": "counter-reviewer",
                "stage": stage,
                "scope_id": scope_id,
                "input_sha256": output_hashes[0],
                "output_path": output_paths[1],
                "output_sha256": output_hashes[1],
                "review_of_receipt_id": producer_id,
                "context_policy": "isolated-context",
                "status": "completed",
                "created_at": "2026-08-09T00:01:00Z",
                "notes": "fixture counter-review",
            },
            {
                "receipt_id": adjudicator_id,
                "task_id": f"/root/nomenclature_{serial:04d}_adjudicator",
                "role": "adjudicator",
                "stage": stage,
                "scope_id": scope_id,
                "input_sha256": output_hashes[1],
                "output_path": output_paths[2],
                "output_sha256": output_hashes[2],
                "review_of_receipt_id": reviewer_id,
                "context_policy": "full-context",
                "status": "accepted",
                "created_at": "2026-08-09T00:02:00Z",
                "notes": "fixture adjudication",
            },
        ]
        return (
            {
                "producer_receipt_id": producer_id,
                "review_receipt_id": reviewer_id,
                "adjudication_receipt_id": adjudicator_id,
                "dossier_path": output_paths[0],
            },
            receipts,
        )

    def _item_subject_sha256(
        self,
        table_rows: dict[str, list[dict[str, str]]],
        item_id: str,
        stage: str,
    ) -> str:
        item = next(
            (row for row in table_rows["items"] if row["item_id"] == item_id),
            {},
        )
        common_item_fields = (
            "item_id",
            "zh_form",
            "kind",
            "first_source_unit",
            "context_anchor",
            "depth",
            "cultural_density",
            "recurrence_scope",
            "mistranslation_risk",
            "source_status",
            "canonical_owner_id",
            "notes",
        )
        payload: dict[str, object] = {
            "item": {field: item.get(field, "") for field in common_item_fields}
        }
        if stage == "M2":
            payload["forms"] = sorted(
                (
                    pipeline.governed_subject_payload(row, exclude_status=True)
                    for row in table_rows["forms"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["form_id"],
            )
            payload["chinese_origins"] = sorted(
                (
                    pipeline.governed_subject_payload(row, exclude_status=True)
                    for row in table_rows["chinese-origins"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["claim_id"],
            )
            fields = (
                "name_analysis_id",
                "item_id",
                "structure_type",
                "surname_zh",
                "given_name_zh",
                "literal_elements",
                "allusion_or_resonance",
                "relationship_scope",
                "disclosure_constraint",
                "notes",
            )
            payload["name_analysis"] = sorted(
                (
                    {field: row[field] for field in fields}
                    for row in table_rows["name-analysis"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["name_analysis_id"],
            )
        else:
            payload["english_precedents"] = sorted(
                (
                    pipeline.governed_subject_payload(row)
                    for row in table_rows["english-precedents"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["precedent_id"],
            )
            payload["rendering_candidates"] = sorted(
                (
                    pipeline.governed_subject_payload(row)
                    for row in table_rows["rendering-candidates"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["rendering_id"],
            )
            fields = (
                "name_analysis_id",
                "item_id",
                "pinyin_form",
                "recommended_strategy",
                "notes",
            )
            payload["name_analysis"] = sorted(
                (
                    {field: row[field] for field in fields}
                    for row in table_rows["name-analysis"]
                    if row["item_id"] == item_id
                ),
                key=lambda row: row["name_analysis_id"],
            )
        return pipeline.canonical_payload_sha256(payload)

    def _validate(
        self,
        *,
        manifest: dict[str, object] | None = None,
        tables: dict[str, list[dict[str, str]]] | None = None,
        use_production_seeds: bool = False,
        research_sources_text: str | None = None,
        complete_inventory_coverage: bool = False,
        accepted_dossier_stages: tuple[str, ...] = (),
    ) -> dict[str, object]:
        supplied_rows = copy.deepcopy(tables or {})
        table_rows = {
            table_name: [
                {field: row.get(field, "") for field in header}
                for row in supplied_rows.get(table_name, [])
            ]
            for table_name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items()
        }
        with tempfile.TemporaryDirectory(
            prefix=".test-nomenclature-",
            dir=ROOT / "data",
        ) as temporary:
            nomenclature_dir = Path(temporary)
            all_scopes = pipeline.chinese_alignment_scopes(self.corpus)
            scopes_by_id = {scope["scope_id"]: scope for scope in all_scopes}
            active_first_units = sorted(
                {
                    row["first_source_unit"]
                    for row in table_rows["items"]
                    if row["research_status"] != "deprecated"
                    and row["first_source_unit"] in scopes_by_id
                }
            )
            fixture_scopes = (
                [scopes_by_id[scope_id] for scope_id in active_first_units]
                if active_first_units
                else [all_scopes[0]]
            )
            receipt_rows: list[dict[str, str]] = []
            chain_serial = 0
            dossier_serial = len(table_rows["dossiers"])
            for stage in accepted_dossier_stages:
                for item in table_rows["items"]:
                    if item["research_status"] == "deprecated":
                        continue
                    chain_serial += 1
                    dossier_serial += 1
                    chain, new_receipts = self._receipt_chain(
                        nomenclature_dir,
                        serial=chain_serial,
                        stage=stage,
                        scope_id=item["item_id"],
                        subject_sha256=self._item_subject_sha256(
                            table_rows,
                            item["item_id"],
                            stage,
                        ),
                    )
                    receipt_rows.extend(new_receipts)
                    table_rows["dossiers"].append(
                        {
                            "dossier_id": f"DOS-{dossier_serial:06d}",
                            "item_id": item["item_id"],
                            "stage": stage,
                            "dossier_path": chain["dossier_path"],
                            "producer_receipt_id": chain["producer_receipt_id"],
                            "review_receipt_id": chain["review_receipt_id"],
                            "adjudication_receipt_id": chain[
                                "adjudication_receipt_id"
                            ],
                            "status": "accepted",
                            "notes": "accepted fixture dossier",
                        }
                    )
                    if stage == "M2":
                        for origin in table_rows["chinese-origins"]:
                            if (
                                origin["item_id"] == item["item_id"]
                                and origin["status"] == "supported"
                            ):
                                origin["evidence_receipt_id"] = chain[
                                    "producer_receipt_id"
                                ]
                        for analysis in table_rows["name-analysis"]:
                            if (
                                analysis["item_id"] == item["item_id"]
                                and analysis["status"] == "reviewed"
                            ):
                                analysis["review_receipt_id"] = chain[
                                    "review_receipt_id"
                                ]
                    if stage == "M3":
                        for analysis in table_rows["name-analysis"]:
                            if (
                                analysis["item_id"] == item["item_id"]
                                and analysis["status"] == "approved"
                            ):
                                analysis["review_receipt_id"] = chain[
                                    "review_receipt_id"
                                ]
                        for rendering in table_rows["rendering-candidates"]:
                            if (
                                rendering["item_id"] == item["item_id"]
                                and rendering["status"] == "approved"
                            ):
                                rendering["review_receipt_id"] = chain[
                                    "review_receipt_id"
                                ]
            manifest_path = nomenclature_dir / "manifest.json"
            manifest_path.write_text(
                json.dumps(manifest or self._manifest(), ensure_ascii=False, indent=2)
                + "\n",
                encoding="utf-8",
            )
            for table_name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items():
                lines = ["\t".join(header)]
                lines.extend(
                    "\t".join(row.get(field, "") for field in header)
                    for row in table_rows.get(table_name, [])
                )
                (nomenclature_dir / f"{table_name}.tsv").write_text(
                    "\n".join(lines) + "\n",
                    encoding="utf-8",
                )
            coverage_lines = ["\t".join(pipeline.N0_INVENTORY_HEADER)]
            if complete_inventory_coverage:
                items_by_scope: dict[str, list[str]] = {}
                for item in table_rows["items"]:
                    if item.get("research_status") != "deprecated":
                        items_by_scope.setdefault(item["first_source_unit"], []).append(
                            item["item_id"]
                        )
                for scope in fixture_scopes:
                    item_ids = sorted(items_by_scope.get(scope["scope_id"], []))
                    row = {
                        "scope_id": scope["scope_id"],
                        "kind": scope["kind"],
                        "volume_id": scope["volume_id"],
                        "inventory_status": (
                            "inventoried" if item_ids else "no-new-items"
                        ),
                        "source_critical_sha256": scope["source_critical_sha256"],
                        "producer_receipt_id": "",
                        "review_receipt_id": "",
                        "adjudication_receipt_id": "",
                        "dossier_path": "",
                        "updated_at": "2026-08-08T00:00:00+08:00",
                        "item_ids": ";".join(item_ids),
                        "notes": "complete synthetic census",
                    }
                    chain_serial += 1
                    chain, new_receipts = self._receipt_chain(
                        nomenclature_dir,
                        serial=chain_serial,
                        stage="M2",
                        scope_id=scope["scope_id"],
                        subject_sha256=pipeline.governed_subject_sha256(
                            row,
                            exclude_status=False,
                        ),
                    )
                    receipt_rows.extend(new_receipts)
                    row.update(chain)
                    coverage_lines.append(
                        "\t".join(row[field] for field in pipeline.N0_INVENTORY_HEADER)
                    )
            (nomenclature_dir / "n0-inventory-coverage.tsv").write_text(
                "\n".join(coverage_lines) + "\n",
                encoding="utf-8",
            )
            receipt_path = nomenclature_dir / "task-receipts.tsv"
            receipt_lines = ["\t".join(pipeline.TASK_RECEIPT_HEADER)]
            receipt_lines.extend(
                "\t".join(row[field] for field in pipeline.TASK_RECEIPT_HEADER)
                for row in receipt_rows
            )
            receipt_path.write_text(
                "\n".join(receipt_lines) + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "NOMENCLATURE_DIR", nomenclature_dir),
                mock.patch.object(
                    pipeline,
                    "NOMENCLATURE_MANIFEST_PATH",
                    manifest_path,
                ),
                mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path),
                mock.patch.object(
                    pipeline,
                    "chinese_alignment_scopes",
                    return_value=copy.deepcopy(fixture_scopes),
                ),
                mock.patch.object(
                    pipeline,
                    "RESEARCH_SOURCES_PATH",
                    (
                        nomenclature_dir / "sources.tsv"
                        if research_sources_text is not None
                        else pipeline.RESEARCH_SOURCES_PATH
                    ),
                ),
            ):
                if research_sources_text is not None:
                    (nomenclature_dir / "sources.tsv").write_text(
                        research_sources_text,
                        encoding="utf-8",
                    )
                return pipeline.validate_nomenclature(
                    self.corpus,
                    self.critical_sha256,
                    required_seed_forms=(None if use_production_seeds else {"修真"}),
                )

    def test_header_only_templates_are_valid_but_incomplete(self) -> None:
        report = self._validate()

        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["item_count"], 0)
        self.assertFalse(report["inventory_frozen"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertFalse(report["english_naming_complete"])
        self.assertIn("inventory has not started", "\n".join(report["warnings"]))

    def test_child_tables_reject_unknown_item_foreign_keys(self) -> None:
        unknown = "NOM-999999"
        report = self._validate(
            tables={
                "chinese-origins": [
                    self._origin(item_id=unknown, status="proposed")
                ],
                "forms": [self._form(item_id=unknown)],
                "english-precedents": [self._precedent(item_id=unknown)],
                "rendering-candidates": [self._rendering(item_id=unknown)],
                "name-analysis": [self._name_analysis(item_id=unknown)],
            }
        )

        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        for table_name in (
            "chinese-origins",
            "forms",
            "english-precedents",
            "rendering-candidates",
            "name-analysis",
        ):
            with self.subTest(table_name=table_name):
                self.assertIn(
                    f"data/nomenclature/{table_name}.tsv:2: unknown item_id",
                    joined,
                )

    def test_english_approval_cannot_precede_chinese_research(self) -> None:
        report = self._validate(
            tables={
                "items": [self._item(research_status="inventoried")],
                "english-precedents": [self._precedent(status="verified")],
                "rendering-candidates": [self._rendering(status="approved")],
            }
        )

        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn(
            "verified English precedent requires completed Chinese research",
            joined,
        )
        self.assertIn(
            "English approval requires completed Chinese research",
            joined,
        )

    def test_manifest_cannot_claim_completion_without_evidence(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
                english_naming_complete=True,
            )
        )

        self.assertFalse(report["valid"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertFalse(report["english_naming_complete"])
        joined = "\n".join(report["errors"])
        self.assertIn(
            "declares Chinese research complete but one or more items lack structural prerequisites or an accepted M2 Codex dossier",
            joined,
        )
        self.assertIn(
            "declares English naming complete but one or more items lack an approved rendering, a documented precedent disposition, or an accepted M3 Codex dossier",
            joined,
        )

    def test_minimal_supported_chinese_inventory_can_complete(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [
                    self._item(
                        research_status="zh-reviewed",
                        depth="D",
                        canonical_owner_id="TERM-0001",
                    )
                ],
                "chinese-origins": [
                    self._origin(
                        status="supported",
                        claim_type="novel-sense",
                        lineage="authorial-recombination",
                    )
                ],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
        )

        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["inventory_frozen"])
        self.assertTrue(report["chinese_research_complete"])
        self.assertFalse(report["english_naming_complete"])
        self.assertEqual(report["item_count"], 1)
        self.assertEqual(report["supported_chinese_origin_claims"], 1)

    def test_m2_completion_requires_an_accepted_item_dossier(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [
                    self._item(
                        research_status="zh-reviewed",
                        depth="D",
                        canonical_owner_id="TERM-0001",
                    )
                ],
                "chinese-origins": [self._origin(status="proposed")],
            },
            complete_inventory_coverage=True,
        )

        self.assertFalse(report["valid"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertIn(
            "accepted M2 Codex dossier",
            "\n".join(report["errors"]),
        )

    def test_deprecated_item_cannot_satisfy_inventory_coverage(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [self._item(research_status="deprecated")],
            },
        )
        self.assertFalse(report["valid"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertIn("omits 1 typed recall obligations", "\n".join(report["errors"]))

    def test_english_rows_cannot_start_before_whole_chinese_stage(self) -> None:
        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed")],
                "chinese-origins": [self._origin()],
                "rendering-candidates": [self._rendering(status="proposed")],
            }
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "English naming rows are forbidden",
            "\n".join(report["errors"]),
        )

    def test_english_item_state_cannot_precede_chinese_research(self) -> None:
        report = self._validate(
            tables={"items": [self._item(research_status="approved")]}
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "item states are forbidden",
            "\n".join(report["errors"]),
        )

    def test_supported_claim_date_and_approved_rendering_register_are_strict(self) -> None:
        report = self._validate(
            manifest=self._manifest(chinese_research_complete=True),
            tables={
                "items": [self._item(research_status="approved", depth="D")],
                "chinese-origins": [self._origin(accessed_at="not-a-date")],
                "english-precedents": [
                    self._precedent(status="excluded", risks="no established equivalent")
                ],
                "rendering-candidates": [
                    self._rendering(status="approved", register="")
                ],
            },
        )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("accessed_at must be YYYY-MM-DD", joined)
        self.assertIn("approved rendering requires register", joined)

    def test_approved_english_rendering_cannot_copy_the_chinese_form(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
                english_naming_complete=True,
            ),
            tables={
                "items": [self._item(research_status="approved", depth="D")],
                "chinese-origins": [
                    self._origin(
                        claim_type="novel-sense",
                        lineage="authorial-recombination",
                    )
                ],
                "english-precedents": [
                    self._precedent(
                        status="excluded",
                        risks="No established full-form English precedent.",
                    )
                ],
                "rendering-candidates": [
                    self._rendering(status="approved", english_form="修真")
                ],
            },
        )
        self.assertFalse(report["valid"])
        self.assertFalse(report["english_naming_complete"])
        self.assertIn(
            "must use an English-script form",
            "\n".join(report["errors"]),
        )

    def test_surname_given_analysis_requires_complete_pinyin_route(self) -> None:
        name_item = self._item(
            zh_form="王林",
            kind="person-name",
            first_source_unit=self.corpus.units[0].source_unit_id,
            context_anchor=self.corpus.paragraphs[0].paragraph_id,
            research_status="zh-reviewed",
        )
        report = self._validate(
            tables={
                "items": [name_item],
                "name-analysis": [
                    self._name_analysis(
                        status="approved",
                        surname_zh="",
                        given_name_zh="",
                        pinyin_form="",
                        recommended_strategy="literary-neologism",
                    )
                ],
            }
        )
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("surname-given analysis requires surname_zh", joined)
        self.assertIn("confirmed surname-given names require pinyin strategy", joined)

    def test_chinese_name_review_does_not_require_english_decisions(self) -> None:
        first_wang = next(
            paragraph for paragraph in self.corpus.paragraphs if "王林" in paragraph.zh_critical
        )
        report = self._validate(
            tables={
                "items": [
                    self._item(
                        zh_form="王林",
                        kind="person-name",
                        depth="A",
                        first_source_unit=first_wang.source_unit_id,
                        context_anchor=first_wang.paragraph_id,
                        research_status="zh-reviewed",
                    )
                ],
                "name-analysis": [
                    self._name_analysis(
                        status="reviewed",
                        pinyin_form="",
                        recommended_strategy="",
                    )
                ],
            },
            accepted_dossier_stages=("M2",),
        )
        self.assertTrue(report["valid"], report["errors"])

    def test_english_name_analysis_cannot_precede_chinese_research(self) -> None:
        first_wang = next(
            paragraph for paragraph in self.corpus.paragraphs if "王林" in paragraph.zh_critical
        )
        report = self._validate(
            tables={
                "items": [
                    self._item(
                        zh_form="王林",
                        kind="person-name",
                        first_source_unit=first_wang.source_unit_id,
                        context_anchor=first_wang.paragraph_id,
                    )
                ],
                "name-analysis": [self._name_analysis(status="approved")],
            }
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "name-analysis decisions are forbidden",
            "\n".join(report["errors"]),
        )

    def test_production_seed_keeps_person_type_and_minimum_depth(self) -> None:
        first_wang = next(
            paragraph for paragraph in self.corpus.paragraphs if "王林" in paragraph.zh_critical
        )
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [
                    self._item(
                        zh_form="王林",
                        kind="other",
                        depth="D",
                        first_source_unit=first_wang.source_unit_id,
                        context_anchor=first_wang.paragraph_id,
                        research_status="zh-reviewed",
                    )
                ],
                "chinese-origins": [
                    self._origin(
                        claim_type="novel-sense",
                        lineage="authorial-recombination",
                    )
                ],
            },
            use_production_seeds=True,
        )
        self.assertFalse(report["chinese_research_complete"])
        self.assertIn("PERS-0001", report["missing_seed_obligations"])

    def test_candidate_obligation_cannot_be_hidden_as_an_unrelated_form(self) -> None:
        first_wang = next(
            paragraph for paragraph in self.corpus.paragraphs if "王林" in paragraph.zh_critical
        )
        first_tianyunzi = next(
            paragraph for paragraph in self.corpus.paragraphs if "天运子" in paragraph.zh_critical
        )
        report = self._validate(
            tables={
                "items": [
                    self._item(
                        zh_form="王林",
                        kind="person-name",
                        depth="A",
                        first_source_unit=first_wang.source_unit_id,
                        context_anchor=first_wang.paragraph_id,
                    )
                ],
                "forms": [
                    self._form(
                        zh_form="天运子",
                        relation_type="alias-surface",
                        first_source_unit=first_tianyunzi.source_unit_id,
                        context_anchor=first_tianyunzi.paragraph_id,
                    )
                ],
            },
            use_production_seeds=True,
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertIn("PERS-0002", report["missing_seed_obligations"])

    def test_depth_a_without_upstream_record_can_close_with_accepted_dossier(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [
                    self._item(
                        research_status="zh-reviewed",
                        depth="A",
                        canonical_owner_id="TERM-0001",
                    )
                ],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"])
        self.assertIn(
            "no qualified upstream Chinese source is recorded; this is a research-risk warning",
            "\n".join(report["warnings"]),
        )

    def test_research_source_registry_has_an_exact_schema(self) -> None:
        report = self._validate(
            research_sources_text="source_id\nSRC-FAKE\n",
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "header does not match the research-source contract",
            "\n".join(report["errors"]),
        )


if __name__ == "__main__":
    unittest.main()
