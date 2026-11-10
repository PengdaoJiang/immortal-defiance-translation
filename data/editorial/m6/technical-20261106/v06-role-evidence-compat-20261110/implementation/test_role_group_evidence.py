"""Only new pure synthetic role-group cases; no actual literary reads or QA."""
import argparse
import copy
import hashlib
import pathlib
import sys
import unittest
from unittest import mock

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
import mainline_bridge as b
import combined_adjudication as c
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'

A, P, C = 'synthetic/A/', 'synthetic/P/', 'synthetic/C/'
UNIT = 'SU-000001'
TARGET = 'translation/en/units/' + UNIT + '.json'
SOURCE_HASH = b.sha('纯合成源文'.encode()).upper()
HISTORY = 'synthetic/historical-original.json'
VIEW = 'synthetic/dependency.reading.json'


class Fixture:
    def __init__(self):
        self.commit = '1' * 40
        self.data = {}
        self.reads = []
        self.read_bytes = 0
        self.admission_guards = {'synthetic/guard': '9' * 40}
        self.p = '/root/synthetic_p'; self.c = '/root/synthetic_c'; self.aid = '/root/synthetic_a'
        self.index = {'files': {name: {'path': 'synthetic/source-' + name + '.jsonl', 'bytes': 3, 'sha256': b.sha(b'{}\n')} for name in ('units', 'paragraphs')}}
        self.source = {'units': [{'source_unit_id': UNIT, 'critical_sha256': 'A' * 64}], 'paragraphs': [{'paragraph_id': UNIT + '-P0001', 'source_unit_id': UNIT, 'critical_sha256': SOURCE_HASH, 'source_line': 10, 'patch_ids': [], 'zh_critical': '纯合成源文'}], 'read_bytes': 3}
        for row in self.index['files'].values(): self.data[row['path']] = b'{}\n'
        self.put(TARGET, {'source_unit_id': UNIT, 'source_critical_sha256': 'A' * 64, 'chapter_title_en': 'Unchanged synthetic title', 'notes': 'whole note', 'segments': [{'target_segment_id': UNIT + '-T0001', 'source_paragraph_ids': [UNIT + '-P0001'], 'en': 'Old synthetic prose.'}]})
        self.put('synthetic/interface.json', {'not_approved': True})
        self.put('synthetic/dependency.md', 'Necessary synthetic complete note')
        self.history = {'path': HISTORY, 'bytes': 123, 'sha256': 'b' * 64, 'commit': '2' * 40, 'git_blob': '3' * 40, 'selected_record_pointers': ['/item_records/0'], 'actual_reading_scope': 'one selected synthetic record'}
        self.view = {'kind': 'literary-judgment-reading-v1', 'original': {key: self.history[key] for key in ('path', 'bytes', 'sha256')}, 'source_git_commit': self.history['commit'], 'document': {'item_records': [{'synthetic': True}]}}
        self.put(VIEW, self.view)
        bases = [self.evidence(TARGET)]; sources = list(self.index['files'].values()); interfaces = [self.evidence('synthetic/interface.json')]
        self.pi = {'role': 'producer', 'task_id': self.p, 'target_bases': bases, 'source_inputs': sources, 'interfaces': interfaces, 'source_basis_guards': [{'path': path, 'git_blob': oid} for path, oid in self.admission_guards.items()], 'authenticated_ranges': {UNIT: {'synthetic': True}}, 'current_direct_inputs': [self.evidence('synthetic/dependency.md'), self.evidence(VIEW)], 'historical_selected_originals': [self.history], 'unselected_old_chain': {'path': 'MUST-NOT-READ/old.json', 'bytes': 0, 'sha256': 'f' * 64}}
        self.delta = {'producer_task_id': self.p, 'changes': [{'path': TARGET, 'pointer': '/segments/0/en', 'target_segment_id': UNIT + '-T0001', 'source_paragraph_ids': [UNIT + '-P0001'], 'source_critical_sha256': SOURCE_HASH, 'before': 'Old synthetic prose.', 'after': 'Accepted synthetic prose.'}]}
        self.put(P + 'changes.json', self.delta)
        self.put(P + 'producer-reading.md', 'Complete independent synthetic producer judgment')
        self.put(C + 'counter-review.md', 'Complete independent synthetic counter judgment')
        self.put(C + 'reading-scope.json', {'synthetic_only': True})
        self.put(A + 'adjudication.md', 'Complete independent synthetic final A judgment')
        self.put(A + 'changes.json', {'synthetic_only': True})
        self.component = {'component_id': 'synthetic-original', 'producer_task_id': self.p, 'counter_reviewer_task_id': self.c, 'accepted_change_pointers': ['/changes/0']}
        self.ci = {'role': 'counter-reviewer', 'task_id': self.c, 'producer_files': [], 'selected_producer_manifest': {'path': P + 'input-locks.json', 'sha256': '', 'current_direct_inputs_selectors': ['/current_direct_inputs/0', '/current_direct_inputs/1'], 'historical_selected_originals_selectors': ['/historical_selected_originals/0'], 'target_bases_selector': '/target_bases/0 through /target_bases/0', 'interface_bases_selectors': ['/interfaces/0'], 'source_inputs_selector': '/source_inputs', 'source_basis_guards_selector': '/source_basis_guards', 'authenticated_ranges_selector': '/authenticated_ranges'}}
        self.ai = {'format': 'combined-final-adjudication-inputs/v1', 'role': 'adjudicator', 'task_id': self.aid, 'adjudicator_task_id': self.aid, 'producer_task_id': self.p, 'counter_reviewer_task_id': self.c, 'target_bases': copy.deepcopy(bases), 'source_inputs': copy.deepcopy(sources), 'interfaces': copy.deepcopy(interfaces), 'source_basis_guards': copy.deepcopy(self.pi['source_basis_guards']), 'direct_P_C_inputs': [], 'existing_exact_dependency_index': {'locked_manifest': {}, 'current_direct_inputs_pointer': '/current_direct_inputs', 'selected_current_indices': [0, 1], 'historical_originals_pointer': '/historical_selected_originals', 'selected_historical_indices': [0]}, 'authenticated_ranges_reference': {'locked_manifest': {}, 'pointer': '/authenticated_ranges'}}
        self.a = {'format': c.FORMAT, 'status': next(iter(c.FINAL_STATUSES)), 'adjudicator_task_id': self.aid, 'author_confirmation': {'confirmed_by': self.aid, 'complete_effective_assigned_P_C_chain_read': True, 'actual_final_literary_adjudication': True}, 'candidate': {'components': [self.component], 'new_mandatory_revisions': 0, 'new_local_holds': 0, 'extra_English_edits': 0, 'pending_requirements': [], 'unresolved_holds': []}}
        self.seal_roles()

    def put(self, path, value):
        self.data[path] = value.encode() if type(value) is str else b.canonical(value)
        return self.evidence(path)

    def read(self, path):
        assert not path.startswith('MUST-NOT-READ') and path != HISTORY, 'unselected or historical payload reopened'
        self.reads.append(path); self.read_bytes += len(self.data[path]); return self.data[path]

    def ref(self, path):
        raw = self.data[path]; return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()

    def evidence(self, path):
        raw = self.data[path]; return {'path': path, 'bytes': len(raw), 'sha256': b.sha(raw), 'git_blob': self.ref(path), 'commit': self.commit}

    def verify(self, row):
        raw = self.read(row['path']); b.need((len(raw), b.sha(raw)) == (row['bytes'], row['sha256'].lower()), 'selected direct input changed')

    def doc(self, path): return b.strict_json(self.read(path))
    def identity_ref(self, path): return {'commit': self.commit, 'path': path, 'git_blob': self.admission_guards[path]}
    def unchanged_head(self): pass

    def seal_a(self):
        self.put(A + 'input-locks.json', self.ai)
        self.a['outputs'] = [self.evidence(A + name) for name in ('adjudication.md', 'changes.json', 'input-locks.json')]
        self.put(A + 'output-locks.json', self.a)

    def seal_roles(self):
        manifest = self.put(P + 'input-locks.json', self.pi)
        pchildren = [self.evidence(P + name) for name in ('producer-reading.md', 'changes.json', 'input-locks.json')]
        proot = self.put(P + 'output-locks.json', {'role': 'producer', 'task_id': self.p, 'outputs': pchildren})
        self.ci['producer_files'] = [proot, *pchildren]
        self.ci['selected_producer_manifest']['sha256'] = manifest['sha256']
        self.put(C + 'input-locks.json', self.ci)
        cchildren = [self.evidence(C + name) for name in ('counter-review.md', 'reading-scope.json', 'input-locks.json')]
        croot = self.put(C + 'output-locks.json', {'role': 'counter-reviewer', 'task_id': self.c, 'producer_task_id': self.p, 'outputs': cchildren})
        self.component.update(producer_output_lock=proot, counter_output_lock=croot, change_file=self.evidence(P + 'changes.json'))
        self.ai['direct_P_C_inputs'] = [{'role': role, 'task_id': tid, 'root': root, 'children': children, 'actual_reading': 'synthetic complete own files'} for role, tid, root, children in (('producer', self.p, proot, pchildren), ('counter-reviewer', self.c, croot, cchildren))]
        self.ai['existing_exact_dependency_index']['locked_manifest'] = manifest
        self.ai['authenticated_ranges_reference']['locked_manifest'] = manifest
        self.seal_a()

    def prepare(self):
        with mock.patch.object(c, '_index', return_value=self.index), mock.patch.object(c.source, 'read', return_value=self.source) as reader, mock.patch.object(c.source, 'qa', side_effect=AssertionError('QA forbidden')) as qa:
            result = c.prepare_combined_adjudication(self, A + 'output-locks.json', 'unused-index', 'unused-hash')
            self.assert_source_calls = reader.call_count; assert qa.call_count == 0
            return result


class RoleGroupTests(unittest.TestCase):
    def reject(self, fixture, regex='.'):
        with self.assertRaisesRegex(b.Rejected, regex): fixture.prepare()

    def test_complete_explicit_selection_preserves_full_payload_and_history_boundary(self):
        f = Fixture(); before = copy.deepcopy(f.data); plan, payloads = f.prepare()
        expected = f.doc(TARGET); expected['segments'][0]['en'] = 'Accepted synthetic prose.'
        self.assertEqual(b.strict_json(payloads[TARGET]), expected)
        self.assertEqual(len(plan['changes']), 1); self.assertEqual(f.assert_source_calls, 1)
        self.assertEqual(set(payloads), {TARGET}); self.assertEqual(f.data, before)
        self.assertTrue({'synthetic/dependency.md', VIEW, P+'input-locks.json', C+'input-locks.json'} <= {row['path'] for row in plan['direct_inputs']})
        self.assertNotIn(HISTORY, f.reads)
        self.assertFalse(plan['new_approval']); self.assertFalse(plan['formal_installation'])

    def test_group_reorder_has_no_role_or_component_effect(self):
        f = Fixture(); expected, payloads = f.prepare(); f.ai['direct_P_C_inputs'].reverse(); f.seal_a(); actual, after = f.prepare()
        self.assertEqual(payloads, after); self.assertEqual(expected['changes'], actual['changes'])

    def test_group_shape_role_identity_roots_and_complete_children_fail_closed(self):
        changes = [lambda x: x.update(role='counter-reviewer'), lambda x: x.update(task_id='/root/other'), lambda x: x.update(component_id='extra'), lambda x: x['root'].update(sha256='f'*64), lambda x: x['children'].pop(), lambda x: x['children'].append(copy.deepcopy(x['children'][0])), lambda x: x['children'][0].update(bytes=0), lambda x: x.update(actual_reading='')]
        for change in changes:
            with self.subTest(change=changes.index(change)):
                f=Fixture(); change(f.ai['direct_P_C_inputs'][0]); f.seal_a(); self.reject(f)

    def test_groups_reject_two_components_missing_roles_and_component_mixing(self):
        for change in (lambda f: f.a['candidate']['components'].append(copy.deepcopy(f.component)), lambda f: f.ai['direct_P_C_inputs'].pop(), lambda f: f.ai['direct_P_C_inputs'].__setitem__(1, {'component_id':'synthetic-original','producer_inputs':[],'counter_inputs':[]})):
            f=Fixture(); change(f); f.seal_a(); self.reject(f)

    def test_A_input_identity_mismatches_rejected(self):
        for field in ('task_id','adjudicator_task_id','producer_task_id','counter_reviewer_task_id'):
            f=Fixture(); f.ai[field]='/root/other'; f.seal_a(); self.reject(f)

    def test_A_selection_absent_duplicate_bool_subset_reordered_or_outside_rejected(self):
        for field, values in (('selected_current_indices', [[], [0], [0,0], [False,1], [1,0], [0,1,2]]), ('selected_historical_indices',[[],[False],[0,0],[1]])):
            for value in values:
                f=Fixture(); f.ai['existing_exact_dependency_index'][field]=value; f.seal_a(); self.reject(f,'complete ordered')
        f=Fixture(); del f.ai['existing_exact_dependency_index']; f.seal_a(); self.reject(f,'dependency manifest')

    def test_dependency_manifest_pointers_or_pins_conflict_rejected(self):
        for key,value in (('current_direct_inputs_pointer','/other'),('historical_originals_pointer','/other'),('locked_manifest',{'path':'wrong','bytes':1,'sha256':'f'*64})):
            f=Fixture(); f.ai['existing_exact_dependency_index'][key]=value; f.seal_a(); self.reject(f)

    def test_C_missing_or_conflicting_explicit_selectors_rejected(self):
        keys=('path','sha256','current_direct_inputs_selectors','historical_selected_originals_selectors','target_bases_selector','interface_bases_selectors','source_inputs_selector','source_basis_guards_selector','authenticated_ranges_selector')
        for key in keys:
            f=Fixture(); del f.ci['selected_producer_manifest'][key]; f.seal_roles()
            # sealing updates path-independent manifest SHA only
            if key=='sha256': del f.ci['selected_producer_manifest'][key]; f.put(C+'input-locks.json',f.ci); children=[f.evidence(C+n) for n in ('counter-review.md','reading-scope.json','input-locks.json')]; f.component['counter_output_lock']=f.put(C+'output-locks.json',{'role':'counter-reviewer','task_id':f.c,'producer_task_id':f.p,'outputs':children}); f.ai['direct_P_C_inputs'][1].update(root=f.component['counter_output_lock'],children=children); f.seal_a()
            self.reject(f)

    def test_current_dependency_stale_bytes_or_git_identity_rejected(self):
        for field,value in (('sha256','f'*64),('bytes',0),('git_blob','f'*40)):
            f=Fixture(); f.pi['current_direct_inputs'][0][field]=value; f.seal_roles(); self.reject(f)
        f=Fixture(); f.data['synthetic/dependency.md']=b'changed after freeze'; self.reject(f)

    def test_P_declared_targets_sources_interfaces_or_guards_must_equal_A(self):
        for field in ('target_bases','source_inputs','interfaces','source_basis_guards'):
            f=Fixture(); f.pi[field]=[]; f.seal_roles(); self.reject(f)

    def test_history_route_identity_and_unique_explicit_record_pointers_rejected(self):
        for field,value in (('commit','4'*40),('bytes',0),('sha256','f'*64),('git_blob','broken'),('selected_record_pointers',[]),('selected_record_pointers',['/item_records/0','/item_records/0']),('selected_record_pointers',['/anything/0'])):
            f=Fixture(); f.history[field]=value; f.seal_roles(); self.reject(f)
        f=Fixture(); f.view['source_git_commit']='4'*40; f.put(VIEW,f.view); f.pi['current_direct_inputs'][1]=f.evidence(VIEW); f.seal_roles(); self.reject(f,'historical original reader')

    def test_A_range_reader_must_name_same_locked_manifest(self):
        for key,value in (('pointer','/wrong'),('locked_manifest',{'path':'wrong','bytes':1,'sha256':'f'*64})):
            f=Fixture(); f.ai['authenticated_ranges_reference'][key]=value; f.seal_a(); self.reject(f,'range reader')

    def test_unknown_selection_fields_cannot_hide_a_second_selection(self):
        f=Fixture(); f.ai['existing_exact_dependency_index']['selected_producer_inputs']=[]; f.seal_a(); self.reject(f)
        f=Fixture(); f.ci['selected_producer_manifest']['extra_current_selectors']=[]; f.seal_roles(); self.reject(f)

    def test_historical_selectors_outside_current_view_rejected(self):
        f=Fixture(); f.history['selected_record_pointers']=['/item_records/1']; f.seal_roles(); self.reject(f,'reading-view records')

    def test_C_producer_files_must_include_all_own_P_outputs(self):
        f=Fixture(); f.ci['producer_files'].pop(); f.put(C+'input-locks.json',f.ci)
        children=[f.evidence(C+n) for n in ('counter-review.md','reading-scope.json','input-locks.json')]
        root=f.put(C+'output-locks.json',{'role':'counter-reviewer','task_id':f.c,'producer_task_id':f.p,'outputs':children})
        f.component['counter_output_lock']=root; f.ai['direct_P_C_inputs'][1].update(root=root,children=children); f.seal_a(); self.reject(f,'every own output')

    def test_existing_finality_hold_source_and_delta_checks_still_reject(self):
        mutators=[lambda f:f.a.update(status='unfinished'),lambda f:f.a['candidate'].update(new_local_holds=1),lambda f:f.a['candidate'].update(unresolved_holds=['hold']),lambda f:f.component.update(accepted_change_pointers=[]),lambda f:f.source['paragraphs'][0].update(critical_sha256='f'*64),lambda f:f.delta['changes'][0].update(before='not current'),lambda f:f.delta['changes'][0].update(source_paragraph_ids=[UNIT+'-P9999'])]
        for mutate in mutators:
            f=Fixture(); mutate(f); f.put(P+'changes.json',f.delta); f.seal_roles(); self.reject(f)

    def test_unchanged_component_group_format_still_works(self):
        f=Fixture(); f.ai['direct_P_C_inputs']=[{'component_id':f.component['component_id'],'producer_inputs':[f.evidence(TARGET)],'counter_inputs':[f.evidence(P+'input-locks.json')]}]; f.seal_a(); plan,payloads=f.prepare(); self.assertEqual(len(plan['changes']),1)


if __name__ == '__main__': unittest.main(verbosity=2)
