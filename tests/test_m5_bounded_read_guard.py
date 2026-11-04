import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

MODULE = Path(__file__).resolve().parents[1] / 'scripts' / 'm5_bounded_freeze.py'
spec = importlib.util.spec_from_file_location('m5_bounded_freeze', MODULE)
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

class Problem(Exception):
    pass

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)
        (self.root / 'translation/en/units').mkdir(parents=True)
        self.file = self.root / 'one'
        self.file.write_bytes(b'original')
        self.guard = b.ReadGuard(SimpleNamespace(ROOT=self.root, PipelineError=Problem))
        self.guard.record_units()

    def test_exact_bytes_ok(self):
        self.guard.add_ref({'path': 'one', 'sha256': hashlib.sha256(b'original').hexdigest().upper(), 'bytes': 8})
        self.guard.verify()

    def test_wrong_hash_rejected(self):
        with self.assertRaises(Problem):
            self.guard.add_ref({'path': 'one', 'sha256': 'A' * 64})

    def test_missing_rejected(self):
        self.file.unlink()
        with self.assertRaises(Problem):
            self.guard.add('one')

    def test_drift_rejected(self):
        self.guard.add('one')
        self.file.write_bytes(b'changed')
        with self.assertRaises(Problem):
            self.guard.verify()

    def test_replace_same_bytes_rejected(self):
        self.guard.add('one')
        self.file.unlink()
        self.file.write_bytes(b'original')
        with self.assertRaises(Problem):
            self.guard.verify()

    def test_new_target_member_rejected(self):
        (self.root / 'translation/en/units/new.json').write_text('{}')
        with self.assertRaises(Problem):
            self.guard.verify()

    def test_symlink_rejected_even_same_bytes(self):
        self.guard.add('one')
        self.file.unlink()
        (self.root / 'other').write_bytes(b'original')
        try:
            self.file.symlink_to(self.root / 'other')
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f'native symlinks unavailable: {exc}')
        with self.assertRaises(Problem):
            self.guard.verify()

    def test_invalid_selected_receipt_report_rejected(self):
        self.guard.p._validate_document_receipts = lambda doc: {'valid': False, 'errors': ['invalid producer']}
        with self.assertRaises(Problem):
            b._watch_receipts(self.guard.p, self.guard, {})

    def test_forged_receipt_output_hash_rejected(self):
        registry = self.root / 'data/governance/task-receipts.tsv'
        registry.parent.mkdir(parents=True)
        registry.write_bytes(b'registry')
        self.guard.p._validate_document_receipts = lambda doc: {
            'valid': True, 'registry_sha256': hashlib.sha256(b'registry').hexdigest().upper(),
            'validated_output_receipt_ids': ['producer'],
            'by_id': {'producer': {'output_path': 'one', 'output_sha256': 'A' * 64}},
        }
        with self.assertRaises(Problem):
            b._watch_receipts(self.guard.p, self.guard, {})

    def test_missing_receipt_output_rejected(self):
        registry = self.root / 'data/governance/task-receipts.tsv'
        registry.parent.mkdir(parents=True)
        registry.write_bytes(b'registry')
        self.guard.p._validate_document_receipts = lambda doc: {
            'valid': True, 'registry_sha256': hashlib.sha256(b'registry').hexdigest().upper(),
            'validated_output_receipt_ids': ['producer'],
            'by_id': {'producer': {'output_path': 'absent', 'output_sha256': 'A' * 64}},
        }
        with self.assertRaises(Problem):
            b._watch_receipts(self.guard.p, self.guard, {})

    def test_parent_escape_rejected(self):
        with self.assertRaises(Problem):
            self.guard.add('../one')

if __name__ == '__main__':
    unittest.main()
