"""Synthetic bounded fixtures only. No repository writes or real literary reads."""
import copy
import hashlib
import os
import pathlib
import tempfile
import unittest
from unittest import mock

import mainline_bridge as b
import combined_adjudication as c

ROOT = 'fixture/A/output-locks.json'
UNIT = 'SU-000001'
TARGET = 'translation/en/units/' + UNIT + '.json'
UNIT_HASH = 'A' * 64
PARAGRAPH_HASH = b.sha('源文'.encode()).upper()


class Fixture(b.Snapshot):
    def __init__(self):
        self.commit = '1' * 40
        self.repo = None
        self.cache = {}
        self.refs = {}
        self.read_bytes = 0
        self.data = {}
        self.admitted = {}
        self.read_paths = []
        self.historical_refs = {}
        self.git_calls = []
        self.guard = 'fixture/source-guard'
        self.put(self.guard, 'synthetic source basis')
        self.admission_guards = {self.guard: self.ref(self.guard)}
        self.index = {'format': 'pinned-source-ranges/v1', 'guards': self.admission_guards, 'files': {}}
        self.source = {'units': [{'source_unit_id': UNIT, 'critical_sha256': UNIT_HASH}], 'paragraphs': [{'paragraph_id': UNIT + '-P000' + str(index + 1), 'source_unit_id': UNIT, 'critical_sha256': PARAGRAPH_HASH, 'diplomatic_sha256': PARAGRAPH_HASH, 'zh_critical': '源文', 'zh_diplomatic': '源文', 'source_line': 100+index, 'patch_ids': []} for index in range(2)]}
        self.source_disk_override = {}
        for kind in ('units', 'paragraphs'):
            path = 'fixture/source-' + kind + '.jsonl'
            raw = b'\n'.join(b.canonical(row) for row in self.source[kind]) + b'\n'
            self.data[path] = raw
            row = self.evidence(path)
            self.index['files'][kind] = {**row, 'ranges': {UNIT: {'offset': 0, 'bytes': len(raw), 'sha256': b.sha(raw), 'rows': len(self.source[kind])}}}
        self.admitted = {row['path']: row for row in self.index['files'].values()}
        self.put(TARGET, {'schema_version': 1, 'source_unit_id': UNIT, 'source_critical_sha256': UNIT_HASH, 'status': 'draft', 'notes': 'retained-unit-note', 'segments': [{'target_segment_id': UNIT + '-T0001', 'source_paragraph_ids': [UNIT + '-P0001'], 'en': 'First old.'}, {'target_segment_id': UNIT + '-T0002', 'source_paragraph_ids': [UNIT + '-P0002'], 'en': 'Second old.', 'notes': 'retained-segment-note'}]})
        self.put('fixture/interface.json', {'unchanged': 'neighbor'})
        self.components = []
        self.selected_edges = []
        for index in range(2):
            name = 'old' if index == 0 else 'local'
            producer = '/root/' + name + '_p'
            counter = '/root/' + name + '_c'
            prefix = 'fixture/' + name
            self.put(prefix + '/P/input-locks.json', {'producer_task_id': producer, 'current': [self.evidence(TARGET)], 'unselected_history': {'path': 'MUST-NOT-READ/history.json', 'bytes': 123, 'sha256': 'F' * 64}})
            change = {'path': TARGET, 'pointer': '/segments/' + str(index) + '/en', 'field': 'en', 'source_unit_id': UNIT, 'target_segment_id': UNIT + '-T000' + str(index + 1), 'source_paragraph_ids': [UNIT + '-P000' + str(index + 1)], 'before': 'First old.' if index == 0 else 'Second old.', 'after': 'First accepted.' if index == 0 else 'Second accepted.'}
            # Legacy original delta has no paragraph hash. Local delta does.
            if index:
                change.update(source_critical_sha256=PARAGRAPH_HASH, source_unit_critical_sha256=UNIT_HASH, source_patch_ids=[])
            self.put(prefix + '/P/changes.json', {'producer_task_id': producer, 'change_count': 1, 'changes': [change]})
            self.put(prefix + '/P/report.md', 'synthetic independent P reasoning')
            self.put(prefix + '/P/output-locks.json', {'producer_task_id': producer, 'counter_task_id': None, 'adjudicator_task_id': None, ('files' if index == 0 else 'outputs'): []})
            self.put(prefix + '/C/input-locks.json', {'counter_reviewer_task_id': counter, 'producer_task_id': producer, 'exact_producer': []})
            self.put(prefix + '/C/report.md', 'synthetic independent C reasoning')
            self.put(prefix + '/C/reading.md', 'synthetic complete fixture reading')
            self.put(prefix + '/C/output-locks.json', {'counter_reviewer_task_id': counter, 'producer_task_id': producer, 'files': []})
            component = {'component_id': name, 'producer_task_id': producer, 'counter_reviewer_task_id': counter, 'producer_output_lock': self.evidence(prefix + '/P/output-locks.json'), 'counter_output_lock': self.evidence(prefix + '/C/output-locks.json'), 'change_file': self.evidence(prefix + '/P/changes.json'), 'accepted_change_pointers': ['/changes/0']}
            self.components.append(component)
            self.selected_edges.append({'component_id': name, 'producer_inputs': [self.evidence(TARGET)], 'counter_inputs': []})
        self.put('fixture/A/adjudication.md', 'synthetic final exact adjudication, not real approval')
        self.put('fixture/A/reading.md', 'synthetic complete fixture reading')
        self.ai = {'target_bases': [self.evidence(TARGET)], 'source_inputs': [self.evidence(row['path']) for row in self.index['files'].values()], 'interfaces': [self.evidence('fixture/interface.json')], 'direct_P_C_inputs': self.selected_edges}
        self.a = {'format': c.FORMAT, 'status': 'completed-final-literary-adjudication; exact selected candidate accepted; not installed', 'adjudicator_task_id': '/root/a', 'author_confirmation': {'confirmed_by': '/root/a', 'complete_effective_assigned_P_C_chain_read': True, 'actual_final_literary_adjudication': True}, 'candidate': {'components': self.components, 'new_mandatory_revisions': 0, 'new_local_holds': 0, 'extra_English_edits': 0, 'pending_requirements': [], 'unresolved_holds': []}, 'outputs': []}
        for index in range(2):
            self.seal_component(index)
        self.seal_a()

    def git(self, *args):
        self.git_calls.append(args)
        if args[:2] == ('cat-file', '-t'):
            b.need(any(revision == args[2] for revision, path in self.historical_refs), 'synthetic target revision absent')
            return b'commit\n'
        if args[:2] == ('ls-tree', '-z') and len(args) == 5 and args[3] == '--':
            key = (args[2], args[4]); oid = self.historical_refs.get(key)
            return b'' if oid is None else ('100644 blob '+oid+'\t'+args[4]+'\0').encode()
        raise AssertionError('unexpected or unbounded Git call: '+repr(args))

    def ref(self, path):
        raw = self.data[path]
        return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()

    def read(self, path):
        if path.startswith('MUST-NOT-READ'):
            raise AssertionError('recursive historical read')
        self.read_paths.append(path)
        self.read_bytes += len(self.data[path])
        return self.data[path]

    def unchanged_head(self):
        pass

    def put(self, path, value):
        self.data[path] = value.encode() if type(value) is str else b.canonical(value)
        return self.evidence(path)

    def doc(self, path):
        return b.strict_json(self.read(path))

    def seal_a(self):
        self.put('fixture/A/input-locks.json', self.ai)
        self.a['outputs'] = [self.evidence('fixture/A/' + name) for name in ('adjudication.md', 'reading.md', 'input-locks.json')]
        self.put(ROOT, self.a)

    def seal_component(self, index):
        component = self.components[index]
        prefix = 'fixture/' + component['component_id']
        plock = self.doc(prefix + '/P/output-locks.json')
        plock['files' if index == 0 else 'outputs'] = [self.evidence(prefix + '/P/' + name) for name in ('input-locks.json', 'report.md', 'changes.json')]
        component['producer_output_lock'] = self.put(prefix + '/P/output-locks.json', plock)
        cinputs = self.doc(prefix + '/C/input-locks.json')
        cinputs['exact_producer'] = [component['producer_output_lock'], self.evidence(prefix + '/P/input-locks.json')]
        self.put(prefix + '/C/input-locks.json', cinputs)
        clock = self.doc(prefix + '/C/output-locks.json')
        clock['files'] = [self.evidence(prefix + '/C/' + name) for name in ('input-locks.json', 'report.md', 'reading.md')]
        component['counter_output_lock'] = self.put(prefix + '/C/output-locks.json', clock)
        component['change_file'] = self.evidence(prefix + '/P/changes.json')
        self.selected_edges[index]['counter_inputs'] = [self.evidence(prefix + '/P/input-locks.json')]
        if hasattr(self, 'a'):
            self.seal_a()

    def change(self, index, **updates):
        path = 'fixture/' + self.components[index]['component_id'] + '/P/changes.json'
        delta = self.doc(path)
        delta['changes'][0].update(updates)
        self.put(path, delta)
        self.seal_component(index)

    def make_V03(self):
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        revision = 'e' * 40
        self.historical_refs[(revision, TARGET)] = self.ref(TARGET)
        path = 'fixture/old/P/changes.json'; delta = self.doc(path)
        delta['task_id'] = delta.pop('producer_task_id')
        change = delta['changes'][0]
        change['paragraph_id'] = change.pop('source_paragraph_ids')[0]
        del change['target_segment_id']
        change['source'] = {'path': self.index['files']['paragraphs']['path'], 'selector': {'paragraph_id': change['paragraph_id']}, 'source_line': 100, 'critical_sha256': PARAGRAPH_HASH, 'patch_ids': [], 'zh_critical': '源文'}
        base = self.evidence(TARGET)
        change['target'] = {'reader': 'git-show', 'revision': revision, **{key: base[key] for key in ('path', 'bytes', 'sha256')}}
        self.put(path, delta); self.seal_component(0)
        return self

    def make_V04(self):
        for index,component in enumerate(self.components):
            path='fixture/'+component['component_id']+'/P/changes.json';delta=self.doc(path)
            revision='e'*40 if index==0 else self.commit;delta['base_git_revision']=revision
            change=delta['changes'][0]
            paragraph_id=change.pop('source_paragraph_ids')[0]
            change['sourceIDs']=[paragraph_id];change['target']=change.pop('target_segment_id')
            change.update(base_git_revision=revision,base_file_bytes=self.evidence(TARGET)['bytes'],base_file_sha256=self.evidence(TARGET)['sha256'],source_anchors=[{'source_paragraph_id':paragraph_id,'source_line':100+index,'critical_sha256':PARAGRAPH_HASH,'patch_ids':[]}])
            if index:
                change.update(zh_critical='源文',before_utf8_sha256=b.sha(change['before'].encode()),after_utf8_sha256=b.sha(change['after'].encode()))
            self.put(path,delta);self.seal_component(index)
        return self

    def prepare(self):
        with tempfile.TemporaryDirectory() as folder:
            index_path = pathlib.Path(folder) / 'index.json'
            index_raw = b.canonical(self.index)
            index_path.write_bytes(index_raw)
            self.repo = pathlib.Path(folder)
            for row in self.index['files'].values():
                path = self.repo / row['path']; path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(self.source_disk_override.get(row['path'], self.data[row['path']]))
            known_basis = {path: self.ref(path) for path in [self.guard, *self.admitted]}
            with mock.patch.object(c, 'PINNED_SOURCE_INDEX_SHA256', b.sha(index_raw)), mock.patch.object(c.source, 'KNOWN_BASIS', known_basis), mock.patch.object(c.source, 'read', wraps=c.source.read) as read:
                result = c.prepare_combined_adjudication(self, ROOT, index_path, b.sha(index_raw))
                read.assert_called_once_with(self, index_path, b.sha(index_raw), [UNIT])
                return result


class CombinedReaderTests(unittest.TestCase):
    def reject(self, fixture, text=None):
        with self.assertRaisesRegex(b.Rejected, text or '.'):
            fixture.prepare()

    def test_two_real_components_same_target_preserve_provenance_and_all_other_fields(self):
        f = Fixture()
        old = f.doc(TARGET)
        plan, patches = f.prepare()
        new = b.strict_json(patches[TARGET])
        expected = copy.deepcopy(old)
        expected['segments'][0]['en'] = 'First accepted.'
        expected['segments'][1]['en'] = 'Second accepted.'
        self.assertEqual(expected, new)
        self.assertEqual(len(plan['components']), 2)
        self.assertEqual([r['producer_task_id'] for r in plan['changes']], ['/root/old_p', '/root/local_p'])
        self.assertEqual([r['delta_path'] for r in plan['changes']], ['fixture/old/P/changes.json', 'fixture/local/P/changes.json'])
        self.assertEqual({r['source_critical_sha256'] for r in plan['changes']}, {PARAGRAPH_HASH})
        for flag in ('new_approval', 'formal_installation', 'native_pending_resolution', 'recursive_history_revalidation'):
            self.assertFalse(plan[flag])
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))
        self.assertEqual(b.sha(patches[TARGET]), plan['target_outputs'][TARGET]['sha256'])
        b.recheck_plan(f, plan, b.sha(b.canonical(plan)))

    def test_legacy_files_local_outputs_and_future_null_roles_are_preserved(self):
        f = Fixture()
        before = {p: raw for p, raw in f.data.items() if '/P/' in p or '/C/' in p}
        f.prepare()
        self.assertEqual(before, {p: raw for p, raw in f.data.items() if '/P/' in p or '/C/' in p})

    def test_missing_role_correspondence_rejected(self):
        f = Fixture(); f.components[0]['producer_task_id'] = '/root/not_the_p'; f.seal_a()
        self.reject(f, 'identity correspondence')

    def test_missing_exact_P_root_in_C_input_rejected(self):
        f = Fixture(); path = 'fixture/old/C/input-locks.json'; d = f.doc(path); d['exact_producer'] = []
        f.put(path, d); lock_path = 'fixture/old/C/output-locks.json'; lock = f.doc(lock_path)
        lock['files'] = [f.evidence(row['path']) for row in lock['files']]; f.components[0]['counter_output_lock'] = f.put(lock_path, lock); f.seal_a()
        self.reject(f, 'exact locked P root')

    def test_C_to_P_identity_mismatch_rejected(self):
        f = Fixture(); path = 'fixture/old/C/output-locks.json'; d = f.doc(path); d['producer_task_id'] = '/root/other'; f.components[0]['counter_output_lock'] = f.put(path, d); f.seal_a()
        self.reject(f, 'C-to-P')

    def test_P_C_A_cannot_share_role_within_component(self):
        f = Fixture(); f.components[0]['counter_reviewer_task_id'] = '/root/a'; f.seal_a()
        self.reject(f, 'three distinct')

    def test_missing_accepted_change_rejected(self):
        f = Fixture(); f.components[0]['accepted_change_pointers'] = []; f.seal_a()
        self.reject(f, 'accepted once')

    def test_duplicate_accepted_pointer_rejected(self):
        f = Fixture(); f.components[0]['accepted_change_pointers'] *= 2; f.seal_a()
        self.reject(f, 'accepted once')

    def test_wrong_accepted_pointer_rejected(self):
        f = Fixture(); f.components[0]['accepted_change_pointers'] = ['/changes/1']; f.seal_a()
        self.reject(f, 'accepted once')

    def test_overlap_rejected_even_with_same_after(self):
        f = Fixture(); f.change(1, pointer='/segments/0/en', target_segment_id=UNIT+'-T0001', source_paragraph_ids=[UNIT+'-P0001'], before='First old.', after='First accepted.')
        self.reject(f, 'overlapping')

    def test_observed_V03_single_component_task_id_paragraph_id_and_target_reader(self):
        f = Fixture().make_V03(); plan, patches = f.prepare()
        self.assertEqual(len(plan['components']),1)
        self.assertEqual(plan['changes'][0]['target'], UNIT+'-T0001')
        self.assertEqual(plan['changes'][0]['source_ids'], [UNIT+'-P0001'])
        self.assertEqual(plan['historical_target_provenance'][0]['current_base']['git_blob'],f.ref(TARGET))
        self.assertFalse(plan['historical_target_provenance'][0]['historical_object_read'])
        self.assertEqual(f.git_calls,[])
        self.assertEqual(b.strict_json(patches[TARGET])['segments'][0]['en'],'First accepted.')

    def test_V03_target_descriptor_mismatches_rejected(self):
        for field, value in [('reader','worktree'),('revision','not-an-exact-commit'),('path','translation/en/units/SU-000002.json'),('bytes',1),('sha256','F'*64)]:
            with self.subTest(field=field):
                f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['target'][field]=value;f.put(path,d);f.seal_component(0);self.reject(f,'git-show target')

    def test_V03_unavailable_old_revision_is_provenance_not_dependency(self):
        f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['target']['revision']='d'*40;f.put(path,d);f.seal_component(0)
        with mock.patch.object(f,'git',side_effect=AssertionError('historical Git must not be read')):
            plan,_=f.prepare()
        self.assertEqual(plan['historical_target_provenance'][0]['original_target_descriptor']['revision'],'d'*40)

    def test_V03_old_objects_are_never_opened_even_if_available_but_different(self):
        f=Fixture().make_V03();f.historical_refs[('e'*40,TARGET)]='f'*40
        with mock.patch.object(f,'git',side_effect=AssertionError('historical Git must not be read')):
            f.prepare()

    def test_V03_unknown_target_descriptor_field_rejected(self):
        f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['target']['unverified_field']='unsafe';f.put(path,d);f.seal_component(0);self.reject(f,'descriptor fields')

    def test_V03_contradictory_explicit_TID_rejected(self):
        f=Fixture().make_V03();f.change(0,target_segment_id=UNIT+'-T9999');self.reject(f,'target and source binding')

    def test_V03_paragraph_and_selector_binding_mismatch_rejected(self):
        f=Fixture().make_V03();f.change(0,paragraph_id=UNIT+'-P0002');self.reject(f,'target and source binding')

    def test_V03_contradictory_source_ID_list_rejected(self):
        f=Fixture().make_V03();f.change(0,source_paragraph_ids=[UNIT+'-P0002']);self.reject(f,'explicit paragraph ID')

    def test_V03_source_line_mismatch_rejected(self):
        f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['source']['source_line']=999;f.put(path,d);f.seal_component(0);self.reject(f,'source line mismatch')

    def test_V03_unverified_extra_source_field_rejected(self):
        f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['source']['unverified_field']='unsafe';f.put(path,d);f.seal_component(0);self.reject(f,'source reader correspondence')

    def test_V03_historical_target_provenance_deduplicated_without_old_reads(self):
        f=Fixture().make_V03();path='fixture/old/P/changes.json';d=f.doc(path);second=copy.deepcopy(d['changes'][0]);second.update(pointer='/segments/1/en',paragraph_id=UNIT+'-P0002',before='Second old.',after='Second accepted.');second['source'].update(selector={'paragraph_id':UNIT+'-P0002'},source_line=101);d['changes'].append(second);d['change_count']=2;f.put(path,d);f.components[0]['accepted_change_pointers'].append('/changes/1');f.seal_component(0);plan,_=f.prepare()
        self.assertEqual(len(plan['changes']),2);self.assertEqual(len(f.git_calls),0);self.assertEqual(len(plan['historical_target_provenance']),1)

    def test_observed_V04_original_local_components_exact_source_and_base_fields(self):
        f=Fixture().make_V04();plan,patches=f.prepare()
        self.assertEqual([r['base_git_revision_provenance'] for r in plan['changes']], ['e'*40,f.commit])
        self.assertTrue(all(not r['historical_base_object_read'] for r in plan['changes']))
        self.assertEqual([r['source_ids'] for r in plan['changes']], [[UNIT+'-P0001'],[UNIT+'-P0002']])
        self.assertEqual(len(patches),1)
        self.assertEqual(f.git_calls,[])

    def test_V04_anchor_cardinality_and_exact_fields_rejected(self):
        for anchors in ([],[{},{}],[{}],[{'source_paragraph_id':UNIT+'-P0001','source_line':100,'critical_sha256':PARAGRAPH_HASH,'patch_ids':[],'extra':'unverified'}]):
            with self.subTest(anchors=anchors):
                f=Fixture().make_V04();f.change(0,source_anchors=anchors);self.reject(f,'one exact V04 source anchor')

    def test_V04_anchor_identity_conflicts_rejected(self):
        for field,value in [('source_paragraph_id',UNIT+'-P0002'),('source_line',999),('source_line',True),('critical_sha256','F'*64),('patch_ids',['fake'])]:
            with self.subTest(field=field,value=value):
                f=Fixture().make_V04();path='fixture/old/P/changes.json';d=f.doc(path);d['changes'][0]['source_anchors'][0][field]=value;f.put(path,d);f.seal_component(0);self.reject(f,'V04 source anchor')

    def test_V04_current_base_bytes_and_hash_conflicts_rejected(self):
        for field,value in [('base_file_bytes',1),('base_file_bytes',True),('base_file_sha256','F'*64),('base_file_sha256',None)]:
            with self.subTest(field=field,value=value):
                f=Fixture().make_V04();f.change(0,**{field:value});self.reject(f,'current target base identity')

    def test_V04_partial_identity_group_rejected(self):
        for field in ('source_anchors','base_git_revision','base_file_bytes','base_file_sha256'):
            with self.subTest(field=field):
                f=Fixture().make_V04();path='fixture/old/P/changes.json';d=f.doc(path);del d['changes'][0][field];f.put(path,d);f.seal_component(0);self.reject(f,'complete observed V04')

    def test_V04_unsupported_extra_base_identity_field_rejected(self):
        f=Fixture().make_V04();f.change(0,base_file_unverified='unsafe');self.reject(f,'unsupported explicit base file')

    def test_V04_revision_provenance_conflicts_rejected(self):
        for revision in ('not-a-commit','d'*40):
            with self.subTest(revision=revision):
                f=Fixture().make_V04();f.change(0,base_git_revision=revision);self.reject(f,'revision provenance conflict')

    def test_V04_root_revision_provenance_format_rejected(self):
        f=Fixture().make_V04();path='fixture/old/P/changes.json';d=f.doc(path);d['base_git_revision']='invalid';f.put(path,d);f.seal_component(0);self.reject(f,'delta base revision provenance')

    def test_V04_unavailable_old_revision_does_not_require_history(self):
        f=Fixture().make_V04()
        with mock.patch.object(f,'git',side_effect=AssertionError('old Git must not be read')):
            plan,_=f.prepare()
        self.assertEqual(plan['changes'][0]['base_git_revision_provenance'],'e'*40)

    def test_V04_local_explicit_source_text_and_byte_hash_conflicts_rejected(self):
        for field,value in [('zh_critical','wrong'),('before_utf8_sha256','F'*64),('after_utf8_sha256','F'*64),('source_critical_sha256','F'*64),('source_unit_critical_sha256','F'*64)]:
            with self.subTest(field=field):
                f=Fixture().make_V04();f.change(1,**{field:value});self.reject(f,'explicit|source paragraph anchor|source unit anchor')

    def test_V04_target_and_source_alias_conflicts_rejected(self):
        for updates in ({'target_segment_id':UNIT+'-T9999'},{'source_paragraph_ids':[UNIT+'-P0002']},{'paragraph_id':UNIT+'-P0002'}):
            with self.subTest(updates=updates):
                f=Fixture().make_V04();f.change(0,**updates);self.reject(f,'contradictory|paragraph ID')

    def test_observed_counter_task_id_and_outputs_alias_supported(self):
        f = Fixture()
        for i, component in enumerate(f.components):
            path = component['counter_output_lock']['path']; root = f.doc(path)
            root['counter_task_id'] = root.pop('counter_reviewer_task_id')
            root['outputs'] = root.pop('files')
            component['counter_output_lock'] = f.put(path, root)
        f.seal_a(); plan, _ = f.prepare(); self.assertEqual(len(plan['changes']), 2)

    def test_observed_C_explicit_upstream_freeze_checked(self):
        f = Fixture(); component = f.components[0]; path = component['counter_output_lock']['path']; root = f.doc(path); root['input_freeze_ref'] = component['producer_output_lock']
        component['counter_output_lock'] = f.put(path, root); f.seal_a(); f.prepare()
        root['input_freeze_ref'] = f.components[1]['producer_output_lock']; component['counter_output_lock'] = f.put(path, root); f.seal_a()
        self.reject(f, 'upstream freeze mismatch')

    def test_conflicting_counter_identity_aliases_rejected(self):
        f = Fixture(); component = f.components[0]; path = component['counter_output_lock']['path']; root = f.doc(path); root['counter_task_id'] = '/root/forged'
        component['counter_output_lock'] = f.put(path, root); f.seal_a(); self.reject(f, 'identity correspondence')

    def test_observed_nested_source_and_target_baseline_verified(self):
        f = Fixture(); source = {'path': f.index['files']['paragraphs']['path'], 'selector': {'paragraph_id': UNIT+'-P0002'}, 'zh_critical': '源文', 'critical_sha256': PARAGRAPH_HASH, 'patch_ids': []}
        f.change(1, source=source, target_baseline=f.evidence(TARGET)); f.prepare()
        for field, value in [('zh_critical', 'wrong'), ('critical_sha256', 'F'*64), ('patch_ids', ['fake'])]:
            with self.subTest(field=field):
                g = Fixture(); bad = copy.deepcopy(source); bad[field] = value; g.change(1, source=bad); self.reject(g, 'explicit source content')

    def test_nested_source_selector_mismatch_rejected(self):
        f = Fixture(); f.change(1, source={'path': f.index['files']['paragraphs']['path'], 'selector': {'paragraph_id': UNIT+'-P0001'}, 'zh_critical': '源文', 'critical_sha256': PARAGRAPH_HASH, 'patch_ids': []})
        self.reject(f, 'source reader correspondence')

    def test_nested_target_baseline_mismatch_rejected(self):
        f = Fixture(); row = f.evidence(TARGET); row['sha256'] = 'F'*64; f.change(1, target_baseline=row)
        self.reject(f, 'target baseline mismatch')

    def test_source_mismatch_rejected(self):
        f = Fixture(); f.change(1, source_critical_sha256='F'*64)
        self.reject(f, 'source paragraph anchor')

    def test_target_source_unit_mismatch_rejected(self):
        f = Fixture(); d = f.doc(TARGET); d['source_critical_sha256'] = 'F'*64; f.put(TARGET, d)
        f.ai['target_bases'] = [f.evidence(TARGET)]
        for item in f.selected_edges: item['producer_inputs'] = [f.evidence(TARGET)]
        # P locked inputs explicitly follow this synthetic changed target too.
        for i in range(2):
            p = 'fixture/'+f.components[i]['component_id']+'/P/input-locks.json'; d = f.doc(p); d['current'] = [f.evidence(TARGET)]; f.put(p,d); f.seal_component(i)
        f.seal_a(); self.reject(f, 'target source unit basis')

    def test_explicit_unit_hash_mismatch_rejected(self):
        f = Fixture(); f.change(1, source_unit_critical_sha256='F'*64)
        self.reject(f, 'source unit anchor')

    def test_patch_mismatch_rejected(self):
        f = Fixture(); f.change(1, source_patch_ids=['fake'])
        self.reject(f, 'source patch')

    def test_target_binding_mismatch_rejected(self):
        f = Fixture(); f.change(1, target_segment_id=UNIT+'-T9999')
        self.reject(f, 'target and source binding')

    def test_source_ID_binding_mismatch_rejected(self):
        f = Fixture(); f.change(1, source_paragraph_ids=[UNIT+'-P0001'])
        self.reject(f, 'target and source binding')

    def test_before_mismatch_rejected(self):
        f = Fixture(); f.change(1, before='incorrect before')
        self.reject(f, 'exact typed before')

    def test_target_outside_allowlist_rejected(self):
        f = Fixture(); f.change(1, path='docs/not-a-target.json')
        self.reject(f, 'allowlist')

    def test_base_outside_allowlist_rejected(self):
        f = Fixture(); f.ai['target_bases'] = [f.put('docs/not-a-target.json', {'synthetic': True})]; f.seal_a()
        self.reject(f, 'allowlist')

    def test_binding_field_operation_rejected(self):
        f = Fixture(); f.change(1, pointer='/segments/1/source_paragraph_ids')
        self.reject(f, 'segment content only')

    def test_contradictory_field_rejected(self):
        f = Fixture(); f.change(1, field='notes')
        self.reject(f, 'contradictory')

    def test_pending_A_requirements_rejected(self):
        for key, value in [('new_mandatory_revisions', 1), ('new_local_holds', 1), ('extra_English_edits', 1), ('pending_requirements', ['repair']), ('unresolved_holds', ['local'])]:
            with self.subTest(key=key):
                f = Fixture(); f.a['candidate'][key] = value; f.seal_a(); self.reject(f, 'pending A|extra edits')

    def test_zero_boolean_does_not_impersonate_integer_zero(self):
        f = Fixture(); f.a['candidate']['new_local_holds'] = False; f.seal_a()
        self.reject(f, 'pending A')

    def test_unfinished_A_rejected(self):
        f = Fixture(); f.a['status'] = 'pending'; f.seal_a(); self.reject(f, 'unfinished')

    def test_real_author_confirmation_required(self):
        for key in ('confirmed_by', 'complete_effective_assigned_P_C_chain_read', 'actual_final_literary_adjudication'):
            with self.subTest(key=key):
                f = Fixture(); del f.a['author_confirmation'][key]; f.seal_a(); self.reject(f, 'author confirmation')

    def test_changed_selected_direct_input_rejected(self):
        f = Fixture(); f.put('fixture/interface.json', {'changed': 'unexpected'})
        self.reject(f, 'direct input changed')

    def test_unstated_role_direct_input_rejected(self):
        f = Fixture(); row = f.put('fixture/not-in-P-input.json', {'made_up': True}); f.selected_edges[0]['producer_inputs'] = [row]; f.seal_a()
        self.reject(f, 'unstated role direct input')

    def test_duplicate_current_base_rejected(self):
        f = Fixture(); f.ai['target_bases'] *= 2; f.seal_a(); self.reject(f, 'duplicate path')

    def test_source_edge_must_be_admitted_exact_source(self):
        f = Fixture(); f.ai['source_inputs'] = [f.evidence('fixture/interface.json')]; f.seal_a()
        self.reject(f, 'exact admitted source')

    def test_delta_must_be_own_P_locked_output(self):
        f = Fixture(); f.components[0]['change_file'] = f.components[1]['change_file']; f.seal_a()
        self.reject(f, 'producer exact frozen output')

    def test_external_plan_tampering_rejected(self):
        f = Fixture(); plan, _ = f.prepare(); digest = b.sha(b.canonical(plan)); plan['changes'][0]['producer_task_id'] = '/root/forged'
        with self.assertRaisesRegex(b.Rejected, 'external plan identity'): b.recheck_plan(f, plan, digest)

    def test_direct_input_change_after_prepare_rejected(self):
        f = Fixture(); plan, _ = f.prepare(); digest = b.sha(b.canonical(plan)); f.put('fixture/interface.json', 'changed')
        with self.assertRaisesRegex(b.Rejected, 'prepared direct input changed'): b.recheck_plan(f, plan, digest)

    def test_unknown_index_rejected_before_any_source_read(self):
        f = Fixture()
        with mock.patch.object(c.source, 'read', side_effect=AssertionError('source read forbidden')):
            with self.assertRaisesRegex(b.Rejected, 'unsupported source index identity'): c.prepare_combined_adjudication(f, ROOT, '/not/read', 'F'*64)

    def test_selected_source_worktree_range_corruption_rejected(self):
        f = Fixture(); path = f.index['files']['paragraphs']['path']; f.source_disk_override[path] = f.data[path].replace('源文'.encode(), '改文'.encode())
        self.reject(f, 'selected source bytes changed')

    def test_snapshot_admission_not_same_index_rejected(self):
        f = Fixture(); f.admission_guards = {'fake/source': 'F'*40}
        self.reject(f, 'snapshot admission correspondence')

    def test_one_component_is_bounded_compatible(self):
        f = Fixture(); f.components.pop(); f.selected_edges.pop(); f.seal_a(); plan, _ = f.prepare(); self.assertEqual(len(plan['components']), 1)

    def test_more_than_two_components_rejected(self):
        f = Fixture(); f.components.append(copy.deepcopy(f.components[0])); f.seal_a(); self.reject(f, 'one or two')

    def test_exact_note_add_missing_null_empty_and_remove_semantics(self):
        for before_present, before, op, after_present, after in [(False,None,'add',True,''),(True,None,'replace',True,'new note'),(True,'old note','remove',False,None)]:
            with self.subTest(op=op,before=before):
                f = Fixture()
                d = f.doc(TARGET)
                if before_present: d['segments'][0]['notes'] = before
                f.put(TARGET,d); f.ai['target_bases'] = [f.evidence(TARGET)]
                for i in range(2):
                    name = f.components[i]['component_id']; path = 'fixture/'+name+'/P/input-locks.json'; inputs=f.doc(path);inputs['current']=[f.evidence(TARGET)];f.put(path,inputs);f.selected_edges[i]['producer_inputs']=[f.evidence(TARGET)];f.seal_component(i)
                f.change(0,pointer='/segments/0/notes',field='notes',before_present=before_present,before=before,op=op,after_present=after_present,after=after)
                _,patches=f.prepare(); result=b.strict_json(patches[TARGET])['segments'][0]
                self.assertEqual('notes' in result,after_present)
                if after_present:self.assertEqual(result['notes'],after)


if __name__ == '__main__':
    unittest.main(verbosity=2)
