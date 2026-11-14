"""Narrow technical tests.  Synthetic records never enter formal provenance."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import check_current as a


class AdapterTests(unittest.TestCase):
    def test_duplicate_json_rejected(self):
        with self.assertRaises(a.p.PipelineError):
            a.document(b'{"x": 1, "x": 2}')

    def test_changed_source_basis_rejected_before_corpus(self):
        guard = SimpleNamespace(add=lambda *args: b"not the admitted source")
        with self.assertRaisesRegex(a.p.PipelineError, "unsupported changed source basis"):
            a.load_corpus(guard)

    def test_partial_selection_blocks_before_current_preparation(self):
        selection = {"coverage": "partial", "segments": {}}
        with patch.object(a.p, "load_json", return_value=selection), \
             patch.object(a, "prepare_current", side_effect=AssertionError("heavy preparation reached")), \
             patch("sys.argv", ["check_current.py", "verify-final", "--expected-head", "unused", "--pipeline-sha256", "unused"]):
            with self.assertRaisesRegex(a.p.PipelineError, "partial"):
                a.main()

    def test_missing_master_roles_refused(self):
        raw = json.dumps({"status": "not-started"}).encode()
        guard = SimpleNamespace(add=lambda *args: raw)
        with self.assertRaisesRegex(a.p.PipelineError, "actual approved"):
            a.distinct_master_originals(guard)

    def test_master_subjects_cannot_share_outputs(self):
        docs = [{"status": "approved", **dict(zip(a.RECEIPT_FIELDS, names))}
                for names in (("p1", "c1", "a1"), ("p2", "c2", "a2"))]
        guard = SimpleNamespace(add=lambda name: json.dumps(docs[0 if name.endswith("final-qa.json") else 1]).encode())
        def receipts(_p, _guard, doc):
            return {"by_id": {doc[field]: {"output_path": field + ".md"} for field in a.RECEIPT_FIELDS}}
        with patch.object(a.bounded, "_watch_receipts", side_effect=receipts):
            with self.assertRaisesRegex(a.p.PipelineError, "own distinct"):
                a.distinct_master_originals(guard)

    def test_existing_transaction_restores_all_outputs(self):
        with TemporaryDirectory(prefix="m7-rollback-test-") as folder:
            root = Path(folder).resolve(strict=True)
            first, second, new = root / "first", root / "second", root / "new"
            first.write_bytes(b"first original")
            second.write_bytes(b"second original")
            guard = a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=a.p.PipelineError))
            with self.assertRaisesRegex(RuntimeError, "injected failure"):
                with a.bounded.output_transaction(guard, (first, second, new)):
                    first.write_bytes(b"changed first")
                    second.write_bytes(b"changed second")
                    new.write_bytes(b"new output")
                    raise RuntimeError("injected failure")
            self.assertEqual(first.read_bytes(), b"first original")
            self.assertEqual(second.read_bytes(), b"second original")
            self.assertFalse(new.exists())
            self.assertEqual({path.name for path in root.iterdir()}, {"first", "second"})


if __name__ == "__main__":
    unittest.main()
