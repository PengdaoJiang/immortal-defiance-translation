"""Focused synthetic compatibility tests and read-only real P/C root parsing.

No real A, source/target read, literary acceptance, Git or native operation.
Launch only after the repository bytecode guard, with a fresh external prefix.
"""
import copy
import hashlib
import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent / 'latest-main'
sys.path.insert(0, str(REPO / 'scripts/optimized_translation'))
sys.path.insert(0, str(HERE))

import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture, CombinedReaderTests, ROOT, TARGET

SCHEMA = 'm6-independent-counter-review-output-locks-v1'
ROLE = 'independent C'
P_DIR = 'data/editorial/m6/v06/read-474-489-continuation-20261110'
C_DIR = 'data/editorial/m6/v06/counter-474-489-continuation-20261110'
REAL_P = '/root/continue_m6_translation/produce_v06_continuous_slice'
REAL_C = '/root/continue_m6_translation/review_v06_continuous_slice'
P_SHA = '9aa5966154589bab03e6125d5e7710d21bac5d4f5e1eb65686af6b6591091294'
C_SHA = '5876b8a8a4dcd26de055639d87dfbb41494a7b00ac6909389dc95099384b91ee'


class AliasFixture(Fixture):
    def alias(self, index=0, canonical=False):
        component = self.components[index]
        path = 'fixture/' + component['component_id'] + '/C/output-locks.json'
        lock = self.doc(path)
        lock.update(schema=SCHEMA, role=ROLE, worker=component['counter_reviewer_task_id'],
                    producer=component['producer_task_id'],
                    exact_producer_root=copy.deepcopy(component['producer_output_lock']))
        if not canonical:
            del lock['counter_reviewer_task_id']
            del lock['producer_task_id']
        self.write_c(lock, index)
        return self

    def write_c(self, lock, index=0):
        component = self.components[index]
        path = 'fixture/' + component['component_id'] + '/C/output-locks.json'
        component['counter_output_lock'] = self.put(path, lock)
        self.seal_a()

    def c_lock(self, index=0):
        return self.doc('fixture/' + self.components[index]['component_id'] + '/C/output-locks.json')


class CounterIdentityCompatibilityTests(unittest.TestCase):
    def reject(self, fixture, message='.'):
        with self.assertRaisesRegex(b.Rejected, message):
            fixture.prepare()

    def test_isolated_candidate_and_scratch_locations(self):
        self.assertEqual(pathlib.Path(c.__file__).resolve(), HERE / 'combined_adjudication.py')
        self.assertEqual(pathlib.Path(tempfile.gettempdir()).resolve(), HERE / 'synthetic-scratch')
        self.assertFalse(pathlib.Path(sys.pycache_prefix).exists())
        self.assertTrue(sys.dont_write_bytecode)

    def test_alias_only_exact_C_root_prepares_synthetic_candidate_without_mutation(self):
        f = AliasFixture().alias()
        before = dict(f.data)
        plan, patches = f.prepare()
        self.assertEqual(f.data, before)
        self.assertEqual(plan['components'][0]['producer_task_id'], '/root/old_p')
        self.assertEqual(plan['components'][0]['counter_reviewer_task_id'], '/root/old_c')
        self.assertEqual(b.strict_json(patches[TARGET])['segments'][0]['en'], 'First accepted.')
        self.assertFalse(plan['new_approval'])
        self.assertFalse(plan['formal_installation'])
        self.assertEqual(f.git_calls, [])

    def test_canonical_and_alias_synthetic_payloads_are_identical(self):
        canonical = AliasFixture()
        alias = AliasFixture().alias(0).alias(1)
        self.assertEqual(canonical.prepare()[1], alias.prepare()[1])

    def test_agreeing_canonical_and_alias_declarations_all_work(self):
        f = AliasFixture().alias(canonical=True)
        lock = f.c_lock()
        lock.update(counter_task_id=lock['worker'], task_id=lock['worker'])
        f.write_c(lock)
        f.prepare()

    def test_conflicting_or_empty_canonical_counter_declarations_never_fall_back(self):
        for field in ('counter_reviewer_task_id', 'counter_task_id', 'task_id'):
            for value in ('/root/wrong_c', '', None, 7):
                with self.subTest(field=field, value=value):
                    f = AliasFixture().alias()
                    lock = f.c_lock(); lock[field] = value; f.write_c(lock)
                    self.reject(f, 'identity correspondence')

    def test_conflicting_or_empty_canonical_producer_declaration_never_falls_back(self):
        for value in ('/root/wrong_p', '', None, 7):
            with self.subTest(value=value):
                f = AliasFixture().alias()
                lock = f.c_lock(); lock['producer_task_id'] = value; f.write_c(lock)
                self.reject(f, 'C-to-P')

    def test_aliases_require_both_exact_canonical_task_values(self):
        for field in ('worker', 'producer'):
            for value in ('', None, 7, True, [], {}, 'some person', '/root/Upper',
                          '/root/old-c', '/root/old_c ', '/root//old_c',
                          'ABCDEF00-0000-0000-0000-000000000000'):
                with self.subTest(field=field, value=value):
                    f = AliasFixture().alias(canonical=True)
                    lock = f.c_lock(); lock[field] = value; f.write_c(lock)
                    self.reject(f, 'exact canonical task identities')
            with self.subTest(field=field, missing=True):
                f = AliasFixture().alias(canonical=True)
                lock = f.c_lock(); del lock[field]; f.write_c(lock)
                self.reject(f, 'exact canonical task identities')

    def test_task_path_and_lowercase_UUID_syntax_do_not_normalize_identity(self):
        for worker, producer in (
            ('/root/test_c', '/root/test_p'),
            ('01234567-89ab-cdef-0123-456789abcdef', 'fedcba98-7654-3210-fedc-ba9876543210'),
        ):
            lock = {'schema': SCHEMA, 'role': ROLE, 'worker': worker, 'producer': producer,
                    'exact_producer_root': {}}
            c._counter_lock_id(lock, 'counter_reviewer_task_id', worker)
            c._counter_lock_id(lock, 'producer_task_id', producer)
            with self.assertRaisesRegex(b.Rejected, 'identity correspondence'):
                c._counter_lock_id(lock, 'counter_reviewer_task_id', worker + '_other')

    def test_unknown_or_missing_schema_role_cannot_enable_aliases(self):
        for canonical in (False, True):
            for field, value in (('schema', None), ('schema', 'unknown'),
                                 ('role', None), ('role', 'producer'),
                                 ('role', 'counter-reviewer'), ('role', 'adjudicator')):
                with self.subTest(canonical=canonical, field=field, value=value):
                    f = AliasFixture().alias(canonical=canonical)
                    lock = f.c_lock()
                    if value is None:
                        del lock[field]
                    else:
                        lock[field] = value
                    f.write_c(lock)
                    self.reject(f, 'unsupported C identity alias schema or role')

    def test_no_root_identity_is_not_recovered_from_input_manifest(self):
        f = AliasFixture()
        lock = f.c_lock(); del lock['counter_reviewer_task_id']; f.write_c(lock)
        self.reject(f, 'identity correspondence')
        f = AliasFixture().alias()
        lock = f.c_lock(); del lock['worker']; del lock['producer']; f.write_c(lock)
        self.reject(f, 'identity correspondence')

    def test_correct_schema_alone_cannot_supply_missing_producer_identity(self):
        f = AliasFixture()
        lock = f.c_lock(); lock.update(schema=SCHEMA, role=ROLE)
        del lock['producer_task_id']; f.write_c(lock)
        self.reject(f, 'C-to-P')

    def test_external_component_counter_and_producer_IDs_still_bind(self):
        f = AliasFixture().alias()
        f.components[0]['counter_reviewer_task_id'] = '/root/wrong_c'; f.seal_a()
        self.reject(f, 'identity correspondence')
        f = AliasFixture().alias()
        lock = f.c_lock(); lock['producer'] = '/root/wrong_p'; f.write_c(lock)
        self.reject(f, 'C-to-P')
        f = AliasFixture().alias()
        f.components[0]['producer_task_id'] = '/root/wrong_p'; f.seal_a()
        self.reject(f, 'identity correspondence')

    def test_empty_external_component_IDs_rejected(self):
        for field in ('producer_task_id', 'counter_reviewer_task_id'):
            for value in ('', None):
                with self.subTest(field=field, value=value):
                    f = AliasFixture().alias()
                    f.components[0][field] = value; f.seal_a()
                    self.reject(f, 'actual participating P/C IDs')

    def test_same_P_C_A_identity_rejected(self):
        for left, right in (('producer_task_id', 'counter_reviewer_task_id'),
                            ('producer_task_id', 'adjudicator_task_id'),
                            ('counter_reviewer_task_id', 'adjudicator_task_id')):
            with self.subTest(left=left, right=right):
                f = AliasFixture().alias()
                f.components[0][left] = f.a[right] if right == 'adjudicator_task_id' else f.components[0][right]
                f.seal_a()
                self.reject(f, 'three distinct')
        f = AliasFixture().alias()
        lock = f.c_lock(); lock['producer'] = lock['worker']; f.write_c(lock)
        self.reject(f, 'distinct P/C')

    def test_aliases_never_authorize_other_roles_or_global_id_helper(self):
        lock = {'schema': SCHEMA, 'role': ROLE, 'worker': '/root/c', 'producer': '/root/p',
                'exact_producer_root': {}}
        for field in ('producer_task_id', 'counter_reviewer_task_id', 'adjudicator_task_id'):
            with self.subTest(field=field):
                with self.assertRaisesRegex(b.Rejected, 'identity correspondence'):
                    c._id(lock, field, '/root/c')
        with self.assertRaisesRegex(b.Rejected, 'C lock identity field'):
            c._counter_lock_id(lock, 'adjudicator_task_id', '/root/c')
        f = AliasFixture().alias()
        path = 'fixture/old/P/output-locks.json'; lock = f.doc(path)
        del lock['producer_task_id']; lock.update(schema=SCHEMA, role=ROLE, worker='/root/old_p')
        f.components[0]['producer_output_lock'] = f.put(path, lock); f.seal_a()
        self.reject(f, 'identity correspondence')

    def test_explicit_producer_root_missing_or_malformed_rejected(self):
        values = (None, [], {}, {'path': 'fixture/other/P/output-locks.json', 'bytes': 1, 'sha256': 'F' * 64},
                  {'path': 'fixture/old/P/output-locks.json', 'bytes': True, 'sha256': 'F' * 64},
                  {'path': 'fixture/old/P/output-locks.json', 'bytes': 1, 'sha256': None})
        for value in values:
            with self.subTest(value=value):
                f = AliasFixture().alias()
                lock = f.c_lock(); lock['exact_producer_root'] = value; f.write_c(lock)
                self.reject(f, 'upstream freeze mismatch')
        f = AliasFixture().alias()
        lock = f.c_lock(); del lock['exact_producer_root']; f.write_c(lock)
        self.reject(f, 'upstream freeze missing')

    def test_each_explicit_root_identity_and_both_root_spellings_must_agree(self):
        for field, value in (('path', 'fixture/other/P/output-locks.json'), ('bytes', 0), ('sha256', 'F' * 64)):
            with self.subTest(field=field):
                f = AliasFixture().alias()
                lock = f.c_lock(); lock['exact_producer_root'][field] = value; f.write_c(lock)
                self.reject(f, 'upstream freeze mismatch')
        f = AliasFixture().alias()
        lock = f.c_lock(); lock['input_freeze_ref'] = copy.deepcopy(lock['exact_producer_root'])
        lock['input_freeze_ref']['sha256'] = 'F' * 64; f.write_c(lock)
        self.reject(f, 'upstream freeze mismatch')

    def test_alias_root_does_not_replace_exact_P_root_in_C_manifest(self):
        f = AliasFixture().alias()
        path = 'fixture/old/C/input-locks.json'; inputs = f.doc(path)
        inputs['exact_producer'] = []; f.put(path, inputs)
        lock = f.c_lock(); lock['files'] = [f.evidence(row['path']) for row in lock['files']]
        f.write_c(lock)
        self.reject(f, 'exact locked P root')

    def test_direct_role_output_identity_checks_unchanged(self):
        f = AliasFixture().alias()
        f.data['fixture/old/C/report.md'] += b'corrupted'
        self.reject(f, 'selected direct input changed')


class ReadOnlyRoots(b.Snapshot):
    """Disk-only bounded parser. Not a Git-tree or acceptance verification."""
    def __init__(self):
        self.read_paths = []
        self.data = {}
        self.admitted = {}
        self.commit = 'disk-only-no-Git-tree-claim'
        allowed = {
            P_DIR + '/' + name for name in ('output-locks.json', 'input-locks.json', 'producer-reading.md', 'changes.json')
        } | {
            C_DIR + '/' + name for name in ('output-locks.json', 'input-locks.json', 'counter-review.md', 'reading-scope.md')
        }
        self.data = {path: (REPO / path).read_bytes() for path in sorted(allowed)}

    def read(self, path):
        if path not in self.data:
            raise AssertionError('outside bounded P/C root/output allowlist: ' + path)
        self.read_paths.append(path)
        return self.data[path]

    def ref(self, path):
        raw = self.read(path)
        return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()

    def git(self, *args):
        raise AssertionError('Git operation forbidden in real-root parser')


class RealRootReadOnlyTests(unittest.TestCase):
    def test_exact_original_roots_outputs_and_C_to_P_edges_parse_without_real_A(self):
        snapshot = ReadOnlyRoots()
        before = dict(snapshot.data)
        proot = snapshot.evidence(P_DIR + '/output-locks.json')
        croot = snapshot.evidence(C_DIR + '/output-locks.json')
        self.assertEqual((proot['bytes'], proot['sha256']), (5210, P_SHA))
        self.assertEqual((croot['bytes'], croot['sha256']), (3326, C_SHA))
        plock, poutputs, pinputs = c._role(snapshot, proot, REAL_P, 'producer_task_id')
        clock, coutputs, cinputs = c._role(snapshot, croot, REAL_C, 'counter_reviewer_task_id')
        c._counter_producer(clock, REAL_P, proot)
        self.assertTrue(any(c._same(proot, row) for row in b.collect_rows(cinputs)))
        selected = c._selected_edges(snapshot, [proot, poutputs[P_DIR + '/input-locks.json']], cinputs)
        self.assertEqual(len(selected), 2)
        self.assertEqual(cinputs['counter_reviewer_task_id'], REAL_C)
        self.assertEqual(cinputs['task_id'], REAL_C)
        self.assertEqual(cinputs['producer_task_id'], REAL_P)
        delta = snapshot.doc(P_DIR + '/changes.json')
        c._id(delta, 'producer_task_id', REAL_P)
        self.assertEqual(len(delta['changes']), 25)
        if 'change_count' in delta:
            self.assertEqual(delta['change_count'], 25)
        self.assertEqual((len(poutputs), len(coutputs)), (3, 3))
        self.assertEqual(sum(row['paragraph_count'] for row in cinputs['coverage']), 1008)
        self.assertEqual(sum(row['retain_other_paragraphs'] for row in cinputs['coverage']), 983)
        self.assertEqual(snapshot.data, before)
        after = {path: (REPO / path).read_bytes() for path in before}
        self.assertEqual(after, before)
        report = {
            'kind': 'read-only real P/C parsing, not literary acceptance or real final QA',
            'producer_task_id': REAL_P, 'counter_reviewer_task_id': REAL_C,
            'producer_root': {k: proot[k] for k in ('path', 'bytes', 'sha256')},
            'counter_root': {k: croot[k] for k in ('path', 'bytes', 'sha256')},
            'producer_outputs': list(poutputs.values()), 'counter_outputs': list(coutputs.values()),
            'C_root_exact_producer_root_matches': True, 'C_manifest_exact_P_root_matches': True,
            'C_manifest_canonical_IDs_agree_with_root_aliases': True,
            'real_A_created_or_read': False, 'real_prepare_or_scoped_QA_run': False,
            'source_or_target_files_read': False, 'Git_or_native_operations': False,
            'all_eight_original_files_unchanged': True,
            'P_delta_top_level_keys': sorted(delta),
            'P_delta_change_key_sets': sorted({','.join(sorted(row)) for row in delta['changes']}),
            'eight_file_identities': {path: {'bytes': len(raw), 'sha256': b.sha(raw)} for path, raw in sorted(before.items())},
            'bounded_file_count': len(before), 'bounded_bytes': sum(map(len, before.values())),
        }
        (HERE / 'REAL_ROOT_READ.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')


def suite():
    result = unittest.TestSuite()
    loader = unittest.TestLoader()
    result.addTests(loader.loadTestsFromTestCase(CounterIdentityCompatibilityTests))
    result.addTests(loader.loadTestsFromTestCase(RealRootReadOnlyTests))
    # Reuse four existing checks only, not the entire historical protocol suite.
    for name in (
        'test_two_real_components_same_target_preserve_provenance_and_all_other_fields',
        'test_legacy_files_local_outputs_and_future_null_roles_are_preserved',
        'test_missing_exact_P_root_in_C_input_rejected',
        'test_C_to_P_identity_mismatch_rejected',
    ):
        result.addTest(CombinedReaderTests(name))
    return result


if __name__ == '__main__':
    run = unittest.TextTestRunner(verbosity=2).run(suite())
    raise SystemExit(not run.wasSuccessful())
