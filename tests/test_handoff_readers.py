"""Small, in-memory handoff regressions; no corpus/acceptance validators."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts import pipeline_governance as g


class HandoffReadersTests(unittest.TestCase):
    def setUp(self):
        self.ref = {"path": "evidence.txt", "sha256": hashlib.sha256(b"proof").hexdigest().upper(), "bytes": 5}

    def test_observed_aliases_and_no_mutation(self):
        for kind, keys in (("inputs", ("files", "inputs")), ("outputs", ("files", "outputs", "output_files"))):
            for key in keys:
                doc = {key: [self.ref]}
                before = copy.deepcopy(doc)
                refs = g.handoff_file_refs(doc, kind=kind)
                refs[0]["bytes"] = 99
                self.assertEqual(doc, before)
        self.assertEqual(len(g.handoff_file_refs({"files": [self.ref], "outputs": [self.ref]}, kind="outputs")), 1)

    def test_missing_empty_conflicting_and_duplicate_refs_rejected(self):
        for doc in ({}, {"inputs": [self.ref]}, {"outputs": []}, {"outputs": None},
                    {"outputs": [self.ref, self.ref]},
                    {"files": [self.ref], "outputs": [{**self.ref, "bytes": 6}]},
                    {"files": [self.ref], "outputs": []}):
            with self.subTest(doc=doc), self.assertRaises(ValueError):
                g.handoff_file_refs(doc, kind="outputs")

    def test_path_and_identity_rejected(self):
        for extra in ({"path": "../elsewhere"}, {"path": "C:/outside"},
                      {"path": "/outside"}, {"storage_path": "C:relative"},
                      {"path": "evidence.txt:ads"}, {"path": "CON.txt"}, {"path": "name. "},
                      {"sha256": ""}, {"bytes": True}, {"bytes": -1}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                g.handoff_file_refs({"outputs": [{**self.ref, **extra}]}, kind="outputs")

    def test_supplementary_inputs_and_path_aliases(self):
        other = {**self.ref, "path": "second.txt"}
        self.assertEqual(len(g.handoff_file_refs({"files": [self.ref], "additional_inputs": [other]}, kind="inputs")), 2)
        for doc in ({"files": [self.ref], "effective_inputs": [self.ref]},
                    {"files": [self.ref, {**self.ref, "path": "./evidence.txt"}]},
                    {"files": [{**self.ref, "path": "a//b"}, {**self.ref, "path": "a/b"}]}):
            with self.assertRaises(ValueError):
                g.handoff_file_refs(doc, kind="inputs")
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "evidence.txt").write_bytes(b"proof")
            with self.assertRaises(FileNotFoundError):
                g.verify_handoff_files({"files": [self.ref], "additional_inputs": [other]}, kind="inputs", workspace_root=Path(d))

    def test_exact_bytes_and_storage_binding(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "evidence.txt").write_bytes(b"proof")
            self.assertEqual(g.verify_handoff_files({"outputs": [self.ref]}, kind="outputs", workspace_root=root)["checked_files"], 1)
            ref = {**self.ref, "path": "old.txt", "storage_path": "evidence.txt"}
            self.assertEqual(g.verify_handoff_files({"files": [ref]}, kind="outputs", workspace_root=root)["checked_files"], 1)
            for extra in ({"sha256": "F" * 64}, {"bytes": 4}):
                with self.subTest(extra=extra), self.assertRaises(ValueError):
                    g.verify_handoff_files({"outputs": [{**self.ref, **extra}]}, kind="outputs", workspace_root=root)

    def test_declared_projection_and_dates(self):
        declared = json.loads('{"id":"SU206","created_at":"2026-10-25T12:20:15Z","count":51}')
        actual = {**declared, "extra_metadata": "not a declared claim"}
        self.assertEqual(g.declared_metadata_differences(declared, actual, required_fields=("id", "count")), [])
        self.assertEqual(g.declared_metadata_differences(declared, {**actual, "count": 52}), ["count"])
        self.assertEqual(g.declared_metadata_differences({"flag": True}, {"flag": 1}), ["flag"])
        self.assertEqual(g.declared_metadata_differences({"n": {"x": True}}, {"n": {"x": 1}}), ["n"])
        self.assertEqual(g.declared_metadata_differences({"x": 1}, {}), ["x"])
        for summary in ({}, {"count": 51}):
            with self.assertRaises(ValueError):
                g.declared_metadata_differences(summary, actual, required_fields=("id",))

    def test_saved_report_not_units_or_wrapper(self):
        report = {"valid": True, "translation_files": 1, "status_counts": {"draft": 1},
                  "files": [{"segments": 51, "status": "draft", "source_unit_id": "SU206",
                             "source_paragraphs_covered": 51, "source_paragraphs_total": 51,
                             "complete_source_coverage": True}], "errors": [], "warnings": []}
        before = copy.deepcopy(report)
        self.assertEqual(g.stored_translation_summary(report)["segments"], 51)
        self.assertEqual(report, before)
        for bad in ({"result": report}, {**report, "translation_files": 2},
                    {**report, "files": [{"segments": True}]},
                    {**report, "status_counts": {"draft": 0}}, {**report, "errors": ["bad"]},
                    {**report, "files": [{**report["files"][0], "complete_source_coverage": False}]},
                    {**report, "units": report["files"], "files": None}):
            with self.assertRaises(ValueError):
                g.stored_translation_summary(bad)
        partial = copy.deepcopy(report)
        partial["files"][0].update(source_paragraphs_total=52, complete_source_coverage=False)
        self.assertEqual(g.stored_translation_summary(partial)["partial_units"], 1)


if __name__ == "__main__":
    unittest.main()
