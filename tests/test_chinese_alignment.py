from __future__ import annotations

import importlib.util
import copy
import sys
import tempfile
import unittest
from pathlib import Path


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
            "reviewer": "",
            "editor": "",
            "updated_at": "",
            "issue_ids": "",
            "notes": "",
        }
        row.update(updates)
        return row

    def _validate(self, *rows: dict[str, str]) -> dict[str, object]:
        lines = ["\t".join(pipeline.CHINESE_REVIEW_HEADER)]
        lines.extend(
            "\t".join(row.get(field, "") for field in pipeline.CHINESE_REVIEW_HEADER)
            for row in rows
        )
        with tempfile.TemporaryDirectory() as temporary:
            status_path = Path(temporary) / "zh-review.tsv"
            status_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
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
                reviewer="Reviewer A",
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

    def test_final_review_requires_distinct_people(self) -> None:
        report = self._validate(
            self._row(
                "approved",
                reviewer="Same Person",
                editor="Same Person",
                updated_at="2026-08-08T10:00:00+08:00",
            )
        )

        self.assertFalse(report["valid"])
        self.assertIn(
            "reviewer and editor must be distinct",
            "\n".join(report["errors"]),
        )

    def test_repaired_and_unresolvable_rows_require_issue_ids(self) -> None:
        cases = {
            "repaired": self._row(
                "repaired",
                reviewer="Reviewer A",
                updated_at="2026-08-08T10:00:00+08:00",
            ),
            "unresolvable": self._row(
                "unresolvable",
                reviewer="Reviewer A",
                editor="Editor B",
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
                reviewer="Reviewer A",
                editor="Editor B",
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
                reviewer="Reviewer A",
                editor="Editor B",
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
