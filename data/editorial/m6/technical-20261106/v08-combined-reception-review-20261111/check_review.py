#!/usr/bin/env python3
"""Bounded independent V08 technical checks. Never prepare/apply/read source."""
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from datetime import datetime

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
C = HERE.parent / 'v08-combined-reception-candidate-20261111'

def digest(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

spec = importlib.util.spec_from_file_location('v08_author_fixture', C / 'test_v08_reception.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
v = fixture.v

def dt(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))

class Independent(unittest.TestCase):
    def setUp(self):
        self.f = fixture.Case('test_positive_actual_originals_and_synthetic_views')
        self.f.setUp()

    def test_locked_identity_and_patch_complete_reconstruction(self):
        expected_lock = {'bytes': 3466, 'sha256': 'bbbdaea905ec5316192c1020094b194ad329353e84fbe1c974ae99405fa8f42a'}
        self.assertEqual(digest(C / 'CANDIDATE_LOCK.json'), expected_lock)
        lock = json.loads((C / 'CANDIDATE_LOCK.json').read_bytes())
        for row in lock['outputs']:
            self.assertEqual(digest(R / row['path']), {k: row[k] for k in ('bytes', 'sha256')})
        self.assertEqual(digest(R / lock['parent_owned_input']['path'])['sha256'],
                         lock['parent_owned_input']['sha256'])
        base = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
        candidate = fixture.candidate
        self.assertEqual(digest(base)['sha256'], lock['receiver_base_sha256'])
        self.assertEqual(digest(candidate)['sha256'], lock['candidate_receiver_sha256'])
        expected = ''.join(difflib.unified_diff(base.read_text().splitlines(True),
                         candidate.read_text().splitlines(True),
                         fromfile='volume-scope-candidate-20261110/receive_volume.py',
                         tofile='volume-scope-candidate-20261110/receive_volume.py'))
        self.assertEqual((C / 'receiver-v08.patch').read_text(), expected)

    def test_all_existing_function_bodies_except_prepare_main_unchanged(self):
        baseline = ast.parse((R.parent / 'volume-scope-candidate-20261110/receive_volume.py').read_text())
        current = ast.parse(fixture.candidate.read_text())
        old = {n.name: n for n in baseline.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        new = {n.name: n for n in current.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for name in old.keys() - {'prepare', 'main'}:
            self.assertEqual(ast.dump(old[name]), ast.dump(new[name]), name)
        new_names = set(new) - set(old)
        self.assertEqual(new_names, {'v08_same_content', 'is_v08_combined', 'configure_v08',
            'v08_read_scope', 'v08_role_views', 'v08_producer_fields', 'v08_combined_plan'})

    def test_actual_original_roots_children_deltas_and_nonoverlap(self):
        snapshot = self.f.snapshot
        old = snapshot.doc(self.f.originals[0]['output_lock']['path'])
        new = snapshot.doc(self.f.originals[2]['output_lock']['path'])
        rows = []
        for root, count in ((old, 8), (new, 4)):
            delta = next(row for row in root['outputs'] if row['path'].endswith('/changes.json'))
            raw = snapshot.read(delta['path'])
            self.assertEqual({'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()},
                             {k: delta[k] for k in ('bytes', 'sha256')})
            changes = json.loads(raw)['changes']
            self.assertEqual(len(changes), count)
            rows.extend((row['path'], row.get('pointer', row.get('field'))) for row in changes)
        self.assertEqual(len(set(rows)), 12)
        self.assertEqual(len({path for path, _ in rows}), 7)
        self.assertEqual(v.v08_role_views(snapshot, R, fixture.governance, self.f.roots),
            {r['output_lock']['path'] for r in self.f.originals} |
            {row['path'] for r in self.f.originals for row in snapshot.doc(r['output_lock']['path'])['outputs']})

    def test_observed_gap_backdated_final_A_not_rejected_by_new_checks(self):
        # Observation, not acceptance: all new V08 checks accept this invalid
        # chronology. The common prepare freeze predicate is evaluated exactly
        # below without invoking prepare, source, Git, QA or a real receipt write.
        f = self.f
        f.roots[2]['first_frozen_at_utc'] = '2026-11-11T16:39:59Z'
        path = f.roles[2]['output_lock']['path']
        f.snapshot.data[path] = fixture.raw_json(f.roots[2])
        f.roles[2]['output_lock'] = fixture.content_row(path, f.snapshot.data[path])
        v.configure_v08(f.contract)
        f.snapshot.verify(f.roles[2]['output_lock'])
        self.assertLess(dt(f.roots[2]['first_frozen_at_utc']), dt(f.roots[1]['first_frozen_at_utc']))
        v.v08_role_views(f.snapshot, R, fixture.governance, f.roots)
        v.v08_producer_fields(f.roots[0], fixture.governance)
        v.v08_combined_plan(f.plan())
        created = dt(f.contract['created_at'])
        for root in f.roots:
            frozen = dt(root['first_frozen_at_utc'])
            self.assertTrue(frozen.tzinfo is not None and created >= frozen)

    def test_observed_gap_counter_subject_alias_conflict_not_rejected(self):
        f = self.f
        f.roots[1]['subject_sha256'] = 'E' * 64
        path = f.roles[1]['output_lock']['path']
        f.snapshot.data[path] = fixture.raw_json(f.roots[1])
        f.roles[1]['output_lock'] = fixture.content_row(path, f.snapshot.data[path])
        v.configure_v08(f.contract)
        f.snapshot.verify(f.roles[1]['output_lock'])
        self.assertNotEqual(f.roots[1]['subject_sha256'], v.FINAL_SUBJECT)
        self.assertEqual(f.roots[1]['candidate_subject_sha256'], v.FINAL_SUBJECT)
        v.v08_role_views(f.snapshot, R, fixture.governance, f.roots)
        v.v08_producer_fields(f.roots[0], fixture.governance)
        v.v08_combined_plan(f.plan())

if __name__ == '__main__':
    names = [
        'test_original_child_cannot_be_dropped',
        'test_c_must_select_every_new_p_child',
        'test_coordinator_cannot_sign_view',
        'test_existing_governance_accepts_three_receipt_primary_view_chain',
        'test_existing_governance_still_rejects_wrong_full_subject',
        'test_c_view_cannot_predate_p_view',
        'test_wrong_note_presence_counts_refused',
        'test_unbound_retention_count_refused',
    ]
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Independent)] +
                              [fixture.Case(name) for name in names])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
