from __future__ import annotations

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
            "reviewer": "Reviewer A",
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
            "reviewer": "Reviewer A",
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
            "reviewer": "Reviewer A",
            "notes": "",
        }
        row.update(updates)
        return row

    def _validate(
        self,
        *,
        manifest: dict[str, object] | None = None,
        tables: dict[str, list[dict[str, str]]] | None = None,
        use_production_seeds: bool = False,
        research_sources_text: str | None = None,
        complete_inventory_coverage: bool = False,
    ) -> dict[str, object]:
        table_rows = tables or {}
        with tempfile.TemporaryDirectory(
            prefix=".test-nomenclature-",
            dir=ROOT,
        ) as temporary:
            nomenclature_dir = Path(temporary)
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
                for item in table_rows.get("items", []):
                    if item.get("research_status") != "deprecated":
                        items_by_scope.setdefault(item["first_source_unit"], []).append(
                            item["item_id"]
                        )
                for scope in pipeline.chinese_alignment_scopes(self.corpus):
                    item_ids = sorted(items_by_scope.get(scope["scope_id"], []))
                    row = {
                        "scope_id": scope["scope_id"],
                        "kind": scope["kind"],
                        "volume_id": scope["volume_id"],
                        "inventory_status": (
                            "inventoried" if item_ids else "no-new-items"
                        ),
                        "source_critical_sha256": scope["source_critical_sha256"],
                        "reviewer": "Reviewer A",
                        "editor": "Editor B",
                        "updated_at": "2026-08-08T00:00:00+08:00",
                        "item_ids": ";".join(item_ids),
                        "notes": "complete synthetic census",
                    }
                    coverage_lines.append(
                        "\t".join(row[field] for field in pipeline.N0_INVENTORY_HEADER)
                    )
            (nomenclature_dir / "n0-inventory-coverage.tsv").write_text(
                "\n".join(coverage_lines) + "\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "NOMENCLATURE_DIR", nomenclature_dir),
                mock.patch.object(
                    pipeline,
                    "NOMENCLATURE_MANIFEST_PATH",
                    manifest_path,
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
            "declares Chinese research complete but item evidence is incomplete",
            joined,
        )
        self.assertIn(
            "declares English naming complete but approvals are incomplete",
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
        )

        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["inventory_frozen"])
        self.assertTrue(report["chinese_research_complete"])
        self.assertFalse(report["english_naming_complete"])
        self.assertEqual(report["item_count"], 1)
        self.assertEqual(report["supported_chinese_origin_claims"], 1)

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
            }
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

    def test_depth_a_requires_nonlocal_upstream_chinese_evidence(self) -> None:
        report = self._validate(
            manifest=self._manifest(
                source_critical_sha256=self.critical_sha256,
                inventory_frozen=True,
                chinese_research_complete=True,
            ),
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="A")],
                "chinese-origins": [
                    self._origin(
                        claim_type="novel-sense",
                        lineage="uncertain",
                    )
                ],
            },
        )
        self.assertFalse(report["chinese_research_complete"])
        self.assertIn(
            "item evidence is incomplete",
            "\n".join(report["errors"]),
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
