"""Affected synthetic reader edges only; no actual literature, QA or installation."""
import argparse
import copy
import importlib.util
import pathlib
import sys
import unittest

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules', required=True)
args, rest = parser.parse_known_args()
sys.argv = [sys.argv[0], *rest]
repo = pathlib.Path(args.repository).resolve()
modules = pathlib.Path(args.candidate_modules).resolve()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(modules), str(repo / 'scripts/optimized_translation')]
import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture, ROOT, TARGET
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == repo / 'scripts/optimized_translation/mainline_bridge.py'

spec = importlib.util.spec_from_file_location('baseline_combined', repo / 'scripts/optimized_translation/combined_adjudication.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
CANONICAL = 'complete_effective_assigned_P_C_chain_read'
ALIAS = 'complete_effective_P_C_two_roots_and_six_children_personally_read'
BAD = [False, None, 0, 1, '', 'true', [], {}]


def one_pair(*, alias=True):
    f = Fixture()
    f.components[:] = f.components[:1]
    f.selected_edges[:] = f.selected_edges[:1]
    if alias:
        del f.a['author_confirmation'][CANONICAL]
        f.a['author_confirmation'][ALIAS] = True
    f.seal_a()
    return f


class FlatFixture(Fixture):
    def __init__(self, *, alias=True):
        super().__init__()
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        component = self.components[0]
        if alias:
            del self.a['author_confirmation'][CANONICAL]
            self.a['author_confirmation'][ALIAS] = True
        old = self.ai
        self.put('fixture/support.md', 'synthetic explicit necessary support')
        self.put('fixture/previous-A.md', 'synthetic exact inherited judgment, no internal references followed')
        self.ai = {'schema_version': 1, 'role': 'adjudicator', 'task_id': '/root/a',
                   'producer_task_id': component['producer_task_id'],
                   'counter_reviewer_task_id': component['counter_reviewer_task_id'],
                   'source_inputs': old['source_inputs'], 'target_inputs': old['target_bases'],
                   'interfaces': old['interfaces'],
                   'selected_support_inputs': [self.evidence('fixture/support.md')],
                   'inherited_previous_A': [self.evidence('fixture/previous-A.md')]}
        self.pi = {'schema_version': 1, 'role': 'producer', 'task_id': component['producer_task_id'],
                   'canonical_task_id': component['producer_task_id'], 'producer_task_id': component['producer_task_id'],
                   'unselected_history': {'path': 'MUST-NOT-READ/history.json', 'bytes': 123, 'sha256': 'f' * 64}}
        self.ci = {'schema_version': 1, 'role': 'counter-reviewer', 'task_id': component['counter_reviewer_task_id'],
                   'canonical_task_id': component['counter_reviewer_task_id'], 'counter_reviewer_task_id': component['counter_reviewer_task_id'],
                   'producer_task_id': component['producer_task_id']}
        external = {'path': '../pinned-source-index-v2.json', 'bytes': len(b.canonical(self.index)), 'sha256': b.sha(b.canonical(self.index))}
        self.ai.update(source_guard_git_blobs=copy.deepcopy(self.admission_guards), external_source_index=copy.deepcopy(external))
        self.pi.update(source_guard_git_blobs=copy.deepcopy(self.admission_guards), external_source_index=copy.deepcopy(external))
        self.ci['source_access'] = {'guard_git_blobs': copy.deepcopy(self.admission_guards), 'external_index': copy.deepcopy(external)}
        for afield, rfield in (('source_inputs', 'source_inputs'), ('target_inputs', 'target_inputs'),
                               ('interfaces', 'interface_inputs'), ('selected_support_inputs', 'selected_support_inputs'),
                               ('inherited_previous_A', 'inherited_previous_A')):
            self.pi[rfield] = copy.deepcopy(self.ai[afield])
            self.ci[rfield] = copy.deepcopy(self.ai[afield])
        self.seal_flat()

    def seal_flat(self):
        component = self.components[0]
        self.put('fixture/old/P/input-locks.json', self.pi)
        pchildren = [self.evidence('fixture/old/P/' + name) for name in ('input-locks.json', 'report.md', 'changes.json')]
        proot = self.put('fixture/old/P/output-locks.json', {'role': 'producer', 'task_id': component['producer_task_id'],
                    'producer_task_id': component['producer_task_id'], 'canonical_task_id': component['producer_task_id'], 'files': pchildren})
        self.ci['producer_artifacts'] = [proot, *pchildren]
        self.put('fixture/old/C/input-locks.json', self.ci)
        cchildren = [self.evidence('fixture/old/C/' + name) for name in ('input-locks.json', 'report.md', 'reading.md')]
        croot = self.put('fixture/old/C/output-locks.json', {'role': 'counter-reviewer', 'task_id': component['counter_reviewer_task_id'],
                    'counter_reviewer_task_id': component['counter_reviewer_task_id'], 'producer_task_id': component['producer_task_id'],
                    'canonical_task_id': component['counter_reviewer_task_id'], 'files': cchildren})
        component.update(producer_output_lock=proot, counter_output_lock=croot, change_file=self.evidence('fixture/old/P/changes.json'))
        self.ai['complete_locked_P_C_chain'] = [proot, *pchildren, croot, *cchildren]
        self.seal_a()


class ReadingConfirmationTests(unittest.TestCase):
    def reject(self, fixture, text='.'):
        with self.assertRaisesRegex(b.Rejected, text):
            fixture.prepare()

    def test_canonical_one_and_two_components_preserve_payloads(self):
        # Run only these affected synthetic fixtures against both implementations.
        from unittest import mock
        for factory in (Fixture, lambda: one_pair(alias=False)):
            f = factory()
            with mock.patch.object(c, 'prepare_combined_adjudication', baseline.prepare_combined_adjudication), mock.patch.object(baseline, 'PINNED_SOURCE_INDEX_SHA256', c.PINNED_SOURCE_INDEX_SHA256):
                # Fixture.prepare patches the candidate module's pin dynamically.
                with mock.patch.object(baseline, '_index', side_effect=lambda *a: c._index(*a)):
                    old_plan, old_payloads = f.prepare()
            new_plan, new_payloads = f.prepare()
            self.assertEqual(old_payloads, new_payloads)
            self.assertEqual(old_plan['changes'], new_plan['changes'])
            self.assertEqual(old_plan['role_ids'], new_plan['role_ids'])
            self.assertEqual(len(new_plan['components']), len(f.components))

    def test_alias_exact_one_pair_reads_two_roots_and_all_six_children(self):
        f = one_pair(); before = copy.deepcopy(f.data)
        plan, payloads = f.prepare()
        expected = f.doc(TARGET)
        expected['segments'][0]['en'] = 'First accepted.'
        self.assertEqual(b.strict_json(payloads[TARGET]), expected)
        roots = [f.components[0][name]['path'] for name in ('producer_output_lock', 'counter_output_lock')]
        children = [row['path'] for path in roots for row in f.doc(path).get('files', f.doc(path).get('outputs'))]
        self.assertEqual(len(set(roots + children)), 8)
        self.assertTrue(set(roots + children) <= set(f.read_paths))
        self.assertEqual(f.data, before)
        self.assertFalse(any(plan[key] for key in ('new_approval', 'formal_installation', 'native_pending_resolution', 'recursive_history_revalidation')))
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))

    def test_both_true_match_and_explicit_conflicts_fail_closed(self):
        f = one_pair(); f.a['author_confirmation'][CANONICAL] = True; f.seal_a(); f.prepare()
        for field in (CANONICAL, ALIAS):
            for value in BAD:
                with self.subTest(field=field, value=value):
                    f = one_pair(); f.a['author_confirmation'][CANONICAL] = True
                    f.a['author_confirmation'][field] = value; f.seal_a()
                    self.reject(f, 'A author confirmation')

    def test_each_single_known_field_requires_literal_true(self):
        for field in (CANONICAL, ALIAS):
            for value in BAD:
                with self.subTest(field=field, value=value):
                    f = one_pair(); f.a['author_confirmation'].pop(ALIAS)
                    f.a['author_confirmation'][field] = value; f.seal_a()
                    self.reject(f, 'A author confirmation')

    def test_missing_unknown_and_bad_confirmation_shapes_reject(self):
        for value in ({}, {'complete_effective_P_C_chain_read': True}, {'all_P_C_personally_read': True}, None, [], True, 'true'):
            f = one_pair(); f.a['author_confirmation'] = value; f.seal_a()
            self.reject(f, 'A author confirmation')

    def test_same_actual_author_and_final_adjudication_still_required(self):
        for alias in (False, True):
            for field, values in (('confirmed_by', [None, '/root/not_the_a', True]), ('actual_final_literary_adjudication', BAD)):
                for value in values:
                    with self.subTest(alias=alias, field=field, value=value):
                        f = one_pair(alias=alias); f.a['author_confirmation'][field] = value; f.seal_a()
                        self.reject(f, 'A author confirmation')

    def test_alias_two_components_four_roots_rejected_even_with_canonical_true(self):
        for both in (False, True):
            f = Fixture(); f.a['author_confirmation'][ALIAS] = True
            if not both: del f.a['author_confirmation'][CANONICAL]
            f.seal_a(); self.reject(f, 'requires one component')

    def test_each_role_must_have_exact_three_own_children(self):
        for role in ('P', 'C'):
            for count in (2, 4):
                f = one_pair(); path = 'fixture/old/' + role + '/output-locks.json'
                lock = f.doc(path); children = lock['files']
                if count == 2:
                    children.pop(1)
                else:
                    children.append(f.put('fixture/old/' + role + '/extra.md', 'extra synthetic own child'))
                field = 'producer_output_lock' if role == 'P' else 'counter_output_lock'
                f.components[0][field] = f.put(path, lock)
                f.seal_a(); self.reject(f, 'three distinct own children each')

    def test_six_children_must_be_distinct_not_shared_between_roles(self):
        f = one_pair(); path = 'fixture/old/C/output-locks.json'; lock = f.doc(path)
        lock['files'][1] = f.evidence('fixture/old/P/report.md')
        f.components[0]['counter_output_lock'] = f.put(path, lock); f.seal_a()
        self.reject(f, 'three distinct own children each')

    def test_identity_and_exact_root_or_child_bytes_still_rejected(self):
        for alias in (False, True):
            for mutate in (
                lambda f: f.components[0].update(producer_task_id='/root/wrong_p'),
                lambda f: f.components[0].update(counter_reviewer_task_id='/root/wrong_c'),
                lambda f: f.components[0].update(counter_reviewer_task_id=f.components[0]['producer_task_id']),
                lambda f: f.components[0]['producer_output_lock'].update(sha256='f' * 64),
                lambda f: f.data.__setitem__('fixture/old/C/report.md', b'changed after freeze'),
            ):
                f = one_pair(alias=alias); mutate(f); f.seal_a(); self.reject(f)

    def test_full_chain_manifest_and_missing_child_remain_rejected(self):
        for alias in (False, True):
            f = one_pair(alias=alias)
            path = 'fixture/old/C/input-locks.json'; ci = f.doc(path); ci['exact_producer'] = []
            f.put(path, ci)
            lock = f.doc('fixture/old/C/output-locks.json')
            lock['files'][0] = f.evidence(path)
            f.components[0]['counter_output_lock'] = f.put('fixture/old/C/output-locks.json', lock)
            f.seal_a(); self.reject(f, 'C must name the exact locked P root')
            f = one_pair(alias=alias); f.selected_edges[0]['counter_inputs'] = []
            f.seal_a(); self.reject(f, 'selected role direct input rows')
            f = one_pair(alias=alias)
            lock = f.doc('fixture/old/P/output-locks.json')
            lock['files'][0]['sha256'] = 'f' * 64
            f.components[0]['producer_output_lock'] = f.put('fixture/old/P/output-locks.json', lock)
            f.seal_a(); self.reject(f, 'selected direct input changed')

    def test_candidate_global_guards_still_reject_with_either_reading_spelling(self):
        for alias in (False, True):
            for mutate in (
                lambda f: f.a.update(status='unfinished'),
                lambda f: f.a['candidate'].update(new_mandatory_revisions=1),
                lambda f: f.a['candidate'].update(new_local_holds=1),
                lambda f: f.a['candidate'].update(extra_English_edits=1),
                lambda f: f.a['candidate'].update(unresolved_holds=['actual hold']),
                lambda f: f.a['candidate'].update(pending_requirements=['actual requirement']),
                lambda f: f.components[0].update(accepted_change_pointers=[]),
                lambda f: f.ai.update(target_bases=[]),
                lambda f: f.change(0, before='not the current bytes'),
                lambda f: f.change(0, source_unit_id='SU-999999'),
                lambda f: f.change(0, target_segment_id='SU-000001-T9999'),
            ):
                f = one_pair(alias=alias); mutate(f); f.seal_a(); self.reject(f)


class FlatChainTests(unittest.TestCase):
    def reject(self, fixture, text='.'):
        with self.assertRaisesRegex(b.Rejected, text): fixture.prepare()

    def test_explicit_flat_chain_both_reading_spellings_and_all_direct_edges(self):
        for alias in (False, True):
            f = FlatFixture(alias=alias); before = copy.deepcopy(f.data)
            plan, payloads = f.prepare()
            self.assertEqual(f.data, before)
            self.assertEqual(len(plan['components']), 1)
            self.assertEqual(len(plan['changes']), 1)
            self.assertEqual(b.strict_json(payloads[TARGET])['segments'][0]['en'], 'First accepted.')
            all_rows = [row for field in ('complete_locked_P_C_chain', 'source_inputs', 'target_inputs', 'interfaces', 'selected_support_inputs', 'inherited_previous_A') for row in f.ai[field]]
            self.assertTrue({row['path'] for row in all_rows} <= {row['path'] for row in plan['direct_inputs']})
            self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))

    def test_missing_null_bad_type_and_empty_selected_partitions_reject(self):
        for field in ('complete_locked_P_C_chain', 'source_inputs', 'target_inputs', 'interfaces', 'selected_support_inputs', 'inherited_previous_A'):
            for value in (None, False, 'rows', {}, []):
                with self.subTest(field=field, value=value):
                    f = FlatFixture(); f.ai[field] = value; f.seal_a(); self.reject(f)
            f = FlatFixture(); del f.ai[field]; f.seal_a(); self.reject(f)

    def test_flat_chain_omission_extra_duplicate_wrong_root_and_mismatch_reject(self):
        changes = (
            lambda rows: rows.pop(),
            lambda rows: rows.append(copy.deepcopy(rows[0])),
            lambda rows: rows.append({'path': TARGET, 'bytes': 1, 'sha256': 'f' * 64}),
            lambda rows: rows.__setitem__(0, copy.deepcopy(rows[4])),
            lambda rows: rows[0].update(sha256='f' * 64),
            lambda rows: rows[1].update(git_blob='f' * 40),
        )
        for mutate in changes:
            f = FlatFixture(); mutate(f.ai['complete_locked_P_C_chain']); f.seal_a(); self.reject(f)

    def test_all_selected_row_commit_blob_bytes_and_sha_assertions_checked(self):
        for field in ('complete_locked_P_C_chain', 'source_inputs', 'target_inputs', 'interfaces', 'selected_support_inputs', 'inherited_previous_A'):
            for key, value in (('commit', None), ('commit', 'not-a-full-commit'), ('commit', True),
                               ('git_blob', 'f' * 40), ('git_blob', None), ('git_blob', 'short'),
                               ('bytes', True), ('bytes', -1), ('bytes', 0), ('sha256', None), ('sha256', 'f' * 64)):
                with self.subTest(field=field, key=key, value=value):
                    f = FlatFixture(); f.ai[field][0][key] = value; f.seal_a(); self.reject(f)
        # A valid old commit remains provenance, not an instruction to read its tree.
        f = FlatFixture(); f.ai['selected_support_inputs'][0]['commit'] = 'e' * 40; f.seal_a(); f.prepare()

    def test_canonical_targets_never_hide_bad_or_conflicting_values(self):
        f = FlatFixture(); f.ai['target_bases'] = copy.deepcopy(f.ai['target_inputs']); f.seal_a(); f.prepare()
        for value in (None, False, [], {}, 'targets', [copy.deepcopy(FlatFixture().ai['interfaces'][0])]):
            f = FlatFixture(); f.ai['target_bases'] = value; f.seal_a(); self.reject(f)
        for value in (None, False, [], {}, 'direct'):
            f = FlatFixture(); f.ai['direct_P_C_inputs'] = value; f.seal_a()
            self.reject(f, 'ambiguous flat-chain and canonical direct inputs')

    def test_A_identity_schema_and_real_role_fields_cannot_be_changed(self):
        for field, value in (('schema_version', True), ('schema_version', 2), ('role', 'producer'),
                              ('task_id', '/root/other'), ('producer_task_id', '/root/other'),
                              ('counter_reviewer_task_id', '/root/other'), ('format', 'unsupported')):
            f = FlatFixture(); f.ai[field] = value; f.seal_a(); self.reject(f)
        for manifest in ('pi', 'ci'):
            for field, value in (('role', 'adjudicator'), ('task_id', '/root/other'), ('canonical_task_id', '/root/other')):
                f = FlatFixture(); getattr(f, manifest)[field] = value; f.seal_flat(); self.reject(f)
        f = FlatFixture(); f.ci['producer_task_id'] = '/root/other'; f.seal_flat(); self.reject(f)

    def test_wrong_root_role_or_canonical_identity_rejects(self):
        for role, component_field in (('P', 'producer_output_lock'), ('C', 'counter_output_lock')):
            for key, value in (('role', 'adjudicator'), ('canonical_task_id', '/root/other')):
                f = FlatFixture(); path = 'fixture/old/' + role + '/output-locks.json'; lock = f.doc(path)
                lock[key] = value; row = f.put(path, lock); f.components[0][component_field] = row
                chain_index = 0 if role == 'P' else 4; f.ai['complete_locked_P_C_chain'][chain_index] = row
                f.seal_a(); self.reject(f)

    def test_A_P_C_partition_membership_not_just_arbitrary_nested_rows(self):
        for manifest in ('pi', 'ci'):
            for field in ('source_inputs', 'target_inputs', 'interface_inputs', 'selected_support_inputs', 'inherited_previous_A'):
                for value in (None, [], [copy.deepcopy(FlatFixture().evidence(TARGET))]):
                    f = FlatFixture(); getattr(f, manifest)[field] = value; f.seal_flat()
                    # The target row is the valid singleton target partition.
                    if field == 'target_inputs' and type(value) is list and value: continue
                    self.reject(f)
            f = FlatFixture(); getattr(f, manifest)['selected_support_inputs'][0]['commit'] = None; f.seal_flat(); self.reject(f)
            f = FlatFixture(); getattr(f, manifest)['selected_support_inputs'].append(copy.deepcopy(getattr(f, manifest)['selected_support_inputs'][0])); f.seal_flat(); self.reject(f)
        f = FlatFixture(); f.ai['selected_support_inputs'] = copy.deepcopy(f.ai['inherited_previous_A'])
        f.seal_a(); self.reject(f, 'partition correspondence')

    def test_C_requires_every_exact_P_artifact_not_a_partial_or_extra_set(self):
        for mutate in (lambda rows: rows.pop(), lambda rows: rows.append(copy.deepcopy(rows[0])),
                       lambda rows: rows.__setitem__(0, {'path': TARGET, 'bytes': 0, 'sha256': 'f' * 64})):
            f = FlatFixture(); mutate(f.ci['producer_artifacts'])
            # Freeze only changed C input/root and matching A chain identities.
            row = f.put('fixture/old/C/input-locks.json', f.ci)
            clock = f.doc('fixture/old/C/output-locks.json'); clock['files'][0] = row
            croot = f.put('fixture/old/C/output-locks.json', clock)
            f.components[0]['counter_output_lock'] = croot
            f.ai['complete_locked_P_C_chain'][4] = croot; f.ai['complete_locked_P_C_chain'][5] = row
            f.seal_a(); self.reject(f)

    def test_explicit_source_ids_alias_cannot_disagree_with_selected_source(self):
        for value in (None, [], ['SU-000001-P0002'], ['SU-000001-P0001', 'SU-000001-P0002']):
            f = FlatFixture(); path = 'fixture/old/P/changes.json'; delta = f.doc(path)
            delta['changes'][0]['source_ids'] = value; f.put(path, delta); f.seal_flat()
            self.reject(f, 'contradictory explicit source_ids binding')
        f = FlatFixture(); path = 'fixture/old/P/changes.json'; delta = f.doc(path)
        delta['changes'][0]['source_ids'] = delta['changes'][0]['source_paragraph_ids']
        f.put(path, delta); f.seal_flat(); f.prepare()

    def test_source_guards_and_external_index_declarations_must_match_admission(self):
        for name in ('ai', 'pi', 'ci'):
            for key, value in (('path', None), ('bytes', True), ('bytes', 0), ('sha256', None), ('sha256', 'f' * 64)):
                f = FlatFixture(); document = getattr(f, name)
                declaration = document['external_source_index'] if name != 'ci' else document['source_access']['external_index']
                declaration[key] = value; f.seal_flat(); self.reject(f)
            f = FlatFixture(); document = getattr(f, name)
            if name != 'ci': document['source_guard_git_blobs'] = {}
            else: document['source_access']['guard_git_blobs'] = {}
            f.seal_flat(); self.reject(f, 'source basis guards')
        f = FlatFixture(); f.ci['source_access'] = None; f.seal_flat(); self.reject(f)

    def test_declared_source_kinds_and_ranges_are_bound_without_whole_source_scan(self):
        for name in ('ai', 'pi', 'ci'):
            for mutate in (
                lambda row: row.update(kind='wrong'),
                lambda row: row.update(selected_ranges=None),
                lambda row: row.update(selected_ranges=[]),
                lambda row: row['selected_ranges'][0].update(offset=True),
                lambda row: row['selected_ranges'][0].update(bytes=0),
                lambda row: row['selected_ranges'][0].update(rows=0),
                lambda row: row['selected_ranges'][0].update(sha256='f' * 64),
                lambda row: row['selected_ranges'][0].update(source_unit_id='SU-999999'),
                lambda row: row['selected_ranges'].append(copy.deepcopy(row['selected_ranges'][0])),
            ):
                f = FlatFixture(); row = getattr(f, name)['source_inputs'][0]
                kind, entry = next((kind, entry) for kind, entry in f.index['files'].items() if entry['path'] == row['path'])
                row.update(kind=kind, selected_ranges=[{'source_unit_id': 'SU-000001', **entry['ranges']['SU-000001']}])
                mutate(row); f.seal_flat(); self.reject(f)
        f = FlatFixture()
        for document in (f.ai, f.pi, f.ci):
            for row in document['source_inputs']:
                kind, entry = next((kind, entry) for kind, entry in f.index['files'].items() if entry['path'] == row['path'])
                row.update(kind=kind, selected_ranges=[{'source_unit_id': 'SU-000001', **entry['ranges']['SU-000001']}])
        f.seal_flat(); f.prepare()


if __name__ == '__main__':
    unittest.main(verbosity=2)
