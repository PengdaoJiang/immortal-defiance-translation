"""Finite metadata/shape tests only. No prepare, QA, source or Git calls."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / 'scripts'))
import pipeline_governance as governance

candidate = R.parent / 'v08-combined-reception-testing-20261111/receive_volume_candidate.py'
spec = importlib.util.spec_from_file_location('v08_candidate', candidate)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def raw_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def content_row(path, raw):
    return {'path': path, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


class FiniteSnapshot:
    def __init__(self):
        self.data = {}
        self.reads = []
        for dirname, _, _ in v.V08_PINNED_ORIGINALS:
            path = v.V08_PREFIX + dirname
            raw = (R / path).read_bytes()
            self.data[path] = raw
            for row in json.loads(raw)['outputs']:
                self.data[row['path']] = (R / row['path']).read_bytes()

    def read(self, path):
        self.reads.append(path)
        if path not in self.data:
            raise AssertionError('unselected or source access forbidden: ' + path)
        return self.data[path]

    def doc(self, path):
        return v.js(self.read(path))

    def ref(self, path):
        return content_row(path, self.data[path])['git_blob']

    def verify(self, row):
        raw = self.read(row['path'])
        actual = content_row(row['path'], raw)
        v.need(v.v08_same_content(row, actual), 'changed finite metadata content')


class Case(unittest.TestCase):
    def setUp(self):
        self.snapshot = FiniteSnapshot()
        self.originals = []
        for i, (path, _, _) in enumerate(v.V08_PINNED_ORIGINALS):
            path = v.V08_PREFIX + path
            root = self.snapshot.doc(path)
            inp = next(x for x in root['outputs'] if x['path'].endswith('/input-locks.json'))
            self.originals.append({'task_id': (v.V08_OLD_IDS + v.V08_NEW_IDS[:2])[i],
                'output_lock': content_row(path, self.snapshot.data[path]),
                'input_lock': content_row(inp['path'], self.snapshot.data[inp['path']])})
        scope = {'scope_id': 'TR-V08', 'kind': 'volume', 'volume_id': 'V08',
                 'source_unit_ids': ['SU-%06d' % n for n in range(875, 1123)]}
        self.roots = []
        self.roles = []
        for i, role in enumerate(('producer', 'counter')):
            prefix = v.V08_PREFIX + 'volume-' + role + '-names-reception-view-20261111/'
            own = self.snapshot.doc(self.originals[i + 2]['output_lock']['path'])
            inputs = {'scope': scope, 'actual_read_scope': v.v08_read_scope(i),
                'original_role_chain': [self.originals[i + 2]['output_lock']] + own['outputs'],
                'inherited_whole_volume_pc': [x['output_lock'] for x in self.originals[:2]]}
            if i == 1:
                inputs['producer_files'] = [self.roles[0]['output_lock']] + self.roots[0]['outputs']
            input_path = prefix + 'input-locks.json'
            self.snapshot.data[input_path] = raw_json(inputs)
            input_row = content_row(input_path, self.snapshot.data[input_path])
            outputs = [x for x in own['outputs'] if not x['path'].endswith('/input-locks.json')] + [input_row]
            root = {'schema_version': 1, 'stage': 'M6', 'scope_id': 'TR-V08',
                'role': ('producer', 'counter-reviewer')[i], 'task_id': v.V08_NEW_IDS[i],
                ('producer_task_id' if i == 0 else 'counter_reviewer_task_id'): v.V08_NEW_IDS[i],
                'frozen': True, 'first_frozen_at_utc': '2026-11-11T16:40:00Z',
                'scope': scope, 'actual_read_scope': v.v08_read_scope(i),
                'subject_sha256': 'F' * 64, 'candidate_subject_sha256': 'F' * 64,
                'current_installed_subject_sha256': v.V08_BASE,
                'inherited_candidate_subject_sha256': v.V08_EIGHT,
                'outputs': outputs, 'input_lock': input_row,
                'producer_confirmation': 'SYNTHETIC TEST ONLY. No literary approval or author confirmation.',
                'inheritance_confirmation': {'confirmed_by': v.V08_NEW_IDS[i],
                    'own_original_output_lock': self.originals[i + 2]['output_lock'],
                    'inherited_producer_output_lock': self.originals[0]['output_lock'],
                    'inherited_counter_output_lock': self.originals[1]['output_lock'],
                    'unchanged_old_eight_responsibility_retained': True,
                    ('owns_only_four_new_en_afters' if i == 0 else 'reviews_only_four_new_en_afters'): True,
                    'whole_subject_identity_is_not_reading': True,
                    'complete_new_view_and_selected_original_own_outputs_read_back': True}}
            if i == 1:
                root['producer_task_id'] = v.V08_NEW_IDS[0]
                root['producer_output_lock'] = self.roles[0]['output_lock']
            root_path = prefix + 'output-locks.json'
            self.snapshot.data[root_path] = raw_json(root)
            self.roots.append(root)
            self.roles.append({'task_id': v.V08_NEW_IDS[i],
                'output_lock': content_row(root_path, self.snapshot.data[root_path]),
                'input_lock': input_row})
        aprefix = v.V08_PREFIX + 'volume-adjudication-continued-final-20261111/'
        self.roles.append({'task_id': v.V08_NEW_IDS[2],
            'output_lock': content_row(aprefix + 'output-locks.json', b'synthetic A'),
            'input_lock': content_row(aprefix + 'input-locks.json', b'synthetic A input')})
        self.roots.append({'adjudicator_task_id': v.V08_NEW_IDS[2], 'scope': scope})
        self.contract = {'format': v.V08_CONTRACT_FORMAT, 'formal_writer_task_id': v.WRITER,
            'head': 'd' * 40, 'pipeline_code': {'scripts_tree': 'a' * 40, 'source_files': 1, 'source_bytes': 1},
            'scope': scope, 'counts': {'units': 248, 'paragraphs': 13911, 'changed_en': 12,
                'changed_unit_files': 7, 'present_segment_notes': 94, 'missing_segment_notes': 13817,
                'retained_installed_afters': 254}, 'base_subject_sha256': v.V08_BASE,
            'final_subject_sha256': 'F' * 64, 'roles': self.roles,
            'receipt_ids': ['RCP-20261111-900%d' % n for n in range(3)],
            'created_at': '2026-11-11T17:00:00Z',
            'contexts': ['isolated-context', 'isolated-context', 'full-context'],
            'stage_notes': 'Synthetic stage only.', 'receipt_notes': ['Synthetic P', 'Synthetic C', 'Synthetic A'],
            'retained_selection': {'role_input_index': 2, 'pointer': '/retained_en_selection'},
            'superseded_afters': [], 'v08_combination': {'inherited_roles': self.originals[:2],
                'original_narrow_roles': self.originals[2:], 'inherited_candidate_subject_sha256': v.V08_EIGHT}}
        v.configure_v08(self.contract)

    def reject_contract(self, edit):
        contract = copy.deepcopy(self.contract)
        edit(contract)
        with self.assertRaises(RuntimeError):
            v.configure_v08(contract)

    def test_positive_actual_originals_and_synthetic_views(self):
        paths = v.v08_role_views(self.snapshot, R, governance, self.roots)
        expected = {r['output_lock']['path'] for r in self.originals}
        expected |= {x['path'] for r in self.originals for x in self.snapshot.doc(r['output_lock']['path'])['outputs']}
        self.assertEqual(paths, expected)
        self.assertTrue(all(x.startswith(v.V08_PREFIX) for x in self.snapshot.reads))
        self.assertEqual(v.v08_producer_fields(self.roots[0], governance)[1:], (v.V08_BASE, 'F' * 64))

    def test_whole_volume_reading_forgery_rejected(self):
        self.roots[0]['actual_read_scope']['full_volume_personally_read'] = True
        with self.assertRaisesRegex(RuntimeError, 'bounded-author'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_c_actual_31_not_p26(self):
        self.roots[1]['actual_read_scope'] = v.v08_read_scope(0)
        with self.assertRaisesRegex(RuntimeError, 'bounded-author'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_view_cannot_backdate_original_freeze(self):
        self.roots[0]['first_frozen_at_utc'] = '2026-11-10T16:00:00Z'
        with self.assertRaisesRegex(RuntimeError, 'predate original freeze'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_c_view_cannot_predate_p_view(self):
        self.roots[0]['first_frozen_at_utc'] = '2026-11-11T16:42:00Z'
        with self.assertRaisesRegex(RuntimeError, 'predate selected P view'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_coordinator_cannot_sign_view(self):
        self.roots[0]['inheritance_confirmation']['confirmed_by'] = v.WRITER
        with self.assertRaisesRegex(RuntimeError, 'same actual author'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_old_eight_cannot_be_relabelled_new_p_twelve(self):
        self.roots[0]['outputs'][0] = self.snapshot.doc(self.originals[0]['output_lock']['path'])['outputs'][0]
        with self.assertRaisesRegex(RuntimeError, 'preserve both original'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_original_child_cannot_be_dropped(self):
        path = self.roles[0]['input_lock']['path']
        d = self.snapshot.doc(path)
        d['original_role_chain'].pop()
        self.snapshot.data[path] = raw_json(d)
        with self.assertRaisesRegex(RuntimeError, 'all original own children'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_c_must_lock_actual_new_p_view(self):
        self.roots[1]['producer_output_lock'] = self.originals[2]['output_lock']
        with self.assertRaisesRegex(RuntimeError, 'exact new P view'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_c_must_select_every_new_p_child(self):
        path = self.roles[1]['input_lock']['path']
        d = self.snapshot.doc(path)
        d['producer_files'].pop()
        self.snapshot.data[path] = raw_json(d)
        with self.assertRaisesRegex(RuntimeError, 'every output'):
            v.v08_role_views(self.snapshot, R, governance, self.roots)

    def test_governance_subject_alias_conflict_rejected(self):
        self.roots[0]['subject_sha256'] = 'E' * 64
        with self.assertRaisesRegex(RuntimeError, 'governed producer subject'):
            v.v08_producer_fields(self.roots[0], governance)

    def test_governance_missing_actual_string_confirmation_rejected(self):
        self.roots[0]['producer_confirmation'] = ''
        with self.assertRaises(RuntimeError):
            v.v08_producer_fields(self.roots[0], governance)

    def receipts(self):
        import csv
        import io
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        ids = self.contract['receipt_ids']
        rows = []
        a_path = self.roles[2]['output_lock']['path']
        self.snapshot.data[a_path] = raw_json({'format': 'combined-final-adjudication/v1',
            'adjudicator_task_id': v.ROLE_IDS[2], 'synthetic_test_only': True})
        self.roles[2]['output_lock'] = content_row(a_path, self.snapshot.data[a_path])
        for i in range(3):
            rows.append([ids[i], v.ROLE_IDS[i], ('producer', 'counter-reviewer', 'adjudicator')[i],
                'M6', 'TR-V08', (self.roles[0]['input_lock']['sha256'] if i == 0
                    else self.roles[i-1]['output_lock']['sha256']).upper(),
                self.roles[i]['output_lock']['path'], self.roles[i]['output_lock']['sha256'].upper(),
                '' if i == 0 else ids[i-1], self.contract['contexts'][i],
                'accepted' if i == 2 else 'completed', now, 'Synthetic test only; no real receipt allocated.'])
        f = io.StringIO(); w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(governance.TASK_RECEIPT_HEADER); w.writerows(rows)
        registry = 'data/governance/__synthetic_v08_receipts__.tsv'
        self.snapshot.data[registry] = f.getvalue().encode()
        receipts = governance.validate_selected_task_receipts(ids, R / registry,
            workspace_root=R, byte_reader=self.snapshot.read, include_review_ancestors=False)
        stage = {'producer_receipt_id': ids[0], 'review_receipt_id': ids[1],
            'adjudication_receipt_id': ids[2], 'dossier_path': self.roles[0]['output_lock']['path']}
        return receipts, stage

    def test_existing_governance_accepts_three_receipt_primary_view_chain(self):
        receipts, stage = self.receipts()
        self.assertTrue(receipts['valid'], receipts['errors'])
        result = governance.validate_codex_artifact_receipts(stage, receipts, stage='M6', scope_id='TR-V08',
            producer_required=True, review_required=True, acceptance_required=True, subject_sha256='F' * 64)
        self.assertTrue(result['receipt_chain_accepted'], result['errors'])
        self.assertEqual(set(receipts['validated_output_receipt_ids']), set(self.contract['receipt_ids']))

    def test_existing_governance_still_rejects_wrong_full_subject(self):
        receipts, stage = self.receipts()
        result = governance.validate_codex_artifact_receipts(stage, receipts, stage='M6', scope_id='TR-V08',
            producer_required=True, review_required=True, acceptance_required=True, subject_sha256=v.V08_EIGHT)
        self.assertFalse(result['valid'])
        self.assertIn('producer dossier subject_sha256 does not match the governed payload', result['errors'])

    def test_wrong_scope_refused(self):
        self.reject_contract(lambda d: d['scope'].update(volume_id='V07', scope_id='TR-V07'))

    def test_changed_original_lock_refused(self):
        self.reject_contract(lambda d: d['v08_combination']['inherited_roles'][0]['output_lock'].update(sha256='0' * 64))

    def test_role_collision_refused(self):
        self.reject_contract(lambda d: d['roles'][1].update(task_id=v.V08_NEW_IDS[0]))

    def test_wrong_note_presence_counts_refused(self):
        self.reject_contract(lambda d: d['counts'].update(present_segment_notes=95, missing_segment_notes=13816))

    def test_unbound_retention_count_refused(self):
        self.reject_contract(lambda d: d['counts'].update(retained_installed_afters=253))

    def test_not_final_twelve_subject_refused(self):
        self.reject_contract(lambda d: d.update(final_subject_sha256=v.V08_EIGHT))

    def test_superseded_retention_escape_refused(self):
        self.reject_contract(lambda d: d['superseded_afters'].append({'delta_path': 'data/a.json', 'change_index': 0,
            'a_output_path': 'data/b.md', 'excerpt': 'not authorized'}))

    def plan(self):
        components, changes = [], []
        for i, (p, c, count) in enumerate(((self.originals[0], self.originals[1], 8),
                                          (self.roles[0], self.roles[1], 4))):
            component_id = ('original-eight', 'new-four')[i]
            delta_path = v.V08_PREFIX + ('volume-producer-reception-view-20261111/changes.json' if i == 0
                else 'volume-producer-followup-names-20261111/changes.json')
            components.append({'component_id': component_id, 'producer_task_id': p['task_id'],
                'counter_reviewer_task_id': c['task_id'], 'producer_output_lock': p['output_lock'],
                'counter_output_lock': c['output_lock'], 'change_file': {'path': delta_path},
                'accepted_change_pointers': ['/changes/%d' % n for n in range(count)]})
            for n in range(count):
                changes.append({'component_id': component_id, 'producer_task_id': p['task_id'],
                    'counter_reviewer_task_id': c['task_id'], 'delta_path': delta_path,
                    'source_ids': [v.V08_FOUR_PARAGRAPHS[n] if i else 'SU-000927-P%04d' % (n+1)]})
        return {'scope_units': v.UNIT_PATHS, 'adjudicator': v.ROLE_IDS[2], 'role_ids': v.V08_OLD_IDS + v.ROLE_IDS,
                'components': components, 'changes': changes}

    def test_exact_two_component_plan_preserves_five_identities(self):
        v.v08_combined_plan(self.plan())

    def test_one_component_cannot_impersonate_combination(self):
        p = self.plan(); p['components'].pop()
        with self.assertRaises(RuntimeError): v.v08_combined_plan(p)

    def test_old_component_author_cannot_be_new_p(self):
        p = self.plan(); p['components'][0]['producer_task_id'] = v.V08_NEW_IDS[0]
        with self.assertRaises(RuntimeError): v.v08_combined_plan(p)

    def test_partial_delta_selection_refused(self):
        p = self.plan(); p['components'][0]['accepted_change_pointers'].pop()
        with self.assertRaises(RuntimeError): v.v08_combined_plan(p)

    def test_wrong_four_carrier_refused(self):
        p = self.plan(); p['changes'][-1]['source_ids'] = ['SU-000951-P0037']
        with self.assertRaises(RuntimeError): v.v08_combined_plan(p)

    def test_ordinary_configure_unmodified_for_old_contract(self):
        p = copy.deepcopy(self.contract); p.pop('v08_combination'); p['format'] = v.CONTRACT_FORMAT
        v.configure(p)
        self.assertFalse(v.is_v08_combined())

    def test_no_new_qa_or_apply_body(self):
        original = (R.parent / 'volume-scope-candidate-20261110/receive_volume.py').read_text()
        patched = candidate.read_text()
        self.assertEqual(original[original.index('def apply('):original.index('# This explicit branch')],
                         patched[patched.index('def apply('):patched.index('# This explicit branch')])
        self.assertEqual(patched.count('qa = p.validate_translation_units(corpus, translation_dir=target_dir,'),
                         original.count('qa = p.validate_translation_units(corpus, translation_dir=target_dir,'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
