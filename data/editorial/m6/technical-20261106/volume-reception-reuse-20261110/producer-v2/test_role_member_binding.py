"""Only the v2 role-member fix; no real prepare, QA, writer or Git invocation."""
import ast
import copy
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
HOME = HERE.parent.parent
spec = importlib.util.spec_from_file_location('volume_receiver_v2', HERE / 'receive_volume.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def identity(path, raw):
    return {'path': path, 'bytes': len(raw), 'sha256': v.sha(raw),
            'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


class SnapshotStub:
    def __init__(self, relative, raw):
        self.relative, self.raw = relative, raw
        self.expected = identity(relative, raw)
        self.ref_calls = []
    def verify(self, row):
        if row['path'] != self.relative or row['bytes'] != len(self.raw) or row['sha256'] != v.sha(self.raw):
            raise RuntimeError('stub direct content identity mismatch')
    def ref(self, path):
        self.ref_calls.append(path)
        if path != self.relative:
            raise RuntimeError('stub wrong Git path')
        return self.expected['git_blob']
    def read(self, path):
        if path != self.relative:
            raise RuntimeError('stub wrong read path')
        return self.raw


class FrozenInputMemberTests(unittest.TestCase):
    def setUp(self):
        self.external = identity('data/editorial/m6/v03/SYNTHETIC/input-locks.json', b'synthetic')
        self.member = {k: val for k, val in self.external.items() if k != 'git_blob'}
    def test_actual_frozen_V03_P_member_without_blob_matches_content(self):
        rel = 'data/editorial/m6/v03/volume-producer-20261110/'
        root_raw = (HOME / 'latest-main' / rel / 'output-locks.json').read_bytes()
        self.assertEqual(len(root_raw), 7461)
        self.assertEqual(v.sha(root_raw), '297b06cd45a2d59ccb0e6b16617fcfbb7c271f021b29e52ea21d96be81498660')
        raw = (HOME / 'latest-main' / rel / 'input-locks.json').read_bytes()
        self.assertEqual(len(raw), 55233)
        self.assertEqual(v.sha(raw), 'd09dd90753584d51a1cad78b54b52c9e6fa8fb322a95e4b4d1afb46887bb2172')
        external = identity(rel + 'input-locks.json', raw)
        member = next(x for x in v.js(root_raw)['outputs'] if x['path'] == external['path'])
        self.assertEqual(set(member), {'path', 'bytes', 'sha256'})
        v.check_row(external)
        self.assertTrue(v.same_frozen_input_member(member, external))
        # The old, still-strong comparator remains false for this representation.
        self.assertFalse(v.same_row(member, external))
        # Exact content membership does not replace the independent blob check.
        snapshot = SnapshotStub(external['path'], raw)
        v.verify_row(snapshot, HOME / 'latest-main', external)
        self.assertEqual(snapshot.ref_calls, [external['path']])
    def test_wrong_path_bytes_hash_or_missing_member_field_refused(self):
        for mutate in [lambda x: x.update(path='wrong'), lambda x: x.update(bytes=x['bytes'] + 1),
                       lambda x: x.update(sha256='0' * 64), lambda x: x.pop('sha256')]:
            member = copy.deepcopy(self.member); mutate(member)
            self.assertFalse(v.same_frozen_input_member(member, self.external))
        upper = dict(self.member, sha256=self.member['sha256'].upper())
        self.assertTrue(v.same_frozen_input_member(upper, self.external))
    def test_present_member_blob_must_agree_neither_null_nor_wrong_is_absent(self):
        self.assertTrue(v.same_frozen_input_member(dict(self.member, git_blob=self.external['git_blob']), self.external))
        for blob in ('0' * 40, None, ''):
            self.assertFalse(v.same_frozen_input_member(dict(self.member, git_blob=blob), self.external))
    def test_external_blob_still_mandatory_in_contract(self):
        with self.assertRaises(RuntimeError): v.check_row(self.member)
        for blob in (None, '', 'not-a-blob'):
            with self.assertRaises(RuntimeError): v.check_row(dict(self.external, git_blob=blob))
    def test_wrong_external_blob_not_hidden_by_root_missing_blob(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            relative = self.external['path']
            path = root / relative; path.parent.mkdir(parents=True); path.write_bytes(b'synthetic')
            wrong_external = dict(self.external, git_blob='0' * 40)
            self.assertTrue(v.same_frozen_input_member(self.member, wrong_external))
            snapshot = SnapshotStub(relative, b'synthetic')
            with self.assertRaisesRegex(RuntimeError, 'external domain Git-blob pin mismatch'):
                v.verify_row(snapshot, root, wrong_external)
            self.assertEqual(snapshot.ref_calls, [relative])
            v.verify_row(SnapshotStub(relative, b'synthetic'), root, self.external)
    def test_other_same_row_comparisons_stay_strong(self):
        self.assertTrue(v.same_row(self.external, dict(self.external)))
        self.assertFalse(v.same_row(self.member, self.external))
        self.assertFalse(v.same_row(dict(self.external, git_blob='0' * 40), self.external))
        old = ast.parse((HERE.parent / 'receive_volume.py').read_text())
        new = ast.parse((HERE / 'receive_volume.py').read_text())
        for name in ('same_row', 'verify_row', 'check_row', 'configure'):
            left = next(x for x in old.body if isinstance(x, ast.FunctionDef) and x.name == name)
            right = next(x for x in new.body if isinstance(x, ast.FunctionDef) and x.name == name)
            self.assertEqual(ast.dump(left), ast.dump(right))
        calls = [node for node in ast.walk(new) if isinstance(node, ast.Call) and
                 isinstance(node.func, ast.Name) and node.func.id == 'same_frozen_input_member']
        self.assertEqual(len(calls), 1)
    def test_duplicate_exact_members_do_not_meet_unique_ownership(self):
        outputs = [dict(self.member), dict(self.member)]
        self.assertEqual(sum(v.same_frozen_input_member(x, self.external) for x in outputs), 2)
        self.assertNotEqual(sum(v.same_frozen_input_member(x, self.external) for x in outputs), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
