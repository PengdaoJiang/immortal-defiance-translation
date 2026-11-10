"""New synthetic boundaries only; never reads actual literary P/C/A.

Load the repository's pinned Fixture class, not its old test suite. Fixture
source JSONL has two synthetic rows and all locked P/C/A are in memory. All
temporary fixture files go beneath this candidate directory's scratch/.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


PINS = {
    'mainline_bridge.py': 'b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf',
    'scoped_source.py': '73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3',
    'test_combined_adjudication.py': '36e179688c6d6d6b27cd9d36ca6763bf722ee8af770c71d08b0b651e69e14449',
}
BASE_SHA = 'aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7'
CANDIDATE_SHA = '0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073'
MISSING = object()
NOTE = 'A complete synthetic note.\n空串、缺失与 null remain distinct.'
CASES = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def note_fixture(actual_before=MISSING, **updates):
    f = fixture.Fixture()
    f.components.pop()
    f.selected_edges.pop()
    document = f.doc(fixture.TARGET)
    if actual_before is MISSING:
        document['segments'][0].pop('notes', None)
    else:
        document['segments'][0]['notes'] = actual_before
    f.put(fixture.TARGET, document)
    f.ai['target_bases'] = [f.evidence(fixture.TARGET)]
    path = 'fixture/old/P/input-locks.json'
    inputs = f.doc(path)
    inputs['current'] = [f.evidence(fixture.TARGET)]
    f.put(path, inputs)
    f.selected_edges[0]['producer_inputs'] = [f.evidence(fixture.TARGET)]
    values = dict(pointer='/segments/0/notes', field='notes', op='add',
                  before_present=False, before=None, after_present=True,
                  after=NOTE, before_sha256=None,
                  after_sha256=b.sha(NOTE.encode()))
    if actual_before is not MISSING:
        values.update(op='replace', before_present=True, before=actual_before,
                      before_sha256=b.sha(actual_before.encode())
                      if type(actual_before) is str else None)
    values.update(updates)
    f.change(0, **values)
    return f


def drop_fields(f, *fields):
    path = 'fixture/old/P/changes.json'
    delta = f.doc(path)
    for field in fields:
        delta['changes'][0].pop(field, None)
    f.put(path, delta)
    f.seal_component(0)
    return f


class MissingNoteHashTests(unittest.TestCase):
    def accept(self, f, label):
        inputs = copy.deepcopy(f.data)
        plan, patches = f.prepare()
        self.assertEqual(inputs, f.data, 'frozen synthetic inputs mutated')
        self.assertFalse(plan['formal_installation'])
        self.assertFalse(plan['new_approval'])
        self.assertFalse(plan['native_pending_resolution'])
        self.assertFalse(plan['recursive_history_revalidation'])
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))
        CASES.append({'case': label, 'result': 'accepted as expected'})
        return plan, b.strict_json(patches[fixture.TARGET])

    def reject(self, f, label, message='.'):
        inputs = copy.deepcopy(f.data)
        with self.assertRaisesRegex(b.Rejected, message):
            f.prepare()
        self.assertEqual(inputs, f.data, 'rejected synthetic input mutated')
        CASES.append({'case': label, 'result': 'rejected as expected'})

    def test_missing_note_add_explicit_null_before_hash(self):
        plan, doc = self.accept(note_fixture(), 'missing note add + before_sha256 null')
        self.assertEqual(doc['segments'][0]['notes'], NOTE)
        change = plan['changes'][0]
        self.assertEqual(change['operation'], 'add')
        self.assertIs(change['before_present'], False)
        self.assertIsNone(change['before_sha256'])
        self.assertEqual(change['after_sha256'], b.sha(NOTE.encode()))
        self.assertFalse(change['native_mutation_supported'])

    def test_empty_string_after_is_present(self):
        _, doc = self.accept(note_fixture(after='', after_sha256=b.sha(b'')), 'missing note add -> empty string')
        self.assertIn('notes', doc['segments'][0])
        self.assertEqual(doc['segments'][0]['notes'], '')

    def test_legacy_missing_before_hash_key(self):
        _, doc = self.accept(drop_fields(note_fixture(), 'before_sha256'), 'legacy missing before hash key')
        self.assertEqual(doc['segments'][0]['notes'], NOTE)

    def test_legacy_all_hash_keys_absent(self):
        self.accept(drop_fields(note_fixture(), 'before_sha256', 'after_sha256'), 'legacy no field hashes')

    def test_legacy_present_null_no_before_hash(self):
        self.accept(drop_fields(note_fixture(None), 'before_sha256'), 'legacy present null replace without before hash')

    def test_legacy_remove_no_after_hash(self):
        f = note_fixture('old note', op='remove', after_present=False, after=None)
        _, doc = self.accept(drop_fields(f, 'after_sha256'), 'legacy note remove without after hash')
        self.assertNotIn('notes', doc['segments'][0])

    def test_present_string_valid_hashes(self):
        for before in ('', 'old note'):
            with self.subTest(before=before):
                f = note_fixture(before, before_sha256=b.sha(before.encode()).upper(),
                                 before_utf8_sha256=b.sha(before.encode()),
                                 after_utf8_sha256=b.sha(NOTE.encode()).upper())
                self.accept(f, 'present string replace valid hashes: ' + repr(before))

    def test_en_replace_valid_string_hashes(self):
        f = fixture.Fixture()
        for index in range(2):
            delta = f.doc('fixture/' + f.components[index]['component_id'] + '/P/changes.json')['changes'][0]
            f.change(index, before_sha256=b.sha(delta['before'].encode()),
                     after_sha256=b.sha(delta['after'].encode()).upper(),
                     before_utf8_sha256=b.sha(delta['before'].encode()),
                     after_utf8_sha256=b.sha(delta['after'].encode()))
        plan, _ = self.accept(f, 'en replace valid all string hash aliases')
        self.assertEqual(len(plan['changes']), 2)

    def test_missing_note_wrong_before_presence(self):
        for value in (True, 0, None, 'false'):
            with self.subTest(value=value):
                self.reject(note_fixture(before_present=value), 'wrong before presence: ' + repr(value))

    def test_wrong_after_presence(self):
        for value in (False, 1, None, 'true'):
            with self.subTest(value=value):
                self.reject(note_fixture(after_present=value), 'wrong after presence: ' + repr(value))

    def test_missing_required_typed_fields(self):
        for field in ('op', 'before_present', 'before', 'after_present', 'after'):
            with self.subTest(field=field):
                self.reject(drop_fields(note_fixture(), field), 'missing typed field: ' + field)

    def test_missing_note_nonnull_before_value(self):
        for value in ('', 'pretend old', False, 0, {}, []):
            with self.subTest(value=value):
                self.reject(note_fixture(before=value), 'nonnull absent before: ' + repr(value))

    def test_present_note_cannot_claim_absent(self):
        for value in (None, '', 'stored note'):
            with self.subTest(value=value):
                self.reject(note_fixture(value, op='add', before_present=False, before=None,
                                         before_sha256=None), 'present note claims missing: ' + repr(value))

    def test_wrong_operation(self):
        for op in ('replace', 'remove', 'ADD', 'append', None):
            with self.subTest(op=op):
                self.reject(note_fixture(op=op), 'missing note wrong op: ' + repr(op))

    def test_present_replace_null_hash_is_not_waived(self):
        for value in (None, '', 'stored note'):
            with self.subTest(value=value):
                self.reject(note_fixture(value, before_sha256=None), 'present replace null before hash: ' + repr(value), 'explicit before_sha256 mismatch')

    def test_non_note_null_hash_not_waived(self):
        f = fixture.Fixture()
        f.change(0, before_sha256=None)
        self.reject(f, 'en replace null before hash', 'explicit before_sha256 mismatch')

    def test_selector_conflicts(self):
        for updates in (dict(field='en'), dict(field='/segments/1/notes'),
                        dict(pointer='/segments/0/en'), dict(pointer='/notes'),
                        dict(pointer='/chapter_title_en')):
            with self.subTest(updates=updates):
                self.reject(note_fixture(**updates), 'selector conflict: ' + repr(updates))

    def test_consistent_selector_pointer_alias(self):
        self.accept(note_fixture(field='/segments/0/notes'), 'consistent full pointer field alias')

    def test_absent_before_nonnull_hash_never_ignored(self):
        for value in ('F' * 64, b.sha(b''), b.sha(b'null'), '', False, 0, {}, []):
            with self.subTest(value=value):
                self.reject(note_fixture(before_sha256=value), 'nonnull missing-before hash: ' + repr(value), 'explicit before_sha256 mismatch')

    def test_after_hash_never_waived(self):
        for value in (None, 'F' * 64, '', False, 0, {}, []):
            with self.subTest(value=value):
                self.reject(note_fixture(after_sha256=value), 'bad after hash: ' + repr(value), 'explicit after_sha256 mismatch')

    def test_after_null_and_nonstrings_rejected(self):
        for value in (None, False, 0, {}, []):
            with self.subTest(value=value):
                self.reject(note_fixture(after=value, after_sha256=None), 'nonstr after: ' + repr(value), 'current target schema requires string content')

    def test_before_utf8_alias_is_not_extended(self):
        for value in (None, 'F' * 64, b.sha(b'')):
            with self.subTest(value=value):
                self.reject(note_fixture(before_utf8_sha256=value), 'before utf8 alias remains strict: ' + repr(value), 'explicit before_utf8_sha256 mismatch')

    def test_source_and_binding_still_guarded(self):
        for updates in (dict(source_critical_sha256='F' * 64),
                        dict(target_segment_id=fixture.UNIT + '-T0002'),
                        dict(source_paragraph_ids=[fixture.UNIT + '-P0002'])):
            with self.subTest(updates=updates):
                self.reject(note_fixture(**updates), 'source/binding conflict: ' + repr(updates))

    def test_final_a_and_frozen_root_still_guarded(self):
        f = note_fixture()
        f.a['status'] = 'unfinished'
        f.seal_a()
        self.reject(f, 'unfinished synthetic A', 'unfinished combined A disposition')
        f = note_fixture()
        f.data['fixture/old/P/changes.json'] += b' '
        self.reject(f, 'tampered synthetic P locked delta')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repository', type=pathlib.Path, required=True)
    parser.add_argument('--reader', type=pathlib.Path, required=True)
    parser.add_argument('--baseline-gap-only', action='store_true')
    args = parser.parse_args()
    scripts = args.repository.resolve() / 'scripts/optimized_translation'
    for name, expected in PINS.items():
        assert hashlib.sha256((scripts / name).read_bytes()).hexdigest() == expected, name + ' dependency pin changed'
    expected = BASE_SHA if args.baseline_gap_only else CANDIDATE_SHA
    assert hashlib.sha256(args.reader.read_bytes()).hexdigest() == expected, 'reader pin changed'
    scratch = pathlib.Path(__file__).resolve().parent / 'scratch'
    assert scratch.is_dir(), 'candidate-local scratch must already exist'
    tempfile.tempdir = str(scratch)
    sys.path.insert(0, str(scripts))
    global b, c, fixture
    import mainline_bridge as b
    c = load('combined_adjudication', args.reader)
    fixture = load('missing_hash_fixture_only', scripts / 'test_combined_adjudication.py')
    if args.baseline_gap_only:
        with unittest.TestCase().assertRaisesRegex(b.Rejected, 'explicit before_sha256 mismatch'):
            note_fixture().prepare()
        print(json.dumps({'baseline_gap_reproduced_on_synthetic_only': True, 'real_A_prepares': 0, 'real_QA_runs': 0}))
        return
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(MissingNoteHashTests))
    print(json.dumps({'tests_run': result.testsRun, 'synthetic_cases': len(CASES), 'passed': result.wasSuccessful(), 'cases': CASES, 'old_test_suite_runs': 0, 'real_A_prepares': 0, 'real_QA_runs': 0}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)


if __name__ == '__main__':
    main()
