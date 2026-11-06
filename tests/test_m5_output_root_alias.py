"""Synthetic root-alias regression; never reads or freezes the actual project."""
import contextlib
import errno
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import novel_pipeline as p, m5_bounded_freeze as b


class OutputRootAliasTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        temporary_root = Path(temp.name).resolve()
        self.root = temporary_root / 'Long Repository Name'
        self.root.mkdir()
        (self.root / 'translation/en/units').mkdir(parents=True)
        self.alias = temporary_root / 'LONGRE~1'
        # Simulate Windows long/short root spelling without requiring Windows.
        # Only the root resolution is aliased; child links remain fully checked.
        resolve = Path.resolve
        def resolve_root(path, *args, **kwargs):
            if path == self.alias:
                return self.root
            return resolve(path, *args, **kwargs)
        stack = self.enterContext(contextlib.ExitStack())
        stack.enter_context(patch.object(Path, 'resolve', resolve_root))
        stack.enter_context(patch.object(p, 'ROOT', self.alias))
        self.archive_relative = 'data/editorial/history/M5-full-draft.zip'
        self.snapshot_relative = 'data/editorial/m5-full-draft-snapshot.json'
        stack.enter_context(patch.object(p, 'M5_TARGET_ARCHIVE_PATH', self.alias / self.archive_relative))
        stack.enter_context(patch.object(p, 'M5_TARGET_SNAPSHOT_PATH', self.alias / self.snapshot_relative))
        guard = b.ReadGuard(p)
        guard.record_units()
        prepared = SimpleNamespace(guard=guard, corpus=SimpleNamespace(units=[]), critical='A'*64,
                                   upstream_row={'state': 'accepted', 'evidence_digest': 'B'*64},
                                   translation={}, issues={})
        stack.enter_context(patch.object(b, 'prepare', return_value=prepared))
        stack.enter_context(patch.object(b, 'evidence_note', return_value='synthetic test'))
        stack.enter_context(patch.object(p, 'validate_delivery_gate', return_value={'decisions': {'full_draft_accepted': False}}))
        stack.enter_context(patch.object(p, '_stage_machine_facts', return_value={'fact': True}))
        stack.enter_context(patch.object(p, '_target_tree_entries', return_value=[]))
        stack.enter_context(patch.object(p, 'validate_translation_volume_plan', return_value={}))
        self.validated = stack.enter_context(patch.object(p, 'validate_target_stage_snapshot', return_value={'complete': True}))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def freeze(self):
        return p.command_freeze_stage(SimpleNamespace(stage='M5', m3_evidence_commit=None))

    def test_actual_writes_and_relative_snapshot_use_the_effective_root(self):
        self.assertEqual(self.freeze(), 0)
        archive = self.root / self.archive_relative
        snapshot = self.root / self.snapshot_relative
        self.assertTrue(archive.is_file())
        document = json.loads(snapshot.read_text())
        self.assertEqual(document['archive_path'], self.archive_relative)
        self.assertEqual(document['archive_sha256'], p.sha256_bytes(archive.read_bytes()))
        self.assertEqual(self.validated.call_args.args[0], snapshot)
        # NTFS may expose this spelling as the directory's real 8.3 alias.
        # An existing alias is valid only when it names the same directory.
        if self.alias.exists():
            self.assertTrue(self.alias.samefile(self.root))
        self.assertEqual(list(self.root.rglob('.m5-rollback-*')), [])

    def test_output_escape_remains_rejected_before_writes(self):
        with patch.object(p, 'M5_TARGET_ARCHIVE_PATH', self.alias / '../outside.zip'):
            with self.assertRaises(p.PipelineError):
                self.freeze()
        self.assertFalse((self.root / self.snapshot_relative).exists())
        self.assertFalse((self.root.parent / 'outside.zip').exists())

    def test_output_outside_configured_root_remains_rejected(self):
        outside = self.root.parent / 'outside.zip'
        with patch.object(p, 'M5_TARGET_ARCHIVE_PATH', outside):
            with self.assertRaisesRegex(p.PipelineError, 'escapes'):
                self.freeze()
        self.assertFalse(outside.exists())

    def test_linked_output_parent_remains_rejected(self):
        outside = self.root.parent / 'outside'
        outside.mkdir()
        try:
            (self.root / 'data').symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            if (isinstance(exc, NotImplementedError) or
                    getattr(exc, 'errno', None) in (errno.EPERM, errno.EACCES, errno.ENOSYS, errno.ENOTSUP) or
                    getattr(exc, 'winerror', None) in (50, 1314)):
                self.skipTest(f'OS cannot create a test symlink: {exc}')
            raise
        with self.assertRaisesRegex(p.PipelineError, 'linked'):
            self.freeze()
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
