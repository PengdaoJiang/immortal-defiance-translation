"""Keep both observed pre-existing single-source candidate branches intact."""
import unittest
import mainline_bridge as b
from test_notes_adjudication import Fixture


class ExistingSingleProtocolTests(unittest.TestCase):
    def test_V08_style_exact_single_producer_delta(self):
        fixture = Fixture({'op': 'add', 'before_present': False, 'before': None, 'after_present': True, 'after': 'note'})
        target = 'translation/en/units/SU-000001.json'
        delta_path = 'fixture/changes.json'
        delta = fixture.doc(delta_path)
        delta['changes'][0].update(pointer='/segments/0/en', before='Synthetic old text.', after='Synthetic accepted text.')
        fixture.data[delta_path] = b.canonical(delta)
        inputs_path = 'fixture/final/input-locks.json'
        inputs = fixture.doc(inputs_path)
        inputs['candidate_base'] = inputs.pop('candidate_bases')
        fixture.data[inputs_path] = b.canonical(inputs)
        lock_path = 'fixture/final/output-locks.json'
        lock = fixture.doc(lock_path)
        lock['candidate'] = {'producer_delta_path': delta_path, 'producer_delta_sha256': b.sha(fixture.read(delta_path)), 'changed_en_count': 1}
        lock['disposition'] = {'extra_English_edits': 0, 'new_dependent_holds': 0}
        lock['outputs'] = [fixture.evidence(row['path']) for row in lock['outputs']]
        fixture.data[lock_path] = b.canonical(lock)
        plan, patches = b.prepare_existing_adjudication(fixture, lock_path)
        self.assertEqual(plan['format'], 'exact-existing-adjudication-plan/v1')
        self.assertEqual(b.strict_json(patches[target])['segments'][0]['en'], 'Synthetic accepted text.')
        self.assertFalse(plan['new_approval'])

    def test_V12_style_exact_single_change_file(self):
        fixture = Fixture({'op': 'add', 'before_present': False, 'before': None, 'after_present': True, 'after': 'note'})
        plan, patches = b.prepare_existing_adjudication(fixture, 'fixture/final/output-locks.json')
        self.assertEqual(plan['format'], 'exact-existing-adjudication-plan/v1')
        self.assertEqual(b.strict_json(next(iter(patches.values())))['segments'][0]['notes'], 'note')
        self.assertFalse(plan['new_approval'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
