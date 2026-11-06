from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from collections import Counter
from contextvars import copy_context
from pathlib import Path
from unittest import mock

from scripts import pipeline_governance as governance


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


class ReceiptReadReuseTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="receipt-read-reuse-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        (self.root / "data").mkdir()
        self.registry = self.root / "data" / "task-receipts.tsv"
        self.paths = [self.root / "data" / f"{name}.md" for name in ("producer", "review", "adjudication")]
        self.rows: list[dict[str, str]] = []
        for index, (path, role) in enumerate(zip(
            self.paths, ("producer", "counter-reviewer", "adjudicator"), strict=True
        )):
            raw = (
                f"# Production\nsubject_sha256: {'A' * 64}\n".encode()
                if index == 0 else f"# {role}\nSynthetic fixture.\n".encode()
            )
            path.write_bytes(raw)
            self.rows.append({
                "receipt_id": f"RCP-20260809-{index + 1:04d}",
                "task_id": f"/root/test_read_reuse_{index}",
                "role": role,
                "stage": "M1",
                "scope_id": "PT-000001",
                "input_sha256": "0" * 64 if index == 0 else self.rows[index - 1]["output_sha256"],
                "output_path": path.relative_to(self.root).as_posix(),
                "output_sha256": digest(raw),
                "review_of_receipt_id": "" if index == 0 else self.rows[index - 1]["receipt_id"],
                "context_policy": "full-context",
                "status": "accepted" if index == 2 else "completed",
                "created_at": f"2026-08-09T00:0{index}:00Z",
                "notes": "synthetic fixture",
            })
        self._write_registry()

    def _write_registry(self) -> None:
        lines = ["\t".join(governance.TASK_RECEIPT_HEADER)]
        lines.extend("\t".join(row[field] for field in governance.TASK_RECEIPT_HEADER) for row in self.rows)
        self.registry.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _set_output(self, index: int, raw: bytes) -> None:
        self.paths[index].write_bytes(raw)
        self.rows[index]["output_sha256"] = digest(raw)
        if index + 1 < len(self.rows):
            self.rows[index + 1]["input_sha256"] = digest(raw)
        self._write_registry()

    def _validate(self) -> dict:
        return governance.validate_task_receipts(self.registry, workspace_root=self.root)

    def test_each_dossier_is_read_once_with_no_separate_text_read(self) -> None:
        counts: Counter[Path] = Counter()
        original = Path.read_bytes

        def counted(path: Path) -> bytes:
            counts[path] += 1
            return original(path)

        with mock.patch.object(Path, "read_bytes", counted), mock.patch.object(
            Path, "read_text", side_effect=AssertionError("unexpected second text read")
        ):
            result = self._validate()
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["accepted_chains"], 1)
        self.assertEqual(counts, Counter({path: 1 for path in self.paths}))
        self.assertEqual(result["by_id"][self.rows[0]["receipt_id"]]["_subject_sha256"], "A" * 64)

    def test_duplicate_owner_is_rejected_even_when_bytes_are_reused(self) -> None:
        self.rows.append({**self.rows[0], "receipt_id": "RCP-20260809-0004", "task_id": "/root/test_duplicate"})
        self._write_registry()
        counts: Counter[Path] = Counter()
        original = Path.read_bytes

        def counted(path: Path) -> bytes:
            counts[path] += 1
            return original(path)

        with mock.patch.object(Path, "read_bytes", counted):
            result = self._validate()
        self.assertFalse(result["valid"])
        self.assertIn("already owned by receipt", "\n".join(result["errors"]))
        self.assertEqual(counts[self.paths[0]], 1)

    def test_no_cache_survives_between_validation_calls(self) -> None:
        first = self._validate()
        self.assertTrue(first["valid"], first["errors"])
        self.paths[0].write_bytes(f"subject_sha256: {'B' * 64}\n".encode())
        second = self._validate()
        self.assertFalse(second["valid"])
        self.assertIn("has drifted", "\n".join(second["errors"]))
        self.assertEqual(second["by_id"][self.rows[0]["receipt_id"]]["_subject_sha256"], "B" * 64)
        self.assertEqual(first["by_id"][self.rows[0]["receipt_id"]]["_subject_sha256"], "A" * 64)

    def test_mid_read_change_cannot_mix_hash_readability_and_subject_versions(self) -> None:
        original = Path.read_bytes
        initial = original(self.paths[0])
        replacements = (f"subject_sha256: {'B' * 64}\n".encode(), b"unreadable \xff")
        for replacement in replacements:
            with self.subTest(replacement=replacement):
                self.paths[0].write_bytes(initial)
                counts: Counter[Path] = Counter()

                def change_after_read(path: Path) -> bytes:
                    raw = original(path)
                    counts[path] += 1
                    if path == self.paths[0]:
                        path.write_bytes(replacement)
                    return raw

                with mock.patch.object(Path, "read_bytes", change_after_read):
                    result = self._validate()
                self.assertTrue(result["valid"], result["errors"])
                self.assertEqual(counts[self.paths[0]], 1)
                self.assertEqual(result["by_id"][self.rows[0]["receipt_id"]]["_subject_sha256"], "A" * 64)
                fresh = self._validate()
                self.assertFalse(fresh["valid"])
                self.assertIn("has drifted", "\n".join(fresh["errors"]))

    def test_hash_drift_is_checked_for_every_role(self) -> None:
        for index, path in enumerate(self.paths):
            with self.subTest(role=self.rows[index]["role"]):
                original = path.read_bytes()
                path.write_bytes(original + b"drift\n")
                result = self._validate()
                self.assertFalse(result["valid"])
                self.assertIn("has drifted", "\n".join(result["errors"]))
                path.write_bytes(original)

    def test_non_utf8_bytes_fail_even_with_a_matching_hash(self) -> None:
        for index in range(3):
            with self.subTest(role=self.rows[index]["role"]):
                original = self.paths[index].read_bytes()
                self._set_output(index, b"invalid \xff")
                result = self._validate()
                self.assertFalse(result["valid"])
                self.assertIn("must be readable UTF-8", "\n".join(result["errors"]))
                self.assertNotIn("has drifted", "\n".join(result["errors"]))
                self._set_output(index, original)

    def test_empty_dossier_is_still_rejected(self) -> None:
        for raw in (b"", b" \r\n\t"):
            with self.subTest(raw=raw):
                self._set_output(0, raw)
                result = self._validate()
                self.assertFalse(result["valid"])
                self.assertIn("must not be empty", "\n".join(result["errors"]))
                self.assertIn("exactly one subject_sha256", "\n".join(result["errors"]))

    def test_missing_dossier_is_not_cached_across_calls(self) -> None:
        raw = self.paths[0].read_bytes()
        self.paths[0].unlink()
        missing = self._validate()
        self.assertFalse(missing["valid"])
        self.assertIn("missing or has drifted", "\n".join(missing["errors"]))
        self.paths[0].write_bytes(raw)
        restored = self._validate()
        self.assertTrue(restored["valid"], restored["errors"])

    def test_duplicate_markdown_subject_declarations_remain_rejected(self) -> None:
        for second in ("A" * 64, "B" * 64):
            with self.subTest(second=second):
                self._set_output(0, f"subject_sha256: {'A' * 64}\nsubject_sha256: {second}\n".encode())
                result = self._validate()
                self.assertFalse(result["valid"])
                self.assertIn("exactly one subject_sha256", "\n".join(result["errors"]))
                self.assertIsNone(governance.read_dossier_subject_sha256(self.paths[0]))

    def test_subject_parser_preserves_universal_newlines(self) -> None:
        for newline in ("\n", "\r\n", "\r"):
            with self.subTest(newline=newline):
                self._set_output(0, newline.join(("# Fixture", f"subject_sha256: `{'A' * 64}`", "")).encode())
                result = self._validate()
                self.assertTrue(result["valid"], result["errors"])
                self.assertEqual(governance.read_dossier_subject_sha256(self.paths[0]), "A" * 64)

    def test_json_subject_validation_is_preserved(self) -> None:
        self.paths[0] = self.paths[0].with_suffix(".json")
        self.rows[0]["output_path"] = self.paths[0].relative_to(self.root).as_posix()
        cases = (
            ({"subject_sha256": "A" * 64}, True),
            ({"subject_sha256": "a" * 64}, False),
            ({"subject_sha256": 42}, False),
            ([{"subject_sha256": "A" * 64}], False),
            ({}, False),
        )
        for document, expected in cases:
            with self.subTest(document=document):
                self._set_output(0, json.dumps(document).encode())
                result = self._validate()
                self.assertEqual(result["valid"], expected, result["errors"])
                self.assertEqual(governance.read_dossier_subject_sha256(self.paths[0]), "A" * 64 if expected else None)
        self._set_output(0, b"not JSON")
        self.assertFalse(self._validate()["valid"])
        self.assertIsNone(governance.read_dossier_subject_sha256(self.paths[0]))

    def _m6_frozen_subject_manifest(self) -> dict:
        return {
            "stage": "M6",
            "scope_id": "TR-META",
            "role": "producer",
            "frozen": True,
            "producer_confirmation": "I confirm these exact frozen outputs.",
            "candidate_subject_sha256": "A" * 64,
            "outputs": [{"path": "data/producer-reading.md", "sha256": "B" * 64, "bytes": 1}],
        }

    def test_frozen_m6_subject_alias_preserves_receipt_and_subject_checks(self) -> None:
        document = self._m6_frozen_subject_manifest()
        for scope in ("TR-META", "TR-V01", "TR-V13"):
            with self.subTest(scope=scope):
                document["scope_id"] = scope
                self.assertEqual(governance._parse_dossier_subject_sha256(
                    json.dumps(document), suffix=".json"), "A" * 64)
        document["scope_id"] = "TR-META"
        self.paths[0] = self.paths[0].with_suffix(".json")
        self.rows[0]["output_path"] = self.paths[0].relative_to(self.root).as_posix()
        for row in self.rows:
            row.update(stage="M6", scope_id="TR-META")
        self._set_output(0, json.dumps(document).encode())
        report = self._validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(governance.read_dossier_subject_sha256(self.paths[0]), "A" * 64)
        errors = governance.validate_producer_receipt(
            report, producer_receipt_id=self.rows[0]["receipt_id"], stage="M6",
            scope_id="TR-META", dossier_path=self.rows[0]["output_path"],
            subject_sha256="C" * 64,
        )
        self.assertIn("producer dossier subject_sha256 does not match the governed payload", errors)
        self.paths[0].write_bytes(self.paths[0].read_bytes() + b" ")
        self.assertIn("has drifted", "\n".join(self._validate()["errors"]))

    def test_m6_subject_alias_requires_frozen_producer_output_lock_shape(self) -> None:
        replacements = (
            ("stage", "M5"), ("role", "counter-reviewer"),
            ("scope_id", "TR-V00"), ("scope_id", "TR-V14"), ("scope_id", None),
            ("frozen", False), ("frozen", 1),
            ("producer_confirmation", "  "), ("producer_confirmation", None),
            ("outputs", []), ("outputs", [{"path": "data/output.md", "sha256": "bad"}]),
            ("candidate_subject_sha256", "a" * 64),
            ("candidate_subject_sha256", "A" * 63), ("candidate_subject_sha256", 42),
        )
        for key, value in replacements:
            with self.subTest(key=key, value=value):
                document = self._m6_frozen_subject_manifest()
                document[key] = value
                self.assertIsNone(governance._parse_dossier_subject_sha256(
                    json.dumps(document), suffix=".json"))
        self.assertIsNone(governance._parse_dossier_subject_sha256(
            json.dumps({"candidate_subject_sha256": "A" * 64}), suffix=".json"))
        self.assertIsNone(governance._parse_dossier_subject_sha256(
            f"The candidate_subject_sha256 is {'A' * 64}.", suffix=".md"))

    def test_subject_alias_conflicts_and_duplicates_cannot_fall_back(self) -> None:
        for canonical in ("B" * 64, "a" * 64, None, 42):
            with self.subTest(canonical=canonical):
                document = self._m6_frozen_subject_manifest()
                document["subject_sha256"] = canonical
                self.assertIsNone(governance._parse_dossier_subject_sha256(
                    json.dumps(document), suffix=".json"))
        document = self._m6_frozen_subject_manifest()
        document["subject_sha256"] = "A" * 64
        self.assertEqual(governance._parse_dossier_subject_sha256(
            json.dumps(document), suffix=".json"), "A" * 64)
        for key in ("candidate_subject_sha256", "subject_sha256"):
            with self.subTest(duplicate=key):
                raw = json.dumps(document)[:-1] + f', "{key}": "' + "A" * 64 + '"}'
                self.assertIsNone(governance._parse_dossier_subject_sha256(raw, suffix=".json"))

    def test_standalone_subject_reader_keeps_missing_and_utf8_failures(self) -> None:
        self.paths[0].unlink()
        self.assertIsNone(governance.read_dossier_subject_sha256(self.paths[0]))
        self.paths[0].write_bytes(b"\xff")
        self.assertIsNone(governance.read_dossier_subject_sha256(self.paths[0]))

    def test_context_runs_full_validation_once_and_rehashes_every_input_on_exit(self) -> None:
        counts: Counter[Path] = Counter()
        original_read = Path.read_bytes

        def counted(path: Path) -> bytes:
            counts[path] += 1
            return original_read(path)

        with mock.patch.object(governance, "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached) as full, \
                mock.patch.object(Path, "read_bytes", counted):
            with governance.receipt_validation_context():
                first = self._validate()
                with governance.receipt_validation_context():
                    second = self._validate()
                self.assertEqual(first, second)
                self.assertEqual(full.call_count, 1)
                self.assertEqual(counts, Counter({path: 1 for path in [self.registry, *self.paths]}))
            self.assertEqual(counts, Counter({path: 2 for path in [self.registry, *self.paths]}))
        self.assertIsNone(governance._active_receipt_context())

    def test_context_returned_reports_cannot_poison_later_consumers(self) -> None:
        expected = self._validate()
        with governance.receipt_validation_context():
            first = self._validate()
            first["valid"] = False
            first["errors"].append("caller mutation")
            first["by_id"][self.rows[0]["receipt_id"]]["task_id"] = "/root/mutated"
            self.assertEqual(self._validate(), expected)

    def test_context_preserves_full_invalid_report(self) -> None:
        self.rows[1]["input_sha256"] = "F" * 64
        self._write_registry()
        expected = self._validate()
        self.assertFalse(expected["valid"])
        with governance.receipt_validation_context():
            self.assertEqual(self._validate(), expected)
            self.assertEqual(self._validate(), expected)

    def test_context_does_not_cross_separate_invocations_or_survive_copied_context(self) -> None:
        with mock.patch.object(governance, "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached) as full:
            with governance.receipt_validation_context():
                self._validate()
                copied = copy_context()
            with governance.receipt_validation_context():
                self._validate()
                self._validate()
            copied.run(self._validate)
            self._validate()
            self.assertEqual(full.call_count, 4)
        self.assertIsNone(governance._active_receipt_context())

    def test_context_isolates_exact_registry_paths(self) -> None:
        alternate = self.root / "data" / "alternate-receipts.tsv"
        alternate.write_bytes(self.registry.read_bytes().replace(b"completed", b"stale").replace(b"accepted", b"stale"))
        with mock.patch.object(governance, "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached) as full:
            with governance.receipt_validation_context():
                official = self._validate()
                other = governance.validate_task_receipts(alternate, workspace_root=self.root)
                self.assertTrue(other["valid"], other["errors"])
                self.assertEqual(official["accepted_chains"], 1)
                self.assertEqual(other["accepted_chains"], 0)
                self.assertEqual(self._validate(), official)
                self.assertEqual(full.call_count, 2)

    def test_context_isolates_workspace_roots_even_for_the_same_registry(self) -> None:
        other_root = self.root / "other-root"
        (other_root / "data").mkdir(parents=True)
        for path in self.paths:
            (other_root / "data" / path.name).write_bytes(path.read_bytes() + b"Other root.\n")
        with mock.patch.object(governance, "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached) as full:
            with governance.receipt_validation_context():
                official = self._validate()
                other = governance.validate_task_receipts(self.registry, workspace_root=other_root)
                self.assertTrue(official["valid"], official["errors"])
                self.assertFalse(other["valid"])
                self.assertIn("has drifted", "\n".join(other["errors"]))
                self.assertEqual(full.call_count, 2)

    def test_context_rejects_same_size_drift_with_restored_mtime_for_every_input(self) -> None:
        for path in [self.registry, *self.paths]:
            with self.subTest(path=path.name):
                raw = path.read_bytes()
                timestamps = path.stat()
                with self.assertRaisesRegex(governance.ReceiptValidationDriftError, "bytes changed"):
                    with governance.receipt_validation_context():
                        self.assertTrue(self._validate()["valid"])
                        path.write_bytes(raw[:-1] + (b" " if raw[-1:] != b" " else b"\n"))
                        os.utime(path, ns=(timestamps.st_atime_ns, timestamps.st_mtime_ns))
                        self.assertTrue(self._validate()["valid"])
                self.assertIsNone(governance._active_receipt_context())
                path.write_bytes(raw)

    def test_context_rechecks_historical_outputs_not_just_accepted_chains(self) -> None:
        for row in self.rows:
            row["status"] = "stale"
        self._write_registry()
        with self.assertRaisesRegex(governance.ReceiptValidationDriftError, "bytes changed"):
            with governance.receipt_validation_context():
                report = self._validate()
                self.assertTrue(report["valid"], report["errors"])
                self.assertEqual(report["accepted_chains"], 0)
                self.paths[1].write_bytes(b"historical output changed")

    def test_context_rejects_creation_of_a_previously_missing_output(self) -> None:
        raw = self.paths[0].read_bytes()
        self.paths[0].unlink()
        with self.assertRaisesRegex(governance.ReceiptValidationDriftError, "bytes changed"):
            with governance.receipt_validation_context():
                self.assertFalse(self._validate()["valid"])
                self.paths[0].write_bytes(raw)

    def test_context_clears_after_body_or_final_recheck_exception(self) -> None:
        with self.assertRaisesRegex(ValueError, "fixture interruption"):
            with governance.receipt_validation_context():
                self._validate()
                raise ValueError("fixture interruption")
        self.assertIsNone(governance._active_receipt_context())
        original_read = Path.read_bytes
        deny_reads = False

        def unreadable(path: Path) -> bytes:
            if deny_reads and path == self.paths[1]:
                raise PermissionError("fixture read denied")
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", unreadable):
            with self.assertRaisesRegex(governance.ReceiptValidationDriftError, "cannot recheck"):
                with governance.receipt_validation_context():
                    self._validate()
                    deny_reads = True
        self.assertIsNone(governance._active_receipt_context())
        self.assertTrue(self._validate()["valid"])

    def test_nomenclature_wrapper_closes_context_before_return_or_error(self) -> None:
        from scripts import novel_pipeline as pipeline

        @pipeline._with_nomenclature_receipt_context
        def nested():
            return self._validate()

        @pipeline._with_nomenclature_receipt_context
        def outer(change=False):
            first = self._validate()
            self.assertEqual(first, nested())
            if change:
                self.paths[0].write_bytes(b"changed before returning")
            return first

        with mock.patch.object(governance, "_validate_task_receipts_uncached", wraps=governance._validate_task_receipts_uncached) as full:
            self.assertTrue(outer()["valid"])
            self.assertEqual(full.call_count, 1)
        self.assertIsNone(governance._active_receipt_context())
        with self.assertRaisesRegex(pipeline.PipelineError, "bytes changed"):
            outer(change=True)
        self.assertIsNone(governance._active_receipt_context())
        self.assertTrue(hasattr(pipeline.validate_nomenclature, "__wrapped__"))


if __name__ == "__main__":
    unittest.main()
