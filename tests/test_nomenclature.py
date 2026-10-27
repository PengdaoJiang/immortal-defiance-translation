from __future__ import annotations

import copy
import importlib.util
import json
import re
import shutil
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
    def test_m2_retirement_anchor_bytes_lock_reopened_form_boundaries(self) -> None:
        """Lock producer-selected anchors; code checks bytes, not literary meaning."""
        discovery = ROOT / "data" / "nomenclature" / "discovery"
        retirements = {
            row["item_id"]: row
            for row in (
                json.loads(line)
                for line in (
                    discovery / "m2-final-producer-retirement-literary-ledger.jsonl"
                ).read_text(encoding="utf-8").splitlines()
            )
        }
        self.assertEqual(len(retirements), 19)
        paragraph_text = {
            paragraph.paragraph_id: paragraph.zh_critical
            for paragraph in [
                *self.corpus.paratext_paragraphs,
                *self.corpus.paragraphs,
            ]
        }
        paragraph_text.update(
            {
                f"{volume.volume_id}#heading": volume.heading_critical
                for volume in self.corpus.volumes
            }
        )
        paragraph_text.update(
            {
                f"{unit.source_unit_id}#heading": unit.heading_critical
                for unit in self.corpus.units
            }
        )
        for item_id, row in retirements.items():
            texts = [paragraph_text[anchor] for anchor in row["source_anchors"]]
            self.assertTrue(any(row["zh_form"] in text for text in texts), item_id)
            if row["target_item_id"]:
                self.assertTrue(
                    any(row["target_zh_form"] in text for text in texts), item_id
                )

        accepted_forms = [
            json.loads(line)
            for line in (
                discovery / "m2-post-n0-accepted-forms-literary-ledger.jsonl"
            ).read_text(encoding="utf-8").splitlines()
        ]
        fire_form = next(
            row
            for row in accepted_forms
            if row["item_id"] == "NOM-001005" and row["zh_form"] == "火雀"
        )
        self.assertEqual(
            (fire_form["anchor"], fire_form["unit"]),
            ("SU-001363#heading", "SU-001363"),
        )
        self.assertEqual(retirements["NOM-001004"]["disposition"], "merge")
        final_n1 = {
            row["item_id"]: row
            for row in (
                json.loads(line)
                for line in (
                    discovery / "m2-n1-final-producer-literary-ledger.jsonl"
                ).read_text(encoding="utf-8").splitlines()
            )
        }
        self.assertNotEqual(final_n1["NOM-001005"]["kind"], "species")
        self.assertIn("火雀", paragraph_text[fire_form["anchor"]])

        soul = retirements["NOM-000560"]
        self.assertTrue(
            any(
                soul["target_zh_form"] in paragraph_text[anchor]
                and soul["zh_form"] not in paragraph_text[anchor]
                for anchor in soul["source_anchors"]
            )
        )
        dream = retirements["NOM-001169"]
        self.assertIn("SU-001413#heading", dream["source_anchors"])
        self.assertIn(dream["zh_form"], paragraph_text["SU-001413#heading"])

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
            "alignment_issue_ids": "",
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
            "claim_type": "novel-sense",
            "lineage": "authorial-recombination",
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
            "alignment_issue_ids": "",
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

    def _json_receipt_chain(
        self,
        directory: Path,
        *,
        serial: int,
        stage: str,
        scope_id: str,
        producer_input_sha256: str,
        producer_document: dict[str, object],
        review_document: dict[str, object],
        adjudication_document: dict[str, object],
    ) -> tuple[dict[str, str], list[dict[str, str]]]:
        producer_id = f"RCP-20260809-{serial * 3 - 2:04d}"
        reviewer_id = f"RCP-20260809-{serial * 3 - 1:04d}"
        adjudicator_id = f"RCP-20260809-{serial * 3:04d}"
        review_document.update({"producer_receipt_id": producer_id})
        adjudication_document.update(
            {
                "producer_receipt_id": producer_id,
                "review_receipt_id": reviewer_id,
            }
        )
        paths = tuple(
            directory / f"governance-{serial:04d}-{stage.lower()}-{suffix}.json"
            for suffix in ("producer", "counter-review", "adjudication")
        )
        paths[0].write_text(
            json.dumps(producer_document, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        producer_hash = pipeline.sha256_bytes(paths[0].read_bytes())
        review_document["producer_output_sha256"] = producer_hash
        paths[1].write_text(
            json.dumps(review_document, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        review_hash = pipeline.sha256_bytes(paths[1].read_bytes())
        adjudication_document["review_output_sha256"] = review_hash
        paths[2].write_text(
            json.dumps(adjudication_document, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        hashes = (
            producer_hash,
            review_hash,
            pipeline.sha256_bytes(paths[2].read_bytes()),
        )
        output_paths = tuple(path.relative_to(ROOT).as_posix() for path in paths)
        receipts = [
            {
                "receipt_id": producer_id,
                "task_id": f"/root/nomenclature_{serial:04d}_producer",
                "role": "producer",
                "stage": stage,
                "scope_id": scope_id,
                "input_sha256": producer_input_sha256,
                "output_path": output_paths[0],
                "output_sha256": hashes[0],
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
                "input_sha256": hashes[0],
                "output_path": output_paths[1],
                "output_sha256": hashes[1],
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
                "input_sha256": hashes[1],
                "output_path": output_paths[2],
                "output_sha256": hashes[2],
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
        owners = {row["item_id"]: row for row in table_rows["items"]}
        return pipeline.nomenclature_item_subject_sha256(
            item_id, stage, item_owners=owners, tables=table_rows
        )

    def _validate(
        self,
        *,
        manifest: dict[str, object] | None = None,
        tables: dict[str, list[dict[str, str]]] | None = None,
        use_production_seeds: bool = False,
        research_sources_text: str | None = None,
        complete_inventory_coverage: bool = False,
        accepted_dossier_stages: tuple[str, ...] = (),
        m2_n1_mutator=None,
        m2_n0_mutator=None,
        termbase_dir: Path | None = None,
        chinese_only: bool = False,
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
                if stage == "M2":
                    owners = {
                        row["item_id"]: row
                        for row in table_rows["items"]
                        if row["research_status"] != "deprecated"
                    }
                    declared_dossier_rows = [
                        {
                            "item_id": item_id,
                            "stage": "M2",
                            "status": "accepted",
                            "research_batch_id": "M2-N1-FIXTURE",
                        }
                        for item_id in owners
                    ]
                    for batch in pipeline.m2_n1_research_batches(
                        owners, declared_dossier_rows
                    ):
                        chain_serial += 1
                        item_ids = list(batch["item_ids"])
                        subject = pipeline.m2_n1_batch_subject_sha256(
                            item_ids, item_owners=owners, tables=table_rows
                        )
                        input_hash = pipeline.m2_n1_batch_input_manifest_sha256(
                            batch["batch_id"],
                            item_ids,
                            item_owners=owners,
                            tables=table_rows,
                        )
                        item_records = []
                        item_reviews = []
                        item_adjudications = []
                        for item_id in item_ids:
                            item_hash = self._item_subject_sha256(
                                table_rows, item_id, "M2"
                            )
                            item = owners[item_id]
                            disposition = (
                                "unresolvable-source"
                                if item["source_status"] == "unresolvable-source"
                                else "no-upstream-after-search"
                            )
                            item_records.append(
                                {
                                    "item_id": item_id,
                                    "item_subject_sha256": item_hash,
                                    "morphology": "The Chinese components and their grammatical relation are explicitly analysed in this fixture.",
                                    "novel_sense": "The local novel usage is distinguished from neighbouring senses with a stable source anchor.",
                                    "search_scope": "The producer searched the local corpus, variants, dictionaries, and relevant Chinese source families.",
                                    "upstream_or_no_source": {
                                        "disposition": disposition,
                                        "rationale": "The recorded search found no defensible upstream claim, so the negative conclusion remains explicit and bounded.",
                                    },
                                    "counterexamples": "Nearby homographs and tempting but unsupported derivations were checked and rejected with reasons.",
                                    "uncertainty_confidence": "Confidence is limited to the stated Chinese conclusion; remaining uncertainty is preserved for later review.",
                                    "alignment_issue_ids": [
                                        value
                                        for value in item["alignment_issue_ids"].split(";")
                                        if value
                                    ],
                                }
                            )
                            item_reviews.append(
                                {
                                    "item_id": item_id,
                                    "item_subject_sha256": item_hash,
                                    "recommendation": "accepted",
                                    "morphology_challenge": "The reviewer challenged component boundaries and found the stated morphology adequately bounded.",
                                    "novel_sense_challenge": "The reviewer tested competing local senses against the cited context and distribution.",
                                    "search_challenge": "The reviewer independently checked the claimed search scope for material omissions.",
                                    "upstream_challenge": "The reviewer tried to defeat the upstream or negative-source conclusion with closer analogues.",
                                    "counterexample_challenge": "The listed counterexamples were checked for omitted homographs and circular reasoning.",
                                    "uncertainty_challenge": "The confidence statement was narrowed where the evidence could not support certainty.",
                                    "rationale": "The locked item record survives counter-review without converting uncertainty into a false positive.",
                                }
                            )
                            item_adjudications.append(
                                {
                                    "item_id": item_id,
                                    "item_subject_sha256": item_hash,
                                    "disposition": "accepted",
                                    "rationale": "The adjudicator reconciled production and counter-review and accepts this bounded Chinese conclusion.",
                                    "remaining_uncertainty": "Any unresolved source-form or provenance uncertainty remains explicit and cannot be erased downstream.",
                                }
                            )
                        producer_document = {
                            "schema_version": 1,
                            "dossier_type": "m2-n1-research-batch",
                            "stage": "M2",
                            "batch_id": batch["batch_id"],
                            "input_manifest_sha256": input_hash,
                            "subject_sha256": subject,
                            "item_records": item_records,
                        }
                        review_document = {
                            "schema_version": 1,
                            "dossier_type": "m2-n1-research-counter-review",
                            "stage": "M2",
                            "batch_id": batch["batch_id"],
                            "subject_sha256": subject,
                            "item_reviews": item_reviews,
                        }
                        adjudication_document = {
                            "schema_version": 1,
                            "dossier_type": "m2-n1-research-adjudication",
                            "stage": "M2",
                            "batch_id": batch["batch_id"],
                            "subject_sha256": subject,
                            "disposition": "accepted",
                            "item_adjudications": item_adjudications,
                        }
                        if m2_n1_mutator is not None:
                            m2_n1_mutator(
                                producer_document,
                                review_document,
                                adjudication_document,
                            )
                        chain, new_receipts = self._json_receipt_chain(
                            nomenclature_dir,
                            serial=chain_serial,
                            stage="M2",
                            scope_id=batch["batch_id"],
                            producer_input_sha256=input_hash,
                            producer_document=producer_document,
                            review_document=review_document,
                            adjudication_document=adjudication_document,
                        )
                        receipt_rows.extend(new_receipts)
                        for item_id in item_ids:
                            dossier_serial += 1
                            table_rows["dossiers"].append(
                                {
                                    "dossier_id": f"DOS-{dossier_serial:06d}",
                                    "item_id": item_id,
                                    "stage": "M2",
                                    "research_batch_id": batch["batch_id"],
                                    "dossier_path": chain["dossier_path"],
                                    "producer_receipt_id": chain["producer_receipt_id"],
                                    "review_receipt_id": chain["review_receipt_id"],
                                    "adjudication_receipt_id": chain["adjudication_receipt_id"],
                                    "status": "accepted",
                                    "notes": "accepted fixture batch member",
                                }
                            )
                            for origin in table_rows["chinese-origins"]:
                                if origin["item_id"] == item_id and origin["status"] == "supported":
                                    origin["evidence_receipt_id"] = chain["producer_receipt_id"]
                            for analysis in table_rows["name-analysis"]:
                                if analysis["item_id"] == item_id and analysis["status"] == "reviewed":
                                    analysis["review_receipt_id"] = chain["review_receipt_id"]
                    continue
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
                            "research_batch_id": "",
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
            fixture_n0_batches: list[dict[str, object]] = []
            if complete_inventory_coverage:
                items_by_scope: dict[str, list[str]] = {}
                for item in table_rows["items"]:
                    if item.get("research_status") != "deprecated":
                        items_by_scope.setdefault(item["first_source_unit"], []).append(
                            item["item_id"]
                        )
                batch = {
                    "batch_id": "M2-N0-TEST-0001",
                    "volume_id": fixture_scopes[0]["volume_id"],
                    "scope_ids": [scope["scope_id"] for scope in fixture_scopes],
                }
                fixture_n0_batches.append(batch)
                coverage_rows: list[dict[str, str]] = []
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
                        "review_batch_id": batch["batch_id"],
                        "producer_receipt_id": "",
                        "review_receipt_id": "",
                        "adjudication_receipt_id": "",
                        "dossier_path": "",
                        "updated_at": "2026-08-08T00:00:00+08:00",
                        "item_ids": ";".join(item_ids),
                        "notes": "complete synthetic census",
                    }
                    coverage_rows.append(row)
                rows_by_scope = {row["scope_id"]: row for row in coverage_rows}
                subject = pipeline.m2_n0_batch_subject_sha256(
                    batch["scope_ids"], rows_by_scope
                )
                with mock.patch.object(
                    pipeline,
                    "chinese_alignment_scopes",
                    return_value=copy.deepcopy(fixture_scopes),
                ):
                    input_hash = pipeline.m2_n0_batch_input_manifest_sha256(
                        self.corpus, batch
                    )
                scope_records = []
                scope_reviews = []
                scope_adjudications = []
                for row in coverage_rows:
                    scope_hash = pipeline.governed_subject_sha256(
                        row, exclude_status=False
                    )
                    scope_records.append(
                        {
                            "scope_id": row["scope_id"],
                            "scope_subject_sha256": scope_hash,
                            "source_critical_sha256": row["source_critical_sha256"],
                            "inventory_status": row["inventory_status"],
                            "item_ids": [value for value in row["item_ids"].split(";") if value],
                            "recall_routes": "The batch checks names, titles, places, objects, techniques, institutions, measures, allusions, and poetic compounds.",
                            "candidate_boundaries": "Every recalled surface is tested for homography, word boundary, identity ownership, and first-attestation scope.",
                            "exclusions": "Rejected substring hits and ordinary uses are recorded with enough context to reproduce the exclusion decision.",
                            "findings": "The producer read the complete bounded scope and reconciled deterministic recall with literary context.",
                            "rationale": "The resulting inventory status and item membership follow from the recorded scope evidence without silent omission.",
                            "notes": "complete fixture scope",
                        }
                    )
                    scope_reviews.append(
                        {
                            "scope_id": row["scope_id"],
                            "scope_subject_sha256": scope_hash,
                            "recommendation": row["inventory_status"],
                            "omission_challenges": "The reviewer searched for missed low-frequency names, titles, allusions, and culturally loaded ordinary nouns.",
                            "ownership_challenges": "The reviewer challenged collapsed aliases, homographs, and improperly shared conceptual owners.",
                            "source_question_challenges": "The reviewer checked every uncertain surface against the final M1 issue links and source status.",
                            "rationale": "The scope conclusion survives independent omission and boundary challenges within the locked batch.",
                        }
                    )
                    scope_adjudications.append(
                        {
                            "scope_id": row["scope_id"],
                            "scope_subject_sha256": scope_hash,
                            "disposition": row["inventory_status"],
                            "rationale": "The adjudicator reconciles production and counter-review and accepts the explicit scope conclusion.",
                            "remaining_uncertainty": "Any bounded source uncertainty remains linked and cannot be promoted into an invented certainty.",
                        }
                    )
                chain_serial += 1
                producer_document = {
                    "schema_version": 1,
                    "dossier_type": "m2-n0-inventory-batch",
                    "stage": "M2",
                    "batch_id": batch["batch_id"],
                    "input_manifest_sha256": input_hash,
                    "subject_sha256": subject,
                    "scope_records": scope_records,
                }
                review_document = {
                    "schema_version": 1,
                    "dossier_type": "m2-n0-inventory-counter-review",
                    "stage": "M2",
                    "batch_id": batch["batch_id"],
                    "subject_sha256": subject,
                    "scope_reviews": scope_reviews,
                }
                adjudication_document = {
                    "schema_version": 1,
                    "dossier_type": "m2-n0-inventory-adjudication",
                    "stage": "M2",
                    "batch_id": batch["batch_id"],
                    "subject_sha256": subject,
                    "disposition": "accepted",
                    "scope_adjudications": scope_adjudications,
                }
                if m2_n0_mutator is not None:
                    m2_n0_mutator(
                        producer_document, review_document, adjudication_document
                    )
                chain, new_receipts = self._json_receipt_chain(
                    nomenclature_dir,
                    serial=chain_serial,
                    stage="M2",
                    scope_id=batch["batch_id"],
                    producer_input_sha256=input_hash,
                    producer_document=producer_document,
                    review_document=review_document,
                    adjudication_document=adjudication_document,
                )
                receipt_rows.extend(new_receipts)
                for row in coverage_rows:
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
                    "m2_n0_inventory_batches",
                    return_value=copy.deepcopy(fixture_n0_batches),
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
                    termbase_dir=termbase_dir,
                    _chinese_only=chinese_only,
                )

    def test_chinese_only_report_does_not_reissue_english_research_warnings(self) -> None:
        inputs = {"tables": {"items": [self._item(research_status="approved", depth="B")]}}
        english = self._validate(**inputs)
        chinese = self._validate(**inputs, chinese_only=True)
        marker = "no qualified professional English correspondence"
        self.assertTrue(any(marker in warning for warning in english["warnings"]))
        self.assertFalse(any(marker in warning for warning in chinese["warnings"]))
        self.assertEqual(chinese["warnings"], [warning for warning in english["warnings"] if marker not in warning])
        self.assertFalse(chinese["valid"])  # suppressing noise is never acceptance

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
                        kind="cultural-concept",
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

    def test_superseded_chinese_rows_are_historical_not_current_evidence(self) -> None:
        report = self._validate(
            tables={
                "items": [self._item()],
                "chinese-origins": [
                    self._origin(
                        claim_text="",
                        source_id="",
                        locator="",
                        evidence_excerpt_or_fact="",
                        accessed_at="",
                        evidence_receipt_id="RCP-20260809-9991",
                        status="superseded",
                    )
                ],
                "name-analysis": [
                    self._name_analysis(
                        pinyin_form="",
                        literal_elements="",
                        allusion_or_resonance="",
                        relationship_scope="",
                        disclosure_constraint="",
                        recommended_strategy="",
                        status="superseded",
                        review_receipt_id="RCP-20260809-9992",
                    )
                ],
            }
        )

        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["supported_chinese_origin_claims"], 0)
        self.assertEqual(report["reviewed_name_analyses"], 0)
        self.assertEqual(report["approved_name_analyses"], 0)
        self.assertFalse(report["chinese_research_complete"])

    def test_stale_m2_history_exception_is_canonical_only(self) -> None:
        canonical_dir = ROOT / "data" / "nomenclature"
        canonical_snapshot = (
            ROOT
            / "data"
            / "editorial"
            / "m2-chinese-nomenclature-snapshot.json"
        )

        self.assertTrue(
            pipeline._canonical_m2_snapshot_is_reopened(
                nomenclature_dir=canonical_dir,
                snapshot_path=canonical_snapshot,
                snapshot_status="stale",
            )
        )
        self.assertFalse(
            pipeline._canonical_m2_snapshot_is_reopened(
                nomenclature_dir=canonical_dir,
                snapshot_path=canonical_snapshot,
                snapshot_status="captured",
            )
        )
        with tempfile.TemporaryDirectory(
            prefix=".test-nomenclature-candidate-", dir=ROOT / "data"
        ) as temporary:
            self.assertFalse(
                pipeline._canonical_m2_snapshot_is_reopened(
                    nomenclature_dir=Path(temporary),
                    snapshot_path=canonical_snapshot,
                    snapshot_status="stale",
                )
            )

    def test_supported_claim_date_is_strict_but_register_is_literary(self) -> None:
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
        self.assertNotIn("approved rendering requires register", joined)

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

    def test_surname_given_analysis_requires_structure_not_default_strategy(self) -> None:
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
        self.assertNotIn("requires pinyin strategy", joined)
        self.assertNotIn("requires pinyin_form", joined)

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
                        literal_elements="",
                        allusion_or_resonance="",
                        relationship_scope="",
                        disclosure_constraint="",
                        recommended_strategy="",
                    )
                ],
            },
            accepted_dossier_stages=("M2",),
        )
        self.assertTrue(report["valid"], report["errors"])

    def test_literary_review_prose_slots_are_not_machine_mandatory(self) -> None:
        report = self._validate(
            manifest=self._manifest(chinese_research_complete=True),
            tables={
                "items": [self._item(research_status="approved", depth="D")],
                "english-precedents": [
                    self._precedent(
                        status="verified",
                        sense_scope="",
                        cultural_assumptions="",
                        strengths="",
                        risks="",
                    )
                ],
                "rendering-candidates": [
                    self._rendering(
                        status="approved",
                        register="",
                        semantic_review="",
                        ecological_review="",
                        phonology_review="",
                        morphology_review="",
                        false_association_review="",
                    )
                ],
            },
        )
        joined = "\n".join(report["errors"])
        for field_name in (
            "sense_scope",
            "cultural_assumptions",
            "strengths",
            "risks",
            "register",
            "semantic_review",
            "ecological_review",
            "phonology_review",
            "morphology_review",
            "false_association_review",
        ):
            self.assertNotIn(f"requires {field_name}", joined)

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

    def test_production_seed_keeps_person_type_without_dictating_depth(self) -> None:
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

        correctly_typed = self._validate(
            tables={
                "items": [
                    self._item(
                        zh_form="王林",
                        kind="person-name",
                        depth="D",
                        first_source_unit=first_wang.source_unit_id,
                        context_anchor=first_wang.paragraph_id,
                    )
                ]
            },
            use_production_seeds=True,
        )
        self.assertNotIn("PERS-0001", correctly_typed["missing_seed_obligations"])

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
                        kind="cultural-concept",
                        canonical_owner_id="TERM-0001",
                    )
                ],
                "chinese-origins": [self._origin(status="supported")],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"])
        self.assertNotIn("no qualified upstream Chinese source", "\n".join(report["warnings"]))

    def test_qualified_external_form_attestation_can_support_ab_provenance(self) -> None:
        def mark_supported_upstream(producer, _review, _adjudication) -> None:
            producer["item_records"][0]["upstream_or_no_source"] = {
                "disposition": "supported-upstream",
                "rationale": (
                    "A qualified Chinese primary source attests the complete form in a "
                    "bounded earlier sense; the novel-sense claim separately limits how "
                    "that historical form evidence applies to this item."
                ),
            }

        source_text = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        source_text += (
            "SRC-FORM-TEST\tprimary-source\tzh\tclassical-text\tprimary\t"
            "Chinese form witness\tTest edition\tchapter 1\t2026-08-10\t"
            "test-only\tAttests the complete Chinese form, not the novel's full sense.\n"
        )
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
                        claim_id="ZHOR-000001",
                        claim_type="novel-sense",
                        lineage="authorial-recombination",
                    ),
                    self._origin(
                        claim_id="ZHOR-000002",
                        claim_type="form",
                        lineage="classical",
                        source_id="SRC-FORM-TEST",
                        locator="chapter 1",
                        claim_text="The complete Chinese form is directly attested.",
                    ),
                ],
            },
            research_sources_text=source_text,
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=mark_supported_upstream,
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"])
        self.assertNotIn(
            "no qualified upstream Chinese source",
            "\n".join(report["warnings"]),
        )

    def test_local_authorial_recombination_is_honest_but_cannot_replace_ab_research(self) -> None:
        def mark_local_recombination(producer, _review, _adjudication) -> None:
            producer["item_records"][0]["upstream_or_no_source"] = {
                "disposition": "local-authorial-recombination",
                "rationale": (
                    "The novel itself establishes this transparent fictional compound, "
                    "its grammatical head, and its designation scope; no historical "
                    "first-use or exhaustive external-search claim is made."
                ),
            }

        low_risk = self._validate(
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
                        canonical_owner_id="",
                    )
                ],
                "chinese-origins": [self._origin(status="supported")],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=mark_local_recombination,
        )
        self.assertTrue(low_risk["valid"], low_risk["errors"])
        self.assertTrue(low_risk["chinese_research_complete"])

        high_risk = self._validate(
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
                "chinese-origins": [self._origin(status="supported")],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=mark_local_recombination,
        )
        self.assertFalse(high_risk["valid"])
        self.assertFalse(high_risk["chinese_research_complete"])

    def test_m2_completion_does_not_require_a_premature_canonical_owner(self) -> None:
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
                        canonical_owner_id="",
                    )
                ],
                "chinese-origins": [self._origin(status="supported")],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
        )
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"])

    def test_m2_subject_excludes_later_canonical_owner_but_m3_includes_it(self) -> None:
        tables = {
            table: [] for table in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        item = {
            field: self._item().get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
        }
        tables["items"] = [item]
        owners = {item["item_id"]: item}
        m2_before = pipeline.nomenclature_item_subject_sha256(
            item["item_id"], "M2", item_owners=owners, tables=tables
        )
        m3_before = pipeline.nomenclature_item_subject_sha256(
            item["item_id"], "M3", item_owners=owners, tables=tables
        )
        item["canonical_owner_id"] = "TERM-0001"
        self.assertEqual(
            m2_before,
            pipeline.nomenclature_item_subject_sha256(
                item["item_id"], "M2", item_owners=owners, tables=tables
            ),
        )
        self.assertNotEqual(
            m3_before,
            pipeline.nomenclature_item_subject_sha256(
                item["item_id"], "M3", item_owners=owners, tables=tables
            ),
        )

    def test_m2_research_packages_follow_explicit_dossier_membership(self) -> None:
        owners = {
            f"NOM-{index:06d}": {
                "item_id": f"NOM-{index:06d}",
                "research_status": "zh-reviewed",
            }
            for index in range(1, 42)
        }
        dossier_rows = [
            {
                "item_id": item_id,
                "stage": "M2",
                "status": "accepted",
                "research_batch_id": (
                    "M2-N1-RELATION-CLUSTER"
                    if index <= 35
                    else "M2-N1-LATE-LEXICON"
                ),
            }
            for index, item_id in enumerate(owners, start=1)
        ]
        packages = pipeline.m2_n1_research_batches(owners, dossier_rows)
        self.assertEqual(
            [package["batch_id"] for package in packages],
            ["M2-N1-LATE-LEXICON", "M2-N1-RELATION-CLUSTER"],
        )
        self.assertEqual(
            [len(package["item_ids"]) for package in packages], [6, 35]
        )
        self.assertEqual(
            packages,
            pipeline.m2_n1_research_batches(
                dict(reversed(list(owners.items()))), list(reversed(dossier_rows))
            ),
        )

    def test_m3_research_packages_follow_explicit_dossier_membership(self) -> None:
        owners = {
            f"NOM-{index:06d}": {
                "item_id": f"NOM-{index:06d}",
                "research_status": "approved",
            }
            for index in range(1, 42)
        }
        owners["NOM-999999"] = {
            "item_id": "NOM-999999",
            "research_status": "deprecated",
        }
        dossier_rows = [
            {
                "item_id": item_id,
                "stage": "M3",
                "status": "accepted",
                "research_batch_id": (
                    "M3-N2N4-NAME-FAMILY"
                    if index <= 31
                    else "M3-N2N4-CULTIVATION-SYSTEM"
                ),
            }
            for index, item_id in enumerate(owners, start=1)
        ]
        batches = pipeline.m3_n2n4_batches(owners, dossier_rows)
        self.assertEqual(
            [batch["batch_id"] for batch in batches],
            ["M3-N2N4-CULTIVATION-SYSTEM", "M3-N2N4-NAME-FAMILY"],
        )
        self.assertEqual([len(batch["item_ids"]) for batch in batches], [10, 31])
        self.assertEqual(
            batches,
            pipeline.m3_n2n4_batches(
                dict(reversed(list(owners.items()))), list(reversed(dossier_rows))
            ),
        )
        self.assertCountEqual(
            [item_id for batch in batches for item_id in batch["item_ids"]],
            [f"NOM-{index:06d}" for index in range(1, 42)],
        )

    def test_m3_subject_locks_status_source_metadata_and_owner_promotion(self) -> None:
        tables = {table: [] for table in pipeline.NOMENCLATURE_TABLE_SCHEMAS}
        item = {
            field: self._item(
                kind="cultural-concept",
                research_status="approved",
                canonical_owner_id="TERM-0001",
            ).get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
        }
        precedent = {
            field: self._precedent(
                status="verified", source_id="SRC-EN-TEST"
            ).get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["english-precedents"]
        }
        rendering = {
            field: self._rendering(status="proposed").get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
        }
        tables["items"] = [item]
        tables["english-precedents"] = [precedent]
        tables["rendering-candidates"] = [rendering]
        owners = {item["item_id"]: item}
        sources = {
            "SRC-EN-TEST": {
                "source_id": "SRC-EN-TEST",
                "title": "A professional source record",
                "accessed_at": "2026-08-11",
            }
        }
        termbase = {table: [] for table in pipeline.TERMBASE_TABLE_SCHEMAS}
        termbase["terms"] = [
            {
                "term_id": "TERM-0001",
                "zh": "修真",
                "status": "provisional",
                "en_preferred": "Cultivation",
            }
        ]

        def digest() -> str:
            return pipeline.nomenclature_item_subject_sha256(
                item["item_id"],
                "M3",
                item_owners=owners,
                tables=tables,
                research_source_metadata=sources,
                termbase_tables=termbase,
            )

        initial = digest()
        rendering["status"] = "approved"
        after_status = digest()
        self.assertNotEqual(initial, after_status)
        sources["SRC-EN-TEST"]["accessed_at"] = "2026-08-12"
        after_source = digest()
        self.assertNotEqual(after_status, after_source)
        termbase["terms"][0]["status"] = "approved"
        self.assertNotEqual(after_source, digest())

    def test_m3_json_contract_checks_membership_not_literary_templates(self) -> None:
        tables = {table: [] for table in pipeline.NOMENCLATURE_TABLE_SCHEMAS}
        item = {
            field: self._item(
                kind="cultural-concept",
                depth="A",
                research_status="approved",
                canonical_owner_id="TERM-0001",
            ).get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
        }
        rendering = {
            field: self._rendering(status="approved").get(field, "")
            for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
        }
        tables["items"] = [item]
        tables["rendering-candidates"] = [rendering]
        owners = {item["item_id"]: item}
        termbase = {table: [] for table in pipeline.TERMBASE_TABLE_SCHEMAS}
        termbase["terms"] = [
            {
                "term_id": "TERM-0001",
                "zh": "修真",
                "status": "approved",
                "en_preferred": "Cultivation",
            }
        ]
        sources: dict[str, dict[str, str]] = {}
        batch = {"batch_id": "M3-N2N4-0001", "item_ids": [item["item_id"]]}
        prose = (
            "This specific bounded review records the evidence, competing route, "
            "literary consequence, and remaining uncertainty for this exact item."
        )
        with tempfile.TemporaryDirectory(
            prefix=".test-m3-contract-", dir=ROOT / "data"
        ) as temporary:
            snapshot_path = Path(temporary) / "m2-snapshot.json"
            snapshot_path.write_text(
                json.dumps(
                    {
                        "status": "captured",
                        "chinese_projection_sha256": "A" * 64,
                    }
                ),
                encoding="utf-8",
            )
            input_hash = pipeline.m3_n2n4_batch_input_manifest_sha256(
                batch["batch_id"],
                batch["item_ids"],
                item_owners=owners,
                tables=tables,
                m2_snapshot_path=snapshot_path,
            )
            subject = pipeline.m3_n2n4_batch_subject_sha256(
                batch["item_ids"],
                item_owners=owners,
                tables=tables,
                research_source_metadata=sources,
                termbase_tables=termbase,
            )
            item_subject = pipeline.nomenclature_item_subject_sha256(
                item["item_id"],
                "M3",
                item_owners=owners,
                tables=tables,
                research_source_metadata=sources,
                termbase_tables=termbase,
            )
            m2_item_subject = pipeline.nomenclature_item_subject_sha256(
                item["item_id"], "M2", item_owners=owners, tables=tables
            )
            producer = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-batch",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "input_manifest_sha256": input_hash,
                "subject_sha256": subject,
                "item_records": [
                    {
                        "item_id": item["item_id"],
                        "m2_item_subject_sha256": m2_item_subject,
                        "item_subject_sha256": item_subject,
                        "n2_correspondence": {
                            "disposition": "not-applicable-low-risk-local",
                            "source_ids": [],
                            "search_scope": prose,
                            "professional_correspondences": prose,
                            "cultural_assumptions": prose,
                            "mistranslation_risks": prose,
                            "rationale": prose,
                        },
                        "n3_rendering_design": {
                            "candidate_ids": [rendering["rendering_id"]],
                            "selected_rendering_id": rendering["rendering_id"],
                            "comparison": prose,
                            "semantic_review": prose,
                            "ecological_review": prose,
                            "phonology_review": prose,
                            "morphology_review": prose,
                            "register_review": prose,
                            "false_association_review": prose,
                            "derivative_review": prose,
                        },
                        "n4_system_review": {
                            "family_item_ids": [item["item_id"]],
                            "alias_and_relation_review": prose,
                            "early_mid_late_backcheck": prose,
                            "word_family_review": prose,
                            "canonical_owner_id": "TERM-0001",
                            "canonical_rendering": rendering["english_form"],
                            "owner_promotion_review": prose,
                        },
                        "remaining_uncertainty": prose,
                    }
                ],
            }
            review = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-counter-review",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": "RCP-20260811-0001",
                "producer_output_sha256": "B" * 64,
                "subject_sha256": subject,
                "item_reviews": [
                    {
                        "item_id": item["item_id"],
                        "item_subject_sha256": item_subject,
                        "recommendation": "accepted",
                        "n2_source_challenge": prose,
                        "n2_correspondence_challenge": prose,
                        "n3_candidate_challenge": prose,
                        "n3_six_dimension_challenge": prose,
                        "n4_family_challenge": prose,
                        "n4_backcheck_challenge": prose,
                        "n4_owner_challenge": prose,
                        "rationale": prose,
                    }
                ],
            }
            adjudication = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-adjudication",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": "RCP-20260811-0001",
                "review_receipt_id": "RCP-20260811-0002",
                "review_output_sha256": "C" * 64,
                "subject_sha256": subject,
                "disposition": "accepted",
                "item_adjudications": [
                    {
                        "item_id": item["item_id"],
                        "item_subject_sha256": item_subject,
                        "disposition": "accepted",
                        "selected_rendering_id": rendering["rendering_id"],
                        "canonical_owner_id": "TERM-0001",
                        "rationale": prose,
                        "remaining_uncertainty": prose,
                    }
                ],
            }
            receipts = {
                "by_id": {
                    "RCP-20260811-0001": {
                        "input_sha256": input_hash,
                        "output_path": "data/nomenclature/batches/test-m3-producer.json",
                        "output_sha256": "B" * 64,
                    },
                    "RCP-20260811-0002": {
                        "output_path": "data/nomenclature/batches/test-m3-review.json",
                        "output_sha256": "C" * 64,
                    },
                    "RCP-20260811-0003": {
                        "output_path": "data/nomenclature/batches/test-m3-adjudication.json",
                        "output_sha256": "D" * 64,
                    },
                }
            }

            def read_artifact(_path, *, label):
                if "producer" in label:
                    return copy.deepcopy(producer), []
                if "counter-review" in label:
                    return copy.deepcopy(review), []
                return copy.deepcopy(adjudication), []

            with mock.patch.object(
                pipeline, "_read_m1_json_artifact", side_effect=read_artifact
            ):
                happy = pipeline.validate_m3_n2n4_batch_artifacts(
                    batch=batch,
                    item_owners=owners,
                    tables=tables,
                    research_source_metadata=sources,
                    termbase_tables=termbase,
                    receipts=receipts,
                    producer_receipt_id="RCP-20260811-0001",
                    review_receipt_id="RCP-20260811-0002",
                    adjudication_receipt_id="RCP-20260811-0003",
                    dossier_path=receipts["by_id"]["RCP-20260811-0001"]["output_path"],
                    subject_sha256=subject,
                    m2_snapshot_path=snapshot_path,
                )
            self.assertEqual(happy["errors"], [])
            self.assertTrue(
                any("depth A" in warning for warning in happy["warnings"]),
                happy["warnings"],
            )

            # A counter-review may disagree with the eventual adjudication.
            # The receipt/hash contract validates that the adjudicator saw the
            # dissent; it must not require performative unanimity.
            review["item_reviews"][0]["recommendation"] = "unresolved"
            with mock.patch.object(
                pipeline, "_read_m1_json_artifact", side_effect=read_artifact
            ):
                dissent = pipeline.validate_m3_n2n4_batch_artifacts(
                    batch=batch,
                    item_owners=owners,
                    tables=tables,
                    research_source_metadata=sources,
                    termbase_tables=termbase,
                    receipts=receipts,
                    producer_receipt_id="RCP-20260811-0001",
                    review_receipt_id="RCP-20260811-0002",
                    adjudication_receipt_id="RCP-20260811-0003",
                    dossier_path=receipts["by_id"]["RCP-20260811-0001"]["output_path"],
                    subject_sha256=subject,
                    m2_snapshot_path=snapshot_path,
                )
            self.assertEqual(dissent["errors"], [])
            review["item_reviews"][0]["recommendation"] = "accepted"

            producer["item_records"] = []
            review["item_reviews"][0]["rationale"] = "TODO"
            with mock.patch.object(
                pipeline, "_read_m1_json_artifact", side_effect=read_artifact
            ):
                rejected = pipeline.validate_m3_n2n4_batch_artifacts(
                    batch=batch,
                    item_owners=owners,
                    tables=tables,
                    research_source_metadata=sources,
                    termbase_tables=termbase,
                    receipts=receipts,
                    producer_receipt_id="RCP-20260811-0001",
                    review_receipt_id="RCP-20260811-0002",
                    adjudication_receipt_id="RCP-20260811-0003",
                    dossier_path=receipts["by_id"]["RCP-20260811-0001"]["output_path"],
                    subject_sha256=subject,
                    m2_snapshot_path=snapshot_path,
                )
            joined = "\n".join(rejected["errors"])
            self.assertIn("cover the declared item set exactly", joined)
            self.assertNotIn("placeholder prose", joined)

    def test_declared_item_record_coverage_is_order_independent(self) -> None:
        errors: list[str] = []
        indexed = pipeline._records_by_declared_item_set(
            [{"item_id": "NOM-000002"}, {"item_id": "NOM-000001"}],
            ["NOM-000001", "NOM-000002"],
            label="fixture records",
            errors=errors,
        )
        self.assertEqual(errors, [])
        self.assertEqual(set(indexed), {"NOM-000001", "NOM-000002"})

    def test_m2_three_artifacts_accept_reordered_package_members(self) -> None:
        def reverse_members(producer, review, adjudication):
            producer["item_records"].reverse()
            review["item_reviews"].reverse()
            adjudication["item_adjudications"].reverse()

        report = self._validate(
            tables={
                "items": [
                    self._item(research_status="zh-reviewed", depth="D"),
                    self._item(
                        item_id="NOM-000002",
                        research_status="zh-reviewed",
                        depth="D",
                        notes="second homographic fixture owner",
                    ),
                ],
                "chinese-origins": [
                    self._origin(),
                    self._origin(
                        claim_id="ZHOR-000002", item_id="NOM-000002"
                    ),
                ],
            },
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=reverse_members,
        )
        self.assertTrue(report["valid"], report["errors"])

    def test_candidate_termbase_directory_controls_owner_compatibility(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            termbase_dir = Path(temporary) / "termbase"
            shutil.copytree(pipeline.TERMBASE_DIR, termbase_dir)
            terms_path = termbase_dir / "terms.tsv"
            terms_path.write_text(
                terms_path.read_text(encoding="utf-8").replace(
                    "TERM-0001\t修真\txiuzhen\tcore-concept",
                    "TERM-0001\t修真\txiuzhen\trealm",
                    1,
                ),
                encoding="utf-8",
            )
            report = self._validate(
                tables={
                    "items": [
                        self._item(
                            research_status="inventoried",
                            canonical_owner_id="TERM-0001",
                        )
                    ]
                },
                termbase_dir=termbase_dir,
            )
        self.assertTrue(report["valid"], report["errors"])

    def test_m2_n1_package_rejects_duplicate_but_not_literary_wording(self) -> None:
        def literary_mutation(producer, review, adjudication):
            producer["item_records"][0]["morphology"] = "TODO"
            producer["item_records"][0]["freeform_literary_note"] = "短。"
            review["item_reviews"][0]["rationale"] = "TODO"
            adjudication["item_adjudications"][0]["remaining_uncertainty"] = ""

        freeform_report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin(status="supported")],
            },
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=literary_mutation,
        )
        self.assertNotIn("placeholder prose", "\n".join(freeform_report["errors"]))

        def duplicate_member(producer, _review, _adjudication):
            producer["item_records"].append(copy.deepcopy(producer["item_records"][0]))

        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin(status="supported")],
            },
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=duplicate_member,
        )
        joined = "\n".join(report["errors"])
        self.assertIn("cover the declared item set exactly", joined)

    def test_m2_n1_batch_rejects_an_unbound_input_manifest(self) -> None:
        def mutate(producer, _review, _adjudication):
            producer["input_manifest_sha256"] = "B" * 64

        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin(status="supported")],
            },
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=mutate,
        )
        self.assertIn(
            "input_manifest_sha256 must be",
            "\n".join(report["errors"]),
        )

    def test_m2_n0_batch_rejects_member_drift(self) -> None:
        def mutate(producer, _review, _adjudication):
            producer["scope_records"][0]["scope_subject_sha256"] = "F" * 64

        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin(status="supported")],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n0_mutator=mutate,
        )
        self.assertIn(
            "scope_subject_sha256 does not match the ledger",
            "\n".join(report["errors"]),
        )

    def test_m2_n0_three_artifacts_are_scope_set_based_and_template_free(self) -> None:
        second_paragraph = next(
            paragraph
            for paragraph in self.corpus.paragraphs
            if paragraph.source_unit_id != self.first_source_unit
            and re.search(r"[\u3400-\u9fff]{2}", paragraph.zh_critical)
        )
        second_form_match = re.search(
            r"[\u3400-\u9fff]{2}", second_paragraph.zh_critical
        )
        assert second_form_match is not None

        def strip_templates_and_reverse(producer, review, adjudication):
            for record in producer["scope_records"]:
                for field_name in (
                    "recall_routes",
                    "candidate_boundaries",
                    "exclusions",
                    "findings",
                    "rationale",
                    "notes",
                ):
                    record.pop(field_name, None)
                record["freeform_editorial_discussion"] = "TODO"
            for record in review["scope_reviews"]:
                for field_name in (
                    "omission_challenges",
                    "ownership_challenges",
                    "source_question_challenges",
                    "rationale",
                ):
                    record.pop(field_name, None)
            for record in adjudication["scope_adjudications"]:
                record.pop("rationale", None)
                record.pop("remaining_uncertainty", None)
            producer["scope_records"].reverse()
            review["scope_reviews"].reverse()
            adjudication["scope_adjudications"].reverse()

        report = self._validate(
            tables={
                "items": [
                    self._item(research_status="zh-reviewed", depth="D"),
                    self._item(
                        item_id="NOM-000002",
                        zh_form=second_form_match.group(0),
                        kind="other",
                        first_source_unit=second_paragraph.source_unit_id,
                        context_anchor=second_paragraph.paragraph_id,
                        research_status="zh-reviewed",
                        depth="D",
                    ),
                ],
                "chinese-origins": [
                    self._origin(),
                    self._origin(
                        claim_id="ZHOR-000002", item_id="NOM-000002"
                    ),
                ],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n0_mutator=strip_templates_and_reverse,
        )
        self.assertTrue(report["valid"], report["errors"])

    def test_m2_n0_rejects_duplicate_scope_member(self) -> None:
        def duplicate_scope(producer, _review, _adjudication):
            producer["scope_records"].append(
                copy.deepcopy(producer["scope_records"][0])
            )

        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin()],
            },
            complete_inventory_coverage=True,
            accepted_dossier_stages=("M2",),
            m2_n0_mutator=duplicate_scope,
        )
        self.assertIn(
            "cover the declared scope set exactly", "\n".join(report["errors"])
        )

    def test_supported_m2_claim_rejects_an_english_language_source(self) -> None:
        source_text = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        source_text += (
            "SRC-EN-TEST\tauthoritative-reference\ten\tdictionary\tscholarly\t"
            "English Test Dictionary\tTest Publisher\tentry\t2026-08-10\t"
            "test-only\tEnglish evidence must not enter M2\n"
        )
        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [
                    self._origin(status="supported", source_id="SRC-EN-TEST")
                ],
            },
            research_sources_text=source_text,
            accepted_dossier_stages=("M2",),
        )
        self.assertIn(
            "must not use an English-language source",
            "\n".join(report["errors"]),
        )

    def test_source_question_and_resolution_require_real_m1_issue_links(self) -> None:
        report = self._validate(
            tables={
                "items": [
                    self._item(
                        source_status="resolved",
                        alignment_issue_ids="ISSUE-FAKE",
                        notes="Purported resolution without a real M1 link.",
                    )
                ]
            }
        )
        joined = "\n".join(report["errors"])
        self.assertIn("unknown alignment issue", joined)
        self.assertIn("lacks a valid resolved link", joined)

    def test_research_source_registry_has_an_exact_schema(self) -> None:
        report = self._validate(
            research_sources_text="source_id\nSRC-FAKE\n",
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "header does not match the research-source contract",
            "\n".join(report["errors"]),
        )

    def test_chinese_scripture_edition_is_an_honest_primary_source_kind(self) -> None:
        source_text = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        source_text += (
            "SRC-SCRIPTURE-TEST\tprimary-source\tzh\tscripture-edition\tprimary\t"
            "中文经文版本\t版本提供者\t卷章定位\t2026-08-10\t"
            "test-only\tA specific Chinese textual edition, not a critical edition.\n"
        )
        report = self._validate(research_sources_text=source_text)
        self.assertNotIn(
            "tier/source_kind/authority_level combination is invalid",
            "\n".join(report["errors"]),
        )

        bad_source_text = source_text.replace(
            "SRC-SCRIPTURE-TEST\tprimary-source\tzh\tscripture-edition\tprimary",
            "SRC-SCRIPTURE-TEST\tauthoritative-reference\tzh\tscripture-edition\tinstitutional",
        )
        bad_report = self._validate(research_sources_text=bad_source_text)
        self.assertIn(
            "tier/source_kind/authority_level combination is invalid",
            "\n".join(bad_report["errors"]),
        )

    def test_scholarly_journal_reference_need_not_assert_peer_review(self) -> None:
        source_text = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        source_text += (
            "SRC-SCHOLARLY-JOURNAL-TEST\tauthoritative-reference\ten\tjournal-article\tscholarly\t"
            "Scholarly journal reference\tTest journal\tarticle or review locator\t2026-10-18\t"
            "Bounded wording evidence only\tNo verified peer-review or full-book claim.\n"
        )
        report = self._validate(research_sources_text=source_text)
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertFalse(report["english_naming_complete"])

    def test_scholarly_journal_reference_does_not_relax_authority_or_scripture(self) -> None:
        base = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        for tier, kind, authority in (
            ("authoritative-reference", "journal-article", "institutional"),
            ("authoritative-reference", "journal-article", "primary"),
            ("authoritative-reference", "journal-article", "project-only"),
            ("primary-source", "journal-article", "primary"),
            ("authoritative-reference", "scripture-edition", "scholarly"),
        ):
            source_text = base + (
                f"SRC-BAD-JOURNAL-TEST\t{tier}\ten\t{kind}\t{authority}\t"
                "Test reference\tTest publisher\tlocator\t2026-10-18\t"
                "test only\tNo literary approval.\n"
            )
            with self.subTest(tier=tier, kind=kind, authority=authority):
                report = self._validate(research_sources_text=source_text)
                self.assertIn("tier/source_kind/authority_level combination is invalid", "\n".join(report["errors"]))

    def test_scholarly_journal_metadata_does_not_complete_literary_acceptance(self) -> None:
        source_text = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
        source_text += (
            "SRC-SCHOLARLY-JOURNAL-TEST\tauthoritative-reference\ten\tjournal-article\tscholarly\t"
            "Scholarly journal reference\tTest journal\tarticle locator\t2026-10-18\t"
            "Bounded evidence only\tNo automatic naming approval.\n"
        )
        report = self._validate(
            manifest=self._manifest(inventory_frozen=True, chinese_research_complete=True, english_naming_complete=True),
            tables={
                "items": [self._item(research_status="approved")],
                "chinese-origins": [self._origin()],
                "english-precedents": [self._precedent(source_id="SRC-SCHOLARLY-JOURNAL-TEST", status="verified", evidence_type="attested")],
                "rendering-candidates": [self._rendering(status="approved")],
            },
            research_sources_text=source_text,
        )
        self.assertFalse(report["valid"])
        self.assertFalse(report["english_naming_complete"])
        self.assertIn("accepted M3 Codex dossier", "\n".join(report["errors"]))
        self.assertNotIn("tier/source_kind/authority_level combination is invalid", "\n".join(report["errors"]))

    def test_m2_receipt_assembler_validates_then_merges_a_complete_chain(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-receipts-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, rows = self._receipt_chain(
                directory,
                serial=300,
                stage="M2",
                scope_id="M2-N1-0001",
                subject_sha256="A" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )

            report = pipeline.assemble_m2_task_receipts(
                candidate_path, registry_path=registry_path
            )

            self.assertTrue(report["valid"], report["errors"])
            self.assertEqual(report["receipt_count"], 3)
            self.assertEqual(
                registry_path.read_text(encoding="utf-8"),
                candidate_path.read_text(encoding="utf-8"),
            )

    def test_m2_formal_chain_rejects_case_varied_staging_paths(self) -> None:
        self.assertTrue(
            pipeline._receipt_output_path_is_staging(
                "data/nomenclature/staging/example.json"
            )
        )
        self.assertTrue(
            pipeline._receipt_output_path_is_staging(
                "data/nomenclature/Staging/example.json"
            )
        )
        self.assertTrue(
            pipeline._receipt_output_path_is_staging("build/staging/example.json")
        )
        self.assertFalse(
            pipeline._receipt_output_path_is_staging(
                "data/nomenclature/batches/example.json"
            )
        )

    def test_n0_coverage_validator_uses_explicit_receipt_registry(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-n0-receipt-path-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            coverage_path = directory / "n0-inventory-coverage.tsv"
            coverage_path.write_text(
                "\t".join(pipeline.N0_INVENTORY_HEADER) + "\n",
                encoding="utf-8",
            )
            receipt_path = directory / "candidate-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            receipt_report = {
                "valid": False,
                "errors": ["explicit candidate registry sentinel"],
            }

            with mock.patch.object(
                pipeline,
                "validate_task_receipts",
                return_value=receipt_report,
            ) as validate_receipts:
                report = pipeline.validate_n0_inventory_coverage(
                    self.corpus,
                    {},
                    coverage_path=coverage_path,
                    receipt_path=receipt_path,
                )

            validate_receipts.assert_called_once_with(receipt_path)
            self.assertIn(
                "Codex task receipts: explicit candidate registry sentinel",
                report["errors"],
            )

    def test_m2_receipt_assembler_refuses_overwrite_without_registry_write(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-receipt-overwrite-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, rows = self._receipt_chain(
                directory,
                serial=301,
                stage="M2",
                scope_id="M2-N1-0001",
                subject_sha256="B" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, [rows[0]]),
                encoding="utf-8",
            )
            before = registry_path.read_bytes()

            with self.assertRaisesRegex(pipeline.PipelineError, "overwrite IDs"):
                pipeline.assemble_m2_task_receipts(
                    candidate_path, registry_path=registry_path
                )

            self.assertEqual(registry_path.read_bytes(), before)

    def test_m2_receipt_assembler_preflights_exact_batch_artifacts_before_write(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-receipt-preflight-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, rows = self._receipt_chain(
                directory,
                serial=304,
                stage="M2",
                scope_id="M2-N1-0001",
                subject_sha256="D" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            before = registry_path.read_bytes()

            with (
                mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", registry_path),
                mock.patch.object(
                    pipeline,
                    "_preflight_m2_accepted_batch_bundle",
                    side_effect=pipeline.PipelineError("exact artifact preflight failed"),
                ) as preflight,
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "exact artifact preflight failed"
                ):
                    pipeline.assemble_m2_task_receipts(
                        candidate_path, registry_path=registry_path
                    )

            preflight.assert_called_once()
            self.assertEqual(registry_path.read_bytes(), before)

    def test_m2_receipt_assembler_preflights_project_subject_before_write(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-project-preflight-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, rows = self._receipt_chain(
                directory,
                serial=305,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="E" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            before = registry_path.read_bytes()

            with (
                mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", registry_path),
                mock.patch.object(
                    pipeline,
                    "_preflight_m2_project_receipts",
                    side_effect=pipeline.PipelineError("PROJECT subject preflight failed"),
                ) as preflight,
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "PROJECT subject preflight failed"
                ):
                    pipeline.assemble_m2_task_receipts(
                        candidate_path, registry_path=registry_path
                    )

            preflight.assert_called_once()
            self.assertEqual(registry_path.read_bytes(), before)

    def test_m2_receipt_assembler_refuses_two_accepted_chains_for_one_scope(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-receipt-double-accept-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, first_chain = self._receipt_chain(
                directory,
                serial=302,
                stage="M2",
                scope_id="M2-N1-0001",
                subject_sha256="C" * 64,
            )
            _, second_chain = self._receipt_chain(
                directory,
                serial=303,
                stage="M2",
                scope_id="M2-N1-0001",
                subject_sha256="C" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*first_chain, *second_chain],
                ),
                encoding="utf-8",
            )
            before = registry_path.read_bytes()

            with self.assertRaisesRegex(
                pipeline.PipelineError, "multiple active accepted adjudications"
            ):
                pipeline.assemble_m2_task_receipts(
                    candidate_path, registry_path=registry_path
                )

            self.assertEqual(registry_path.read_bytes(), before)

    def test_m2_repair_registry_lifecycle_closes_and_replaces_a_whole_chain(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-registry-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, old_chain = self._receipt_chain(
                directory,
                serial=306,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="A" * 64,
            )
            _, replacement_chain = self._receipt_chain(
                directory,
                serial=307,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="B" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, old_chain),
                encoding="utf-8",
            )
            lifecycle_chain = copy.deepcopy(old_chain)
            for row in lifecycle_chain:
                row["status"] = "stale"
                row["notes"] = (
                    "Stale after a later Chinese-only full-text omission was established."
                )
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*lifecycle_chain, *replacement_chain],
                ),
                encoding="utf-8",
            )

            result = pipeline._prepare_m2_repair_registry(
                candidate_path, registry_path=registry_path
            )

            self.assertEqual(len(result["lifecycle_ids"]), 3)
            self.assertEqual(len(result["new_ids"]), 3)
            self.assertEqual(result["lifecycle_scopes"], {"PROJECT"})
            self.assertEqual(result["new_scopes"], {"PROJECT"})
            self.assertTrue(result["receipt_report"]["valid"])

    def test_m2_repair_stale_prestate_resolves_exact_integrity_reopen(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-stale-prestate-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            project_meta, project_chain = self._receipt_chain(
                directory,
                serial=320,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="A" * 64,
            )
            _, package_chain = self._receipt_chain(
                directory,
                serial=321,
                stage="M2",
                scope_id="M2-N1-TEST-REOPEN",
                subject_sha256="B" * 64,
            )
            _, reopen_chain = self._receipt_chain(
                directory,
                serial=322,
                stage="M3",
                scope_id="PROJECT-M3-INTEGRITY",
                subject_sha256="C" * 64,
            )
            reopen_id = reopen_chain[2]["receipt_id"]
            for row in (*project_chain, *package_chain):
                row["status"] = "stale"
                row["notes"] = f"Lifecycle-close authorized by {reopen_id}."
            project_chain[0]["input_sha256"] = "D" * 64
            reopen_chain[0]["created_at"] = "2026-08-09T00:04:00Z"
            reopen_chain[1]["created_at"] = "2026-08-09T00:05:00Z"
            reopen_chain[2]["created_at"] = "2026-08-09T00:06:00Z"
            reopen_chain[2]["status"] = "rework-required"
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*project_chain, *package_chain, *reopen_chain],
                ),
                encoding="utf-8",
            )
            receipts = pipeline.validate_task_receipts(receipt_path)
            self.assertTrue(receipts["valid"], receipts["errors"])
            snapshot = {
                "schema_version": 1,
                "status": "stale",
                "source_critical_sha256": self.critical_sha256,
                "chinese_projection_sha256": "D" * 64,
                "scope_count": 1,
                "item_count": 1,
                **project_meta,
                "captured_at": "2026-08-09T00:03:00Z",
                "notes": f"Captured projection reopened by {reopen_id}.",
            }
            snapshot_path = directory / "snapshot.json"
            snapshot_path.write_text(
                json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            snapshot_report = pipeline.validate_m2_nomenclature_snapshot(
                {},
                self.critical_sha256,
                snapshot_path=snapshot_path,
                receipt_path=receipt_path,
            )

            result = pipeline._m2_repair_stale_prestate(
                snapshot,
                snapshot_report,
                receipts,
                self.critical_sha256,
            )

            self.assertEqual(result["reopen_adjudication_receipt_id"], reopen_id)
            self.assertEqual(
                result["preclosed_scopes"],
                {"PROJECT", "M2-N1-TEST-REOPEN"},
            )
            self.assertEqual(
                result["preclosed_chains"]["PROJECT"],
                frozenset(row["receipt_id"] for row in project_chain),
            )

            not_started = {
                **snapshot,
                "status": "not-started",
                "source_critical_sha256": None,
                "chinese_projection_sha256": None,
                "scope_count": 0,
                "item_count": 0,
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "captured_at": None,
                "notes": "",
            }
            not_started_path = directory / "not-started.json"
            not_started_path.write_text(
                json.dumps(not_started, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            not_started_report = pipeline.validate_m2_nomenclature_snapshot(
                {},
                self.critical_sha256,
                snapshot_path=not_started_path,
                receipt_path=receipt_path,
            )
            with self.assertRaisesRegex(
                pipeline.PipelineError, "explicitly stale formerly captured"
            ):
                pipeline._m2_repair_stale_prestate(
                    not_started,
                    not_started_report,
                    receipts,
                    self.critical_sha256,
                )

            invalid = {**snapshot, "producer_receipt_id": "not-a-receipt"}
            invalid_path = directory / "invalid.json"
            invalid_path.write_text(
                json.dumps(invalid, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            invalid_report = pipeline.validate_m2_nomenclature_snapshot(
                {},
                self.critical_sha256,
                snapshot_path=invalid_path,
                receipt_path=receipt_path,
            )
            with self.assertRaisesRegex(
                pipeline.PipelineError, "structurally valid M2 snapshot"
            ):
                pipeline._m2_repair_stale_prestate(
                    invalid,
                    invalid_report,
                    receipts,
                    self.critical_sha256,
                )

    def test_m2_accidental_prewrite_manifest_is_artifact_locked(self) -> None:
        path = pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH
        self.assertTrue(path.is_file())
        self.assertEqual(
            pipeline.sha256_bytes(path.read_bytes()),
            pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
        )
        document = pipeline.load_json(path)
        self.assertEqual(
            document["incident_id"],
            pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_ID,
        )
        self.assertEqual(document["schema_version"], 2)
        transitions = document["transition_exceptions"]
        self.assertTrue(transitions)
        self.assertEqual(
            len(transitions),
            len(
                {
                    (
                        row["table"],
                        row["row_id"],
                        row.get("field") or row.get("action"),
                    )
                    for row in transitions
                }
            ),
        )
        self.assertEqual(
            document["incident_continuation"],
            pipeline.load_json(
                ROOT
                / "data"
                / "governance"
                / "incidents"
                / "M2-ACCIDENTAL-PREWRITE-20260828-audit.json"
            )["incident_continuation"],
        )
        self.assertEqual(len(document["leaked_formal_bundle"]["files"]), 10)
        recovery = document["required_recovery"]
        self.assertGreater(recovery["n0_batch_count"], 0)
        self.assertGreater(recovery["n1_batch_count"], 0)
        self.assertEqual(
            recovery["batch_count"],
            recovery["n0_batch_count"] + recovery["n1_batch_count"],
        )
        self.assertEqual(
            recovery["scope_count_including_project"],
            recovery["batch_count"] + 1,
        )
        self.assertEqual(
            recovery["new_receipt_count"],
            recovery["batch_count"] * 3 + 3,
        )
        first_project_receipt = recovery["batch_count"] * 3 + 1
        self.assertEqual(
            recovery["project_receipt_ids"],
            [
                f"RCP-20260828-{number:04d}"
                for number in range(
                    first_project_receipt, first_project_receipt + 3
                )
            ],
        )

    def test_m2_accidental_prewrite_continuation_is_artifact_locked(self) -> None:
        path = pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH
        self.assertTrue(path.is_file())
        self.assertEqual(
            pipeline.sha256_bytes(path.read_bytes()),
            pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256,
        )
        document = pipeline.load_json(path)
        self.assertEqual(
            document["continuation_id"],
            pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_ID,
        )
        self.assertEqual(
            document["predecessor_incident"],
            {
                "incident_id": pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_ID,
                "path": pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(
                    ROOT
                ).as_posix(),
                "sha256": pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
            },
        )
        m1 = document["m1_relock_authority"]
        self.assertEqual(len(m1["artifact_lock_transitions"]), 5)
        self.assertEqual(len(m1["accepted_batch_chains"]), 14)
        self.assertEqual(len(m1["stale_predecessor_receipt_ids"]), 42)
        plan = document["frozen_recovery_plan"]
        self.assertEqual(
            (plan["n0_batch_count"], plan["n1_batch_count"]),
            (139, 167),
        )
        self.assertEqual(plan["new_receipt_count"], 921)

    def test_m2_repair_requires_continuation_not_predecessor_alone(self) -> None:
        with self.assertRaisesRegex(
            pipeline.PipelineError, "predecessor-plus-continuation"
        ):
            pipeline._resolve_m2_repair_prestate(
                {"valid": False, "errors": ["synthetic invalid projection"]},
                self.critical_sha256,
                corpus=self.corpus,
                accidental_prewrite_recovery_manifest=(
                    pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH
                ),
            )

    def test_m2_repair_continuation_rejects_any_second_active_lock_drift(self) -> None:
        states = {
            decision_name: "verified"
            for decision_name in pipeline.REQUIRED_EDITORIAL_DECISIONS
        }
        states["full_text_alignment_completed"] = "drifted"
        states["target_language_confirmed"] = "drifted"
        with mock.patch.object(
            pipeline,
            "validate_gate_artifact_locks",
            return_value={"states": states},
        ):
            with self.assertRaisesRegex(
                pipeline.PipelineError, "permits only the exact active M1 lock drift"
            ):
                pipeline._resolve_m2_repair_prestate(
                    {"valid": False, "errors": ["synthetic invalid projection"]},
                    self.critical_sha256,
                    corpus=self.corpus,
                    accidental_prewrite_recovery_manifest=(
                        pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH
                    ),
                )

    def test_m2_accidental_prewrite_rejects_unrecorded_manifest_path(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-unrecorded-incident-", dir=ROOT / "data"
        ) as temporary:
            path = Path(temporary) / "incident.json"
            path.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(
                pipeline.PipelineError, "only the recorded incident path"
            ):
                pipeline._validate_m2_accidental_prewrite_incident(
                    path,
                    {"valid": False, "errors": []},
                    self.critical_sha256,
                )

    def test_m2_repair_prestate_keeps_ordinary_invalid_projection_strict(self) -> None:
        verified_locks = {
            "states": {
                decision_name: "verified"
                for decision_name in pipeline.REQUIRED_EDITORIAL_DECISIONS
            }
        }
        with mock.patch.object(
            pipeline,
            "validate_gate_artifact_locks",
            return_value=verified_locks,
        ):
            with self.assertRaisesRegex(
                pipeline.PipelineError, "structurally valid current nomenclature"
            ):
                pipeline._resolve_m2_repair_prestate(
                    {"valid": False, "errors": ["synthetic invalid projection"]},
                    self.critical_sha256,
                )

    def test_m2_repair_registry_replaces_preclosed_scopes_and_allows_new_candidate_scopes(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-preclosed-registry-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, old_project = self._receipt_chain(
                directory,
                serial=323,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="A" * 64,
            )
            _, old_package = self._receipt_chain(
                directory,
                serial=324,
                stage="M2",
                scope_id="M2-N1-TEST-REOPEN",
                subject_sha256="B" * 64,
            )
            _, active_n0 = self._receipt_chain(
                directory,
                serial=328,
                stage="M2",
                scope_id="M2-N0-V01-01",
                subject_sha256="F" * 64,
            )
            for row in (*old_project, *old_package):
                row["status"] = "stale"
                row["notes"] = "Legally preclosed historical chain."
            official_rows = [*old_project, *old_package, *active_n0]
            registry_path = directory / "official.tsv"
            registry_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER, official_rows
                ),
                encoding="utf-8",
            )
            _, new_project = self._receipt_chain(
                directory,
                serial=325,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="C" * 64,
            )
            _, new_package = self._receipt_chain(
                directory,
                serial=326,
                stage="M2",
                scope_id="M2-N1-TEST-REOPEN",
                subject_sha256="D" * 64,
            )
            candidate_path = directory / "candidate.tsv"
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*official_rows, *new_project, *new_package],
                ),
                encoding="utf-8",
            )
            preclosed = {
                "PROJECT": frozenset(row["receipt_id"] for row in old_project),
                "M2-N1-TEST-REOPEN": frozenset(
                    row["receipt_id"] for row in old_package
                ),
            }

            result = pipeline._prepare_m2_repair_registry(
                candidate_path,
                registry_path=registry_path,
                preclosed_chains=preclosed,
            )

            self.assertEqual(result["lifecycle_ids"], set())
            self.assertEqual(result["preclosed_scopes"], set(preclosed))
            self.assertEqual(result["new_scopes"], set(preclosed))

            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*official_rows, *new_project],
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                pipeline.PipelineError, "replace every lifecycle-closed scope"
            ):
                pipeline._prepare_m2_repair_registry(
                    candidate_path,
                    registry_path=registry_path,
                    preclosed_chains=preclosed,
                )

            lifecycle_closed_n0 = copy.deepcopy(active_n0)
            for row in lifecycle_closed_n0:
                row["status"] = "stale"
                row["notes"] = "Lifecycle-closed by the bounded M2 repair."
            _, replacement_n0 = self._receipt_chain(
                directory,
                serial=329,
                stage="M2",
                scope_id="M2-N0-V01-01",
                subject_sha256="F" * 64,
            )
            mixed_prefix = [*old_project, *old_package, *lifecycle_closed_n0]
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [
                        *mixed_prefix,
                        *new_project,
                        *new_package,
                        *replacement_n0,
                    ],
                ),
                encoding="utf-8",
            )
            mixed = pipeline._prepare_m2_repair_registry(
                candidate_path,
                registry_path=registry_path,
                preclosed_chains=preclosed,
            )
            self.assertEqual(
                mixed["lifecycle_ids"],
                {row["receipt_id"] for row in active_n0},
            )
            self.assertEqual(
                mixed["new_scopes"],
                {"PROJECT", "M2-N1-TEST-REOPEN", "M2-N0-V01-01"},
            )

            _, newly_discovered = self._receipt_chain(
                directory,
                serial=327,
                stage="M2",
                scope_id="M2-N1-NEW",
                subject_sha256="E" * 64,
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [
                        *official_rows,
                        *new_project,
                        *new_package,
                        *newly_discovered,
                    ],
                ),
                encoding="utf-8",
            )
            expanded = pipeline._prepare_m2_repair_registry(
                candidate_path,
                registry_path=registry_path,
                preclosed_chains=preclosed,
            )
            self.assertEqual(expanded["lifecycle_ids"], set())
            self.assertEqual(expanded["preclosed_scopes"], set(preclosed))
            self.assertEqual(
                expanded["new_scopes"],
                {"PROJECT", "M2-N1-TEST-REOPEN", "M2-N1-NEW"},
            )

    def test_m2_repair_registry_refuses_partial_chain_lifecycle_transition(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-partial-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, old_chain = self._receipt_chain(
                directory,
                serial=308,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="C" * 64,
            )
            _, replacement_chain = self._receipt_chain(
                directory,
                serial=309,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="D" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, old_chain),
                encoding="utf-8",
            )
            partial_chain = copy.deepcopy(old_chain)
            partial_chain[2]["status"] = "stale"
            partial_chain[2]["notes"] = "Stale after an established upstream omission."
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*partial_chain, *replacement_chain],
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                pipeline.PipelineError, "lifecycle status must agree across receipt edge"
            ):
                pipeline._prepare_m2_repair_registry(
                    candidate_path, registry_path=registry_path
                )

    def test_m2_repair_registry_refuses_existing_provenance_mutation(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-provenance-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, old_chain = self._receipt_chain(
                directory,
                serial=310,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="E" * 64,
            )
            _, replacement_chain = self._receipt_chain(
                directory,
                serial=311,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256="F" * 64,
            )
            registry_path = directory / "official.tsv"
            candidate_path = directory / "candidate.tsv"
            registry_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, old_chain),
                encoding="utf-8",
            )
            mutated_chain = copy.deepcopy(old_chain)
            for row in mutated_chain:
                row["status"] = "superseded"
                row["notes"] = "Superseded by a complete Chinese-only replacement."
            mutated_chain[0]["output_sha256"] = "0" * 64
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.TASK_RECEIPT_HEADER,
                    [*mutated_chain, *replacement_chain],
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                pipeline.PipelineError, "may not mutate receipt.*output_sha256"
            ):
                pipeline._prepare_m2_repair_registry(
                    candidate_path, registry_path=registry_path
                )

    def test_m2_repair_detects_active_staging_receipt_artifacts(self) -> None:
        report = {
            "by_id": {
                "active": {
                    "stage": "M2",
                    "status": "completed",
                    "output_path": "data/nomenclature/staging/m2/producer.json",
                },
                "historical": {
                    "stage": "M2",
                    "status": "superseded",
                    "output_path": "data/nomenclature/staging/m2/old.json",
                },
                "other-stage": {
                    "stage": "M3",
                    "status": "completed",
                    "output_path": "data/nomenclature/staging/m3/producer.json",
                },
                "formal": {
                    "stage": "M2",
                    "status": "accepted",
                    "output_path": "data/nomenclature/batches/formal.json",
                },
            }
        }

        self.assertEqual(
            pipeline._m2_repair_active_staging_paths(report),
            ["data/nomenclature/staging/m2/producer.json"],
        )

    def test_m2_repair_forbids_m3_owner_change_and_silent_deprecation(self) -> None:
        current = self._item(
            research_status="zh-reviewed", canonical_owner_id="TERM-0001"
        )
        changed_owner = copy.deepcopy(current)
        changed_owner["canonical_owner_id"] = "TERM-0002"
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not change canonical_owner_id"
        ):
            pipeline._validate_m2_repair_item_transition(
                [current], [changed_owner]
            )

        deprecated = copy.deepcopy(current)
        deprecated["research_status"] = "deprecated"
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not silently deprecate"
        ):
            pipeline._validate_m2_repair_item_transition([current], [deprecated])

    def test_m2_repair_owner_clear_requires_an_explicit_recovery_exception(self) -> None:
        current = self._item(
            research_status="rendering-review",
            canonical_owner_id="TERM-0001",
        )
        cleared = copy.deepcopy(current)
        cleared["canonical_owner_id"] = ""

        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not change canonical_owner_id"
        ):
            pipeline._validate_m2_repair_item_transition([current], [cleared])

        pipeline._validate_m2_repair_item_transition(
            [current],
            [cleared],
            allowed_owner_clears={current["item_id"]},
        )

        reassigned = copy.deepcopy(current)
        reassigned["canonical_owner_id"] = "TERM-0002"
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not change canonical_owner_id"
        ):
            pipeline._validate_m2_repair_item_transition(
                [current],
                [reassigned],
                allowed_owner_clears={current["item_id"]},
            )

    def test_m2_owner_clear_classifier_rejects_unexplained_clear(self) -> None:
        current = self._item(
            kind="organization", canonical_owner_id="ENT-0001"
        )
        candidate = copy.deepcopy(current)
        candidate["canonical_owner_id"] = ""
        with self.assertRaisesRegex(pipeline.PipelineError, "unexplained=.*NOM-000001"):
            pipeline._classify_m2_governed_owner_clears(
                [current], [candidate],
                final_n1_ledger={current["item_id"]: {
                    "zh_form": current["zh_form"], "kind": current["kind"],
                    "context_anchor": current["context_anchor"],
                }},
                retirement_ledger={}, incident_owner_clear_ids=set(),
                owner_categories={"ENT-0001": "organization"},
            )

    def test_m2_owner_clear_classifier_rejects_legacy_terminal_hardcodes(self) -> None:
        for item_id in ("NOM-000513", "NOM-000607", "NOM-000927"):
            with self.subTest(item_id=item_id):
                current = self._item(
                    item_id=item_id, kind="organization",
                    canonical_owner_id="ENT-0001",
                )
                candidate = copy.deepcopy(current)
                candidate["canonical_owner_id"] = ""
                with self.assertRaisesRegex(
                    pipeline.PipelineError, f"unexplained=.*{item_id}"
                ):
                    pipeline._classify_m2_governed_owner_clears(
                        [current], [candidate],
                        final_n1_ledger={item_id: {
                            "zh_form": current["zh_form"],
                            "kind": current["kind"],
                            "context_anchor": current["context_anchor"],
                        }},
                        retirement_ledger={},
                        incident_owner_clear_ids=set(),
                        owner_categories={"ENT-0001": "organization"},
                    )

    def test_m2_owner_clear_classifier_retains_anchor_only_changes(self) -> None:
        for item_id in (
            "NOM-000513", "NOM-000607", "NOM-000927", "NOM-001038"
        ):
            with self.subTest(item_id=item_id):
                current = self._item(
                    item_id=item_id, kind="organization",
                    context_anchor="SU-000001-P0001",
                    canonical_owner_id="ENT-0001",
                )
                locked = {
                    "zh_form": current["zh_form"], "kind": current["kind"],
                    "context_anchor": "SU-000001-P0002",
                }
                projected = copy.deepcopy(current)
                projected["context_anchor"] = locked["context_anchor"]
                result = pipeline._classify_m2_governed_owner_clears(
                    [current], [projected],
                    final_n1_ledger={item_id: locked},
                    retirement_ledger={}, incident_owner_clear_ids=set(),
                    owner_categories={"ENT-0001": "organization"},
                )
                self.assertEqual(result["actual"], set())
                cleared = copy.deepcopy(projected)
                cleared["canonical_owner_id"] = ""
                with self.assertRaisesRegex(
                    pipeline.PipelineError, f"unexplained=.*{item_id}"
                ):
                    pipeline._classify_m2_governed_owner_clears(
                        [current], [cleared],
                        final_n1_ledger={item_id: locked},
                        retirement_ledger={}, incident_owner_clear_ids=set(),
                        owner_categories={"ENT-0001": "organization"},
                    )

    def test_m2_owner_clear_classifier_requires_every_governed_clear(self) -> None:
        current = self._item(
            kind="organization", canonical_owner_id="ENT-0001"
        )
        locked = {
            "zh_form": current["zh_form"], "kind": "person-name",
            "context_anchor": current["context_anchor"],
        }
        projected_without_clear = copy.deepcopy(current)
        projected_without_clear["kind"] = locked["kind"]
        with self.assertRaisesRegex(pipeline.PipelineError, "missing=.*NOM-000001"):
            pipeline._classify_m2_governed_owner_clears(
                [current], [projected_without_clear],
                final_n1_ledger={current["item_id"]: locked},
                retirement_ledger={}, incident_owner_clear_ids=set(),
                owner_categories={"ENT-0001": "organization"},
            )

    def test_m2_owner_clear_classifier_accepts_locked_identity_change(self) -> None:
        current = self._item(
            kind="organization", canonical_owner_id="ENT-0001"
        )
        candidate = copy.deepcopy(current)
        candidate.update(kind="person-name", canonical_owner_id="")
        result = pipeline._classify_m2_governed_owner_clears(
            [current], [candidate],
            final_n1_ledger={current["item_id"]: {
                "zh_form": current["zh_form"], "kind": "person-name",
                "context_anchor": current["context_anchor"],
            }},
            retirement_ledger={}, incident_owner_clear_ids=set(),
            owner_categories={"ENT-0001": "organization"},
        )
        self.assertEqual(result["actual"], {current["item_id"]})

    def test_m2_owner_clear_classifier_rejects_unprojected_forged_ledger(self) -> None:
        current = self._item(
            kind="organization", canonical_owner_id="ENT-0001"
        )
        candidate = copy.deepcopy(current)
        candidate["canonical_owner_id"] = ""
        with self.assertRaisesRegex(
            pipeline.PipelineError, "authority is not exactly projected"
        ):
            pipeline._classify_m2_governed_owner_clears(
                [current], [candidate],
                final_n1_ledger={current["item_id"]: {
                    "zh_form": current["zh_form"], "kind": "person-name",
                    "context_anchor": current["context_anchor"],
                }},
                retirement_ledger={}, incident_owner_clear_ids=set(),
                owner_categories={"ENT-0001": "organization"},
            )

    def test_m2_owner_clear_classifier_locks_retirement_surfaces_and_direct_ids(self) -> None:
        current_retired = self._item(
            item_id="NOM-000001",
            zh_form="retired-source",
            kind="material",
            research_status="rendering-review",
            canonical_owner_id="TERM-0001",
        )
        candidate_retired = copy.deepcopy(current_retired)
        candidate_retired.update(
            research_status="deprecated", canonical_owner_id=""
        )
        current_target = self._item(
            item_id="NOM-000002", zh_form="active-target", kind="artifact"
        )
        candidate_target = copy.deepcopy(current_target)
        active_ledger = {
            current_target["item_id"]: {
                "zh_form": current_target["zh_form"],
                "kind": current_target["kind"],
                "context_anchor": current_target["context_anchor"],
            }
        }
        merge_decision = {
            "zh_form": current_retired["zh_form"],
            "disposition": "merge",
            "target_item_id": current_target["item_id"],
            "target_zh_form": current_target["zh_form"],
        }
        classifier_args = {
            "final_n1_ledger": active_ledger,
            "incident_owner_clear_ids": set(),
            "owner_categories": {"TERM-0001": "term"},
        }
        merged = pipeline._classify_m2_governed_owner_clears(
            [current_retired, current_target],
            [candidate_retired, candidate_target],
            retirement_ledger={current_retired["item_id"]: merge_decision},
            **classifier_args,
        )
        self.assertEqual(merged["producer_direct_retirement"], set())

        source_drift = {**merge_decision, "zh_form": "forged-source"}
        with self.assertRaisesRegex(
            pipeline.PipelineError, "retirement owner-clear source identity drift"
        ):
            pipeline._classify_m2_governed_owner_clears(
                [current_retired, current_target],
                [candidate_retired, candidate_target],
                retirement_ledger={current_retired["item_id"]: source_drift},
                **classifier_args,
            )

        target_drift = {**merge_decision, "target_zh_form": "forged-target"}
        with self.assertRaisesRegex(
            pipeline.PipelineError, "retirement merge topology drift"
        ):
            pipeline._classify_m2_governed_owner_clears(
                [current_retired, current_target],
                [candidate_retired, candidate_target],
                retirement_ledger={current_retired["item_id"]: target_drift},
                **classifier_args,
            )

        direct_decision = {
            **merge_decision,
            "disposition": "retire-no-independent-surface",
            "target_item_id": "",
            "target_zh_form": "",
        }
        direct = pipeline._classify_m2_governed_owner_clears(
            [current_retired, current_target],
            [candidate_retired, candidate_target],
            retirement_ledger={current_retired["item_id"]: direct_decision},
            **classifier_args,
        )
        self.assertEqual(
            direct["producer_direct_retirement"], {current_retired["item_id"]}
        )
        pipeline._validate_m2_repair_item_transition(
            [current_retired, current_target],
            [candidate_retired, candidate_target],
            allowed_merge_deprecations=direct["producer_direct_retirement"],
            allowed_owner_clears=direct["actual"],
        )

        malformed_direct = {**direct_decision, "target_zh_form": "forged-target"}
        with self.assertRaisesRegex(
            pipeline.PipelineError, "direct retirement topology drift"
        ):
            pipeline._classify_m2_governed_owner_clears(
                [current_retired, current_target],
                [candidate_retired, candidate_target],
                retirement_ledger={current_retired["item_id"]: malformed_direct},
                **classifier_args,
            )

    def test_m2_inherited_incident_owner_clears_select_only_unchanged_subjects(self) -> None:
        rows = []
        for number in range(13):
            rows.append({
                "table": "items", "row_id": f"NOM-{number + 1:06d}",
                "field": "canonical_owner_id", "from": "TERM-0001", "to": "",
                "m2_subject_changed": number >= 3,
            })
        transitions = pipeline._m2_inherited_incident_owner_clear_transitions(
            {"transition_exceptions": rows}
        )
        self.assertEqual(
            set(transitions), {"NOM-000001", "NOM-000002", "NOM-000003"}
        )

    def test_m2_owner_clear_authority_rejects_missing_producer_adoption(self) -> None:
        with mock.patch.object(
            pipeline._m2_recall_projection,
            "producer_adoption_root_lock",
            side_effect=ValueError("missing producer adoption"),
        ):
            with self.assertRaisesRegex(
                pipeline.PipelineError, "trusted strict projection validation"
            ):
                pipeline._load_m2_owner_clear_authorities(
                    {"receipt_report": {"by_id": {}}, "new_ids": set()}
                )

    def test_m2_owner_clear_authority_never_executes_candidate_loader(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            marker = root / "candidate-loader-executed"
            fake_loader = root / "recall_projection_loader.py"
            fake_loader.write_text(
                "from pathlib import Path\n"
                f"Path({str(marker)!r}).write_text('executed')\n"
                "def producer_adoption_root_lock(): return {}\n",
                encoding="utf-8",
            )
            with (
                mock.patch.object(pipeline, "ROOT", root),
                mock.patch.object(
                    pipeline._m2_recall_projection,
                    "producer_adoption_root_lock",
                    side_effect=ValueError("trusted rejection"),
                ),
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "trusted strict projection validation"
                ):
                    pipeline._load_m2_owner_clear_authorities(
                        {"receipt_report": {"by_id": {}}, "new_ids": set()}
                    )
            self.assertFalse(marker.exists())

    def test_m2_owner_clear_authority_rejects_n0_chain_without_root_lock(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest_rel = (
                "data/nomenclature/discovery/"
                "m2-recall-mechanical-projection/manifest.json"
            )
            adoption_rel = (
                "data/nomenclature/discovery/"
                "m2-recall-mechanical-projection-producer-adoption.json"
            )
            manifest = root / manifest_rel
            manifest.parent.mkdir(parents=True)
            manifest.write_text("{}\n", encoding="utf-8")
            manifest_sha = pipeline.sha256_bytes(manifest.read_bytes())
            adoption = root / adoption_rel
            adoption.write_text(json.dumps({
                "producer_task_id": "/root/m2_178_200_close_read",
                "status": "producer-reviewed",
                "projection_manifest_path": manifest_rel,
                "projection_manifest_sha256": manifest_sha,
            }) + "\n", encoding="utf-8")
            lock = {
                "projection_manifest_path": manifest_rel,
                "projection_manifest_sha256": manifest_sha,
                "producer_adoption_path": adoption_rel,
                "producer_adoption_sha256": pipeline.sha256_bytes(
                    adoption.read_bytes()
                ),
            }
            rows = {}
            for receipt_id, role, parent in (
                ("R1", "producer", ""),
                ("R2", "counter-reviewer", "R1"),
                ("R3", "adjudicator", "R2"),
            ):
                path = root / f"{receipt_id}.json"
                payload = {
                    "recall_projection_root_lock": lock
                    if role != "counter-reviewer"
                    else None
                }
                if role == "producer":
                    payload.update(
                        producer_receipt_id=receipt_id,
                        producer_task_id="/root/m2_178_200_close_read",
                        batch_id="M2-N0-V01-01",
                    )
                elif role == "counter-reviewer":
                    payload.update(
                        producer_receipt_id="R1",
                        counter_receipt_id="R2",
                        adjudication_receipt_id="R3",
                        counter_reviewer_task_id="/root/m2_m1_counter_refresh",
                    )
                else:
                    payload.update(
                        producer_receipt_id="R1",
                        review_receipt_id="R2",
                        adjudication_receipt_id="R3",
                        adjudicator_task_id="/root",
                    )
                path.write_text(json.dumps(payload), encoding="utf-8")
                rows[receipt_id] = {
                    "receipt_id": receipt_id,
                    "role": role,
                    "stage": "M2",
                    "scope_id": "M2-N0-V01-01",
                    "status": "accepted" if role == "adjudicator" else "completed",
                    "task_id": (
                        "/root/m2_178_200_close_read"
                        if role == "producer"
                        else "/root/m2_m1_counter_refresh"
                        if role == "counter-reviewer"
                        else "/root"
                    ),
                    "review_of_receipt_id": parent,
                    "output_path": f"{receipt_id}.json",
                }
            with (
                mock.patch.object(pipeline, "ROOT", root),
                mock.patch.object(
                    pipeline._m2_recall_projection,
                    "producer_adoption_root_lock",
                    return_value=lock,
                ),
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "counter-review artifact lacks the current exact recall projection",
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })
                # Switch the same synthetic chain to N1 and complete its root
                # lock so the remaining checks can reach ledger/task linkage.
                for receipt in rows.values():
                    receipt["scope_id"] = "M2-N1-0001"
                counter_path = root / "R2.json"
                counter_payload = json.loads(
                    counter_path.read_text(encoding="utf-8")
                )
                counter_payload["recall_projection_root_lock"] = lock
                counter_path.write_text(
                    json.dumps(counter_payload), encoding="utf-8"
                )
                producer_path = root / "R1.json"
                producer_payload = json.loads(
                    producer_path.read_text(encoding="utf-8")
                )
                producer_payload["batch_id"] = "M2-N1-0001"
                morphology_rel = (
                    "data/nomenclature/discovery/"
                    "m2-repair-20260828-literary-morphology-ledger.jsonl"
                )
                morphology_path = root / morphology_rel
                morphology_path.parent.mkdir(parents=True, exist_ok=True)
                morphology_path.write_text("{}\n", encoding="utf-8")
                morphology_lock = {
                    "morphology_ledger_path": morphology_rel,
                    "morphology_ledger_sha256": pipeline.sha256_bytes(
                        morphology_path.read_bytes()
                    ),
                }
                producer_payload.update(morphology_lock)
                producer_path.write_text(
                    json.dumps(producer_payload), encoding="utf-8"
                )
                for artifact_path in (counter_path, root / "R3.json"):
                    artifact_payload = json.loads(
                        artifact_path.read_text(encoding="utf-8")
                    )
                    artifact_payload.update(morphology_lock)
                    artifact_path.write_text(
                        json.dumps(artifact_payload), encoding="utf-8"
                    )
                literary_rel = (
                    "data/nomenclature/discovery/"
                    "m2-n1-final-producer-literary-ledger.jsonl"
                )
                retirement_rel = (
                    "data/nomenclature/discovery/"
                    "m2-final-producer-retirement-literary-ledger.jsonl"
                )
                literary_path = root / literary_rel
                retirement_path = root / retirement_rel
                literary_path.parent.mkdir(parents=True, exist_ok=True)
                literary_row = {
                    "item_id": "NOM-000001",
                    "producer_task_id": "/wrong-producer",
                    "status": "producer-reviewed",
                    "zh_form": "甲",
                    "kind": "other",
                    "context_anchor": "SU-000001-P0001",
                }
                retirement_row = {
                    "item_id": "NOM-000002",
                    "producer_task_id": rows["R1"]["task_id"],
                    "status": "producer-reviewed",
                }
                literary_path.write_text(
                    json.dumps(literary_row) + "\n", encoding="utf-8"
                )
                retirement_path.write_text(
                    json.dumps(retirement_row) + "\n", encoding="utf-8"
                )
                producer_payload.update(
                    literary_ledger_path=literary_rel,
                    literary_ledger_sha256=pipeline.sha256_bytes(
                        literary_path.read_bytes()
                    ),
                    retirement_literary_ledger_path=retirement_rel,
                    retirement_literary_ledger_sha256=pipeline.sha256_bytes(
                        retirement_path.read_bytes()
                    ),
                )
                producer_path.write_text(
                    json.dumps(producer_payload), encoding="utf-8"
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "final N1 owner-clear authority identity/status drift",
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })
                literary_row["producer_task_id"] = rows["R1"]["task_id"]
                retirement_row["producer_task_id"] = "/wrong-producer"
                literary_path.write_text(
                    json.dumps(literary_row) + "\n", encoding="utf-8"
                )
                retirement_path.write_text(
                    json.dumps(retirement_row) + "\n", encoding="utf-8"
                )
                producer_payload.update(
                    literary_ledger_sha256=pipeline.sha256_bytes(
                        literary_path.read_bytes()
                    ),
                    retirement_literary_ledger_sha256=pipeline.sha256_bytes(
                        retirement_path.read_bytes()
                    ),
                )
                producer_path.write_text(
                    json.dumps(producer_payload), encoding="utf-8"
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "final retirement owner-clear authority identity/status drift",
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })
                counter_path = root / "R2.json"
                counter_payload = json.loads(counter_path.read_text(encoding="utf-8"))
                counter_payload.update(
                    recall_projection_root_lock=lock,
                    counter_reviewer_task_id="/wrong-counter-task",
                )
                counter_path.write_text(json.dumps(counter_payload), encoding="utf-8")
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "counter-review artifact task/receipt identity drift",
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })
                counter_payload["counter_reviewer_task_id"] = rows["R2"]["task_id"]
                counter_path.write_text(json.dumps(counter_payload), encoding="utf-8")
                adjudication_path = root / "R3.json"
                adjudication_payload = json.loads(
                    adjudication_path.read_text(encoding="utf-8")
                )
                adjudication_payload["adjudicator_task_id"] = "/wrong-adjudicator"
                adjudication_path.write_text(
                    json.dumps(adjudication_payload), encoding="utf-8"
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError,
                    "adjudication artifact task/receipt identity drift",
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })

    def test_m2_owner_clear_authority_rejects_unlocked_final_ledgers(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest_rel = (
                "data/nomenclature/discovery/"
                "m2-recall-mechanical-projection/manifest.json"
            )
            adoption_rel = (
                "data/nomenclature/discovery/"
                "m2-recall-mechanical-projection-producer-adoption.json"
            )
            manifest = root / manifest_rel
            manifest.parent.mkdir(parents=True)
            manifest.write_text("{}\n", encoding="utf-8")
            manifest_sha = pipeline.sha256_bytes(manifest.read_bytes())
            adoption = root / adoption_rel
            adoption.write_text(json.dumps({
                "producer_task_id": "/root/m2_178_200_close_read",
                "status": "producer-reviewed",
                "projection_manifest_path": manifest_rel,
                "projection_manifest_sha256": manifest_sha,
            }) + "\n", encoding="utf-8")
            lock = {
                "projection_manifest_path": manifest_rel,
                "projection_manifest_sha256": manifest_sha,
                "producer_adoption_path": adoption_rel,
                "producer_adoption_sha256": pipeline.sha256_bytes(adoption.read_bytes()),
            }
            morphology_rel = (
                "data/nomenclature/discovery/"
                "m2-repair-20260828-literary-morphology-ledger.jsonl"
            )
            morphology_path = root / morphology_rel
            morphology_path.parent.mkdir(parents=True, exist_ok=True)
            morphology_path.write_text("{}\n", encoding="utf-8")
            morphology_sha = pipeline.sha256_bytes(morphology_path.read_bytes())
            rows = {}
            for receipt_id, role, parent in (
                ("R1", "producer", ""),
                ("R2", "counter-reviewer", "R1"),
                ("R3", "adjudicator", "R2"),
            ):
                path = root / f"{receipt_id}.json"
                payload = {
                    "recall_projection_root_lock": lock,
                    "morphology_ledger_path": morphology_rel,
                    "morphology_ledger_sha256": morphology_sha,
                }
                if role == "producer":
                    payload.update(
                        producer_receipt_id=receipt_id,
                        producer_task_id="/root/m2_178_200_close_read",
                        batch_id="M2-N1-0001",
                    )
                elif role == "counter-reviewer":
                    payload.update(
                        producer_receipt_id="R1",
                        counter_receipt_id="R2",
                        adjudication_receipt_id="R3",
                        counter_reviewer_task_id="/root/m2_m1_counter_refresh",
                    )
                else:
                    payload.update(
                        producer_receipt_id="R1",
                        review_receipt_id="R2",
                        adjudication_receipt_id="R3",
                        adjudicator_task_id="/root",
                    )
                path.write_text(json.dumps(payload), encoding="utf-8")
                rows[receipt_id] = {
                    "receipt_id": receipt_id, "role": role, "stage": "M2",
                    "scope_id": "M2-N1-0001", "status": (
                        "accepted" if role == "adjudicator" else "completed"
                    ),
                    "task_id": (
                        "/root/m2_178_200_close_read"
                        if role == "producer"
                        else "/root/m2_m1_counter_refresh"
                        if role == "counter-reviewer"
                        else "/root"
                    ),
                    "review_of_receipt_id": parent, "output_path": f"{receipt_id}.json",
                }
            with (
                mock.patch.object(pipeline, "ROOT", root),
                mock.patch.object(
                    pipeline._m2_recall_projection,
                    "producer_adoption_root_lock",
                    return_value=lock,
                ),
            ):
                producer_path = root / "R1.json"
                producer_payload = json.loads(
                    producer_path.read_text(encoding="utf-8")
                )
                producer_payload["morphology_ledger_sha256"] = "F" * 64
                producer_path.write_text(
                    json.dumps(producer_payload), encoding="utf-8"
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "exact morphology ledger lock"
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })
                producer_payload["morphology_ledger_sha256"] = morphology_sha
                producer_path.write_text(
                    json.dumps(producer_payload), encoding="utf-8"
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "lacks exact literary_ledger_path"
                ):
                    pipeline._load_m2_owner_clear_authorities({
                        "receipt_report": {"by_id": rows},
                        "new_ids": set(rows),
                    })

    def test_m2_repair_item_transition_allows_chinese_correction_and_new_item(self) -> None:
        current = self._item(
            research_status="zh-reviewed", canonical_owner_id="TERM-0001"
        )
        corrected = copy.deepcopy(current)
        corrected.update(
            {
                "zh_form": "修真界",
                "kind": "cultural-concept",
                "context_anchor": "SU-000001-P0001",
            }
        )
        added = self._item(
            item_id="NOM-000002",
            zh_form="修道",
            research_status="zh-reviewed",
            canonical_owner_id="",
        )

        pipeline._validate_m2_repair_item_transition(
            [current], [corrected, added]
        )

        added_with_owner = copy.deepcopy(added)
        added_with_owner["canonical_owner_id"] = "TERM-0002"
        with self.assertRaisesRegex(
            pipeline.PipelineError,
            "new items must leave canonical_owner_id empty until M3",
        ):
            pipeline._validate_m2_repair_item_transition(
                [current], [corrected, added_with_owner]
            )

    def test_m2_repair_allows_only_explicit_exact_surface_owner_merge(self) -> None:
        retired = self._item(
            item_id="NOM-000001",
            zh_form="土遁术",
            research_status="rendering-review",
            canonical_owner_id="TERM-0001",
        )
        target = self._item(
            item_id="NOM-000002",
            zh_form="土遁之术",
            research_status="zh-researching",
            canonical_owner_id="TERM-0002",
        )
        retired_candidate = {**retired, "research_status": "deprecated"}
        target_candidate = {**target, "research_status": "zh-reviewed"}
        package_scope = "M2-N1-EARTH-ESCAPE-MERGE"
        producer_id = "RCP-20260828-0100"
        review_id = "RCP-20260828-0101"
        adjudication_id = "RCP-20260828-0102"
        producer_path = "data/nomenclature/batches/earth-escape-merge.producer.md"
        old_retired_dossier = {
            "dossier_id": "DOS-000001",
            "item_id": retired["item_id"],
            "stage": "M2",
            "research_batch_id": "M2-N1-OLD",
            "dossier_path": "data/nomenclature/batches/old.producer.md",
            "producer_receipt_id": "RCP-20260801-0001",
            "review_receipt_id": "RCP-20260801-0002",
            "adjudication_receipt_id": "RCP-20260801-0003",
            "status": "superseded",
            "notes": "Historical item dossier closed by the integrity reopen.",
        }
        target_dossier = {
            "dossier_id": "DOS-000002",
            "item_id": target["item_id"],
            "stage": "M2",
            "research_batch_id": package_scope,
            "dossier_path": producer_path,
            "producer_receipt_id": producer_id,
            "review_receipt_id": review_id,
            "adjudication_receipt_id": adjudication_id,
            "status": "accepted",
            "notes": "Replacement package accepts the surviving conceptual item.",
        }
        merge_ledger = {
            **target_dossier,
            "dossier_id": "DOS-000003",
            "item_id": retired["item_id"],
            "status": "superseded",
            "notes": "The replacement chain adjudicates this retired duplicate as a surface-owner merge.",
        }
        takeover_form = self._form(
            form_id="FORM-000010",
            item_id=target["item_id"],
            zh_form=retired["zh_form"],
            relation_type="abbreviation",
        )
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        current["items"] = [retired, target]
        current["dossiers"] = [old_retired_dossier]
        candidate = copy.deepcopy(current)
        candidate["items"] = [retired_candidate, target_candidate]
        candidate["forms"] = [takeover_form]
        candidate["dossiers"] = [
            old_retired_dossier,
            target_dossier,
            merge_ledger,
        ]
        receipt_report = {
            "by_id": {
                producer_id: {
                    "receipt_id": producer_id,
                    "role": "producer",
                    "stage": "M2",
                    "scope_id": package_scope,
                    "status": "completed",
                    "review_of_receipt_id": "",
                    "output_path": producer_path,
                },
                review_id: {
                    "receipt_id": review_id,
                    "role": "counter-reviewer",
                    "stage": "M2",
                    "scope_id": package_scope,
                    "status": "completed",
                    "review_of_receipt_id": producer_id,
                    "output_path": "data/nomenclature/batches/earth-escape-merge.counter.md",
                },
                adjudication_id: {
                    "receipt_id": adjudication_id,
                    "role": "adjudicator",
                    "stage": "M2",
                    "scope_id": package_scope,
                    "status": "accepted",
                    "review_of_receipt_id": review_id,
                    "output_path": "data/nomenclature/batches/earth-escape-merge.adjudication.md",
                },
            }
        }
        new_ids = {producer_id, review_id, adjudication_id}

        allowed = pipeline._m2_repair_explicit_merge_deprecations(
            current,
            candidate,
            receipt_report=receipt_report,
            new_receipt_ids=new_ids,
            replacement_scopes={package_scope, "PROJECT"},
        )
        self.assertEqual(allowed, {retired["item_id"]})
        pipeline._validate_m2_repair_item_transition(
            current["items"],
            candidate["items"],
            allowed_merge_deprecations=allowed,
        )

        locked_merge = {
            retired["item_id"]: {
                "item_id": retired["item_id"],
                "zh_form": retired["zh_form"],
                "disposition": "merge",
                "target_item_id": target["item_id"],
                "target_zh_form": target["zh_form"],
            }
        }
        self.assertEqual(
            pipeline._m2_repair_explicit_merge_deprecations(
                current,
                candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
                retirement_ledger=locked_merge,
            ),
            {retired["item_id"]},
        )

        no_surface_candidate = copy.deepcopy(candidate)
        no_surface_candidate["forms"] = []
        locked_no_surface = copy.deepcopy(locked_merge)
        locked_no_surface[retired["item_id"]]["disposition"] = (
            "merge-no-independent-surface"
        )
        no_surface_allowed = pipeline._m2_repair_explicit_merge_deprecations(
            current,
            no_surface_candidate,
            receipt_report=receipt_report,
            new_receipt_ids=new_ids,
            replacement_scopes={package_scope, "PROJECT"},
            retirement_ledger=locked_no_surface,
        )
        self.assertEqual(no_surface_allowed, {retired["item_id"]})
        pipeline._validate_m2_repair_item_transition(
            current["items"],
            no_surface_candidate["items"],
            allowed_merge_deprecations=no_surface_allowed,
        )

        with self.assertRaisesRegex(
            pipeline.PipelineError,
            "no-independent-surface merge registered the retired source form",
        ):
            pipeline._m2_repair_explicit_merge_deprecations(
                current,
                candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
                retirement_ledger=locked_no_surface,
            )

        drifted_target = copy.deepcopy(locked_no_surface)
        drifted_target[retired["item_id"]]["target_zh_form"] = "drifted-target"
        with self.assertRaisesRegex(
            pipeline.PipelineError,
            "no-independent-surface merge target identity drift",
        ):
            pipeline._m2_repair_explicit_merge_deprecations(
                current,
                no_surface_candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
                retirement_ledger=drifted_target,
            )

        self.assertEqual(
            pipeline._m2_repair_explicit_merge_deprecations(
                current,
                no_surface_candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
                retirement_ledger={},
            ),
            set(),
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not silently deprecate"
        ):
            pipeline._validate_m2_repair_item_transition(
                current["items"], no_surface_candidate["items"]
            )

        legacy_other_current = copy.deepcopy(current)
        legacy_other_form = {
            **takeover_form,
            "relation_type": "other",
        }
        legacy_other_current["forms"] = [legacy_other_form]
        legacy_other_candidate = copy.deepcopy(candidate)
        legacy_other_candidate["forms"] = [legacy_other_form]
        self.assertEqual(
            pipeline._m2_repair_explicit_merge_deprecations(
                legacy_other_current,
                legacy_other_candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
            ),
            {retired["item_id"]},
        )

        unsafe_legacy_current = copy.deepcopy(legacy_other_current)
        unsafe_legacy_current["forms"][0]["source_status"] = "source-question"
        unsafe_legacy_candidate = copy.deepcopy(legacy_other_candidate)
        unsafe_legacy_candidate["forms"][0]["source_status"] = "source-question"
        self.assertEqual(
            pipeline._m2_repair_explicit_merge_deprecations(
                unsafe_legacy_current,
                unsafe_legacy_candidate,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
            ),
            set(),
        )

        candidate_without_ledger = copy.deepcopy(candidate)
        candidate_without_ledger["dossiers"] = [
            old_retired_dossier,
            target_dossier,
        ]
        self.assertEqual(
            pipeline._m2_repair_explicit_merge_deprecations(
                current,
                candidate_without_ledger,
                receipt_report=receipt_report,
                new_receipt_ids=new_ids,
                replacement_scopes={package_scope, "PROJECT"},
            ),
            set(),
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not silently deprecate"
        ):
            pipeline._validate_m2_repair_item_transition(
                current["items"], candidate_without_ledger["items"]
            )

    def test_m2_repair_freezes_reopened_english_history_but_rejects_new_work(self) -> None:
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        historical_item = self._item(research_status="rendering-review")
        current["items"] = [historical_item]
        current["english-precedents"] = [
            self._precedent(status="deprecated")
        ]
        current["rendering-candidates"] = [
            self._rendering(status="rejected")
        ]
        current["name-analysis"] = [
            self._name_analysis(status="superseded")
        ]
        current["dossiers"] = [
            {
                "dossier_id": "DOS-000001",
                "item_id": "NOM-000001",
                "stage": "M3",
                "research_batch_id": "M3-N2N4-HISTORY",
                "dossier_path": "data/nomenclature/batches/history.producer.md",
                "producer_receipt_id": "RCP-20260801-0001",
                "review_receipt_id": "RCP-20260801-0002",
                "adjudication_receipt_id": "RCP-20260801-0003",
                "status": "superseded",
                "notes": "Frozen reopened M3 history.",
            }
        ]
        candidate = copy.deepcopy(current)

        pipeline._validate_m2_repair_table_history(current, candidate)
        pipeline._validate_m2_repair_item_transition(
            current["items"], candidate["items"]
        )

        added_english = copy.deepcopy(candidate)
        added_english["english-precedents"].append(
            self._precedent(precedent_id="ENPR-000002")
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not alter English-stage table"
        ):
            pipeline._validate_m2_repair_table_history(current, added_english)

        changed_status = copy.deepcopy(candidate["items"])
        changed_status[0]["research_status"] = "approved"
        with self.assertRaisesRegex(
            pipeline.PipelineError, "frozen English-stage item status history"
        ):
            pipeline._validate_m2_repair_item_transition(
                current["items"],
                changed_status,
                allowed_merge_deprecations={historical_item["item_id"]},
            )

        new_name_work = copy.deepcopy(candidate)
        new_name_work["name-analysis"].append(
            self._name_analysis(
                name_analysis_id="NAME-000002",
                item_id="NOM-000001",
                status="approved",
            )
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not append English-stage name decisions"
        ):
            pipeline._validate_m2_repair_table_history(current, new_name_work)

    def test_m2_repair_preserves_historical_rows_and_appends_replacements(self) -> None:
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        current["forms"] = [self._form(form_id="FORM-000010")]
        current["chinese-origins"] = [
            self._origin(claim_id="ZHOR-000010", status="supported")
        ]
        current["name-analysis"] = [
            self._name_analysis(
                name_analysis_id="NAME-000010",
                status="reviewed",
                review_receipt_id="RCP-20260811-0001",
                pinyin_form="",
                recommended_strategy="",
            )
        ]
        current["dossiers"] = [
            {
                "dossier_id": "DOS-000010",
                "item_id": "NOM-000001",
                "stage": "M2",
                "research_batch_id": "M2-N1-0001",
                "dossier_path": "data/nomenclature/batches/old.json",
                "producer_receipt_id": "RCP-20260811-0001",
                "review_receipt_id": "RCP-20260811-0002",
                "adjudication_receipt_id": "RCP-20260811-0003",
                "status": "accepted",
                "notes": "Historical accepted dossier.",
            }
        ]
        candidate = copy.deepcopy(current)
        candidate["forms"].append(
            self._form(form_id="FORM-000011", zh_form="修道")
        )
        candidate["chinese-origins"][0].update(
            {"status": "superseded", "notes": "Superseded by corrected evidence."}
        )
        candidate["chinese-origins"].append(
            self._origin(claim_id="ZHOR-000011", claim_text="Corrected claim.")
        )
        candidate["name-analysis"][0].update(
            {"status": "superseded", "notes": "Superseded by exact batch re-review."}
        )
        candidate["name-analysis"].append(
            self._name_analysis(
                name_analysis_id="NAME-000011",
                status="reviewed",
                review_receipt_id="RCP-20260826-0002",
                pinyin_form="",
                recommended_strategy="",
            )
        )
        candidate["dossiers"][0].update(
            {"status": "superseded", "notes": "Superseded by the M2 repair chain."}
        )
        candidate["dossiers"].append(
            {
                **current["dossiers"][0],
                "dossier_id": "DOS-000011",
                "dossier_path": "data/nomenclature/batches/new.json",
                "producer_receipt_id": "RCP-20260826-0001",
                "review_receipt_id": "RCP-20260826-0002",
                "adjudication_receipt_id": "RCP-20260826-0003",
                "status": "accepted",
                "notes": "Replacement accepted dossier.",
            }
        )

        pipeline._validate_m2_repair_table_history(current, candidate)

    def test_m2_repair_refuses_historical_form_rewrite(self) -> None:
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        current["forms"] = [self._form(form_id="FORM-000010")]
        candidate = copy.deepcopy(current)
        candidate["forms"][0]["item_id"] = "NOM-000002"

        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not rewrite historical form rows"
        ):
            pipeline._validate_m2_repair_table_history(current, candidate)

    def test_m2_repair_form_removal_requires_an_explicit_recovery_exception(self) -> None:
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        current["forms"] = [
            self._form(form_id="FORM-000010", zh_form="茶境"),
            self._form(form_id="FORM-000011", zh_form="茶境"),
        ]
        candidate = copy.deepcopy(current)
        candidate["forms"] = [candidate["forms"][0]]

        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not remove historical forms IDs"
        ):
            pipeline._validate_m2_repair_table_history(current, candidate)

        pipeline._validate_m2_repair_table_history(
            current,
            candidate,
            allowed_removed_form_ids={"FORM-000011"},
        )

    def test_m2_repair_receipt_relink_uses_lifecycle_successors(self) -> None:
        current = {
            table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
        }
        current["chinese-origins"] = [
            self._origin(
                claim_id="ZHOR-000010",
                status="supported",
                evidence_receipt_id="RCP-20260811-0001",
            )
        ]
        current["name-analysis"] = [
            self._name_analysis(
                name_analysis_id="NAME-000010",
                status="reviewed",
                review_receipt_id="RCP-20260811-0002",
                pinyin_form="",
                recommended_strategy="",
            )
        ]

        mutated_origin = copy.deepcopy(current)
        mutated_origin["chinese-origins"][0]["evidence_receipt_id"] = (
            "RCP-20260828-0001"
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not rewrite historical origin"
        ):
            pipeline._validate_m2_repair_table_history(current, mutated_origin)

        mutated_name = copy.deepcopy(current)
        mutated_name["name-analysis"][0]["review_receipt_id"] = (
            "RCP-20260828-0002"
        )
        with self.assertRaisesRegex(
            pipeline.PipelineError, "may not rewrite historical name-analysis"
        ):
            pipeline._validate_m2_repair_table_history(current, mutated_name)

    def test_m2_repair_rejects_receipt_scope_outside_candidate_topology(self) -> None:
        item = self._item(research_status="zh-reviewed")
        dossier_rows = [
            {
                "item_id": item["item_id"],
                "stage": "M2",
                "status": "accepted",
                "research_batch_id": "M2-N1-RELATION-CLUSTER",
            }
        ]
        with self.assertRaisesRegex(
            pipeline.PipelineError, "outside the exact candidate topology"
        ):
            pipeline._validate_m2_repair_scope_topology(
                {"PROJECT", "M2-UNUSED-9999"},
                corpus=self.corpus,
                candidate_item_owners={item["item_id"]: item},
                candidate_dossier_rows=dossier_rows,
            )

        pipeline._validate_m2_repair_scope_topology(
            {"PROJECT", "M2-N1-RELATION-CLUSTER"},
            corpus=self.corpus,
            candidate_item_owners={item["item_id"]: item},
            candidate_dossier_rows=dossier_rows,
        )


    def test_m2_repair_source_registry_is_exact_prefix_append_only(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-sources-", dir=ROOT / "data"
        ) as temporary:
            candidate_path = Path(temporary) / "sources.tsv"
            original = pipeline.RESEARCH_SOURCES_PATH.read_text(encoding="utf-8")
            candidate_path.write_text(original, encoding="utf-8")
            pipeline._validate_m2_repair_source_registry(candidate_path)

            lines = original.splitlines()
            values = lines[1].split("\t")
            values[-1] = values[-1] + " mutated"
            lines[1] = "\t".join(values)
            candidate_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(
                pipeline.PipelineError, "preserve every formal row exactly"
            ):
                pipeline._validate_m2_repair_source_registry(candidate_path)

    def test_m2_repair_accepts_exact_locked_search_source_without_positive_claim(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-locked-search-source-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            candidate_path = directory / "sources.tsv"
            origin_path = directory / "chinese-origins.tsv"
            current_rows = pipeline._read_exact_tsv_rows(
                pipeline.RESEARCH_SOURCES_PATH,
                pipeline.RESEARCH_SOURCE_HEADER,
                label="test formal sources",
            )
            locked_source = {
                "source_id": "SRC-TEST-M2-LOCKED-SEARCH",
                "tier": "authoritative-reference",
                "language": "zh",
                "source_kind": "terminology-database",
                "authority_level": "institutional",
                "title": "Locked search-source fixture",
                "publisher_or_owner": "Test institution",
                "locator": "https://example.invalid/locked-search-source",
                "accessed_at": "2026-08-31",
                "allowed_use": "Structured Chinese-internal search only.",
                "notes": "A search route need not become a positive origin claim.",
            }
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.RESEARCH_SOURCE_HEADER,
                    [*current_rows, locked_source],
                ),
                encoding="utf-8",
            )
            origin_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], []
                ),
                encoding="utf-8",
            )
            with mock.patch.object(
                pipeline._m2_recall_projection,
                "load_effective_projection",
                return_value={"source_additions": (copy.deepcopy(locked_source),)},
            ):
                pipeline._validate_m2_repair_source_registry(
                    candidate_path, candidate_origin_path=origin_path
                )
                drifted = copy.deepcopy(locked_source)
                drifted["notes"] += " mutated"
                candidate_path.write_text(
                    pipeline._tsv_rows_text(
                        pipeline.RESEARCH_SOURCE_HEADER,
                        [*current_rows, drifted],
                    ),
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "differs from its trusted producer projection"
                ):
                    pipeline._validate_m2_repair_source_registry(
                        candidate_path, candidate_origin_path=origin_path
                    )

    def test_m2_repair_rejects_unused_or_english_stage_source_additions(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-repair-source-scope-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            candidate_path = directory / "sources.tsv"
            origin_path = directory / "chinese-origins.tsv"
            current_rows = pipeline._read_exact_tsv_rows(
                pipeline.RESEARCH_SOURCES_PATH,
                pipeline.RESEARCH_SOURCE_HEADER,
                label="test formal sources",
            )
            added_source = {
                "source_id": "SRC-TEST-M2-ADDITION",
                "tier": "authoritative-reference",
                "language": "zh",
                "source_kind": "dictionary",
                "authority_level": "scholarly",
                "title": "M2 repair source fixture",
                "publisher_or_owner": "Test publisher",
                "locator": "https://example.invalid/m2-source",
                "accessed_at": "2026-08-26",
                "allowed_use": "Chinese-internal provenance fixture.",
                "notes": "Must be cited by active M2 evidence.",
            }
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.RESEARCH_SOURCE_HEADER,
                    [*current_rows, added_source],
                ),
                encoding="utf-8",
            )
            origin_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], []
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                pipeline.PipelineError, "only sources cited by an active supported"
            ):
                pipeline._validate_m2_repair_source_registry(
                    candidate_path, candidate_origin_path=origin_path
                )

            added_source["language"] = "en"
            candidate_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.RESEARCH_SOURCE_HEADER,
                    [*current_rows, added_source],
                ),
                encoding="utf-8",
            )
            origin_path.write_text(
                pipeline._tsv_rows_text(
                    pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],
                    [self._origin(source_id=added_source["source_id"])],
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                pipeline.PipelineError, "may not append English-stage"
            ):
                pipeline._validate_m2_repair_source_registry(
                    candidate_path, candidate_origin_path=origin_path
                )

    def test_m2_n1_assembler_missing_chain_leaves_all_formal_ledgers_unchanged(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-n1-assembly-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            tables = {
                table_name: [] for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS
            }
            tables["items"] = [self._item(research_status="zh-researching")]
            tables["dossiers"] = [
                {
                    "dossier_id": "DOS-000001",
                    "item_id": "NOM-000001",
                    "stage": "M2",
                    "research_batch_id": "M2-N1-0001",
                    "dossier_path": "data/nomenclature/batches/M2-N1-0001.producer.json",
                    "producer_receipt_id": "RCP-20260811-9001",
                    "review_receipt_id": "",
                    "adjudication_receipt_id": "",
                    "status": "unresolved",
                    "notes": "Locked producer row awaiting an exact independent chain.",
                }
            ]
            for table_name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items():
                (directory / f"{table_name}.tsv").write_text(
                    pipeline._tsv_rows_text(header, tables[table_name]),
                    encoding="utf-8",
                )
            manifest_path = directory / "manifest.json"
            manifest_path.write_text(
                json.dumps(self._manifest(), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            governed_paths = (
                directory / "items.tsv",
                directory / "name-analysis.tsv",
                directory / "dossiers.tsv",
                manifest_path,
            )
            before = {path: path.read_bytes() for path in governed_paths}
            n0_report = {"valid": True, "complete": True, "errors": []}

            with mock.patch.object(
                pipeline, "validate_n0_inventory_coverage", return_value=n0_report
            ):
                with self.assertRaisesRegex(
                    pipeline.PipelineError, "expected exactly one accepted adjudication"
                ):
                    pipeline.assemble_m2_n1_ledgers(
                        self.corpus,
                        self.critical_sha256,
                        nomenclature_dir=directory,
                        manifest_path=manifest_path,
                        research_sources_path=pipeline.RESEARCH_SOURCES_PATH,
                        receipt_path=receipt_path,
                        coverage_path=directory / "n0-inventory-coverage.tsv",
                    )

            self.assertEqual(
                {path: path.read_bytes() for path in governed_paths}, before
            )

    def test_m2_snapshot_capture_uses_the_exact_project_chain(self) -> None:
        report = {
            "valid": True,
            "chinese_research_complete": True,
            "english_naming_complete": False,
            "english_work_started": False,
            "chinese_projection_sha256": "C" * 64,
            "item_count": 1497,
            "inventory_coverage": {
                "valid": True,
                "complete": True,
                "scope_total": 3260,
            },
        }
        subject = pipeline.m2_nomenclature_snapshot_subject_sha256(
            report, self.critical_sha256
        )
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-snapshot-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            _, rows = self._receipt_chain(
                directory,
                serial=302,
                stage="M2",
                scope_id="PROJECT",
                subject_sha256=subject,
            )
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            snapshot_path = directory / "snapshot.json"
            snapshot_path.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "status": "not-started",
                        "source_critical_sha256": None,
                        "chinese_projection_sha256": None,
                        "scope_count": 0,
                        "item_count": 0,
                        "producer_receipt_id": None,
                        "review_receipt_id": None,
                        "adjudication_receipt_id": None,
                        "dossier_path": None,
                        "captured_at": None,
                        "notes": "Not captured.",
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )

            snapshot_report = pipeline.capture_m2_nomenclature_snapshot(
                report,
                self.critical_sha256,
                output_path=snapshot_path,
                receipt_path=receipt_path,
                captured_at="2026-08-11T00:00:00+08:00",
            )

            document = json.loads(snapshot_path.read_text(encoding="utf-8"))
            self.assertTrue(snapshot_report["complete"], snapshot_report["errors"])
            self.assertEqual(document["status"], "captured")
            self.assertEqual(document["scope_count"], 3260)
            self.assertEqual(
                pipeline.governed_subject_sha256(document), subject
            )

    def test_m2_snapshot_capture_missing_project_chain_does_not_write(self) -> None:
        report = {
            "valid": True,
            "chinese_research_complete": True,
            "english_naming_complete": False,
            "english_work_started": False,
            "chinese_projection_sha256": "D" * 64,
            "item_count": 1497,
            "inventory_coverage": {
                "valid": True,
                "complete": True,
                "scope_total": 3260,
            },
        }
        with tempfile.TemporaryDirectory(
            prefix=".test-m2-snapshot-missing-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            snapshot_path = directory / "snapshot.json"
            snapshot_path.write_text('{"status": "not-started"}\n', encoding="utf-8")
            before = snapshot_path.read_bytes()

            with self.assertRaisesRegex(
                pipeline.PipelineError, "exactly one accepted PROJECT adjudication"
            ):
                pipeline.capture_m2_nomenclature_snapshot(
                    report,
                    self.critical_sha256,
                    output_path=snapshot_path,
                    receipt_path=receipt_path,
                )

            self.assertEqual(snapshot_path.read_bytes(), before)

    def test_m3_snapshot_not_started_capture_and_projection_drift(self) -> None:
        report = {
            "valid": True,
            "english_naming_complete": True,
            "canonical_promotion_complete": True,
            "english_projection_sha256": "E" * 64,
            "active_item_count": 1498,
            "m3_batch_total": 75,
            "approved_renderings": 1498,
            "canonical_promotions": 1498,
        }
        with tempfile.TemporaryDirectory(
            prefix=".test-m3-snapshot-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            m2_snapshot_path = directory / "m2-snapshot.json"
            m2_snapshot_path.write_text(
                '{"schema_version":1,"status":"captured"}\n',
                encoding="utf-8",
            )
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            snapshot_path = directory / "m3-snapshot.json"
            not_started = {
                "schema_version": 1,
                "status": "not-started",
                "source_critical_sha256": None,
                "m2_snapshot_sha256": None,
                "english_projection_sha256": None,
                "item_count": 0,
                "batch_count": 0,
                "approved_rendering_count": 0,
                "canonical_promotion_count": 0,
                "producer_receipt_id": None,
                "review_receipt_id": None,
                "adjudication_receipt_id": None,
                "dossier_path": None,
                "captured_at": None,
                "notes": "Not captured.",
            }
            snapshot_path.write_text(
                json.dumps(not_started, indent=2) + "\n", encoding="utf-8"
            )
            initial = pipeline.validate_m3_naming_snapshot(
                report,
                self.critical_sha256,
                snapshot_path=snapshot_path,
                receipt_path=receipt_path,
                m2_snapshot_path=m2_snapshot_path,
            )
            self.assertTrue(initial["valid"], initial["errors"])
            self.assertFalse(initial["complete"])

            subject = pipeline.m3_naming_snapshot_subject_sha256(
                report,
                self.critical_sha256,
                m2_snapshot_path=m2_snapshot_path,
            )
            _, rows = self._receipt_chain(
                directory,
                serial=351,
                stage="M3",
                scope_id="PROJECT",
                subject_sha256=subject,
            )
            receipt_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            captured = pipeline.capture_m3_naming_snapshot(
                report,
                self.critical_sha256,
                output_path=snapshot_path,
                receipt_path=receipt_path,
                m2_snapshot_path=m2_snapshot_path,
                captured_at="2026-08-11T01:00:00+08:00",
            )
            self.assertTrue(captured["complete"], captured["errors"])
            document = json.loads(snapshot_path.read_text(encoding="utf-8"))
            self.assertEqual(document["batch_count"], 75)
            self.assertEqual(document["approved_rendering_count"], 1498)

            drifted_report = {**report, "english_projection_sha256": "F" * 64}
            drifted = pipeline.validate_m3_naming_snapshot(
                drifted_report,
                self.critical_sha256,
                snapshot_path=snapshot_path,
                receipt_path=receipt_path,
                m2_snapshot_path=m2_snapshot_path,
            )
            self.assertFalse(drifted["valid"])
            self.assertIn(
                "English projection has drifted", "\n".join(drifted["errors"])
            )

    def test_m3_snapshot_missing_project_chain_does_not_write(self) -> None:
        report = {
            "valid": True,
            "english_naming_complete": True,
            "canonical_promotion_complete": True,
            "english_projection_sha256": "E" * 64,
            "active_item_count": 1,
            "m3_batch_total": 1,
            "approved_renderings": 1,
            "canonical_promotions": 1,
        }
        with tempfile.TemporaryDirectory(
            prefix=".test-m3-snapshot-missing-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            m2_snapshot_path = directory / "m2.json"
            m2_snapshot_path.write_text('{"status":"captured"}\n', encoding="utf-8")
            snapshot_path = directory / "m3.json"
            snapshot_path.write_text('{"status":"not-started"}\n', encoding="utf-8")
            before = snapshot_path.read_bytes()
            with self.assertRaisesRegex(
                pipeline.PipelineError, "exactly one accepted PROJECT adjudication"
            ):
                pipeline.capture_m3_naming_snapshot(
                    report,
                    self.critical_sha256,
                    output_path=snapshot_path,
                    receipt_path=receipt_path,
                    m2_snapshot_path=m2_snapshot_path,
                )
            self.assertEqual(snapshot_path.read_bytes(), before)

    def test_m3_batch_receipts_cannot_bypass_atomic_table_assembly(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m3-receipts-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            registry_path = directory / "official.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            candidate_path = directory / "candidate.tsv"
            row = {field: "" for field in pipeline.TASK_RECEIPT_HEADER}
            row.update(
                {
                    "receipt_id": "RCP-20260811-0999",
                    "task_id": "/root/m3_fixture_adjudicator",
                    "role": "adjudicator",
                    "stage": "M3",
                    "scope_id": "M3-N2N4-0001",
                    "input_sha256": "A" * 64,
                    "output_path": "data/nomenclature/batches/m3-test.json",
                    "output_sha256": "B" * 64,
                    "review_of_receipt_id": "RCP-20260811-0998",
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": "2026-08-11T00:00:00Z",
                    "notes": "fixture",
                }
            )
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, [row]),
                encoding="utf-8",
            )
            before = registry_path.read_bytes()
            with self.assertRaisesRegex(
                pipeline.PipelineError, "must be merged atomically with m3-assemble"
            ):
                pipeline.assemble_m3_task_receipts(
                    candidate_path, registry_path=registry_path
                )
            self.assertEqual(registry_path.read_bytes(), before)

    def test_m3_project_receipt_merge_is_exact_and_post_assembly_preflighted(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-m3-project-receipts-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            registry_path = directory / "official.tsv"
            registry_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n",
                encoding="utf-8",
            )
            _, rows = self._receipt_chain(
                directory,
                serial=371,
                stage="M3",
                scope_id="PROJECT",
                subject_sha256="A" * 64,
            )
            candidate_path = directory / "candidate.tsv"
            candidate_path.write_text(
                pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows),
                encoding="utf-8",
            )
            with mock.patch.object(
                pipeline, "_preflight_m3_project_receipts"
            ) as preflight:
                report = pipeline.assemble_m3_task_receipts(
                    candidate_path, registry_path=registry_path
                )
            preflight.assert_called_once()
            self.assertTrue(report["valid"], report["errors"])
            merged = pipeline._read_exact_tsv_rows(
                registry_path,
                pipeline.TASK_RECEIPT_HEADER,
                label="merged fixture",
            )
            self.assertEqual(len(merged), 3)

    def test_atomic_file_set_rolls_back_failed_post_write_verification(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            first = directory / "first.txt"
            second = directory / "second.txt"
            first.write_bytes(b"old-first")
            second.write_bytes(b"old-second")

            def reject_new_files() -> None:
                self.assertEqual(first.read_bytes(), b"new-first")
                self.assertEqual(second.read_bytes(), b"new-second")
                raise pipeline.PipelineError("injected verification failure")

            with self.assertRaisesRegex(
                pipeline.PipelineError, "injected verification failure"
            ):
                pipeline._atomic_replace_file_set(
                    {first: b"new-first", second: b"new-second"},
                    verify=reject_new_files,
                )
            self.assertEqual(first.read_bytes(), b"old-first")
            self.assertEqual(second.read_bytes(), b"old-second")


if __name__ == "__main__":
    unittest.main()
