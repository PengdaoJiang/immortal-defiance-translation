#!/usr/bin/env python3
"""Only the two r2 repairs and adjacent metadata boundaries. No real pipeline."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
R1 = HERE.parent / 'v08-combined-reception-candidate-20261111'
CANDIDATE = R.parent / 'v08-combined-reception-r2-testing-20261111/receive_volume_candidate_r2.py'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fixture = module('v08_r1_fixture_for_r2', R1 / 'test_v08_reception.py')
v = module('v08_r2_repaired_candidate', CANDIDATE)
fixture.v = v  # In-memory reuse only; no r1 source or test suite is changed/run.


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.f = fixture.Case('test_positive_actual_originals_and_synthetic_views')
        self.f.setUp()
        self.f.roots[2]['first_frozen_at_utc'] = '2026-11-11T16:40:00Z'

    def check_views(self):
        # Keep modified memory roots and contract pins mutually consistent, as
        # in the independent review reproduction; never invoke real prepare.
        for i in (1, 2):
            path = self.f.roles[i]['output_lock']['path']
            self.f.snapshot.data[path] = fixture.raw_json(self.f.roots[i])
            self.f.roles[i]['output_lock'] = fixture.content_row(path, self.f.snapshot.data[path])
        v.configure_v08(self.f.contract)
        return v.v08_role_views(self.f.snapshot, R, fixture.governance, self.f.roots)

    def test_A_equal_C_aware_UTC_accepts(self):
        self.check_views()

    def test_A_after_C_fractional_plus00_accepts(self):
        self.f.roots[2]['first_frozen_at_utc'] = '2026-11-11T16:40:00.000001+00:00'
        self.check_views()

    def test_review_R1_1_backdated_A_now_rejected(self):
        self.f.roots[2]['first_frozen_at_utc'] = '2026-11-11T16:39:59Z'
        with self.assertRaisesRegex(RuntimeError, 'A cannot predate C view'):
            self.check_views()

    def test_A_naive_timestamp_rejected(self):
        self.f.roots[2]['first_frozen_at_utc'] = '2026-11-11T16:41:00'
        with self.assertRaisesRegex(RuntimeError, 'aware UTC freezes'):
            self.check_views()

    def test_A_nonUTC_offset_rejected_even_if_later_instant(self):
        self.f.roots[2]['first_frozen_at_utc'] = '2026-11-11T17:41:00+01:00'
        with self.assertRaisesRegex(RuntimeError, 'aware UTC freezes'):
            self.check_views()

    def test_selected_C_nonUTC_offset_rejected_even_at_same_instant(self):
        self.f.roots[1]['first_frozen_at_utc'] = '2026-11-11T17:40:00+01:00'
        with self.assertRaisesRegex(RuntimeError, 'aware UTC freezes'):
            self.check_views()

    def test_A_missing_or_invalid_timestamp_fails_closed(self):
        for value in (None, 'not-an-ISO-time'):
            with self.subTest(value=value):
                if value is None:
                    self.f.roots[2].pop('first_frozen_at_utc', None)
                else:
                    self.f.roots[2]['first_frozen_at_utc'] = value
                with self.assertRaises((KeyError, ValueError)):
                    self.check_views()

    def test_review_R1_2_conflicting_C_subject_now_rejected(self):
        self.f.roots[1]['subject_sha256'] = 'E' * 64
        with self.assertRaisesRegex(RuntimeError, 'governed subject disagreement'):
            self.check_views()

    def test_C_subject_alias_absent_remains_allowed(self):
        self.f.roots[1].pop('subject_sha256')
        self.check_views()

    def test_C_subject_alias_present_equal_remains_allowed(self):
        self.f.roots[1]['subject_sha256'] = v.FINAL_SUBJECT
        self.check_views()

    def test_C_subject_alias_present_null_rejected(self):
        self.f.roots[1]['subject_sha256'] = None
        with self.assertRaisesRegex(RuntimeError, 'governed subject disagreement'):
            self.check_views()

    def test_only_v08_role_views_function_differs_from_r1(self):
        old_path = R.parent / 'v08-combined-reception-testing-20261111/receive_volume_candidate.py'
        old_raw = old_path.read_bytes()
        self.assertEqual(hashlib.sha256(old_raw).hexdigest(),
                         '0841c271f3c82f7dfe1d16ccb7708f7c067cd43b6fc95f3e384678dfa2fa69c6')
        old = ast.parse(old_raw)
        new = ast.parse(CANDIDATE.read_bytes())
        old_f = {n.name: ast.dump(n) for n in old.body if isinstance(n, ast.FunctionDef)}
        new_f = {n.name: ast.dump(n) for n in new.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(old_f), set(new_f))
        self.assertEqual([name for name in old_f if old_f[name] != new_f[name]], ['v08_role_views'])
        # Ordinary/V07/apply functions and r1 prepare/main are unchanged in r2.
        self.assertEqual(old_f['apply'], new_f['apply'])
        self.assertEqual(old_f['prepare'], new_f['prepare'])
        self.assertEqual(old_f['main'], new_f['main'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
