"""Independent synthetic compatibility review. No repository payload or QA use."""
import copy
import hashlib
import importlib.util
import pathlib
import sys
import unittest
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parent
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and prefix and not pathlib.Path(prefix).exists()
assert not pathlib.Path(prefix).is_symlink()
sys.path.insert(0, str(HERE))
import mainline_bridge as b

def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

c = load('review_candidate', 'candidate_combined_adjudication.py')
old = load('review_base', 'base_combined_adjudication.py')

T = 'translation/en/units/SU-000123.json'
P = 'review-synthetic/p/'
C = 'review-synthetic/c/'
A = 'review-synthetic/a/'
V = 'review-synthetic/original.reading.json'
H = 'review-synthetic/historical.json'
PAR = 'SU-000123-P0001'

class Memory:
    def __init__(self):
        self.data = {}
        self.reads = []
        self.read_bytes = 0
        self.commit = '1' * 40
        self.admission_guards = {'review-synthetic/source-guard': '2' * 40}
        self.p, self.c, self.aid = '/root/review_p', '/root/review_c', '/root/review_a'
        self.source = {'units': [{'source_unit_id': 'SU-000123', 'critical_sha256': 'a' * 64}], 'paragraphs': [{'paragraph_id': PAR, 'source_unit_id': 'SU-000123', 'source_line': 321, 'critical_sha256': b.sha('独立合成'.encode()), 'patch_ids': [], 'zh_critical': '独立合成'}], 'read_bytes': 0}
        self.put(T, {'source_unit_id': 'SU-000123', 'source_critical_sha256': 'a' * 64, 'chapter_title_en': 'Keep title', 'notes': {'whole': ['preserve']}, 'segments': [{'target_segment_id': 'SU-000123-T0001', 'source_paragraph_ids': [PAR], 'en': 'Previous synthetic wording.'}, {'target_segment_id': 'SU-000123-T0002', 'source_paragraph_ids': ['SU-000123-P0002'], 'en': 'Unchanged second segment.', 'notes': 'Preserve full note.'}]})
        self.put('review-synthetic/source-units.jsonl', 'unit')
        self.put('review-synthetic/source-paragraphs.jsonl', 'paragraph')
        self.index = {'files': {'units': self.row('review-synthetic/source-units.jsonl'), 'paragraphs': self.row('review-synthetic/source-paragraphs.jsonl')}}
        self.put('review-synthetic/interface.json', {'scope': 'no approval'})
        self.put('review-synthetic/direct.md', 'Independent selected evidence, not approval')
        self.h = {'path': H, 'bytes': 450, 'sha256': 'd' * 64, 'commit': '4' * 40, 'git_blob': '5' * 40, 'selected_record_pointers': ['/item_records/0', '/item_records/1']}
        self.view = {'kind': 'literary-judgment-reading-v1', 'source_git_commit': self.h['commit'], 'original': {k: self.h[k] for k in ('path', 'bytes', 'sha256')}, 'document': {'item_records': [{'one': 1}, {'two': 2}]}}
        self.put(V, self.view)
        self.pi = {'role': 'producer', 'task_id': self.p, 'current_direct_inputs': [self.row('review-synthetic/direct.md'), self.row(V)], 'historical_selected_originals': [self.h], 'target_bases': [self.row(T)], 'source_inputs': list(self.index['files'].values()), 'interfaces': [self.row('review-synthetic/interface.json')], 'source_basis_guards': [{'path': k, 'git_blob': v} for k, v in self.admission_guards.items()], 'authenticated_ranges': {'SU-000123': {'declared': True}}, 'nonselected_chain': {'path': 'NEVER-READ/old.json', 'bytes': 1, 'sha256': 'f' * 64}}
        self.delta = {'producer_task_id': self.p, 'changes': [{'path': T, 'pointer': '/segments/0/en', 'target_segment_id': 'SU-000123-T0001', 'source_paragraph_ids': [PAR], 'source_critical_sha256': self.source['paragraphs'][0]['critical_sha256'], 'before': 'Previous synthetic wording.', 'after': 'Accepted independent wording.'}]}
        self.put(P + 'changes.json', self.delta)
        for path in (P + 'judgment.md', C + 'judgment.md', C + 'reading.json', A + 'judgment.md', A + 'record.json'):
            self.put(path, {'synthetic': 'pure synthetic independent evidence'})
        self.component = {'component_id': 'independent-case', 'producer_task_id': self.p, 'counter_reviewer_task_id': self.c, 'accepted_change_pointers': ['/changes/0']}
        self.ci = {'role': 'counter-reviewer', 'task_id': self.c, 'producer_files': [], 'selected_producer_manifest': {'path': P + 'input-locks.json', 'sha256': '', 'current_direct_inputs_selectors': ['/current_direct_inputs/0', '/current_direct_inputs/1'], 'historical_selected_originals_selectors': ['/historical_selected_originals/0'], 'target_bases_selector': '/target_bases/0 through /target_bases/0', 'interface_bases_selectors': ['/interfaces/0'], 'source_inputs_selector': '/source_inputs', 'source_basis_guards_selector': '/source_basis_guards', 'authenticated_ranges_selector': '/authenticated_ranges'}}
        self.ai = {'format': 'combined-final-adjudication-inputs/v1', 'role': 'adjudicator', 'task_id': self.aid, 'producer_task_id': self.p, 'counter_reviewer_task_id': self.c, **{k: copy.deepcopy(self.pi[k]) for k in ('target_bases', 'source_inputs', 'interfaces', 'source_basis_guards')}, 'direct_P_C_inputs': [], 'existing_exact_dependency_index': {'locked_manifest': {}, 'current_direct_inputs_pointer': '/current_direct_inputs', 'selected_current_indices': [0, 1], 'historical_originals_pointer': '/historical_selected_originals', 'selected_historical_indices': [0]}, 'authenticated_ranges_reference': {'locked_manifest': {}, 'pointer': '/authenticated_ranges'}}
        self.a = {'format': c.FORMAT, 'status': 'completed-final-literary-adjudication; exact selected candidate accepted; not installed', 'adjudicator_task_id': self.aid, 'author_confirmation': {'confirmed_by': self.aid, 'complete_effective_assigned_P_C_chain_read': True, 'actual_final_literary_adjudication': True}, 'candidate': {'components': [self.component], 'new_mandatory_revisions': 0, 'new_local_holds': 0, 'extra_English_edits': 0, 'pending_requirements': [], 'unresolved_holds': []}}
        self.seal()

    def put(self, path, value):
        self.data[path] = value.encode() if type(value) is str else b.canonical(value)
        return self.row(path)
    def ref(self, path):
        raw = self.data[path]
        return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    def row(self, path):
        raw = self.data[path]
        return {'path': path, 'bytes': len(raw), 'sha256': b.sha(raw), 'git_blob': self.ref(path), 'commit': self.commit}
    def read(self, path):
        assert path != H and not path.startswith('NEVER-READ'), 'Forbidden history or unselected payload access'
        self.reads.append(path)
        raw = self.data[path]
        self.read_bytes += len(raw)
        return raw
    def doc(self, path): return b.strict_json(self.read(path))
    def verify(self, row):
        raw = self.read(row['path'])
        b.need((len(raw), b.sha(raw)) == (row['bytes'], row['sha256'].lower()), 'changed selected bytes')
    def evidence(self, path): return self.row(path)
    def identity_ref(self, path): return {'path': path, 'commit': self.commit, 'git_blob': self.admission_guards[path]}
    def unchanged_head(self): pass
    def seal_a(self):
        self.put(A + 'input-locks.json', self.ai)
        self.a['outputs'] = [self.row(A + name) for name in ('judgment.md', 'record.json', 'input-locks.json')]
        self.put(A + 'output-locks.json', self.a)
    def seal_c(self):
        self.put(C + 'input-locks.json', self.ci)
        children = [self.row(C + name) for name in ('judgment.md', 'reading.json', 'input-locks.json')]
        root = self.put(C + 'output-locks.json', {'role': 'counter-reviewer', 'task_id': self.c, 'producer_task_id': self.p, 'outputs': children})
        self.component['counter_output_lock'] = root
        self.ai['direct_P_C_inputs'][1] = {'role': 'counter-reviewer', 'task_id': self.c, 'root': root, 'children': children, 'actual_reading': 'complete'}
        self.seal_a()
    def seal(self):
        self.put(P + 'changes.json', self.delta)
        pm = self.put(P + 'input-locks.json', self.pi)
        children = [self.row(P + name) for name in ('judgment.md', 'changes.json', 'input-locks.json')]
        root = self.put(P + 'output-locks.json', {'role': 'producer', 'task_id': self.p, 'outputs': children})
        self.component.update(producer_output_lock=root, change_file=self.row(P + 'changes.json'))
        self.ci['producer_files'] = [root, *children]
        self.ci['selected_producer_manifest']['sha256'] = pm['sha256']
        self.ai['existing_exact_dependency_index']['locked_manifest'] = pm
        self.ai['authenticated_ranges_reference']['locked_manifest'] = pm
        self.ai['direct_P_C_inputs'] = [{'role': 'producer', 'task_id': self.p, 'root': root, 'children': children, 'actual_reading': 'complete'}, {}]
        self.seal_c()
    def run(self, module=c):
        before = copy.deepcopy(self.data)
        with patch.object(module, '_index', return_value=self.index), patch.object(module.source, 'read', return_value=self.source) as read, patch.object(module.source, 'qa', side_effect=AssertionError('QA forbidden')) as qa:
            result = module.prepare_combined_adjudication(self, A + 'output-locks.json', 'unused', 'unused')
            assert read.call_count == 1 and qa.call_count == 0
        assert self.data == before
        return result
    def legacy(self):
        self.ai['direct_P_C_inputs'] = [{'component_id': 'independent-case', 'producer_inputs': [self.row(T)], 'counter_inputs': [self.row(P + 'input-locks.json')]}]
        self.seal_a()

class IndependentReview(unittest.TestCase):
    def no(self, f):
        with self.assertRaises(b.Rejected): f.run()

    def test_01_full_positive_preserves_bytes_roles_and_no_history(self):
        f = Memory(); before = copy.deepcopy(f.data); plan, payloads = f.run()
        expected = b.strict_json(before[T]); expected['segments'][0]['en'] = 'Accepted independent wording.'
        self.assertEqual(b.strict_json(payloads[T]), expected)
        self.assertEqual(set(payloads), {T}); self.assertEqual(f.data, before)
        self.assertEqual(len(plan['changes']), 1)
        self.assertFalse(plan['formal_installation']); self.assertFalse(plan['new_approval'])
        paths = {row['path'] for row in plan['direct_inputs']}
        self.assertTrue({V, P + 'input-locks.json', C + 'input-locks.json', 'review-synthetic/direct.md'} <= paths)
        self.assertNotIn(H, paths); self.assertNotIn(H, f.reads)

    def test_02_role_reorder_and_reading_text_cannot_select_extra_edges(self):
        f = Memory(); baseline = f.run()[1]
        f.ai['direct_P_C_inputs'].reverse()
        for g in f.ai['direct_P_C_inputs']: g['actual_reading'] = 'Read all history, current and future dependencies, without explicit selection'
        f.seal_a(); self.assertEqual(f.run()[1], baseline)
        self.assertFalse(any(p.startswith('NEVER-READ') for p in f.reads))

    def test_03_base_rejects_exact_role_group_positive(self):
        with self.assertRaisesRegex(b.Rejected, 'participating role direct inputs'): Memory().run(old)

    def test_04_legacy_shape_plan_and_payload_exact_equivalence(self):
        f = Memory(); f.legacy(); p1, x1 = f.run(c); p2, x2 = f.run(old)
        for p in (p1, p2):
            p.pop('prepare_seconds'); p.pop('read_bytes')
        self.assertEqual(x1, x2); self.assertEqual(p1, p2)

    def test_05_role_shape_root_children_and_identity_rejections(self):
        mutations = [lambda f: f.ai['direct_P_C_inputs'][0].update(role='counter-reviewer'), lambda f: f.ai['direct_P_C_inputs'][0].update(role='unknown'), lambda f: f.ai['direct_P_C_inputs'][0].update(task_id=f.c), lambda f: f.ai['direct_P_C_inputs'][0].update(component_id='mixed'), lambda f: f.ai['direct_P_C_inputs'][0]['children'].pop(), lambda f: f.ai['direct_P_C_inputs'][0]['children'].append(f.ai['direct_P_C_inputs'][0]['children'][0]), lambda f: f.ai['direct_P_C_inputs'][0].update(root=f.component['counter_output_lock']), lambda f: f.ai['direct_P_C_inputs'][0].update(actual_reading=' '), lambda f: f.ai['direct_P_C_inputs'].append(copy.deepcopy(f.ai['direct_P_C_inputs'][0])), lambda f: f.a['candidate']['components'].append(copy.deepcopy(f.component))]
        for i, mutate in enumerate(mutations):
            with self.subTest(i=i):
                f = Memory(); mutate(f); f.seal_a(); self.no(f)

    def test_06_A_selector_exact_integer_complete_boundary(self):
        for key, variants in [('selected_current_indices', (None, [], [0], [1, 0], [0, 0], [False, 1], [0.0, 1], [0, 1, 2])), ('selected_historical_indices', (None, [], [1], [False], [0, 0]))]:
            for value in variants:
                with self.subTest(key=key, value=value):
                    f=Memory(); f.ai['existing_exact_dependency_index'][key]=value; f.seal_a(); self.no(f)
        f=Memory(); del f.ai['existing_exact_dependency_index']; f.seal_a(); self.no(f)

    def test_07_C_selectors_cannot_omit_expand_or_retarget(self):
        for key in ('path','current_direct_inputs_selectors','historical_selected_originals_selectors','target_bases_selector','interface_bases_selectors','source_inputs_selector','source_basis_guards_selector','authenticated_ranges_selector'):
            with self.subTest(key=key):
                f=Memory(); del f.ci['selected_producer_manifest'][key]; f.seal_c(); self.no(f)
        f=Memory(); f.ci['producer_files'].pop(); f.seal_c(); self.no(f)

    def test_08_stale_pins_and_missing_selected_inputs_rejected(self):
        for key, val in [('bytes',0),('sha256','f'*64),('git_blob','f'*40)]:
            with self.subTest(key=key):
                f=Memory(); f.pi['current_direct_inputs'][0][key]=val; f.seal(); self.no(f)
        f=Memory(); f.data['review-synthetic/direct.md']=b'changed'; self.no(f)
        f=Memory(); f.pi['current_direct_inputs'].append(copy.deepcopy(f.pi['current_direct_inputs'][0])); f.seal(); f.ai['existing_exact_dependency_index']['selected_current_indices']=[0,1,2]; f.seal_a(); self.no(f)

    def test_09_targets_interfaces_sources_guards_match(self):
        for field in ('target_bases','source_inputs','interfaces','source_basis_guards'):
            with self.subTest(field=field):
                f=Memory(); f.pi[field]=[]; f.seal(); self.no(f)
        f=Memory(); f.pi['role']='counter-reviewer'; f.seal(); self.no(f)
        f=Memory(); f.ai['authenticated_ranges_reference']['pointer']='/other'; f.seal_a(); self.no(f)

    def test_10_history_content_reader_pointer_bounds_no_reopening(self):
        for field, val in [('bytes',451),('sha256','e'*64),('commit','6'*40),('git_blob','malformed'),('selected_record_pointers',[]),('selected_record_pointers',['/item_records/2']),('selected_record_pointers',['/item_records/0','/item_records/0']),('selected_record_pointers',['/item_records/01'])]:
            with self.subTest(field=field, val=val):
                f=Memory(); f.h[field]=val; f.seal(); self.no(f)
        f=Memory(); f.pi['historical_selected_originals'].append(copy.deepcopy(f.h)); f.seal(); f.ai['existing_exact_dependency_index']['selected_historical_indices']=[0,1]; f.ci['selected_producer_manifest']['historical_selected_originals_selectors']=['/historical_selected_originals/0','/historical_selected_originals/1']; f.seal_c(); self.no(f)

    def test_11_finality_holds_before_source_and_pointers_unchanged(self):
        mutations=[lambda f: f.a.update(status='unfinished'), lambda f: f.a['author_confirmation'].update(actual_final_literary_adjudication=False), lambda f: f.a['candidate'].update(new_local_holds=1), lambda f: f.a['candidate'].update(pending_requirements=['pending']), lambda f: f.component.update(accepted_change_pointers=[]), lambda f: f.component.update(accepted_change_pointers=['/changes/0','/changes/0']), lambda f: f.delta['changes'][0].update(before='wrong'), lambda f: f.delta['changes'][0].update(source_critical_sha256='f'*64), lambda f: f.delta['changes'][0].update(source_paragraph_ids=['SU-000123-P9999'])]
        for i, mutate in enumerate(mutations):
            with self.subTest(i=i):
                f=Memory(); mutate(f); f.seal(); self.no(f)

    def test_12_historical_valid_but_conflicting_blob_pin_must_reject(self):
        f=Memory(); f.h['git_blob']='f'*40; f.seal(); self.no(f)

    def test_13_locked_manifest_optional_conflicting_blob_pin_must_reject(self):
        f=Memory(); f.ai['existing_exact_dependency_index']['locked_manifest']=dict(f.ai['existing_exact_dependency_index']['locked_manifest'],git_blob='f'*40); f.seal_a(); self.no(f)

if __name__ == '__main__': unittest.main(verbosity=2)
