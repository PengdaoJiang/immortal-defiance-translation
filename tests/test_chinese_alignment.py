from __future__ import annotations

import importlib.util
import copy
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


class ChineseAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config = pipeline.load_config()
        _, _, lines, _ = pipeline.read_and_validate_baseline(config)
        records, _ = pipeline.apply_patches(lines, config)
        cls.corpus = pipeline.segment_corpus(records, lines, config)
        cls.scope = pipeline.chinese_alignment_scopes(cls.corpus)[0]

    def _row(self, review_status: str, **updates: str) -> dict[str, str]:
        row = {
            **self.scope,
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

    def _receipt_chain(
        self,
        directory: Path,
        row: dict[str, str],
        *,
        serial: int,
        mode: str,
    ) -> list[dict[str, str]]:
        receipt_ids = {
            "producer": f"RCP-20260809-{serial * 3 - 2:04d}",
            "counter-reviewer": f"RCP-20260809-{serial * 3 - 1:04d}",
            "adjudicator": f"RCP-20260809-{serial * 3:04d}",
        }
        producer_path = directory / f"alignment-{serial:04d}-producer.md"
        review_path = directory / f"alignment-{serial:04d}-counter-review.md"
        adjudication_path = directory / f"alignment-{serial:04d}-adjudication.md"
        row.update(
            {
                "producer_receipt_id": receipt_ids["producer"],
                "review_receipt_id": (
                    receipt_ids["counter-reviewer"]
                    if mode in {"review", "accepted"}
                    else ""
                ),
                "adjudication_receipt_id": (
                    receipt_ids["adjudicator"] if mode == "accepted" else ""
                ),
                "dossier_path": producer_path.relative_to(ROOT).as_posix(),
            }
        )
        subject_sha256 = pipeline.governed_subject_sha256(
            row,
            exclude_status=False,
        )
        producer_path.write_text(
            "\n".join(
                (
                    "# Chinese alignment production dossier",
                    f"subject_sha256: `{subject_sha256}`",
                    f"Scope: {row['scope_id']}",
                    "The producer records the Chinese-text finding, its source anchor, "
                    "and the literary rationale in a locked substantive artifact.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        rows = [
            {
                "receipt_id": receipt_ids["producer"],
                "task_id": f"/root/alignment_{serial:04d}_producer",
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
                "notes": "fixture producer",
            }
        ]
        if mode in {"review", "accepted"}:
            review_path.write_text(
                "\n".join(
                    (
                        "# Isolated Chinese alignment counter-review",
                        f"Upstream producer receipt: {receipt_ids['producer']}",
                        "The counter-review independently checks the locked producer "
                        "dossier, source anchors, correction logic, and residual risk.",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            rows.append(
                {
                    "receipt_id": receipt_ids["counter-reviewer"],
                    "task_id": f"/root/alignment_{serial:04d}_counter_review",
                    "role": "counter-reviewer",
                    "stage": "M1",
                    "scope_id": row["scope_id"],
                    "input_sha256": rows[0]["output_sha256"],
                    "output_path": review_path.relative_to(ROOT).as_posix(),
                    "output_sha256": pipeline.sha256_bytes(review_path.read_bytes()),
                    "review_of_receipt_id": receipt_ids["producer"],
                    "context_policy": "isolated-context",
                    "status": "completed",
                    "created_at": "2026-08-09T00:01:00Z",
                    "notes": "fixture counter-review",
                }
            )
        if mode == "accepted":
            adjudication_path.write_text(
                "\n".join(
                    (
                        "# Chinese alignment adjudication",
                        f"Producer receipt: {receipt_ids['producer']}",
                        f"Counter-review receipt: {receipt_ids['counter-reviewer']}",
                        "Disposition: accepted. The adjudicator reconciles the locked "
                        "production and review artifacts with full context.",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            rows.append(
                {
                    "receipt_id": receipt_ids["adjudicator"],
                    "task_id": f"/root/alignment_{serial:04d}_adjudicator",
                    "role": "adjudicator",
                    "stage": "M1",
                    "scope_id": row["scope_id"],
                    "input_sha256": rows[1]["output_sha256"],
                    "output_path": adjudication_path.relative_to(ROOT).as_posix(),
                    "output_sha256": pipeline.sha256_bytes(
                        adjudication_path.read_bytes()
                    ),
                    "review_of_receipt_id": receipt_ids["counter-reviewer"],
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": "2026-08-09T00:02:00Z",
                    "notes": "fixture adjudication",
                }
            )
        return rows

    def _validate(
        self,
        *rows: dict[str, str],
        chain_modes: dict[int, str] | None = None,
    ) -> dict[str, object]:
        with tempfile.TemporaryDirectory(
            prefix=".test-alignment-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            working_rows = copy.deepcopy(rows)
            receipt_rows: list[dict[str, str]] = []
            for index, row in enumerate(working_rows):
                mode = (chain_modes or {}).get(index)
                if mode is None:
                    if row["review_status"] in pipeline.CHINESE_REVIEW_FINAL_STATUSES:
                        mode = "accepted"
                    elif row["review_status"] != "unreviewed":
                        mode = "producer"
                    else:
                        mode = "none"
                if mode != "none":
                    receipt_rows.extend(
                        self._receipt_chain(
                            directory,
                            row,
                            serial=index + 1,
                            mode=mode,
                        )
                    )
            lines = ["\t".join(pipeline.CHINESE_REVIEW_HEADER)]
            lines.extend(
                "\t".join(
                    row.get(field, "") for field in pipeline.CHINESE_REVIEW_HEADER
                )
                for row in working_rows
            )
            status_path = directory / "zh-review.tsv"
            status_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            receipt_path = directory / "task-receipts.tsv"
            receipt_lines = ["\t".join(pipeline.TASK_RECEIPT_HEADER)]
            receipt_lines.extend(
                "\t".join(row[field] for field in pipeline.TASK_RECEIPT_HEADER)
                for row in receipt_rows
            )
            receipt_path.write_text(
                "\n".join(receipt_lines) + "\n",
                encoding="utf-8",
            )
            with mock.patch.object(pipeline, "TASK_RECEIPTS_PATH", receipt_path):
                return pipeline.validate_chinese_alignment(
                    self.corpus,
                    status_path=status_path,
                )

    def test_header_only_ledger_is_valid_but_incomplete(self) -> None:
        report = self._validate()

        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["complete_for_translation"])
        self.assertEqual(report["row_count"], 0)
        self.assertEqual(report["reviewed_scope_count"], 0)
        self.assertEqual(report["final_scope_count"], 0)
        self.assertEqual(report["implicit_unreviewed"], report["scope_total"])
        self.assertEqual(report["scope_total"], 2093)

    def test_volume_headings_are_review_scopes_and_hash_bound(self) -> None:
        scopes = pipeline.chinese_alignment_scopes(self.corpus)
        volume_scopes = [scope for scope in scopes if scope["kind"] == "volume-heading"]
        self.assertEqual(len(volume_scopes), 13)
        changed = copy.deepcopy(self.corpus)
        changed.volumes[0].heading_critical += "（改）"
        changed_scope = next(
            scope
            for scope in pipeline.chinese_alignment_scopes(changed)
            if scope["scope_id"] == "V01"
        )
        original_scope = next(scope for scope in scopes if scope["scope_id"] == "V01")
        self.assertNotEqual(
            changed_scope["source_critical_sha256"],
            original_scope["source_critical_sha256"],
        )

    def test_reviewed_row_rejects_stale_source_hash(self) -> None:
        report = self._validate(
            self._row(
                "scanned",
                source_critical_sha256="0" * 64,
                updated_at="2026-08-08T10:00:00+08:00",
            )
        )

        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("stale source_critical_sha256", joined)
        self.assertIn("reviewed row requires the current source hash", joined)

    def test_duplicate_scope_is_rejected(self) -> None:
        row = self._row("unreviewed", source_critical_sha256="")
        report = self._validate(row, row)

        self.assertFalse(report["valid"])
        self.assertIn(
            f"duplicate scope_id {self.scope['scope_id']}",
            "\n".join(report["errors"]),
        )

    def test_final_review_requires_complete_codex_chain(self) -> None:
        report = self._validate(
            self._row(
                "approved",
                updated_at="2026-08-08T10:00:00+08:00",
            ),
            chain_modes={0: "review"},
        )

        self.assertFalse(report["valid"])
        self.assertIn(
            "producer, counter-review, and adjudication receipts are required",
            "\n".join(report["errors"]),
        )

    def test_repaired_and_unresolvable_rows_require_issue_ids(self) -> None:
        cases = {
            "repaired": self._row(
                "repaired",
                updated_at="2026-08-08T10:00:00+08:00",
            ),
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
                self.assertIn(
                    f"{status} row requires issue_ids",
                    "\n".join(report["errors"]),
                )

    def test_unresolvable_issue_must_be_linked_to_the_exact_scope(self) -> None:
        report = self._validate(
            self._row(
                "unresolvable",
                updated_at="2026-08-08T10:00:00+08:00",
                issue_ids="ISSUE-TITLE-0001",
                notes="Explicitly preserved uncertainty.",
            )
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "is not linked to PT-000001 as an unresolved source condition",
            "\n".join(report["errors"]),
        )

    def test_active_unresolved_scope_cannot_be_silently_approved(self) -> None:
        report = self._validate(
            self._row(
                "approved",
                updated_at="2026-08-08T10:00:00+08:00",
            )
        )
        self.assertFalse(report["valid"])
        self.assertIn(
            "cannot be approved while active unresolved issue ISSUE-FRONT-0001 is linked",
            "\n".join(report["errors"]),
        )


if __name__ == "__main__":
    unittest.main()
