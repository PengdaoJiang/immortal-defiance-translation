"""Synthetic portable-name and containment regressions; writes only to temp dirs."""
from pathlib import Path
import argparse
import errno
import hashlib
import io
import importlib.util
import subprocess
import sys
import json
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import archive_transport as transport
import m5_backup as backup
from portable_paths import destination, validate_names


class PortablePathsTests(unittest.TestCase):
    def test_host_independent_rejection(self):
        for name in ('/absolute', '../escape', 'a/../b', 'a//b', './x',
                     'C:/outside', 'C:relative', 'x:stream', 'x/y:stream',
                     '\\\\host\\share', '\\rooted', 'NUL', 'con.txt', 'LPT1.log',
                     'COM¹.txt', 'CONIN$', 'x.', 'x ', 'x/a. ', 'x\0y',
                     'x\ny', 'a?b', 'a*b', 'a|b', 'a<b', 'a>b', 'a"b'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    backup.safe(name)
                with self.assertRaises(ValueError):
                    transport.basename(name)

    def test_scope_sensitive_case_aliases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            scope = backup.Scope.__new__(backup.Scope)
            scope.config_path = root / 'scope.json'
            scope.tools = root / 'tools'
            scope.shared = root
            scope.repo = root
            scope.files = {}; scope.dirs = {}
            for name in ('.AWS/key', '.Env', '.ENV.local', '.Git/config', '.SSH/id'):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    scope.allowed(root / name)

    def test_project_name_validation(self):
        source = Path(__file__).resolve().parents[1] / 'project_paths.py'
        spec = importlib.util.spec_from_file_location('tested_project_paths', source)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        for name in ('a?b', 'a*b', 'a|b', 'a<b', 'a>b', 'a"b', 'a\nb',
                     'C:relative', 'a:ads', 'a/CONIN$', 'a/COM¹', 'a. ', '../x'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                module._relative(name)
        self.assertEqual(module._relative('data/中文/file.json'), ['data', '中文', 'file.json'])

    def test_verify_cli_needs_no_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp).resolve() / 'fixture.tar.gz'; self.archive(archive, ['中文/test'])
            result = subprocess.run([sys.executable, str(Path(backup.__file__)), 'verify', str(archive)],
                                    capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_temporary_evidence_requires_explicit_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(); config = root / 'scope.json'
            config.write_text(json.dumps({'schema': backup.BASE_SCHEMA,
                'canonical_repo': '{workspace}', 'recovery_dirs': {'evidence': '{temporary}/selected'},
                'recovery_files': {}}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'exact --temporary'):
                backup.Scope(config, root, root, root)
            evidence = root / 'evidence'; evidence.mkdir()
            scope = backup.Scope(config, root, root, root, evidence)
            self.assertEqual(scope.dirs['evidence'], evidence / 'selected')

    def test_collisions(self):
        for names in (['a', 'a'], ['a', 'A'], ['a', 'a/b'], ['A/x', 'a/y'],
                      ['é/x', 'e\u0301/y'], ['RESTORE-WIP.json', 'restore-wip.json']):
            with self.subTest(names=names), self.assertRaises(ValueError):
                validate_names(names)
        validate_names(['中文/a.txt', '中文/b.txt', 'other/file'])

    def test_real_target_containment(self):
        with tempfile.TemporaryDirectory() as tmp:
            temporary_root = Path(tmp).resolve()
            root = temporary_root / 'root'; root.mkdir()
            outside = temporary_root / 'outside'; outside.mkdir()
            self.assertEqual(destination(root, '中文/a'), root / '中文/a')
            try:
                (root / 'linked').symlink_to(outside, target_is_directory=True)
                (root / 'inside').symlink_to(root / '中文', target_is_directory=True)
            except (OSError, NotImplementedError) as exc:
                if (isinstance(exc, NotImplementedError) or
                        getattr(exc, 'errno', None) in (errno.EPERM, errno.EACCES, errno.ENOSYS, errno.ENOTSUP) or
                        getattr(exc, 'winerror', None) in (50, 1314)):
                    self.skipTest('Symlink creation unavailable: ' + str(exc))
                raise
            for name in ('linked/file', 'inside/file'):
                with self.assertRaises(ValueError):
                    destination(root, name)
            self.assertEqual(list(outside.iterdir()), [])

    @staticmethod
    def archive(path, names):
        rows = [{'path': name, 'bytes': 1, 'sha256': backup.sha(b'x')} for name in names]
        meta = {'required_wip_base': None, 'required_wip_deltas': [], 'files': rows}
        with tarfile.open(path, 'w:gz') as tar:
            for name, raw in [(name, b'x') for name in names] + [
                    ('RESTORE-WIP.json', json.dumps(meta).encode('utf-8'))]:
                member = tarfile.TarInfo(name); member.size = len(raw)
                tar.addfile(member, io.BytesIO(raw))

    def test_restore_rejects_before_creating_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for i, names in enumerate((['C:/escape'], ['NUL'], ['a', 'A'], ['a', 'a/b'])):
                archive = root / f'{i}.tar.gz'; self.archive(archive, names)
                output = root / f'out{i}'
                args = argparse.Namespace(inputs_json=None, base=archive, base_drive_id='fixture',
                    base_sha256=backup.file_identity(archive)['sha256'], parent_delta=[],
                    base_transport_manifest=None, output=output)
                with self.assertRaises(ValueError):
                    backup.restore(args, None)
                self.assertFalse(output.exists())

    def test_transport_unicode_and_manifest_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(); archive = root / '归档.tar.gz'; archive.write_bytes(b'test bytes')
            manifest = root / '清单.json'
            transport.prepare(archive, manifest)
            self.assertIn('归档', manifest.read_text(encoding='utf-8'))
            output = root / 'restored.tar.gz'
            transport.assemble(manifest, output, hashlib.sha256(manifest.read_bytes()).hexdigest())
            self.assertEqual(output.read_bytes(), archive.read_bytes())
            other = root / 'Case.tar.gz'; other.write_bytes(b'other')
            with self.assertRaises(ValueError):
                transport.prepare(other, root / 'case.TAR.GZ')

    def test_split_threshold_and_part_collision(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(transport, 'LIMIT', 8), patch.object(transport, 'PART_BYTES', 4):
            root = Path(tmp).resolve(); archive = root / 'sample.tar.gz'; archive.write_bytes(b'12345678')
            with self.assertRaises(ValueError):
                transport.prepare(archive, root / 'SAMPLE.tar.gz.PART001')
            self.assertFalse((root / 'sample.tar.gz.part001').exists())
            manifest = root / 'manifest.json'
            result = transport.prepare(archive, manifest)
            self.assertEqual(result['transport_file_count'], 2)
            output = root / 'assembled.tar.gz'
            transport.assemble(manifest, output, hashlib.sha256(manifest.read_bytes()).hexdigest())
            self.assertEqual(output.read_bytes(), archive.read_bytes())


if __name__ == '__main__':
    unittest.main()
