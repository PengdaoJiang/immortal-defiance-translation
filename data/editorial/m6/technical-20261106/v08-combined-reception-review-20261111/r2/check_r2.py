#!/usr/bin/env python3
"""Independent r2 delta and actual P/C metadata only; no final A or source."""
import ast
import copy
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
R = REVIEW.parents[4]
AUTHOR = REVIEW.parent / 'v08-combined-reception-candidate-r2-20261111'

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def identity(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

tests = module('r2_author_focused_fixture', AUTHOR / 'test_r2.py')
v, fixture = tests.v, tests.fixture

class DeltaReview(unittest.TestCase):
    def test_exact_locked_delta_and_full_patch(self):
        self.assertEqual(identity(AUTHOR / 'identity.json'), {'bytes': 3915,
            'sha256': 'd5f467411e78fe051db381428076ce05d804a261999b908fc2d696b986be6128'})
        lock = json.loads((AUTHOR / 'identity.json').read_bytes())
        for row in lock['outputs']:
            self.assertEqual(identity(R / row['path']), {k: row[k] for k in ('bytes', 'sha256')})
        self.assertEqual(identity(REVIEW / 'REPORT.md')['sha256'], lock['review_r1_report_sha256'])
        self.assertEqual(identity(REVIEW / 'identity.json')['sha256'], lock['review_r1_identity_sha256'])
        base = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
        r1 = R.parent / 'v08-combined-reception-testing-20261111/receive_volume_candidate.py'
        r2 = tests.CANDIDATE
        self.assertEqual(identity(base), lock['current_receiver_base'])
        self.assertEqual(identity(r1)['sha256'], lock['r1_candidate_receiver_sha256'])
        self.assertEqual(identity(r2), lock['r2_candidate_receiver'])
        for left, right, patch, names in (
            (r1, r2, 'r1-to-r2.patch', ('receive_volume_candidate_r1.py', 'receive_volume_candidate_r2.py')),
            (base, r2, 'receiver-v08-r2.patch', ('volume-scope-candidate-20261110/receive_volume.py',)*2)):
            expected = ''.join(difflib.unified_diff(left.read_text().splitlines(True),
                right.read_text().splitlines(True), fromfile=names[0], tofile=names[1]))
            self.assertEqual((AUTHOR / patch).read_text(), expected)
        old, new = ast.parse(r1.read_bytes()), ast.parse(r2.read_bytes())
        of = {n.name: ast.dump(n) for n in old.body if isinstance(n, ast.FunctionDef)}
        nf = {n.name: ast.dump(n) for n in new.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(of), set(nf))
        self.assertEqual([name for name in of if of[name] != nf[name]], ['v08_role_views'])
        self.assertEqual([ast.dump(n) for n in old.body if not isinstance(n, ast.FunctionDef)],
                         [ast.dump(n) for n in new.body if not isinstance(n, ast.FunctionDef)])

    def test_actual_frozen_P_C_view_metadata_compatible(self):
        # A below is explicitly a metadata-only sentinel, NOT a final-A root or
        # a literary freeze claim. Its synthetic time is equal to selected C so
        # this check need not read or fabricate a real final A.
        f = fixture.Case('test_positive_actual_originals_and_synthetic_views')
        f.setUp()
        expected = (
            ('producer', 12177, 'd4d3b3fc1b32cfd45cf8df63819d657fbf9c7d1cf9198806ba7605a7cea649f1'),
            ('counter', 13493, '0fb68a3e5306e2bdf3c5289b62fda901896ec30b6822a37f11f3d1f2c48e9675'))
        for i, (role, size, digest) in enumerate(expected):
            path = 'data/editorial/m6/v08/volume-' + role + '-names-reception-view-20261111/output-locks.json'
            self.assertEqual(identity(R / path), {'bytes': size, 'sha256': digest})
            raw = (R / path).read_bytes()
            root = v.js(raw)
            f.snapshot.data[path] = raw
            for row in root['outputs']:
                f.snapshot.data[row['path']] = (R / row['path']).read_bytes()
                f.snapshot.verify(row)
            inp = root['input_lock']
            f.roles[i] = {'task_id': v.V08_NEW_IDS[i],
                'output_lock': fixture.content_row(path, raw),
                'input_lock': fixture.content_row(inp['path'], f.snapshot.data[inp['path']])}
            f.roots[i] = root
            fixture.governance.verify_handoff_files(root, kind='outputs', workspace_root=R)
        final = json.loads((REVIEW.parent / 'v08-combined-reception-candidate-20261111/parent-subject-identity.json').read_bytes())['candidate_subject_sha256']
        f.contract['roles'] = f.roles
        f.contract['final_subject_sha256'] = final
        f.roots[2]['first_frozen_at_utc'] = f.roots[1]['first_frozen_at_utc']
        f.roots[2]['synthetic_metadata_only_not_final_A'] = True
        v.configure_v08(f.contract)
        protected = v.v08_role_views(f.snapshot, R, fixture.governance, f.roots)
        self.assertEqual(protected,
            {row['output_lock']['path'] for row in f.originals} |
            {child['path'] for row in f.originals
             for child in f.snapshot.doc(row['output_lock']['path'])['outputs']})
        self.assertEqual(v.v08_producer_fields(f.roots[0], fixture.governance)[1:], (v.V08_BASE, final))
        sys.path.insert(0, str(R / 'scripts/optimized_translation'))
        combined = module('r2_metadata_only_combined_reader', R / 'scripts/optimized_translation/combined_adjudication.py')
        for i, field in ((0, 'producer_task_id'), (1, 'counter_reviewer_task_id')):
            root, outputs, inputs = combined._role(f.snapshot, f.roles[i]['output_lock'], v.ROLE_IDS[i], field)
            self.assertEqual(root, f.roots[i])
            self.assertEqual(set(outputs), {x['path'] for x in root['outputs']})
        combined._counter_producer(f.snapshot, f.roots[1], v.ROLE_IDS[0], f.roles[0]['output_lock'])
        self.assertTrue(all(path.startswith('data/editorial/m6/v08/') for path in f.snapshot.reads))
        # Actual frozen C is unchanged. Its subject conflict must now reject.
        bad = copy.deepcopy(f.roots)
        bad[1]['subject_sha256'] = 'E' * 64
        with self.assertRaisesRegex(RuntimeError, 'governed subject disagreement'):
            v.v08_role_views(f.snapshot, R, fixture.governance, bad)

if __name__ == '__main__':
    focused = [
        'test_review_R1_1_backdated_A_now_rejected',
        'test_A_equal_C_aware_UTC_accepts',
        'test_A_after_C_fractional_plus00_accepts',
        'test_A_naive_timestamp_rejected',
        'test_selected_C_nonUTC_offset_rejected_even_at_same_instant',
        'test_review_R1_2_conflicting_C_subject_now_rejected',
        'test_C_subject_alias_absent_remains_allowed',
        'test_C_subject_alias_present_null_rejected',
    ]
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(DeltaReview)] +
                              [tests.RepairTests(name) for name in focused])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
