#!/usr/bin/env python3
"""One narrow metadata suite. No real prepare/source/QA/Git or literary reading."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
sys.path.insert(0, str(R / 'scripts'))
import pipeline_governance as governance
CANDIDATE = R.parent / 'v08-combined-reception-r3-testing-20261111/receive_volume_candidate_r3.py'
spec = importlib.util.spec_from_file_location('r3_candidate', CANDIDATE)
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
# Assigned only after parent supplies the real same-author reception view freeze.
A_VIEW_SHA = 'c9e63bbe16d9f1f80c61c2434ff650580d8bf6a1b2f43bc1693c407ce3909c23'


def row(path, raw):
    return {'path': path, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


class FiniteMetadata:
    def __init__(self):
        if A_VIEW_SHA is None:
            raise RuntimeError('actual frozen A view has not been supplied; no actual metadata pass is possible')
        self.data = {}; self.reads = []
        pins = v.V08_SUCCESSOR_HISTORY_PINS + [v.V08_SUCCESSOR_P_PIN, v.V08_SUCCESSOR_C_PIN]
        for suffix, count, sha in pins:
            path = v.V08_PREFIX + suffix; raw = (R / path).read_bytes()
            assert (len(raw), hashlib.sha256(raw).hexdigest()) == (count, sha)
            self.data[path] = raw
            for child in json.loads(raw)['outputs']:
                if child['path'] not in self.data:
                    self.data[child['path']] = (R / child['path']).read_bytes()
        raw = (R / v.V08_SUCCESSOR_A_VIEW).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == A_VIEW_SHA
        self.data[v.V08_SUCCESSOR_A_VIEW] = raw

    def read(self, path):
        self.reads.append(path)
        if path not in self.data:
            raise AssertionError('source/target/history traversal forbidden: ' + path)
        return self.data[path]

    def doc(self, path): return json.loads(self.read(path))
    def ref(self, path): return row(path, self.data[path])['git_blob']
    def verify(self, expected):
        actual = row(expected['path'], self.read(expected['path']))
        v.need(v.v08_same_content(actual, expected), 'metadata content drift')


def role(snapshot, suffix, task):
    path = v.V08_PREFIX + suffix
    document = snapshot.doc(path)
    input_path = next(x['path'] for x in document['outputs'] if x['path'].endswith('/input-locks.json'))
    return {'task_id': task, 'output_lock': row(path, snapshot.data[path]),
            'input_lock': row(input_path, snapshot.data[input_path])}


def contract(snapshot):
    authors = v.V08_OLD_IDS + v.V08_NEW_IDS[:2] + v.V08_NEW_IDS + [v.V08_NEW_IDS[2]]
    prior = [role(snapshot, pin[0], author) for pin, author in zip(v.V08_SUCCESSOR_HISTORY_PINS, authors)]
    roles = [role(snapshot, pin[0], author) for pin, author in zip(
        (v.V08_SUCCESSOR_P_PIN, v.V08_SUCCESSOR_C_PIN), v.V08_NEW_IDS[:2])]
    roles.append(role(snapshot, v.V08_SUCCESSOR_A_VIEW.removeprefix(v.V08_PREFIX), v.V08_NEW_IDS[2]))
    return {'format': v.V08_SUCCESSOR_FORMAT, 'formal_writer_task_id': v.WRITER,
        'head': 'f' * 40,  # TEST PLACEHOLDER, never a claim that HEAD contains these frozen files.
        'pipeline_code': {'scripts_tree': 'a' * 40, 'source_files': 1, 'source_bytes': 1},
        'scope': snapshot.doc(roles[0]['output_lock']['path'])['scope'],
        'counts': {'units': 248, 'paragraphs': 13911, 'changed_en': 18, 'changed_unit_files': 13,
            'present_segment_notes': 94, 'missing_segment_notes': 13817, 'retained_installed_afters': 254},
        'base_subject_sha256': v.V08_BASE, 'final_subject_sha256': v.V08_EIGHTEEN,
        'roles': roles, 'receipt_ids': ['RCP-20261111-990%d' % n for n in range(3)],
        'created_at': '2026-11-12T00:00:00Z', 'contexts': ['isolated-context', 'full-context', 'full-context'],
        'stage_notes': 'TEST ONLY. No approval or actual receipt allocation.',
        'receipt_notes': ['TEST P', 'TEST C', 'TEST A'],
        'retained_selection': {'role_input_index': 2, 'pointer': '/retained_en_selection'},
        'superseded_afters': [], 'v08_successor': {'inherited_roles': prior[:2],
            'original_narrow_roles': prior[2:4], 'prior_reception_roles': prior[4:6],
            'needs_revision_adjudication': prior[6], 'completed_successor_adjudication': prior[7]}}


class SuccessorTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = FiniteMetadata(); self.contract = contract(self.snapshot)
        v.configure_v08_successor(self.contract)
        self.roots = [self.snapshot.doc(x['output_lock']['path']) for x in self.contract['roles']]

    def check(self):
        return v.v08_successor_roles(self.snapshot, R, governance, self.roots)

    def reject_contract(self, edit):
        changed = copy.deepcopy(self.contract); edit(changed)
        with self.assertRaises(RuntimeError): v.configure_v08_successor(changed)

    def test_actual_frozen_P_C_A_view_metadata_and_all_necessary_guards(self):
        protected = self.check()
        wanted = set()
        for suffix, _, _ in v.V08_SUCCESSOR_HISTORY_PINS:
            path = v.V08_PREFIX + suffix; wanted.add(path)
            wanted.update(x['path'] for x in self.snapshot.doc(path)['outputs'])
        self.assertEqual(protected, wanted)
        self.assertEqual(v.v08_producer_fields(self.roots[0], governance)[1:], (v.V08_BASE, v.V08_EIGHTEEN))
        self.assertTrue(all(x.startswith(v.V08_PREFIX) for x in self.snapshot.reads))

    def test_old_twelve_counts_or_subject_do_not_authorize_eighteen(self):
        for edit in (lambda d: d.update(final_subject_sha256=v.V08_TWELVE),
                     lambda d: d['counts'].update(changed_en=12, changed_unit_files=7)):
            with self.subTest(edit=edit): self.reject_contract(edit)

    def test_only_exact_frozen_current_P_C_and_prior_roots_allowed(self):
        for target in ('current', 'prior'):
            with self.subTest(target=target):
                self.reject_contract(lambda d: (d['roles'][1] if target == 'current' else
                    d['v08_successor']['original_narrow_roles'][1])['output_lock'].update(sha256='0' * 64))

    def test_C_alias_and_actual_author_confirmation_conflicts_rejected(self):
        for field in ('subject', 'author'):
            roots = copy.deepcopy(self.roots)
            if field == 'subject': self.roots[1]['subject_sha256'] = 'E' * 64
            else: self.roots[1]['inheritance_confirmation']['confirmed_by'] = v.WRITER
            with self.subTest(field=field), self.assertRaises(RuntimeError): self.check()
            self.roots = roots

    def test_P_C_actual_scopes_cannot_be_claimed_whole_reading(self):
        for i in (0, 1):
            saved = copy.deepcopy(self.roots[i])
            self.roots[i]['actual_read_scope']['full_volume_personally_read'] = True
            with self.subTest(role=i), self.assertRaises(RuntimeError): self.check()
            self.roots[i] = saved

    def test_A_must_follow_selected_C_in_aware_UTC(self):
        for value in ('2026-11-11T17:50:00Z', '2026-11-11T19:00:00', '2026-11-11T20:00:00+01:00'):
            self.roots[2]['first_frozen_at_utc'] = value
            with self.subTest(value=value), self.assertRaises(RuntimeError): self.check()

    def test_original_four_values_and_C_complete_new_P_edge_required(self):
        path = v.V08_PREFIX + 'volume-producer-followup-six-repairs-20261111/changes.json'
        original = self.snapshot.data[path]; changed = json.loads(original)
        changed['changes'][0]['reason'] += ' SYNTHETIC ALTERATION'
        self.snapshot.data[path] = json.dumps(changed).encode()
        with self.assertRaisesRegex(RuntimeError, 'original four complete'): self.check()
        self.snapshot.data[path] = original
        path = self.contract['roles'][1]['input_lock']['path']; changed = self.snapshot.doc(path)
        changed['complete_locked_producer_chain'].pop()
        self.snapshot.data[path] = json.dumps(changed).encode()
        with self.assertRaisesRegex(RuntimeError, 'all three children'): self.check()

    def test_A_view_only_representation_changes_and_exact_cross_directory_exception(self):
        self.roots[2]['candidate']['changed_en_fields'] = 19
        with self.assertRaisesRegex(RuntimeError, 'only representation'): self.check()
        ordinary = copy.deepcopy(self.contract); ordinary.pop('v08_successor'); ordinary['format'] = v.CONTRACT_FORMAT
        with self.assertRaisesRegex(RuntimeError, 'same exact role domain directory'): v.configure(ordinary)
        self.reject_contract(lambda d: d['roles'][2]['input_lock'].update(sha256='0' * 64))

    def test_actual_two_components_not_three_or_old_four_again(self):
        components = copy.deepcopy(self.roots[2]['candidate']['components']); changes = []
        for c in components:
            delta = self.snapshot.doc(c['change_file']['path'])
            changes.extend({'component_id': c['component_id'], 'producer_task_id': c['producer_task_id'],
                'counter_reviewer_task_id': c['counter_reviewer_task_id'], 'delta_path': c['change_file']['path'],
                'source_ids': x['source_paragraph_ids']} for x in delta['changes'])
        plan = {'scope_units': v.UNIT_PATHS, 'role_ids': v.V08_OLD_IDS + v.ROLE_IDS,
                'adjudicator': v.ROLE_IDS[2], 'components': components, 'changes': changes}
        v.v08_successor_plan(plan)
        self.assertEqual(len(changes), 18)
        plan['components'].append(copy.deepcopy(components[1]))
        with self.assertRaises(RuntimeError): v.v08_successor_plan(plan)

    def test_all_unmodified_functions_and_V13_apply_bodies_preserved(self):
        base = (R.parent / 'volume-scope-candidate-20261110/receive_volume.py').read_text()
        new = CANDIDATE.read_text()
        old_f = {n.name: n for n in ast.parse(base).body if isinstance(n, ast.FunctionDef)}
        new_f = {n.name: n for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)}
        changed = {k for k in old_f if ast.dump(old_f[k]) != ast.dump(new_f[k])}
        self.assertEqual(changed, {'configure', 'is_v08_combined', 'prepare', 'main'})
        for name in old_f.keys() - changed:
            self.assertEqual(ast.get_source_segment(base, old_f[name]), ast.get_source_segment(new, new_f[name]), name)
        self.assertEqual(new.count('qa = p.validate_translation_units(corpus, translation_dir=target_dir,'),
                         base.count('qa = p.validate_translation_units(corpus, translation_dir=target_dir,'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
