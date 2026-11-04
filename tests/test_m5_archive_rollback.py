"""Isolated mechanical archive checks; no upstream acceptance is constructed."""
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

CANDIDATE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CANDIDATE))
from scripts import novel_pipeline as p
spec = importlib.util.spec_from_file_location('m5_bounded_freeze', CANDIDATE / 'scripts/m5_bounded_freeze.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

class ArchiveGuardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.archive = self.root / 'data/editorial/history/M5-full-draft.zip'
        self.snapshot = self.root / 'data/editorial/m5-full-draft-snapshot.json'
        self.status = self.root / 'data/alignment/status.tsv'
        self.issues = self.root / 'data/editorial/translation-issues.tsv'
        self.package = self.root / 'data/editorial/translation-work-packages.json'
        self.metadata = self.root / 'translation/en/metadata.json'
        self.unit = self.root / 'translation/en/units/SU-000001.json'
        for file in (self.archive, self.snapshot, self.status, self.issues, self.package, self.metadata, self.unit):
            file.parent.mkdir(parents=True, exist_ok=True); file.write_bytes(b'original:' + file.name.encode())
        self.corpus = SimpleNamespace(units=[SimpleNamespace(source_unit_id='SU-000001')])
        self.original_archive = self.archive.read_bytes(); self.original_snapshot = self.snapshot.read_bytes()
        for name, value in {'ROOT': self.root, 'M5_TARGET_ARCHIVE_PATH': self.archive,
                'ALIGNMENT_STATUS_PATH': self.status, 'TRANSLATION_ISSUES_PATH': self.issues,
                'METADATA_TRANSLATION_PATH': self.metadata, 'TRANSLATION_DIR': self.unit.parent}.items():
            context = patch.object(p, name, value); context.start(); self.addCleanup(context.stop)
        self.guard = b.ReadGuard(p); self.guard.add(self.unit.relative_to(self.root).as_posix()); self.guard.record_units()
        self.entries = p._target_tree_entries(self.corpus)

    def _snapshot(self):
        d = {'schema_version': 1, 'milestone_id': 'M5', 'quality_profile': 'full-draft-v1',
             'status': 'frozen', 'source_critical_sha256': 'A'*64, 'upstream_acceptance_digest': 'B'*64,
             'translation_snapshot_sha256': p._target_tree_digest(self.entries),
             'archive_path': self.archive.relative_to(self.root).as_posix(),
             'archive_sha256': p.sha256_bytes(self.archive.read_bytes()), 'file_count': len(self.entries),
             'files': self.entries, 'machine_facts': {'fact': True},
             'captured_at': datetime.now(timezone.utc).isoformat(), 'notes': 'isolated test'}
        self.snapshot.write_bytes((json.dumps(d)).encode('utf-8'))
        return p.validate_target_stage_snapshot(self.snapshot, milestone_id='M5', quality_profile='full-draft-v1',
                corpus=self.corpus, critical_sha256='A'*64, upstream_acceptance_digest='B'*64,
                current_machine_facts={'fact': True}, historical_acceptance=False)

    def test_real_original_archive_validator_accepts_exact_content(self):
        p._write_deterministic_target_archive(self.archive, self.entries)
        out = self._snapshot()
        self.assertTrue(out['complete'], out['errors'])

    def test_target_change_during_zip_is_detected_and_outputs_rolled_back(self):
        with self.assertRaises(p.PipelineError):
            with b.output_transaction(self.guard, (self.archive, self.snapshot)):
                self.unit.write_bytes(b'modified after capture')
                p._write_deterministic_target_archive(self.archive, self.entries)
                out = self._snapshot()
                self.assertTrue(any('archive member hash differs' in e for e in out['errors']), out['errors'])
                if not out['complete']:
                    raise p.PipelineError('archive validation failed')
        self.assertEqual(self.archive.read_bytes(), self.original_archive)
        self.assertEqual(self.snapshot.read_bytes(), self.original_snapshot)

    def test_final_watch_drift_rolls_back_both_outputs(self):
        with self.assertRaises(p.PipelineError):
            with b.output_transaction(self.guard, (self.archive, self.snapshot)):
                p._write_deterministic_target_archive(self.archive, self.entries)
                self.assertTrue(self._snapshot()['complete'])
                self.unit.write_bytes(b'drift after validation')
                self.guard.verify()
        self.assertEqual(self.archive.read_bytes(), self.original_archive)
        self.assertEqual(self.snapshot.read_bytes(), self.original_snapshot)

    def test_missing_previous_output_removed_on_failure(self):
        self.archive.unlink()
        with self.assertRaises(RuntimeError):
            with b.output_transaction(self.guard, (self.archive, self.snapshot)):
                self.archive.write_bytes(b'new'); self.snapshot.write_bytes(b'new')
                raise RuntimeError('abort')
        self.assertFalse(self.archive.exists())
        self.assertEqual(self.snapshot.read_bytes(), self.original_snapshot)

if __name__ == '__main__': unittest.main()
