from __future__ import annotations

import copy
import csv
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Callable
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


DocumentMutator = Callable[[dict[str, Any]], None]


class ChineseAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = pipeline.load_config()
        _, _, lines, _ = pipeline.read_and_validate_baseline(config)
        records, _ = pipeline.apply_patches(lines, config)
        cls.corpus = pipeline.segment_corpus(records, lines, config)
        cls.scopes = pipeline.chinese_alignment_scopes(cls.corpus)
        cls.scopes_by_id = {scope["scope_id"]: scope for scope in cls.scopes}
        cls.batches = pipeline.chinese_alignment_batches(cls.corpus)
        cls.batches_by_id = {batch["batch_id"]: batch for batch in cls.batches}
        cls.batch_by_scope = {
            scope_id: batch
            for batch in cls.batches
            for scope_id in batch["scope_ids"]
        }
        cls.scope = cls.scopes[0]

    def _row(self, review_status: str, *, scope_id: str = "PT-000001", **updates: str) -> dict[str, str]:
        row = {
            **self.scopes_by_id[scope_id],
            "review_status": review_status,
            "producer_receipt_id": "",
            "review_receipt_id": "",
            "adjudication_receipt_id": "",
            "dossier_path": "",
            "updated_at": "",
            "issue_ids": "",
            "notes": "",
        }
        row.update(updates)
        return row

    def _final_batch_rows(self, batch_id: str) -> list[dict[str, str]]:
        return [
            self._row(
                "approved",
                scope_id=scope_id,
                updated_at="2026-08-09T08:00:00+08:00",
                notes="The source reading and continuity evidence were adjudicated.",
            )
            for scope_id in self.batches_by_id[batch_id]["scope_ids"]
        ]

    @staticmethod
    def _write_json(path: Path, document: dict[str, Any]) -> None:
        path.write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def _scope_producer_receipt(
        self,
        directory: Path,
        row: dict[str, str],
        *,
        serial: int,
    ) -> dict[str, str]:
        receipt_id = f"RCP-20260809-{serial:04d}"
        producer_path = directory / f"scope-{serial:04d}-producer.md"
        row.update(
            {
                "producer_receipt_id": receipt_id,
                "dossier_path": producer_path.relative_to(ROOT).as_posix(),
            }
        )
        subject_sha256 = pipeline.governed_subject_sha256(
            row, exclude_status=False
        )
        producer_path.write_text(
            "\n".join(
                (
                    "# Nonfinal Chinese alignment production dossier",
                    f"subject_sha256: `{subject_sha256}`",
                    f"Scope: {row['scope_id']}",
                    "The producer records provisional Chinese-source findings, exact "
                    "anchors, and remaining work without claiming final acceptance.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        return {
            "receipt_id": receipt_id,
            "task_id": f"/root/alignment_scope_{serial:04d}_producer",
            "role": "producer",
            "stage": "M1",
            "scope_id": row["scope_id"],
            "input_sha256": "A" * 64,
            "output_path": producer_path.relative_to(ROOT).as_posix(),
            "output_sha256": pipeline.sha256_bytes(producer_path.read_bytes()),
            "review_of_receipt_id": "",
            "context_policy": "full-context",
            "status": "completed",
            "created_at": "2026-08-09T00:00:00Z",
            "notes": "fixture nonfinal producer",
        }

    def _batch_receipt_chain(
        self,
        directory: Path,
        batch: dict[str, Any],
        rows_by_scope: dict[str, dict[str, str]],
        *,
        serial: int,
        mode: str = "accepted",
        producer_mutator: DocumentMutator | None = None,
        review_mutator: DocumentMutator | None = None,
        adjudication_mutator: DocumentMutator | None = None,
        wrong_input_manifest: bool = False,
        corpus: Any | None = None,
    ) -> list[dict[str, str]]:
        governed_corpus = corpus if corpus is not None else self.corpus
        base = serial * 3
        producer_id = f"RCP-20260809-{base - 2:04d}"
        review_id = f"RCP-20260809-{base - 1:04d}"
        adjudication_id = f"RCP-20260809-{base:04d}"
        producer_path = directory / f"batch-{serial:04d}-producer.json"
        review_path = directory / f"batch-{serial:04d}-counter-review.json"
        adjudication_path = directory / f"batch-{serial:04d}-adjudication.json"
        for scope_id in batch["scope_ids"]:
            rows_by_scope[scope_id].update(
                {
                    "producer_receipt_id": producer_id,
                    "review_receipt_id": review_id if mode in {"review", "accepted"} else "",
                    "adjudication_receipt_id": adjudication_id if mode == "accepted" else "",
                    "dossier_path": producer_path.relative_to(ROOT).as_posix(),
                }
            )
        subject_sha256 = pipeline.chinese_alignment_batch_subject_sha256(
            batch["scope_ids"], rows_by_scope
        )
        input_manifest_sha256 = pipeline.chinese_alignment_batch_input_manifest_sha256(
            governed_corpus, batch
        )
        evidence = pipeline.chinese_alignment_scope_evidence(governed_corpus)
        producer = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch",
            "stage": "M1",
            "batch_id": batch["batch_id"],
            "input_manifest_sha256": input_manifest_sha256,
            "subject_sha256": subject_sha256,
            "scope_records": [],
        }
        for scope_id in batch["scope_ids"]:
            row = rows_by_scope[scope_id]
            producer["scope_records"].append(
                {
                    "scope_id": scope_id,
                    "scope_subject_sha256": pipeline.governed_subject_sha256(
                        row, exclude_status=False
                    ),
                    "source_critical_sha256": row["source_critical_sha256"],
                    "review_status": row["review_status"],
                    "issue_ids": [
                        value.strip()
                        for value in row["issue_ids"].split(";")
                        if value.strip()
                    ],
                    "paragraph_count": evidence[scope_id]["paragraph_count"],
                    "source_line_start": evidence[scope_id]["source_line_start"],
                    "source_line_end": evidence[scope_id]["source_line_end"],
                    "patch_ids": evidence[scope_id]["patch_ids"],
                    "checks": {
                        "diplomatic_critical_checked": True,
                        "adjacent_continuity_checked": True,
                        "full_text_variants_checked": True,
                        "heading_paragraph_quote_checked": True,
                    },
                    "findings": "The locked source and its full-text context were examined.",
                    "disposition_rationale": "The recorded final status follows the cited evidence.",
                    "notes": row["notes"],
                }
            )
        if producer_mutator:
            producer_mutator(producer)
        self._write_json(producer_path, producer)
        producer_hash = pipeline.sha256_bytes(producer_path.read_bytes())
        receipt_rows = [
            {
                "receipt_id": producer_id,
                "task_id": f"/root/m1_batch_{serial:04d}_producer",
                "role": "producer",
                "stage": "M1",
                "scope_id": batch["batch_id"],
                "input_sha256": "F" * 64 if wrong_input_manifest else input_manifest_sha256,
                "output_path": producer_path.relative_to(ROOT).as_posix(),
                "output_sha256": producer_hash,
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": "2026-08-09T00:00:00Z",
                "notes": "fixture batch producer",
            }
        ]
        if mode in {"review", "accepted"}:
            review = {
                "schema_version": 1,
                "dossier_type": "m1-alignment-batch-counter-review",
                "stage": "M1",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": producer_id,
                "producer_output_sha256": producer_hash,
                "subject_sha256": subject_sha256,
                "scope_reviews": [
                    {
                        "scope_id": scope_id,
                        "scope_subject_sha256": pipeline.governed_subject_sha256(
                            rows_by_scope[scope_id], exclude_status=False
                        ),
                        "recommendation": rows_by_scope[scope_id]["review_status"],
                        "findings": "Independent review rechecked the locked evidence.",
                        "rationale": "The recommendation follows the scope-specific finding.",
                    }
                    for scope_id in batch["scope_ids"]
                ],
            }
            if review_mutator:
                review_mutator(review)
            self._write_json(review_path, review)
            review_hash = pipeline.sha256_bytes(review_path.read_bytes())
            receipt_rows.append(
                {
                    "receipt_id": review_id,
                    "task_id": f"/root/m1_batch_{serial:04d}_counter_review",
                    "role": "counter-reviewer",
                    "stage": "M1",
                    "scope_id": batch["batch_id"],
                    "input_sha256": producer_hash,
                    "output_path": review_path.relative_to(ROOT).as_posix(),
                    "output_sha256": review_hash,
                    "review_of_receipt_id": producer_id,
                    "context_policy": "isolated-context",
                    "status": "completed",
                    "created_at": "2026-08-09T00:01:00Z",
                    "notes": "fixture batch counter-review",
                }
            )
        if mode == "accepted":
            adjudication = {
                "schema_version": 1,
                "dossier_type": "m1-alignment-batch-adjudication",
                "stage": "M1",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": producer_id,
                "review_receipt_id": review_id,
                "review_output_sha256": review_hash,
                "subject_sha256": subject_sha256,
                "disposition": "accepted",
                "scope_adjudications": [
                    {
                        "scope_id": scope_id,
                        "scope_subject_sha256": pipeline.governed_subject_sha256(
                            rows_by_scope[scope_id], exclude_status=False
                        ),
                        "disposition": rows_by_scope[scope_id]["review_status"],
                        "rationale": "Full-context adjudication accepts this final scope status.",
                    }
                    for scope_id in batch["scope_ids"]
                ],
            }
            if adjudication_mutator:
                adjudication_mutator(adjudication)
            self._write_json(adjudication_path, adjudication)
            receipt_rows.append(
                {
                    "receipt_id": adjudication_id,
                    "task_id": f"/root/m1_batch_{serial:04d}_adjudicator",
                    "role": "adjudicator",
                    "stage": "M1",
                    "scope_id": batch["batch_id"],
                    "input_sha256": review_hash,
                    "output_path": adjudication_path.relative_to(ROOT).as_posix(),
                    "output_sha256": pipeline.sha256_bytes(adjudication_path.read_bytes()),
                    "review_of_receipt_id": review_id,
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": "2026-08-09T00:02:00Z",
                    "notes": "fixture batch adjudication",
                }
            )
        return receipt_rows

    def _validate(
        self,
        *rows: dict[str, str],
        batch_modes: dict[str, str] | None = None,
        batch_mutations: dict[str, dict[str, Any]] | None = None,
    ) -> dict[str, object]:
        with tempfile.TemporaryDirectory(prefix=".test-alignment-", dir=ROOT / "data") as temporary:
            directory = Path(temporary)
            working_rows = copy.deepcopy(rows)
            rows_by_scope = {row["scope_id"]: row for row in working_rows}
            receipt_rows: list[dict[str, str]] = []
            serial = 1
            for row in working_rows:
                if row["review_status"] not in {"unreviewed", *pipeline.CHINESE_REVIEW_FINAL_STATUSES}:
                    receipt_rows.append(
                        self._scope_producer_receipt(directory, row, serial=serial)
                    )
                    serial += 1
            for batch in self.batches:
                batch_rows = [rows_by_scope.get(scope_id) for scope_id in batch["scope_ids"]]
                if not batch_rows or not all(
                    row is not None
                    and row["review_status"] in pipeline.CHINESE_REVIEW_FINAL_STATUSES
                    for row in batch_rows
                ):
                    continue
                mutation = (batch_mutations or {}).get(batch["batch_id"], {})
                receipt_rows.extend(
                    self._batch_receipt_chain(
                        directory,
                        batch,
                        rows_by_scope,
                        serial=serial,
                        mode=(batch_modes or {}).get(batch["batch_id"], "accepted"),
                        **mutation,
                    )
                )
                serial += 1
            status_path = directory / "zh-review.tsv"
            status_lines = ["\t".join(pipeline.CHINESE_REVIEW_HEADER)]
            status_lines.extend(
                "\t".join(row.get(field, "") for field in pipeline.CHINESE_REVIEW_HEADER)
                for row in working_rows
            )
            status_path.write_text("\n".join(status_lines) + "\n", encoding="utf-8")
            receipt_path = directory / "task-receipts.tsv"
            receipt_lines = ["\t".join(pipeline.TASK_RECEIPT_HEADER)]
            receipt_lines.extend(
                "\t".join(row[field] for field in pipeline.TASK_RECEIPT_HEADER)
                for row in receipt_rows
            )
            receipt_path.write_text("\n".join(receipt_lines) + "\n", encoding="utf-8")
            with mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path):
                return pipeline.validate_chinese_alignment(
                    self.corpus, status_path=status_path
                )

    def test_header_only_ledger_is_valid_but_incomplete(self) -> None:
        report = self._validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["complete_for_translation"])
        self.assertEqual(report["scope_total"], 2093)
        self.assertEqual(report["batch_total"], 182)
        self.assertEqual(report["implicit_unreviewed"], report["scope_total"])

    def test_batches_are_ordered_volume_local_and_bounded(self) -> None:
        self.assertEqual(self.batches[0]["batch_id"], "M1-PT")
        self.assertEqual(self.batches[0]["scope_ids"], ["PT-000001"])
        flattened = [scope_id for batch in self.batches for scope_id in batch["scope_ids"]]
        self.assertEqual(flattened, [scope["scope_id"] for scope in self.scopes])
        units = {unit.source_unit_id: unit for unit in self.corpus.units}
        paragraphs: dict[str, list[Any]] = {}
        for paragraph in self.corpus.paragraphs:
            paragraphs.setdefault(paragraph.source_unit_id, []).append(paragraph)
        for batch in self.batches[1:]:
            source_unit_ids = [scope_id for scope_id in batch["scope_ids"] if scope_id.startswith("SU-")]
            self.assertLessEqual(len(source_unit_ids), 12)
            self.assertTrue(source_unit_ids)
            self.assertTrue(all(units[scope_id].volume_id == batch["volume_id"] for scope_id in source_unit_ids))
            han_count = sum(
                pipeline._source_unit_han_character_count(
                    units[scope_id], paragraphs[scope_id]
                )
                for scope_id in source_unit_ids
            )
            self.assertLessEqual(han_count, 60_000)

    def test_individually_over_limit_source_unit_is_rejected(self) -> None:
        changed = copy.deepcopy(self.corpus)
        changed.units[0].heading_critical = "汉" * 60_001
        with self.assertRaises(pipeline.PipelineError) as raised:
            pipeline.chinese_alignment_batches(changed)
        self.assertIn("the M1 batch ceiling is 60000", str(raised.exception))

    def test_volume_headings_are_review_scopes_and_hash_bound(self) -> None:
        volume_scopes = [scope for scope in self.scopes if scope["kind"] == "volume-heading"]
        self.assertEqual(len(volume_scopes), 13)
        changed = copy.deepcopy(self.corpus)
        changed.volumes[0].heading_critical += "（改）"
        changed_scope = next(
            scope for scope in pipeline.chinese_alignment_scopes(changed) if scope["scope_id"] == "V01"
        )
        self.assertNotEqual(changed_scope["source_critical_sha256"], self.scopes_by_id["V01"]["source_critical_sha256"])

    def test_reviewed_row_rejects_stale_source_hash(self) -> None:
        report = self._validate(
            self._row(
                "scanned",
                source_critical_sha256="0" * 64,
                updated_at="2026-08-08T10:00:00+08:00",
            )
        )
        joined = "\n".join(report["errors"])
        self.assertFalse(report["valid"])
        self.assertIn("stale source_critical_sha256", joined)
        self.assertIn("reviewed row requires the current source hash", joined)

    def test_duplicate_scope_is_rejected(self) -> None:
        row = self._row("unreviewed", source_critical_sha256="")
        report = self._validate(row, row)
        self.assertFalse(report["valid"])
        self.assertIn("duplicate scope_id PT-000001", "\n".join(report["errors"]))

    def test_exact_batch_contract_is_accepted(self) -> None:
        # Use a batch with no active unresolved-source-condition links.  The
        # opening batch now contains two genuine M1 forensic uncertainties,
        # so treating every one of its scopes as approved would correctly be
        # rejected by the production validator.
        rows = self._final_batch_rows("M1-V01-03")
        report = self._validate(*rows)
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["final_scope_count"], len(rows))
        self.assertEqual(report["final_batch_count"], 1)

    def test_m1_assemble_atomically_builds_ledger_from_complete_batches(self) -> None:
        tiny_corpus = pipeline.Corpus(
            volumes=[],
            units=[],
            paragraphs=[],
            paratext_paragraphs=copy.deepcopy(self.corpus.paratext_paragraphs),
            coverage={},
        )
        batch = pipeline.chinese_alignment_batches(tiny_corpus)[0]
        row = {
            **pipeline.chinese_alignment_scopes(tiny_corpus)[0],
            "review_status": "unresolvable",
            "producer_receipt_id": "",
            "review_receipt_id": "",
            "adjudication_receipt_id": "",
            "dossier_path": "",
            "updated_at": "",
            "issue_ids": "ISSUE-FRONT-0001",
            "notes": "The duplicated paratext remains an explicitly preserved source fact.",
        }
        with tempfile.TemporaryDirectory(
            prefix=".test-m1-assemble-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            rows_by_scope = {"PT-000001": row}
            receipt_rows = self._batch_receipt_chain(
                directory,
                batch,
                rows_by_scope,
                serial=1,
                corpus=tiny_corpus,
            )
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\n".join(
                    [
                        "\t".join(pipeline.TASK_RECEIPT_HEADER),
                        *(
                            "\t".join(receipt[field] for field in pipeline.TASK_RECEIPT_HEADER)
                            for receipt in receipt_rows
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            issue_scopes_path = directory / "issue-scopes.tsv"
            issue_scopes_path.write_text(
                "\t".join(pipeline.ISSUE_SCOPE_HEADER)
                + "\nISSUE-FRONT-0001\tPT-000001\tunresolved-source-condition\t"
                "The paratext duplication is intentionally unresolved.\n",
                encoding="utf-8",
            )
            output_path = directory / "assembled-zh-review.tsv"
            with (
                mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path),
                mock.patch.object(pipeline, "ISSUE_SCOPES_PATH", issue_scopes_path),
                mock.patch.object(
                    pipeline, "m1_unresolved_typo_candidate_ids", return_value=[]
                ),
            ):
                report = pipeline.assemble_m1_alignment_ledger(
                    tiny_corpus, output_path=output_path
                )
            self.assertTrue(report["complete_for_translation"], report["errors"])
            with output_path.open("r", encoding="utf-8", newline="") as handle:
                assembled = list(csv.DictReader(handle, delimiter="\t"))
            self.assertEqual(len(assembled), 1)
            self.assertEqual(assembled[0]["review_status"], "unresolvable")
            self.assertEqual(assembled[0]["issue_ids"], "ISSUE-FRONT-0001")
            self.assertEqual(assembled[0]["notes"], row["notes"])
            self.assertEqual(assembled[0]["updated_at"], "2026-08-09T00:02:00Z")
            accepted_ledger = output_path.read_bytes()
            with (
                mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path),
                mock.patch.object(pipeline, "ISSUE_SCOPES_PATH", issue_scopes_path),
                mock.patch.object(
                    pipeline,
                    "m1_unresolved_typo_candidate_ids",
                    return_value=["TYPO-CAND-FUTURE"],
                ),
                self.assertRaises(pipeline.PipelineError) as raised,
            ):
                pipeline.assemble_m1_alignment_ledger(
                    tiny_corpus, output_path=output_path
                )
            self.assertIn("needs-* status", str(raised.exception))
            self.assertEqual(output_path.read_bytes(), accepted_ledger)

    def test_m1_assemble_missing_batch_does_not_touch_ledger(self) -> None:
        tiny_corpus = pipeline.Corpus(
            volumes=[],
            units=[],
            paragraphs=[],
            paratext_paragraphs=copy.deepcopy(self.corpus.paratext_paragraphs),
            coverage={},
        )
        with tempfile.TemporaryDirectory(
            prefix=".test-m1-assemble-missing-", dir=ROOT / "data"
        ) as temporary:
            directory = Path(temporary)
            receipt_path = directory / "task-receipts.tsv"
            receipt_path.write_text(
                "\t".join(pipeline.TASK_RECEIPT_HEADER) + "\n", encoding="utf-8"
            )
            output_path = directory / "zh-review.tsv"
            sentinel = b"existing formal ledger must survive\n"
            output_path.write_bytes(sentinel)
            with mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path):
                with self.assertRaises(pipeline.PipelineError) as raised:
                    pipeline.assemble_m1_alignment_ledger(
                        tiny_corpus, output_path=output_path
                    )
            self.assertIn("expected exactly one accepted adjudication", str(raised.exception))
            self.assertEqual(output_path.read_bytes(), sentinel)

    def test_final_status_is_atomic_for_the_whole_batch(self) -> None:
        batch = self.batches_by_id["M1-V01-01"]
        report = self._validate(
            self._row(
                "approved",
                scope_id=batch["scope_ids"][0],
                updated_at="2026-08-09T08:00:00+08:00",
            )
        )
        self.assertFalse(report["valid"])
        self.assertIn("final status is batch-atomic", "\n".join(report["errors"]))

    def test_final_review_requires_complete_codex_chain(self) -> None:
        report = self._validate(
            self._row(
                "unresolvable",
                updated_at="2026-08-08T10:00:00+08:00",
                issue_ids="ISSUE-FRONT-0001",
                notes="The duplicate paratext remains a source fact.",
            ),
            batch_modes={"M1-PT": "review"},
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "producer, counter-review, and adjudication receipts are required",
            "\n".join(report["errors"]),
        )

    def test_producer_input_manifest_drift_is_rejected(self) -> None:
        rows = self._final_batch_rows("M1-V01-01")
        report = self._validate(
            *rows,
            batch_mutations={"M1-V01-01": {"wrong_input_manifest": True}},
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "M1 producer dossier input_manifest_sha256 must equal its producer receipt input_sha256",
            "\n".join(report["errors"]),
        )

    def test_m1_artifact_arrays_are_scope_sets_and_literary_structure_is_free(self) -> None:
        rows = self._final_batch_rows("M1-V01-03")

        def mutate_producer(document: dict[str, Any]) -> None:
            for record in document["scope_records"]:
                for field_name in (
                    "paragraph_count",
                    "source_line_start",
                    "source_line_end",
                    "patch_ids",
                    "checks",
                    "findings",
                    "disposition_rationale",
                    "notes",
                ):
                    record.pop(field_name, None)
                record["freeform_literary_analysis"] = "??? retained as review evidence"
            document["scope_records"].reverse()

        def mutate_review(document: dict[str, Any]) -> None:
            for record in document["scope_reviews"]:
                record.pop("findings", None)
                record.pop("rationale", None)
            document["scope_reviews"].reverse()

        def mutate_adjudication(document: dict[str, Any]) -> None:
            for record in document["scope_adjudications"]:
                record.pop("rationale", None)
            document["scope_adjudications"].reverse()

        report = self._validate(
            *rows,
            batch_mutations={
                "M1-V01-03": {
                    "producer_mutator": mutate_producer,
                    "review_mutator": mutate_review,
                    "adjudication_mutator": mutate_adjudication,
                }
            },
        )
        self.assertTrue(report["valid"], report["errors"])

    def test_producer_scope_contract_requires_machine_identity_fields(self) -> None:
        rows = self._final_batch_rows("M1-V01-01")

        def mutate(document: dict[str, Any]) -> None:
            document["scope_records"][0].pop("source_critical_sha256")

        report = self._validate(
            *rows,
            batch_mutations={"M1-V01-01": {"producer_mutator": mutate}},
        )
        joined = "\n".join(report["errors"])
        self.assertFalse(report["valid"])
        self.assertIn("missing required machine fields ['source_critical_sha256']", joined)

    def test_counter_review_must_cover_every_scope_and_may_dissent(self) -> None:
        rows = self._final_batch_rows("M1-V01-01")

        def mutate(document: dict[str, Any]) -> None:
            document["scope_reviews"].pop()
            document["scope_reviews"][0]["recommendation"] = "unresolvable"

        report = self._validate(
            *rows,
            batch_mutations={"M1-V01-01": {"review_mutator": mutate}},
        )
        joined = "\n".join(report["errors"])
        self.assertFalse(report["valid"])
        self.assertIn("scope_reviews must cover the declared scope set exactly", joined)
        self.assertNotIn("recommendation does not match the governed ledger row", joined)

    def test_adjudication_scope_disposition_must_match_ledger(self) -> None:
        rows = self._final_batch_rows("M1-V01-01")

        def mutate(document: dict[str, Any]) -> None:
            document["scope_adjudications"][0]["disposition"] = "unresolvable"

        report = self._validate(
            *rows,
            batch_mutations={"M1-V01-01": {"adjudication_mutator": mutate}},
        )
        self.assertFalse(report["valid"])
        self.assertIn("disposition does not match the governed ledger row", "\n".join(report["errors"]))

    def test_repaired_and_unresolvable_rows_require_issue_ids(self) -> None:
        cases = {
            "repaired": self._row("repaired", updated_at="2026-08-08T10:00:00+08:00"),
            "unresolvable": self._row(
                "unresolvable",
                updated_at="2026-08-08T10:00:00+08:00",
                notes="Version evidence is insufficient.",
            ),
        }
        for status, row in cases.items():
            with self.subTest(status=status):
                report = self._validate(row)
                self.assertFalse(report["valid"])
                self.assertIn(f"{status} row requires issue_ids", "\n".join(report["errors"]))

    def test_unresolvable_issue_must_be_linked_to_exact_scope(self) -> None:
        report = self._validate(
            self._row(
                "unresolvable",
                updated_at="2026-08-08T10:00:00+08:00",
                issue_ids="ISSUE-TITLE-0001",
                notes="Explicitly preserved uncertainty.",
            )
        )
        self.assertFalse(report["valid"])
        self.assertIn("is not linked to PT-000001 as an unresolved source condition", "\n".join(report["errors"]))

    def test_active_unresolved_scope_cannot_be_silently_approved(self) -> None:
        report = self._validate(
            self._row("approved", updated_at="2026-08-08T10:00:00+08:00")
        )
        self.assertFalse(report["valid"])
        self.assertIn("cannot be approved while active unresolved issue ISSUE-FRONT-0001 is linked", "\n".join(report["errors"]))

    def test_typo_candidate_ledger_is_resolved_and_locked_for_completion(self) -> None:
        with (ROOT / "data" / "editorial" / "typo-candidates.tsv").open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        unresolved = [
            row["candidate_id"]
            for row in rows
            if row["status"].startswith("needs-")
        ]
        self.assertEqual(unresolved, [])
        manifest = pipeline.chinese_alignment_batch_input_manifest(
            self.corpus, self.batches_by_id["M1-V01-01"]
        )
        locked_paths = {row["path"] for row in manifest["locked_inputs"]}
        self.assertIn("data/editorial/typo-candidates.tsv", locked_paths)
        self.assertIn(
            "data/editorial/typo-candidates.tsv",
            pipeline.DECISION_REQUIRED_LOCK_PATHS["full_text_alignment_completed"],
        )

    def test_every_needs_prefixed_typo_status_is_a_completion_blocker(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-needs-star-", dir=ROOT / "data"
        ) as temporary:
            temporary_root = Path(temporary)
            typo_path = temporary_root / "data" / "editorial" / "typo-candidates.tsv"
            typo_path.parent.mkdir(parents=True)
            typo_path.write_text(
                "candidate_id\tstatus\n"
                "TYPO-CAND-CONTEXT\tneeds-context\n"
                "TYPO-CAND-FUTURE\tneeds-semantic-review\n"
                "TYPO-CAND-CLOSED\tpreserve\n",
                encoding="utf-8",
            )
            with mock.patch.object(pipeline, "ROOT", temporary_root):
                self.assertEqual(
                    pipeline.m1_unresolved_typo_candidate_ids(),
                    ["TYPO-CAND-CONTEXT", "TYPO-CAND-FUTURE"],
                )


if __name__ == "__main__":
    unittest.main()
