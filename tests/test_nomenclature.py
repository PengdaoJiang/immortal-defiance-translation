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
                    for batch in pipeline.m2_n1_research_batches(owners):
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

    def test_m2_research_batches_are_deterministic_and_bounded(self) -> None:
        owners = {
            f"NOM-{index:06d}": {
                "item_id": f"NOM-{index:06d}",
                "research_status": "zh-reviewed",
            }
            for index in range(1, 42)
        }
        batches = pipeline.m2_n1_research_batches(owners)
        self.assertEqual([len(batch["item_ids"]) for batch in batches], [20, 20, 1])
        self.assertEqual(batches, pipeline.m2_n1_research_batches(dict(reversed(list(owners.items())))))

    def test_m2_n1_batch_rejects_omitted_member_and_placeholder_prose(self) -> None:
        def mutate(producer, _review, _adjudication):
            producer["item_records"][0]["morphology"] = "TODO"
            producer["item_records"].append(copy.deepcopy(producer["item_records"][0]))

        report = self._validate(
            tables={
                "items": [self._item(research_status="zh-reviewed", depth="D")],
                "chinese-origins": [self._origin(status="supported")],
            },
            accepted_dossier_stages=("M2",),
            m2_n1_mutator=mutate,
        )
        joined = "\n".join(report["errors"])
        self.assertIn("exactly cover the deterministic item batch", joined)
        self.assertIn("placeholder prose", joined)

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


if __name__ == "__main__":
    unittest.main()
