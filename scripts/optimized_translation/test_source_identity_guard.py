"""Tiny synthetic Git/source fixtures only. Never reads the project's corpus."""
import copy
import hashlib
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import mainline_bridge as b
import scoped_source as s


UNIT = 'SU-000001'
ORDINARY = 'fixture/evidence.md'
ALIAS = 'translation/en/units/source-byte-alias.json'


class TinyFixture:
    def __init__(self, folder):
        self.repo = pathlib.Path(folder) / 'repo'
        self.repo.mkdir()
        self.data = {s.SOURCE_GUARDS[0]: b'synthetic baseline',
                     s.SOURCE_GUARDS[1]: b'{}', ORDINARY: b'ordinary locked evidence'}
        self.index = {'format': 'pinned-source-ranges/v1', 'guards': {}, 'files': {}}
        for kind, path in s.SOURCE_FILES.items():
            raw = b''
            ranges = {}
            for number in (1, 2):
                unit = 'SU-%06d' % number
                row = {'source_unit_id': unit}
                if kind == 'paragraphs':
                    text = 'synthetic source %d' % number
                    row.update(paragraph_id=unit+'-P0001', zh_critical=text,
                               zh_diplomatic=text, critical_sha256=b.sha(text.encode()).upper(),
                               diplomatic_sha256=b.sha(text.encode()).upper())
                chunk = b.canonical(row) + b'\n'
                ranges[unit] = {'offset': len(raw), 'bytes': len(chunk),
                                'rows': 1, 'sha256': b.sha(chunk)}
                raw += chunk
            self.data[path] = raw
            self.index['files'][kind] = {'path': path, 'bytes': len(raw),
                                        'sha256': b.sha(raw), 'ranges': ranges}
        self.data[ALIAS] = self.data[s.SOURCE_FILES['units']]
        for path, raw in self.data.items():
            target = self.repo/path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        self.git('init', '-b', 'main')
        self.commit_all()
        snapshot = b.Snapshot(self.repo, self.commit)
        self.basis = {path: snapshot.ref(path) for path in (*s.SOURCE_GUARDS, *s.SOURCE_FILES.values())}
        self.index['guards'] = {path: self.basis[path] for path in s.SOURCE_GUARDS}
        for entry in self.index['files'].values():
            entry['git_blob'] = self.basis[entry['path']]
        self.index_path = pathlib.Path(folder)/'index.json'
        self.index_raw = b.canonical(self.index)
        self.index_path.write_bytes(self.index_raw)
        self.digest = b.sha(self.index_raw)

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args],
                                       env=b.safe_git_env(), stderr=subprocess.DEVNULL).strip().decode()

    def commit_all(self):
        self.git('add', '.')
        self.git('-c', 'user.name=Synthetic Test', '-c', 'user.email=synthetic@example.invalid',
                 'commit', '-m', 'tiny synthetic fixture')
        self.commit = self.git('rev-parse', 'HEAD')

    def snapshot(self, admitted=True):
        return b.Snapshot(self.repo, self.commit, self.index_path, self.digest) if admitted else b.Snapshot(self.repo, self.commit)

    def row(self, kind):
        return {key: value for key, value in self.index['files'][kind].items() if key != 'ranges'}


class SourceIdentityGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='source-identity-tiny-')
        self.addCleanup(self.temp.cleanup)
        self.f = TinyFixture(self.temp.name)

    def test_admitted_verify_evidence_never_read_source_or_hash_source(self):
        snap = self.f.snapshot()
        with mock.patch.object(snap, 'read', side_effect=AssertionError('no full read')), \
             mock.patch.object(pathlib.Path, 'read_bytes', side_effect=AssertionError('no disk read')), \
             mock.patch.object(b, 'sha', side_effect=AssertionError('no source hash')), \
             mock.patch.object(snap, 'git', wraps=snap.git) as git:
            for kind in s.SOURCE_FILES:
                row = self.f.row(kind)
                self.assertIsNone(snap.verify(row))
                self.assertIsNone(snap.verify({**row, 'sha256': row['sha256'].upper()}))
                self.assertEqual(snap.evidence(row['path']), {'commit': snap.commit, **row})
            self.assertFalse(any(call.args[:2] == ('cat-file', 'blob') for call in git.call_args_list))
        self.assertEqual((snap.read_bytes, snap.cache), (0, {}))

    def test_ordinary_full_source_read_and_read_after_cache_are_rejected(self):
        snap = self.f.snapshot()
        self.assertEqual(snap.read(ALIAS), self.f.data[ALIAS])
        self.assertEqual(snap.ref(ALIAS), snap.ref(s.SOURCE_FILES['units']))
        for path in s.SOURCE_FILES.values():
            with self.subTest(path=path), mock.patch.object(snap, 'git', side_effect=AssertionError('no Git read')):
                with self.assertRaisesRegex(b.Rejected, 'whole source read forbidden'):
                    snap.read(path)
                with self.assertRaisesRegex(b.Rejected, 'explicit first source admission only'):
                    snap.read(path, source_admission=True)

    def test_unauthenticated_known_source_never_falls_back_to_hash(self):
        snap = self.f.snapshot(False)
        with mock.patch.object(snap, 'git', side_effect=AssertionError('no Git read')), \
             mock.patch.object(b, 'sha', side_effect=AssertionError('no source hash')):
            for kind, path in s.SOURCE_FILES.items():
                with self.subTest(kind=kind):
                    with self.assertRaisesRegex(b.Rejected, 'whole source read forbidden'):
                        snap.read(path)
                    with self.assertRaisesRegex(b.Rejected, 'authenticated source admission'):
                        snap.evidence(path)
                    with self.assertRaisesRegex(b.Rejected, 'authenticated source admission'):
                        snap.verify(self.f.row(kind))

    def test_source_row_bad_size_hash_and_optional_blob_rejected(self):
        snap = self.f.snapshot()
        for kind in s.SOURCE_FILES:
            row = self.f.row(kind)
            for key, value in (('bytes', row['bytes']+1), ('bytes', True), ('bytes', None),
                               ('sha256', '0'*64), ('sha256', None), ('sha256', 3),
                               ('git_blob', '0'*40), ('git_blob', None)):
                with self.subTest(kind=kind, key=key, value=value), self.assertRaisesRegex(b.Rejected, 'selected admitted input changed'):
                    snap.verify({**row, key: value})
            del row['git_blob']  # Existing path/bytes/SHA-only source rows remain supported.
            self.assertIsNone(snap.verify(row))
        self.assertEqual(snap.read_bytes, 0)

    def test_changed_index_authentication_missing_file_or_empty_guards_rejected(self):
        with self.assertRaisesRegex(b.Rejected, 'external admission identity'):
            b.Snapshot(self.f.repo, self.f.commit, self.f.index_path, '0'*64)
        for change in ('missing-source', 'empty-guards'):
            index = copy.deepcopy(self.f.index)
            if change == 'missing-source':
                del index['files']['units']
            else:
                index['guards'] = {}
            raw = b.canonical(index)
            altered = pathlib.Path(self.temp.name)/('altered-'+change+'.json')
            altered.write_bytes(raw)
            snap = b.Snapshot(self.f.repo, self.f.commit, altered, b.sha(raw))
            with mock.patch.object(snap, 'read', side_effect=AssertionError('no fallback read')):
                with self.assertRaisesRegex(b.Rejected, 'authenticated source admission'):
                    snap.evidence(s.SOURCE_FILES['units'])

    def test_changed_source_blob_and_guard_rejected(self):
        path = s.SOURCE_FILES['units']
        (self.f.repo/path).write_bytes(self.f.data[path]+b' ')
        self.f.commit_all()
        snap = self.f.snapshot()
        with mock.patch.object(snap, 'read', side_effect=AssertionError('no fallback read')):
            with self.assertRaisesRegex(b.Rejected, 'admitted source version changed'):
                snap.evidence(path)
        (self.f.repo/s.SOURCE_GUARDS[0]).write_bytes(b'changed synthetic guard')
        self.f.commit_all()
        with self.assertRaisesRegex(b.Rejected, 'source basis changed since admission'):
            self.f.snapshot()

    def test_existing_scoped_reader_only_reads_selected_ranges_and_rejects_corruption(self):
        snap = self.f.snapshot()
        reads = []
        original_open = pathlib.Path.open
        source_paths = {self.f.repo/path for path in s.SOURCE_FILES.values()}

        class RangeReader:
            def __init__(self, path, handle):
                self.path, self.handle = path, handle
            def __enter__(self):
                self.handle.__enter__()
                return self
            def __exit__(self, *args):
                return self.handle.__exit__(*args)
            def seek(self, offset):
                return self.handle.seek(offset)
            def read(self, size=-1):
                if size < 0:
                    raise AssertionError('unbounded source read')
                reads.append((self.path, size))
                return self.handle.read(size)

        def open_range(path, *args, **kwargs):
            handle = original_open(path, *args, **kwargs)
            return RangeReader(path, handle) if path in source_paths else handle

        with mock.patch.object(s, 'KNOWN_BASIS', self.f.basis), \
             mock.patch.object(pathlib.Path, 'open', new=open_range), \
             mock.patch.object(snap, 'read', side_effect=AssertionError('no Git source read')):
            selected = s.read(snap, self.f.index_path, self.f.digest, [UNIT])
        expected = [(self.f.repo/entry['path'], entry['ranges'][UNIT]['bytes']) for entry in self.f.index['files'].values()]
        self.assertCountEqual(reads, expected)
        self.assertEqual(selected['read_bytes'], sum(size for _, size in expected))
        self.assertLess(selected['read_bytes'], sum(entry['bytes'] for entry in self.f.index['files'].values()))
        self.assertEqual(snap.read_bytes, 0)
        for kind, path in s.SOURCE_FILES.items():
            original = self.f.data[path]
            (self.f.repo/path).write_bytes(b'!'+original[1:])
            with mock.patch.object(s, 'KNOWN_BASIS', self.f.basis):
                with self.subTest(kind=kind), self.assertRaisesRegex(b.Rejected, 'selected source bytes changed'):
                    s.read(snap, self.f.index_path, self.f.digest, [UNIT])
            (self.f.repo/path).write_bytes(original)
        self.f.index_path.write_bytes(self.f.index_raw+b' ')
        with mock.patch.object(s, 'KNOWN_BASIS', self.f.basis):
            with self.assertRaisesRegex(b.Rejected, 'external source index hash'):
                s.read(snap, self.f.index_path, self.f.digest, [UNIT])

    def test_explicit_first_build_supported_but_not_admitted_or_changed_basis(self):
        snap = self.f.snapshot(False)
        output = pathlib.Path(self.temp.name)/'first-build.json'
        with mock.patch.object(s, 'KNOWN_BASIS', self.f.basis), mock.patch.object(snap, 'read', wraps=snap.read) as read:
            result = s.build(snap, output)
        self.assertEqual(b.strict_json(output.read_bytes()), self.f.index)
        self.assertEqual(result['import_read_bytes'], sum(entry['bytes'] for entry in self.f.index['files'].values()))
        self.assertEqual([(call.args, call.kwargs) for call in read.call_args_list],
                         [((path,), {'source_admission': True}) for path in s.SOURCE_FILES.values()])
        admitted = self.f.snapshot()
        with mock.patch.object(s, 'KNOWN_BASIS', self.f.basis):
            with self.assertRaisesRegex(b.Rejected, 'explicit first source admission only'):
                s.build(admitted, pathlib.Path(self.temp.name)/'must-not-build.json')
        self.assertEqual(admitted.read_bytes, 0)
        bad_basis = {**self.f.basis, s.SOURCE_GUARDS[0]: '0'*40}
        with mock.patch.object(s, 'KNOWN_BASIS', bad_basis), mock.patch.object(snap, 'read', side_effect=AssertionError('no read')):
            with self.assertRaisesRegex(b.Rejected, 'unsupported changed source basis'):
                s.build(snap, output)
        with self.assertRaisesRegex(b.Rejected, 'explicit first source admission only'):
            self.f.snapshot(False).read(ORDINARY, source_admission=True)

    def test_ordinary_originals_still_check_exact_bytes_sha_and_git_content(self):
        snap = self.f.snapshot()
        raw = self.f.data[ORDINARY]
        row = {'path': ORDINARY, 'bytes': len(raw), 'sha256': b.sha(raw)}
        self.assertEqual(snap.verify(row), raw)
        self.assertEqual(snap.evidence(ORDINARY)['sha256'], b.sha(raw))
        self.assertEqual(snap.read_bytes, len(raw))
        for change in ({'bytes': len(raw)+1}, {'sha256': '0'*64}):
            with self.subTest(change=change), self.assertRaisesRegex(b.Rejected, 'selected direct input changed'):
                snap.verify({**row, **change})
        fresh = self.f.snapshot()
        git = fresh.git
        with mock.patch.object(fresh, 'git', side_effect=lambda *args: raw+b'!' if args[:2] == ('cat-file', 'blob') else git(*args)):
            with self.assertRaisesRegex(b.Rejected, 'Git content identity'):
                fresh.read(ORDINARY)


if __name__ == '__main__':
    unittest.main()
