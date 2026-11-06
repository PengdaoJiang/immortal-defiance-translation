"""Fault injection for output preparation, independent recovery and cleanup."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import m5_bounded_freeze as b


class PipelineError(Exception):
    pass


class OutputTransactionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.paths = tuple(self.root / name for name in ('archive', 'snapshot', 'third'))
        for path in self.paths:
            path.write_bytes(b'old:' + path.name.encode())
        self.guard = b.ReadGuard(SimpleNamespace(ROOT=self.root, PipelineError=PipelineError))

    def backups(self):
        return list(self.root.glob('.m5-rollback-*'))

    def write_outputs(self):
        for path in self.paths:
            path.write_bytes(b'new')

    def test_all_backups_ready_before_body_and_success_cleans_them(self):
        with b.output_transaction(self.guard, self.paths):
            self.assertEqual(len(self.backups()), 3)
            self.assertEqual({p.read_bytes() for p in self.backups()},
                             {p.read_bytes() for p in self.paths})
            self.write_outputs()
        self.assertEqual(self.backups(), [])
        self.assertTrue(all(p.read_bytes() == b'new' for p in self.paths))

    def test_later_copy_failure_never_enters_body_or_replaces_originals(self):
        copy = b.shutil.copyfile
        before = [(p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns) for p in self.paths]
        def fail_second(source, target):
            if source == self.paths[1]:
                target.write_bytes(b'partial')
                raise OSError('copy injection')
            return copy(source, target)
        with patch.object(b.shutil, 'copyfile', side_effect=fail_second), \
                patch.object(b.os, 'replace') as replace:
            with self.assertRaisesRegex(PipelineError, 'copy injection') as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.fail('body ran before all backups succeeded')
        replace.assert_not_called()
        self.assertIn(str(self.paths[1]), str(caught.exception))
        self.assertEqual(before, [(p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns) for p in self.paths])
        self.assertEqual(self.backups(), [])

    def test_failed_restore_keeps_backup_and_does_not_stop_other_restores(self):
        replace = b.os.replace
        restored = []
        def fail_middle(source, target):
            restored.append(target)
            if target == self.paths[1]:
                raise OSError('restore injection')
            return replace(source, target)
        original = ValueError('freeze injection')
        with patch.object(b.os, 'replace', side_effect=fail_middle):
            with self.assertRaises(PipelineError) as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.write_outputs()
                    raise original
        self.assertEqual(restored, list(reversed(self.paths)))
        self.assertEqual(self.paths[0].read_bytes(), b'old:archive')
        self.assertEqual(self.paths[2].read_bytes(), b'old:third')
        self.assertEqual(self.paths[1].read_bytes(), b'new')
        self.assertEqual(len(self.backups()), 1)
        self.assertEqual(self.backups()[0].read_bytes(), b'old:snapshot')
        for detail in ('freeze injection', 'restore injection', str(self.paths[1]), str(self.backups()[0])):
            self.assertIn(detail, str(caught.exception))
        self.assertIs(caught.exception.__cause__, original)

    def test_multiple_restore_failures_report_each_retained_backup(self):
        with patch.object(b.os, 'replace', side_effect=OSError('restore injection')):
            with self.assertRaises(PipelineError) as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.write_outputs()
                    raise RuntimeError('body injection')
        self.assertEqual(len(self.backups()), 3)
        self.assertIn('body injection', str(caught.exception))
        for path in (*self.paths, *self.backups()):
            self.assertIn(str(path), str(caught.exception))
        self.assertEqual({p.read_bytes() for p in self.backups()},
                         {b'old:' + p.name.encode() for p in self.paths})

    def test_later_tempfile_failure_cleans_prior_backup_without_restore(self):
        mkstemp = b.tempfile.mkstemp
        calls = 0
        def fail_second(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError('tempfile injection')
            return mkstemp(*args, **kwargs)
        with patch.object(b.tempfile, 'mkstemp', side_effect=fail_second), \
                patch.object(b.os, 'replace') as replace:
            with self.assertRaisesRegex(PipelineError, 'tempfile injection'):
                with b.output_transaction(self.guard, self.paths):
                    self.fail('body ran')
        replace.assert_not_called()
        self.assertEqual(self.backups(), [])
        self.assertTrue(all(p.read_bytes() == b'old:' + p.name.encode() for p in self.paths))

    def test_failed_new_output_removal_still_restores_other_outputs(self):
        self.paths[1].unlink()
        unlink = Path.unlink
        def fail_remove(path, *args, **kwargs):
            if path == self.paths[1]:
                raise OSError('unlink injection')
            return unlink(path, *args, **kwargs)
        with patch.object(Path, 'unlink', fail_remove):
            with self.assertRaisesRegex(PipelineError, 'unlink injection') as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.write_outputs()
                    raise RuntimeError('body injection')
        self.assertIn('body injection', str(caught.exception))
        self.assertIn(str(self.paths[1]), str(caught.exception))
        self.assertEqual(self.paths[0].read_bytes(), b'old:archive')
        self.assertEqual(self.paths[2].read_bytes(), b'old:third')
        self.assertEqual(self.backups(), [])

    def test_success_cleanup_failure_never_rolls_back_and_continues_cleanup(self):
        unlink = Path.unlink
        attempted = []
        def fail_first(path, *args, **kwargs):
            if path.name.startswith('.m5-rollback-'):
                attempted.append(path)
                if len(attempted) == 1:
                    raise OSError('cleanup injection')
            return unlink(path, *args, **kwargs)
        with patch.object(Path, 'unlink', fail_first), patch.object(b.os, 'replace') as replace:
            with self.assertRaisesRegex(PipelineError, 'committed successfully') as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.write_outputs()
        replace.assert_not_called()
        self.assertEqual(len(attempted), 3)
        self.assertEqual(self.backups(), [attempted[0]])
        self.assertIn(str(attempted[0]), str(caught.exception))
        self.assertTrue(all(p.read_bytes() == b'new' for p in self.paths))

    def test_preparation_and_cleanup_errors_both_reported(self):
        unlink = Path.unlink
        def fail_cleanup(path, *args, **kwargs):
            if path.name.startswith('.m5-rollback-'):
                raise OSError('cleanup injection')
            return unlink(path, *args, **kwargs)
        with patch.object(b.shutil, 'copyfile', side_effect=OSError('copy injection')), \
                patch.object(Path, 'unlink', fail_cleanup):
            with self.assertRaises(PipelineError) as caught:
                with b.output_transaction(self.guard, self.paths):
                    self.fail('body ran')
        self.assertIn('copy injection', str(caught.exception))
        self.assertIn('cleanup injection', str(caught.exception))
        self.assertIn(str(self.backups()[0]), str(caught.exception))
        self.assertTrue(all(p.read_bytes() == b'old:' + p.name.encode() for p in self.paths))

    def test_interrupt_restores_outputs_and_preserves_original_exception(self):
        original = KeyboardInterrupt('interrupted')
        with self.assertRaises(KeyboardInterrupt) as caught:
            with b.output_transaction(self.guard, self.paths):
                self.write_outputs()
                raise original
        self.assertIs(caught.exception, original)
        self.assertEqual(self.backups(), [])
        self.assertTrue(all(p.read_bytes() == b'old:' + p.name.encode() for p in self.paths))


if __name__ == '__main__':
    unittest.main()
