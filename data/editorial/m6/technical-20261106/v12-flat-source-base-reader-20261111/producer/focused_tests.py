"""Focused synthetic V12 flat-anchor tests; no formal files or Git writes.

python -B focused_tests.py --repository CHECKOUT --candidate CANDIDATE.py
The candidate is imported only into this process before existing test fixtures.
"""
import argparse
import copy
import importlib.util
import pathlib
import sys
import unittest

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate', required=True)
args, remaining = parser.parse_known_args()
repository = pathlib.Path(args.repository).resolve()
sys.path.insert(0, str(repository / 'scripts/optimized_translation'))
spec = importlib.util.spec_from_file_location('combined_adjudication', pathlib.Path(args.candidate).resolve())
c = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = c
spec.loader.exec_module(c)
import mainline_bridge as b
from test_combined_adjudication import Fixture, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH
sys.argv = [sys.argv[0], *remaining]

FLAT_FIELDS = ('source_paragraph_ids', 'source_critical_sha256', 'source_line', 'patch_ids',
               'target_segment_id', 'base_git_revision', 'base_git_blob',
               'base_file_bytes', 'base_file_sha256')


def edit(fixture, callback, ordinal=0, change_index=0):
    path = fixture.components[ordinal]['change_file']['path']
    delta = fixture.doc(path)
    callback(delta['changes'][change_index])
    fixture.put(path, delta)
    fixture.seal_component(ordinal)
    return fixture


def flat_fixture():
    fixture = Fixture().make_V04()
    for ordinal in range(2):
        def flatten(change):
            anchor = change.pop('source_anchors')[0]
            change['source_paragraph_ids'] = change.pop('sourceIDs')
            change['target_segment_id'] = change.pop('target')
            change.update(source_critical_sha256=anchor['critical_sha256'],
                          source_line=anchor['source_line'], patch_ids=anchor['patch_ids'],
                          base_git_blob=fixture.ref(TARGET))
            for field in ('before', 'after'):
                change[field + '_utf8_sha256'] = b.sha(change[field].encode())
        edit(fixture, flatten, ordinal)
    return fixture


def add_note(fixture, hashes=('before_utf8_sha256',)):
    path = fixture.components[0]['change_file']['path']
    delta = fixture.doc(path)
    note = copy.deepcopy(delta['changes'][0])
    note.update(pointer='/segments/0/notes', field='notes', op='add',
                before_present=False, before=None, after_present=True,
                after='Complete invented uncertainty note.')
    note.pop('before_utf8_sha256', None)
    for field in hashes:
        note[field] = None
    note['after_utf8_sha256'] = b.sha(note['after'].encode())
    delta['changes'].append(note)
    delta['change_count'] = len(delta['changes'])
    fixture.components[0]['accepted_change_pointers'] = ['/changes/0', '/changes/1']
    fixture.put(path, delta)
    fixture.seal_component(0)
    return fixture


class V12FlatReaderTests(unittest.TestCase):
    def reject(self, fixture, message='.'):
        with self.assertRaisesRegex(b.Rejected, message):
            fixture.prepare()

    def test_full_flat_en_and_missing_note_add_read_only_exact_outputs(self):
        fixture = add_note(flat_fixture())
        originals = copy.deepcopy(fixture.data)
        before = fixture.doc(TARGET)
        plan, patches = fixture.prepare()
        expected = copy.deepcopy(before)
        expected['segments'][0].update(en='First accepted.', notes='Complete invented uncertainty note.')
        expected['segments'][1]['en'] = 'Second accepted.'
        self.assertEqual(expected, b.strict_json(patches[TARGET]))
        self.assertEqual(originals, fixture.data)
        self.assertEqual(len(plan['changes']), 3)
        self.assertEqual([row['base_git_revision_provenance'] for row in plan['changes']],
                         ['e' * 40, 'e' * 40, fixture.commit])
        self.assertEqual({row['source_critical_sha256'] for row in plan['changes']}, {PARAGRAPH_HASH})
        self.assertTrue(all(row['historical_base_object_read'] is False for row in plan['changes']))
        self.assertFalse(plan['changes'][1]['native_mutation_supported'])
        self.assertEqual(fixture.git_calls, [])
        for flag in ('new_approval', 'formal_installation', 'native_pending_resolution',
                     'recursive_history_revalidation'):
            self.assertIs(plan[flag], False)

    def test_every_flat_field_is_required_as_a_complete_group(self):
        for field in FLAT_FIELDS:
            with self.subTest(field=field):
                fixture = flat_fixture()
                edit(fixture, lambda change: change.pop(field))
                self.reject(fixture, 'complete observed V04 source/base identity')

    def test_flat_source_line_exact_integer_only(self):
        for value in (101, True, 100.0, None, '100'):
            with self.subTest(value=value):
                fixture = flat_fixture()
                fixture.change(0, source_line=value)
                self.reject(fixture, 'explicit source line mismatch')

    def test_flat_patch_ids_exact_list_only(self):
        for value in (['fake'], None, {}, '', True):
            with self.subTest(value=value):
                fixture = flat_fixture()
                fixture.change(0, patch_ids=value)
                self.reject(fixture, 'explicit source patch identity mismatch')

    def test_flat_hash_is_paragraph_not_unit_and_is_not_inferred_from_name(self):
        for value in (UNIT_HASH, 'F' * 64, '', None, True, 1):
            with self.subTest(value=value):
                fixture = flat_fixture()
                fixture.change(0, source_critical_sha256=value)
                self.reject(fixture, 'source paragraph anchor mismatch')

    def test_flat_hash_matching_is_case_insensitive(self):
        fixture = flat_fixture()
        fixture.change(0, source_critical_sha256=PARAGRAPH_HASH.lower())
        fixture.prepare()

    def test_target_and_source_ids_remain_exact(self):
        for updates in ({'source_paragraph_ids': [UNIT + '-P0002']},
                        {'source_paragraph_ids': []},
                        {'source_paragraph_ids': [UNIT + '-P0001', UNIT + '-P0001']},
                        {'target_segment_id': UNIT + '-T9999'}):
            with self.subTest(updates=updates):
                fixture = flat_fixture()
                fixture.change(0, **updates)
                self.reject(fixture, 'exact target and source binding')

    def test_every_explicit_source_or_target_alias_must_agree(self):
        for updates in ({'sourceIDs': [UNIT + '-P0002']},
                        {'source_ids': [UNIT + '-P0002']},
                        {'paragraph_id': UNIT + '-P0002'},
                        {'target': UNIT + '-T0002'},
                        {'target_segment_ids': [UNIT + '-T0002']},
                        {'source_unit_id': 'SU-000002'},
                        {'source_patch_ids': ['fake']}):
            with self.subTest(updates=updates):
                fixture = flat_fixture()
                fixture.change(0, **updates)
                self.reject(fixture, 'binding|target segment IDs mismatch|unit identity|source patch identity')

    def test_base_byte_and_sha_identities_still_exact(self):
        for updates in ({'base_file_bytes': 1}, {'base_file_bytes': True},
                        {'base_file_sha256': 'F' * 64}, {'base_file_sha256': None}):
            with self.subTest(updates=updates):
                fixture = flat_fixture()
                fixture.change(0, **updates)
                self.reject(fixture, 'current target base identity mismatch')

    def test_current_git_blob_identity_cannot_be_historical_or_malformed(self):
        for value in ('f' * 40, 'not-an-oid', None, True):
            with self.subTest(value=value):
                fixture = flat_fixture()
                fixture.change(0, base_git_blob=value)
                self.reject(fixture, 'explicit target base Git identity mismatch')

    def test_per_change_revision_and_every_revision_alias_must_match_delta(self):
        for updates in ({'base_git_revision': 'd' * 40}, {'base_git_revision': 'bad'},
                        {'base_git_revision': None}, {'base_commit': 'd' * 40},
                        {'base_commit': None}):
            with self.subTest(updates=updates):
                fixture = flat_fixture()
                fixture.change(0, **updates)
                self.reject(fixture, 'revision provenance conflict')

    def test_flat_shape_does_not_substitute_base_commit_for_observed_revision(self):
        fixture = flat_fixture()
        edit(fixture, lambda change: change.update(base_commit=change.pop('base_git_revision')))
        self.reject(fixture, 'complete observed V04 source/base identity')

    def test_unknown_explicit_base_file_identity_remains_rejected(self):
        fixture = flat_fixture()
        fixture.change(0, base_file_unknown='unverified')
        self.reject(fixture, 'unsupported explicit base file identity')

    def test_coexisting_nested_and_flat_anchors_accept_only_agreeing_values(self):
        for field, value in ((None, None), ('source_line', 999),
                             ('patch_ids', ['fake']), ('critical_sha256', 'F' * 64),
                             ('source_paragraph_id', UNIT + '-P0002')):
            with self.subTest(field=field):
                fixture = flat_fixture()
                anchor = {'source_paragraph_id': UNIT + '-P0001', 'source_line': 100,
                          'critical_sha256': PARAGRAPH_HASH, 'patch_ids': []}
                if field:
                    anchor[field] = value
                fixture.change(0, source_anchors=[anchor])
                if field:
                    self.reject(fixture, 'V04 source anchor')
                else:
                    fixture.prepare()

    def test_flat_explicit_line_and_patches_cannot_hide_behind_valid_nested_anchor(self):
        for updates in ({'source_line': 999}, {'patch_ids': ['fake']},
                        {'source_critical_sha256': 'F' * 64}):
            with self.subTest(updates=updates):
                fixture = flat_fixture()
                fixture.change(0, source_anchors=[{'source_paragraph_id': UNIT + '-P0001',
                    'source_line': 100, 'critical_sha256': PARAGRAPH_HASH, 'patch_ids': []}], **updates)
                self.reject(fixture, 'explicit source line|explicit source patch|source paragraph anchor')

    def test_both_before_hash_spellings_may_be_null_only_on_missing_note_add(self):
        for hashes in (('before_utf8_sha256',), ('before_sha256',),
                       ('before_utf8_sha256', 'before_sha256')):
            with self.subTest(hashes=hashes):
                add_note(flat_fixture(), hashes).prepare()

    def test_null_before_hash_on_en_still_rejected(self):
        for field in ('before_utf8_sha256', 'before_sha256'):
            with self.subTest(field=field):
                fixture = flat_fixture()
                fixture.change(0, **{field: None})
                self.reject(fixture, 'explicit ' + field + ' mismatch')

    def test_nonnull_hash_does_not_authenticate_missing_note_absence(self):
        for field in ('before_utf8_sha256', 'before_sha256'):
            with self.subTest(field=field):
                fixture = add_note(flat_fixture(), (field,))
                edit(fixture, lambda change: change.update({field: b.sha(b'')}), change_index=1)
                self.reject(fixture, 'explicit ' + field + ' mismatch')

    def test_after_hash_never_null_even_for_missing_note_add(self):
        for field in ('after_utf8_sha256', 'after_sha256'):
            with self.subTest(field=field):
                fixture = add_note(flat_fixture())
                edit(fixture, lambda change: change.update({field: None}), change_index=1)
                self.reject(fixture, 'explicit ' + field + ' mismatch')

    def test_null_hash_on_note_replace_or_remove_still_rejected(self):
        for op in ('replace', 'remove'):
            for hash_field in ('before_utf8_sha256', 'before_sha256'):
                with self.subTest(op=op, hash_field=hash_field):
                    fixture = flat_fixture()
                    def update(change):
                        change.update(pointer='/segments/1/notes', field='notes', op=op,
                            before_present=True, before='retained-segment-note',
                            after_present=op == 'replace',
                            after='Replacement note.' if op == 'replace' else None)
                        change.pop('after_utf8_sha256', None)
                        change.pop('before_utf8_sha256', None)
                        change[hash_field] = None
                    edit(fixture, update, ordinal=1)
                    self.reject(fixture, 'explicit ' + hash_field + ' mismatch')

    def test_note_add_cannot_lie_about_existing_null_empty_or_string_key(self):
        for before in (None, '', 'existing'):
            with self.subTest(before=before):
                fixture = flat_fixture()
                # Segment 1 already has a real note key. Its exact old state is
                # irrelevant to a forged claim that the key was absent.
                edit(fixture, lambda change: change.update(pointer='/segments/1/notes',
                    field='notes', op='add', before_present=False, before=None,
                    after_present=True, after='Added note.', before_utf8_sha256=None), ordinal=1)
                # For null/empty variants, use typed application directly. The
                # actual reader's string-key case runs its complete P/C/A path.
                if before == 'existing':
                    self.reject(fixture, 'content presence changed')
                else:
                    doc = {'segments': [{'notes': before}]}
                    operation = {'op': 'add', 'pointer': '/segments/0/notes',
                                 'before_present': False, 'before': None,
                                 'after_present': True, 'after': 'Added note.'}
                    with self.assertRaises(b.Rejected):
                        b.apply_content_changes(doc, [operation])

    def test_all_before_and_after_hash_aliases_still_checked(self):
        for field in ('before_utf8_sha256', 'before_sha256', 'after_utf8_sha256', 'after_sha256'):
            with self.subTest(field=field):
                fixture = flat_fixture()
                fixture.change(0, **{field: 'F' * 64})
                self.reject(fixture, 'explicit ' + field + ' mismatch')

    def test_binding_mutation_is_rejected_independent_of_obsolete_message_regex(self):
        fixture = flat_fixture()
        fixture.change(0, pointer='/segments/0/source_paragraph_ids')
        self.reject(fixture, 'scoped segment content or exact unit-note replacement only')


if __name__ == '__main__':
    unittest.main(verbosity=2)
