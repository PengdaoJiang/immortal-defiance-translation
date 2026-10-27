"""Source-only search regression; every generated artifact stays in a temp root."""
import argparse
from contextlib import closing, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock


SPEC = importlib.util.spec_from_file_location(
    "corpus_search_pipeline", Path(__file__).resolve().parents[1] / "scripts/novel_pipeline.py"
)
p = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = p
SPEC.loader.exec_module(p)


class CorpusSearchFreshnessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="corpus-search-offline-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name, value in (("ROOT", self.root), ("CONFIG_PATH", self.root / "project.json")):
            patcher = mock.patch.object(p, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for name in ("run_build", "build_is_fresh", "build_input_fingerprint", "validate_nomenclature"):
            patcher = mock.patch.object(p, name, side_effect=AssertionError("whole-project path called"))
            patcher.start()
            self.addCleanup(patcher.stop)
        source = "卷前文字\r\n第一卷 开篇\r\n第一章 初始\r\n王林走进山门。\r\n".encode("utf-8")
        (self.root / "source.txt").write_bytes(source)
        (self.root / "cleaning.md").write_bytes(b"locked provenance")
        volume = SimpleNamespace(ordinal=1, volume_id="V01", declared_number=1,
            title_zh="开篇", heading_critical="第一卷 开篇", source_line=2)
        unit = SimpleNamespace(ordinal=1, source_unit_id="SU-000001", volume_id="V01",
            declared_start=1, declared_end=1, declared_occurrence=1, heading_kind="normal",
            title_zh="初始", heading_critical="第一章 初始", source_line_start=3,
            source_anchor_sha256=p.sha256_text("第一章 初始"))
        self.config = {"source_path": "source.txt", "patches_path": "patches.json",
            "cleaning_log_path": "cleaning.md", "build_dir": "build",
            "expected_source": {"sha256": p.sha256_bytes(source), "bytes": len(source), "crlf_count": 4},
            "expected_structure": {"volumes": 1, "source_units": 1, "last_declared_chapter": 1,
                "composite_ranges": [], "repeated_declared_numbers": [], "volume_unit_counts": [1],
                "structure_signature_sha256": p.structure_signature([volume], [unit])}}
        self.save("project.json", self.config)
        self.save("data/source/baseline.json", {"schema_version": 1,
            "current_clean_baseline": {"path": "source.txt", "bytes": len(source),
                "physical_lines_crlf": 4, "sha256": p.sha256_bytes(source)},
            "cleaning_evidence": "cleaning.md", "cleaning_evidence_sha256": p.sha256_bytes(b"locked provenance")})
        self.ledger = {"schema_version": 1, "application_model": "line-anchored-first-then-ordered-global",
            "baseline_sha256": p.sha256_bytes(source), "patches": []}
        self.save("patches.json", self.ledger)
        issue_path = self.root / "data/editorial/issues.tsv"
        issue_path.parent.mkdir(parents=True, exist_ok=True)
        issue_path.write_text("\t".join(p.ISSUE_HEADER) + "\n" + "\t".join(
            ["ISSUE-SEARCH"] + [""] * (len(p.ISSUE_HEADER) - 1)) + "\n", encoding="utf-8")
        self.db = self.root / "build/corpus.sqlite3"

    def save(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def search(self, query="王林"):
        output = io.StringIO()
        with redirect_stdout(output):
            result = p.command_search(argparse.Namespace(query=query, limit=10))
        return result, output.getvalue()

    def patch(self, expected="山门"):
        self.ledger["patches"] = [{"patch_id": "SEARCH-1", "issue_id": "ISSUE-SEARCH",
            "status": "approved", "kind": "replace_text", "source_line": 4,
            "expected": expected, "replacement": "古门", "expected_occurrences": 1, "reason": "fixture"}]
        self.save("patches.json", self.ledger)

    def test_search_builds_only_index_then_ignores_editorial_changes(self):
        self.assertIn("SU-000001-P0001", self.search()[1])
        before = self.db.read_bytes()
        for path in ("data/nomenclature/items.tsv", "data/governance/task-receipts.tsv",
                     "docs/editorial/translation-style-guide.md"):
            self.save(path, {"changed": True})
        self.config["work_title_en_provisional"] = "Editorial-only change"
        self.save("project.json", self.config)
        with mock.patch.object(p, "create_sqlite_index", side_effect=AssertionError("unnecessary rebuild")):
            self.assertEqual(0, self.search()[0])
        self.assertEqual(before, self.db.read_bytes())
        self.assertEqual([self.db], list((self.root / "build").rglob("*")))

    def test_patch_change_rebuilds_and_old_index_upgrades_once(self):
        self.search()
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("DELETE FROM metadata WHERE key='corpus_input_fingerprint'")
            connection.commit()
        with mock.patch.object(p, "create_sqlite_index", wraps=p.create_sqlite_index) as create:
            self.search()
            self.search()
            self.assertEqual(1, create.call_count)
        self.patch()
        self.assertIn("古门", self.search()[1])
        with closing(sqlite3.connect(self.db)) as connection:
            marker = connection.execute("SELECT value FROM metadata WHERE key='input_fingerprint'").fetchone()[0]
        self.assertTrue(marker.startswith("source-only:"))

    def test_invalid_source_anchor_or_structure_preserves_previous_index(self):
        self.search()
        before = self.db.read_bytes()
        source_path = self.root / "source.txt"
        source = source_path.read_bytes()
        source_path.write_bytes(source.replace("王林".encode(), "李明".encode()))
        with self.assertRaisesRegex(p.PipelineError, "Source hash mismatch"):
            self.search()
        self.assertEqual(before, self.db.read_bytes())
        source_path.write_bytes(source)
        self.patch(expected="不存在")
        with self.assertRaisesRegex(p.PipelineError, "expected 1 occurrences"):
            self.search()
        self.assertEqual(before, self.db.read_bytes())
        self.ledger["patches"] = []
        self.save("patches.json", self.ledger)
        self.config["expected_structure"]["source_units"] = 2
        self.save("project.json", self.config)
        with self.assertRaisesRegex(p.PipelineError, "Expected 2 source units"):
            self.search()
        self.assertEqual(before, self.db.read_bytes())

    def test_code_lock_tracks_helpers_and_constants_not_english_or_line_shifts(self):
        source = Path(p.__file__).read_text(encoding="utf-8")
        original = p._corpus_search_code_fingerprint(source)
        for old, new in (("number = 0\n    for char in value:", "number = 1\n    for char in value:"),
                         ('CN_UNITS = {"十": 10', 'CN_UNITS = {"十": 11'),
                         ('rf"^第(?P<start>', 'rf"^章(?P<start>')):
            self.assertIn(old, source)
            self.assertNotEqual(original, p._corpus_search_code_fingerprint(source.replace(old, new, 1)))
        self.assertEqual(original, p._corpus_search_code_fingerprint("\n\n" + source + "\ndef english_only():\n    return 1\n"))
        with self.assertRaisesRegex(p.PipelineError, "code lock is incomplete"):
            p._corpus_search_code_fingerprint(source.replace("def parse_numeral(", "def renamed_parse_numeral(", 1))

    def test_parser_version_rebuilds_without_claiming_full_build_freshness(self):
        self.search()
        with mock.patch.object(p, "_corpus_search_code_fingerprint", return_value="F" * 64), \
                mock.patch.object(p, "create_sqlite_index", wraps=p.create_sqlite_index) as create:
            self.search()
            self.assertEqual(1, create.call_count)
        report = p.inspect_search_index(self.db, expected_input_fingerprint="full-project-proof",
            expected_critical_sha256=None, expected_source_units=1, expected_paragraphs=1,
            expected_search_documents=4)
        self.assertTrue(any("metadata mismatch for input_fingerprint" in error for error in report["errors"]))

    def test_input_drift_during_index_generation_does_not_publish(self):
        self.search()
        before = self.db.read_bytes()
        self.patch()
        original = p.create_sqlite_index
        def drift(*args, **kwargs):
            (self.root / "cleaning.md").write_bytes(b"changed during preparation")
            return original(*args, **kwargs)
        with mock.patch.object(p, "create_sqlite_index", side_effect=drift):
            with self.assertRaisesRegex(p.PipelineError, "inputs changed"):
                self.search()
        self.assertEqual(before, self.db.read_bytes())
        self.assertEqual([self.db], list((self.root / "build").rglob("*")))


if __name__ == "__main__":
    unittest.main()
