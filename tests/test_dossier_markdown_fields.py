"""Exact dossier field presentation; no literary or identity inference."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts import pipeline_governance as governance


class DossierMarkdownFieldTests(unittest.TestCase):
    def subject(self, raw: str) -> str | None:
        return governance._parse_dossier_subject_sha256(raw, suffix=".md")

    def test_plain_dash_and_balanced_inline_code(self):
        digest = "A" * 64
        for prefix in ("", "- ", "-\t"):
            for value in (digest, "`" + digest + "`"):
                for newline in ("\n", "\r\n", "\r"):
                    raw = newline.join(("# Fixture", prefix + "subject_sha256: " + value + "  ", ""))
                    with self.subTest(raw=raw):
                        self.assertEqual(self.subject(raw), digest)

    def test_duplicates_are_counted_before_value_validation(self):
        first = "subject_sha256: " + "A" * 64
        for prefix in ("", "- "):
            for second in ("A" * 64, "B" * 64, "bad", "", "`" + "A" * 64):
                raw = first + "\n" + prefix + "subject_sha256: " + second + "\n"
                with self.subTest(raw=raw):
                    self.assertIsNone(self.subject(raw))
                    self.assertIsNone(governance._parse_dossier_scalar_field(raw, "subject_sha256"))

    def test_sha_is_exact_uppercase_hex(self):
        for value in ("a" * 64, "A" * 63, "A" * 65, "G" * 64,
                      "`" + "A" * 64, "A" * 64 + "`", "``" + "A" * 64 + "``",
                      "` " + "A" * 64 + "`", "`" + "A" * 64 + " `",
                      "A" * 64 + " comment", "", "` `"):
            with self.subTest(value=value):
                self.assertIsNone(self.subject("- subject_sha256: " + value + "\n"))

    def test_line_boundaries_do_not_read_prose_or_multiline_values(self):
        digest = "A" * 64
        for raw in ("Prose subject_sha256: " + digest,
                    "> subject_sha256: " + digest,
                    " subject_sha256: " + digest,
                    "    - subject_sha256: " + digest,
                    "* subject_sha256: " + digest,
                    "subject_sha256_extra: " + digest,
                    "Subject_sha256: " + digest,
                    "subject_sha256:\n" + digest,
                    "subject_sha256: `\n" + digest + "`",
                    "- subject_sha256:\nsubject_sha256: " + digest):
            with self.subTest(raw=raw):
                self.assertIsNone(self.subject(raw))

    def test_scalar_keys_are_literal_and_values_are_not_identity_aliases(self):
        reader = governance._parse_dossier_scalar_field
        self.assertEqual(reader("- task_id: `/root/actual_producer`", "task_id"), "/root/actual_producer")
        self.assertEqual(reader("- task_id: `/root/Other`", "task_id"), "/root/Other")
        self.assertNotEqual(reader("- task_id: `/root/Other`", "task_id"), "/root/other")
        self.assertEqual(reader("- task.id: `literal`", "task.id"), "literal")
        self.assertIsNone(reader("- taskXid: `literal`", "task.id"))
        self.assertEqual(reader("- task_id: ` /root/actual_producer `", "task_id"), " /root/actual_producer ")
        self.assertNotEqual(reader("- task_id: ` /root/actual_producer `", "task_id"), "/root/actual_producer")

    def test_scalar_empty_unbalanced_and_duplicate_fields_fail(self):
        for raw in ("", "- task_id:", "- task_id: ``", "- task_id: `/root/p",
                    "task_id: /root/p`", "task_id: /root/`p",
                    "task_id: /root/p\n- task_id: `/root/p`",
                    "task_id: /root/p\n- task_id: `/root/q`",
                    "task_id: /root/p\n- task_id:"):
            with self.subTest(raw=raw):
                self.assertIsNone(governance._parse_dossier_scalar_field(raw, "task_id"))

    def test_json_subject_branch_is_unchanged(self):
        for document, expected in (({"subject_sha256": "A" * 64}, "A" * 64),
                                   ({"subject_sha256": "a" * 64}, None),
                                   ({"subject_sha256": 42}, None),
                                   ([{"subject_sha256": "A" * 64}], None), ({}, None)):
            with self.subTest(document=document):
                self.assertEqual(governance._parse_dossier_subject_sha256(json.dumps(document), suffix=".json"), expected)
        self.assertIsNone(governance._parse_dossier_subject_sha256("not JSON", suffix=".json"))

    def test_standalone_reader_never_rewrites_signed_bytes(self):
        with tempfile.TemporaryDirectory(prefix="dossier-format-fixture-") as directory:
            path = Path(directory) / "fixture.md"
            raw = ("# Fixture\r\n- subject_sha256: `" + "A" * 64 + "`  \r\n").encode()
            path.write_bytes(raw)
            self.assertEqual(governance.read_dossier_subject_sha256(path), "A" * 64)
            self.assertEqual(path.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
