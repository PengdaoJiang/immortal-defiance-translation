"""Independent bounded review: isolated candidate/base and synthetic guards.

Read-only real P/C parsing is separate from synthetic preparation. No real A,
real source/target reads, Git/native operations, or repository writes.
"""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
H = HERE.parent
R = H / 'latest-main'
CANDIDATE = H / 'counter-identity-compat-20261110/combined_adjudication.py'
BASE = R / 'scripts/optimized_translation/combined_adjudication.py'
C_SHA = 'd79ef45600a4ce75aa57fd5d70ced6326b656c5a99792c87e27770ff67869001'
B_SHA = '96d3898bc905b61fbe5b0d24235489dec82a2d31f309c5a727b053c7da06821a'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
assert sha(CANDIDATE.read_bytes()) == C_SHA
assert sha(BASE.read_bytes()) == B_SHA
assert sys.dont_write_bytecode and sys.pycache_prefix
assert not Path(sys.pycache_prefix).exists()
assert Path(tempfile.gettempdir()).resolve() == HERE / 'synthetic-scratch'
sys.path.insert(0, str(R / 'scripts/optimized_translation'))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

c = load('combined_adjudication', CANDIDATE)
base = load('independent_original_combined', BASE)
import mainline_bridge as b
import test_combined_adjudication as original_fixture
F = original_fixture.Fixture
TARGET = original_fixture.TARGET
SCHEMA = 'm6-independent-counter-review-output-locks-v1'
ROLE = 'independent C'
P = 'data/editorial/m6/v06/read-474-489-continuation-20261110'
C = 'data/editorial/m6/v06/counter-474-489-continuation-20261110'
REAL_P = '/root/continue_m6_translation/produce_v06_continuous_slice'
REAL_C = '/root/continue_m6_translation/review_v06_continuous_slice'
CHECKS = []


def counter_path(f, i=0):
    return 'fixture/' + f.components[i]['component_id'] + '/C/output-locks.json'


def write_counter(f, lock, i=0):
    f.components[i]['counter_output_lock'] = f.put(counter_path(f, i), lock)
    f.seal_a()


def alias(f, i=0, canonical_field=None):
    lock = f.doc(counter_path(f, i))
    lock.update(schema=SCHEMA, role=ROLE,
                worker=f.components[i]['counter_reviewer_task_id'],
                producer=f.components[i]['producer_task_id'],
                exact_producer_root=copy.deepcopy(f.components[i]['producer_output_lock']))
    del lock['counter_reviewer_task_id']
    del lock['producer_task_id']
    if canonical_field:
        lock[canonical_field] = lock['worker']
        lock['producer_task_id'] = lock['producer']
    write_counter(f, lock, i)
    return f


def refresh_c_inputs(f, document, i=0):
    prefix = 'fixture/' + f.components[i]['component_id'] + '/C/'
    f.put(prefix + 'input-locks.json', document)
    lock = f.doc(counter_path(f, i))
    key = 'files' if 'files' in lock else 'outputs'
    lock[key] = [f.evidence(row['path']) for row in lock[key]]
    write_counter(f, lock, i)


def prepare_as(f, reader):
    with mock.patch.object(original_fixture, 'c', reader):
        result = f.prepare()
    assert f.git_calls == []
    return result


class BoundedDisk(b.Snapshot):
    """Eight explicitly selected real artifacts, with any Git/read expansion fatal."""
    def __init__(self):
        allowed = [P + '/' + name for name in ('output-locks.json', 'input-locks.json', 'changes.json', 'producer-reading.md')]
        allowed += [C + '/' + name for name in ('output-locks.json', 'input-locks.json', 'counter-review.md', 'reading-scope.md')]
        self.originals = {p: (R / p).read_bytes() for p in allowed}
        self.commit = 'disk-only-not-Git-authenticated'
        self.admitted = {}
        self.read_paths = set()
    def read(self, path):
        if path not in self.originals:
            raise AssertionError('out-of-scope real read: ' + str(path))
        self.read_paths.add(path)
        return self.originals[path]
    def ref(self, path):
        raw = self.read(path)
        return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    def git(self, *args):
        raise AssertionError('real Git operations forbidden')


class IndependentChecks(unittest.TestCase):
    def rejects(self, f, message):
        with self.assertRaisesRegex(b.Rejected, message):
            prepare_as(f, c)

    def test_01_real_roots_and_all_four_locked_P_chain_edges(self):
        s = BoundedDisk()
        proot, croot = s.evidence(P + '/output-locks.json'), s.evidence(C + '/output-locks.json')
        self.assertEqual((proot['bytes'], proot['sha256']), (5210, '9aa5966154589bab03e6125d5e7710d21bac5d4f5e1eb65686af6b6591091294'))
        self.assertEqual((croot['bytes'], croot['sha256']), (3326, '5876b8a8a4dcd26de055639d87dfbb41494a7b00ac6909389dc95099384b91ee'))
        plock, poutputs, pinputs = c._role(s, proot, REAL_P, 'producer_task_id')
        clock, coutputs, cinputs = c._role(s, croot, REAL_C, 'counter_reviewer_task_id')
        c._counter_producer(clock, REAL_P, proot)
        self.assertEqual((clock['schema'], clock['role'], clock['worker'], clock['producer']), (SCHEMA, ROLE, REAL_C, REAL_P))
        self.assertEqual(cinputs['counter_reviewer_task_id'], REAL_C)
        self.assertEqual(cinputs['task_id'], REAL_C)
        self.assertEqual(cinputs['producer_task_id'], REAL_P)
        expected = {proot['path']: proot, **poutputs}
        actual = c._selected_edges(s, cinputs['complete_locked_P_chain'], cinputs)
        self.assertEqual(set(actual), set(expected))
        for path, row in expected.items():
            self.assertTrue(c._same(actual[path], row))
        delta = s.doc(P + '/changes.json')
        c._id(delta, 'producer_task_id', REAL_P)
        self.assertEqual(len(delta['changes']), 25)
        self.assertTrue(all(s.originals[p] == (R / p).read_bytes() for p in s.originals))
        self.assertEqual(s.read_paths, set(s.originals))
        report = {'scope': 'eight explicit real P/C artifacts only; disk parsing, not Git authentication, real A or QA',
                  'files': {p: {'bytes': len(raw), 'sha256': sha(raw)} for p, raw in sorted(s.originals.items())},
                  'file_count': len(s.originals), 'bytes': sum(map(len, s.originals.values())),
                  'all_four_C_manifest_P_edges_exact': True, 'all_originals_unchanged': True}
        (HERE / 'REAL_LINK_CHECK.json').write_text(json.dumps(report, indent=2) + '\n')
        CHECKS.append('real selected roots, six children, all four C→P-chain edges exact; originals unchanged')

    def test_02_canonical_differential_and_mixed_alias_order(self):
        for use_pointer in (False, True):
            canonical = F()
            if use_pointer:
                for i in range(2):
                    lock = canonical.doc(counter_path(canonical, i))
                    lock['input_freeze_ref'] = copy.deepcopy(canonical.components[i]['producer_output_lock'])
                    lock['input_freeze_ref']['sha256'] = lock['input_freeze_ref']['sha256'].upper()
                    write_counter(canonical, lock, i)
            old_plan, old_patches = prepare_as(canonical, base)
            new_plan, new_patches = prepare_as(canonical, c)
            for volatile in ('prepare_seconds', 'read_bytes'):
                old_plan.pop(volatile); new_plan.pop(volatile)
            self.assertEqual((old_plan, old_patches), (new_plan, new_patches))
            for i, spelling in ((0, 'counter_task_id'), (1, 'task_id')):
                mixed = F()
                alias(mixed, i, spelling)
                before = dict(mixed.data)
                plan, patches = prepare_as(mixed, c)
                self.assertEqual(patches, old_patches)
                self.assertEqual(plan['changes'], new_plan['changes'])
                self.assertEqual(before, mixed.data)
                self.assertFalse(plan['formal_installation'] or plan['new_approval'])
        CHECKS.append('base/candidate canonical plans equal except timing/read counts; both mixed alias positions preserve payloads and provenance')

    def test_03_partial_alias_unknown_schema_and_false_canonical_never_fall_back(self):
        variants = [('schema', 'm6-independent-counter-review-output-locks-v2'), ('role', 'independent C '),
                    ('worker', None), ('producer', None), ('task_id', None),
                    ('counter_task_id', '/root/another_c'), ('producer_task_id', '/root/another_p')]
        for key, value in variants:
            with self.subTest(key=key, value=value):
                f = alias(F(), 0, 'counter_reviewer_task_id')
                lock = f.doc(counter_path(f)); lock[key] = value; write_counter(f, lock)
                self.rejects(f, '(alias schema or role|exact canonical task|identity correspondence)')
        CHECKS.append('partial/malformed alias and unknown exact protocol reject even alongside otherwise valid canonical declarations')

    def test_04_external_identity_and_every_role_collision_remain_mandatory(self):
        for left, right in (('producer_task_id', 'counter_reviewer_task_id'),
                            ('producer_task_id', 'adjudicator_task_id'),
                            ('counter_reviewer_task_id', 'adjudicator_task_id')):
            f = alias(F())
            f.components[0][left] = f.a[right] if right == 'adjudicator_task_id' else f.components[0][right]
            f.seal_a(); self.rejects(f, 'three distinct')
        for field in ('producer_task_id', 'counter_reviewer_task_id'):
            f = alias(F()); f.components[0][field] = '/root/unselected'; f.seal_a()
            self.rejects(f, 'identity correspondence')
        CHECKS.append('externally chosen IDs bind; all P=C/P=A/C=A collisions reject before downstream work')

    def test_05_both_pointer_spellings_and_actual_locked_input_are_required(self):
        f = alias(F()); lock = f.doc(counter_path(f))
        lock['input_freeze_ref'] = copy.deepcopy(lock['exact_producer_root'])
        lock['input_freeze_ref']['bytes'] += 1; write_counter(f, lock)
        self.rejects(f, 'upstream freeze mismatch')
        f = alias(F()); inputs = f.doc('fixture/old/C/input-locks.json')
        inputs['exact_producer'][0]['sha256'] = '0' * 64
        refresh_c_inputs(f, inputs)
        self.rejects(f, 'C must name the exact locked P root')
        f = alias(F()); lock = f.doc(counter_path(f)); del lock['exact_producer_root']; write_counter(f, lock)
        self.rejects(f, 'upstream freeze missing')
        CHECKS.append('correct alias pointer cannot waive contradictory input_freeze_ref, false C-input P-root hash, or missing exact_producer_root')

    def test_06_report_and_manifest_ids_do_not_repair_missing_root_ids(self):
        f = F(); lock = f.doc(counter_path(f)); del lock['counter_reviewer_task_id']; write_counter(f, lock)
        inputs = f.doc('fixture/old/C/input-locks.json')
        inputs.update(worker='/root/old_c', producer='/root/old_p', task_id='/root/old_c', complete=True)
        refresh_c_inputs(f, inputs)
        self.rejects(f, 'identity correspondence')
        CHECKS.append('input-manifest identities/booleans do not supply missing C-root responsibility')

    def test_07_alias_does_not_extend_producer_delta_adjudicator_or_generic_id(self):
        doc = {'schema': SCHEMA, 'role': ROLE, 'worker': '/root/old_c', 'producer': '/root/old_p', 'exact_producer_root': {}}
        for role in ('producer_task_id', 'counter_reviewer_task_id', 'adjudicator_task_id'):
            with self.assertRaises(b.Rejected): c._id(doc, role, '/root/old_c')
        for role in ('P', 'delta', 'A'):
            f = F()
            if role == 'P':
                path = 'fixture/old/P/output-locks.json'; d = f.doc(path); del d['producer_task_id']; d.update(worker='/root/old_p', schema=SCHEMA, role=ROLE)
                f.put(path, d); f.seal_component(0); alias(f)
            elif role == 'delta':
                path = 'fixture/old/P/changes.json'; d = f.doc(path); del d['producer_task_id']; d.update(worker='/root/old_p', schema=SCHEMA, role=ROLE)
                f.put(path, d); f.seal_component(0); alias(f)
            else:
                alias(f); del f.a['adjudicator_task_id']; f.a['worker'] = '/root/a'; f.seal_a()
            self.rejects(f, '(identity correspondence|actual adjudicator ID)')
        CHECKS.append('worker aliases cannot replace canonical P/delta/A IDs or generic identity helper')

    def test_08_alias_keeps_final_A_source_target_and_selected_edge_failures(self):
        for kind in ('unfinished_A', 'false_confirmation', 'source_hash', 'stale_before', 'source_anchor', 'unselected_edge'):
            with self.subTest(kind=kind):
                f = F()
                pattern = '.'
                if kind == 'source_hash':
                    f.change(0, source_critical_sha256='0' * 64); pattern = 'source paragraph anchor mismatch'
                elif kind == 'stale_before':
                    f.change(0, before='not current'); pattern = 'before'
                elif kind == 'source_anchor':
                    f.make_V04(); f.change(0, source_anchors=[{'source_paragraph_id':'SU-000001-P0001', 'source_line':999, 'critical_sha256':original_fixture.PARAGRAPH_HASH, 'patch_ids':[]}]); pattern = 'source anchor paragraph or line mismatch'
                alias(f)
                if kind == 'unfinished_A': f.a['status'] = 'pending'; pattern = 'unfinished combined A disposition'
                elif kind == 'false_confirmation': f.a['author_confirmation']['actual_final_literary_adjudication'] = False; pattern = 'A author confirmation'
                elif kind == 'unselected_edge': f.selected_edges[0]['counter_inputs'] = [f.evidence('fixture/interface.json')]; pattern = 'unstated role direct input'
                f.seal_a(); self.rejects(f, pattern)
        CHECKS.append('unfinished/false-confirmed A, source hash/line conflicts, stale target before and unstated C edges still reject')

    def test_09_unique_source_loading_and_unchanged_pins(self):
        self.assertEqual(Path(c.__file__).resolve(), CANDIDATE)
        self.assertEqual(Path(base.__file__).resolve(), BASE)
        self.assertEqual(sha(CANDIDATE.read_bytes()), C_SHA)
        self.assertEqual(sha(BASE.read_bytes()), B_SHA)
        self.assertFalse(Path(sys.pycache_prefix).exists())
        self.assertTrue(sys.dont_write_bytecode)
        CHECKS.append('isolated candidate and pinned base loaded directly; fresh external pycache prefix absent at end')


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IndependentChecks))
    if result.wasSuccessful():
        (HERE / 'CHECKS.json').write_text(json.dumps({'candidate_sha256': C_SHA, 'base_sha256': B_SHA,
            'tests_run': result.testsRun, 'checks': CHECKS,
            'real_A_or_real_prepare_or_QA': False, 'Git_or_native_operations': False,
            'real_source_or_target_files_read': False}, indent=2) + '\n')
    raise SystemExit(not result.wasSuccessful())
