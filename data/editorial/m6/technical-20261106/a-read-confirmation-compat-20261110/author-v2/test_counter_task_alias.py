"""Only the observed V08 C identity protocol and unchanged prior branches."""
import argparse
import copy
import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules', required=True)
args, rest = parser.parse_known_args(); sys.argv = [sys.argv[0], *rest]
repo = pathlib.Path(args.repository).resolve(); modules = pathlib.Path(args.candidate_modules).resolve()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(modules), str(repo / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
from test_combined_adjudication import Fixture, ROOT, TARGET
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'
spec = importlib.util.spec_from_file_location('v1_combined', modules.parent / 'combined_adjudication.py')
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)


def fixture():
    f = Fixture(); f.components[:] = f.components[:1]; f.selected_edges[:] = f.selected_edges[:1]
    component = f.components[0]
    old = f.doc('fixture/old/C/output-locks.json')
    f.counter = {'schema_version': 1, 'role': 'independent M6 counter-review',
                 'C_task_id': component['counter_reviewer_task_id'],
                 'P_task_id': component['producer_task_id'], 'P_root': copy.deepcopy(component['producer_output_lock']),
                 'files': old['files']}
    return freeze(f)


def freeze(f):
    f.components[0]['counter_output_lock'] = f.put('fixture/old/C/output-locks.json', f.counter)
    f.seal_a()
    return f


class CounterTaskAliasTests(unittest.TestCase):
    def reject(self, f, regex='.'):
        with self.assertRaisesRegex(b.Rejected, regex): f.prepare()

    def test_exact_alias_only_root_reads_to_same_scoped_payload(self):
        f = fixture(); before = copy.deepcopy(f.data)
        plan, payloads = f.prepare()
        self.assertEqual(b.strict_json(payloads[TARGET])['segments'][0]['en'], 'First accepted.')
        self.assertEqual(plan['role_ids'], ['/root/a', '/root/old_p', '/root/old_c'])
        self.assertEqual(f.data, before)
        self.assertFalse(plan['formal_installation']); self.assertFalse(plan['new_approval'])
        # v1 correctly rejected this previously unsupported root.
        with mock.patch.object(c, 'prepare_combined_adjudication', v1.prepare_combined_adjudication), mock.patch.object(v1, '_index', side_effect=lambda *a: c._index(*a)):
            self.reject(f, 'identity correspondence')

    def test_all_present_canonical_aliases_must_agree(self):
        f = fixture()
        for key in ('counter_reviewer_task_id', 'counter_task_id', 'task_id', 'canonical_task_id'):
            f.counter[key] = '/root/old_c'
        f.counter['producer_task_id'] = '/root/old_p'
        freeze(f).prepare()
        for key in ('counter_reviewer_task_id', 'counter_task_id', 'task_id', 'canonical_task_id', 'producer_task_id'):
            for value in (None, False, '', '/root/other'):
                with self.subTest(key=key, value=value):
                    f = fixture(); f.counter[key] = value; freeze(f); self.reject(f)

    def test_schema_role_and_incomplete_protocol_fail_closed_even_with_canonical_ids(self):
        for key, values in (('schema_version', [None, False, True, 0, 2, '1']),
                            ('role', [None, '', 'independent C', 'counter-reviewer'])):
            for value in values:
                f = fixture(); f.counter[key] = value; freeze(f); self.reject(f)
        for key in ('schema_version', 'role', 'C_task_id', 'P_task_id', 'P_root'):
            f = fixture(); del f.counter[key]
            f.counter.update(counter_reviewer_task_id='/root/old_c', producer_task_id='/root/old_p')
            freeze(f); self.reject(f)

    def test_task_aliases_require_nonempty_exact_canonical_syntax_and_external_identity(self):
        for key in ('C_task_id', 'P_task_id'):
            for value in (None, False, 1, [], {}, '', ' ', 'reviewer', '/root/Bad', '/root/c/../other', '/root/other'):
                f = fixture(); f.counter[key] = value; freeze(f); self.reject(f)
        f = fixture(); f.counter['P_task_id'] = f.counter['C_task_id']; freeze(f)
        self.reject(f, 'distinct P/C')

    def test_mixing_worker_producer_or_another_schema_is_not_allowed(self):
        for key, value in (('worker', '/root/old_c'), ('producer', '/root/old_p'),
                            ('worker', None), ('producer', None),
                            ('schema', 'm6-independent-counter-review-output-locks-v1'), ('schema', None)):
            f = fixture(); f.counter[key] = value; freeze(f); self.reject(f, 'mixed')

    def test_P_root_requires_exact_selected_producer_bytes_path_and_hash(self):
        for value in (None, False, [], '', {}):
            f = fixture(); f.counter['P_root'] = value; freeze(f); self.reject(f, 'upstream freeze')
        for key in ('path', 'bytes', 'sha256'):
            f = fixture(); del f.counter['P_root'][key]; freeze(f); self.reject(f, 'upstream freeze')
        for key, value in (('path', None), ('path', 'fixture/old/P/input-locks.json'),
                            ('bytes', None), ('bytes', True), ('bytes', -1), ('bytes', 0),
                            ('sha256', None), ('sha256', 'not-a-hash'), ('sha256', 'f' * 64)):
            f = fixture(); f.counter['P_root'][key] = value; freeze(f); self.reject(f, 'upstream freeze')

    def test_other_explicit_upstream_roots_cannot_conflict(self):
        for field in ('input_freeze_ref', 'exact_producer_root'):
            f = fixture(); f.counter[field] = copy.deepcopy(f.counter['P_root']); freeze(f).prepare()
            f.counter[field]['sha256'] = 'f' * 64; freeze(f); self.reject(f, 'upstream freeze')

    def test_alias_protocol_cannot_be_added_to_nonobserved_canonical_role(self):
        for key in ('C_task_id', 'P_task_id', 'P_root'):
            f = Fixture(); component = f.components[0]; path = component['counter_output_lock']['path']; lock = f.doc(path)
            lock[key] = '/root/old_c' if key == 'C_task_id' else ('/root/old_p' if key == 'P_task_id' else component['producer_output_lock'])
            component['counter_output_lock'] = f.put(path, lock); f.seal_a(); self.reject(f, 'protocol')

    def test_old_canonical_branch_and_worker_producer_branch_are_unchanged(self):
        for worker in (False, True):
            f = Fixture()
            if worker:
                for component in f.components:
                    path = component['counter_output_lock']['path']; lock = f.doc(path)
                    lock.update(schema='m6-independent-counter-review-output-locks-v1', role='independent C',
                                worker=component['counter_reviewer_task_id'], producer=component['producer_task_id'],
                                exact_producer_root=copy.deepcopy(component['producer_output_lock']))
                    component['counter_output_lock'] = f.put(path, lock)
                f.seal_a()
            current, current_payload = f.prepare()
            with mock.patch.object(c, 'prepare_combined_adjudication', v1.prepare_combined_adjudication), mock.patch.object(v1, '_index', side_effect=lambda *a: c._index(*a)):
                previous, previous_payload = f.prepare()
            self.assertEqual(current_payload, previous_payload)
            self.assertEqual(current['changes'], previous['changes'])
            self.assertEqual(current['role_ids'], previous['role_ids'])


if __name__ == '__main__': unittest.main(verbosity=2)
