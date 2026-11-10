"""Narrow regression tests for observed V07 source/base field spellings.

Synthetic in-memory P/C/A fixtures only. No real originals or formal targets are
written. Run beside the existing optimized_translation test modules.
"""
import copy
import unittest

import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH


class V07AnchorFormatTests(unittest.TestCase):
    def fixture(self):
        fixture = Fixture().make_V04()
        for ordinal, component in enumerate(fixture.components):
            path = component['change_file']['path']
            delta = fixture.doc(path)
            change = delta['changes'][0]
            change['base_commit'] = change.pop('base_git_revision')
            change['source_critical_sha256'] = UNIT_HASH
            change['target_segment_ids'] = [change['target']]
            change['base_git_blob'] = fixture.ref(TARGET)
            change['zh_critical'] = '源文'
            for field in ('before', 'after'):
                change[field + '_sha256'] = b.sha(change[field].encode())
            fixture.put(path, delta)
            fixture.seal_component(ordinal)
        return fixture

    def edit(self, fixture, edit, ordinal=0):
        path = fixture.components[ordinal]['change_file']['path']
        delta = fixture.doc(path)
        edit(delta['changes'][0])
        fixture.put(path, delta)
        fixture.seal_component(ordinal)
        return fixture

    def reject(self, fixture, message):
        with self.assertRaisesRegex(b.Rejected, message):
            fixture.prepare()

    def test_unit_hash_old_spelling_with_validated_full_anchor_is_read_only(self):
        fixture = self.fixture()
        before = copy.deepcopy(fixture.data)
        plan, patches = fixture.prepare()
        self.assertEqual(fixture.data, before)
        self.assertEqual(len(plan['changes']), 2)
        self.assertEqual({row['source_critical_sha256'] for row in plan['changes']}, {PARAGRAPH_HASH})
        self.assertEqual([row['base_git_revision_provenance'] for row in plan['changes']], ['e' * 40, fixture.commit])
        self.assertTrue(all(row['historical_base_object_read'] is False for row in plan['changes']))
        self.assertEqual(len(patches), 1)
        self.assertEqual(fixture.git_calls, [])
        for field in ('new_approval', 'formal_installation', 'native_pending_resolution', 'recursive_history_revalidation'):
            self.assertFalse(plan[field])

    def test_standard_paragraph_hash_and_missing_optional_hash_remain_supported(self):
        for use_anchors in (False, True):
            with self.subTest(use_anchors=use_anchors):
                fixture = Fixture()
                if use_anchors:
                    fixture.make_V04()
                plan, _ = fixture.prepare()
                self.assertEqual({row['source_critical_sha256'] for row in plan['changes']}, {PARAGRAPH_HASH})

    def test_canonical_revision_and_all_matching_aliases_remain_supported(self):
        fixture = self.fixture()
        for ordinal in range(2):
            def edit(change):
                change['base_git_revision'] = change['base_commit']
                change['source_unit_critical_sha256'] = UNIT_HASH.lower()
                change['source_critical_sha256'] = UNIT_HASH.lower()
                for field in ('before', 'after'):
                    change[field + '_utf8_sha256'] = change[field + '_sha256'].upper()
            self.edit(fixture, edit, ordinal)
        fixture.prepare()

    def test_canonical_only_revision_with_legacy_unit_field_supported(self):
        fixture = self.fixture()
        self.edit(fixture, lambda change: change.update(base_git_revision=change.pop('base_commit')))
        fixture.prepare()

    def test_unit_hash_without_complete_paragraph_anchor_never_accepted(self):
        fixture = Fixture()
        fixture.change(1, source_critical_sha256=UNIT_HASH)
        self.reject(fixture, 'source paragraph anchor mismatch')

    def test_explicit_unit_field_alone_cannot_rescue_bad_paragraph_field(self):
        fixture = Fixture()
        fixture.change(1, source_critical_sha256='F' * 64, source_unit_critical_sha256=UNIT_HASH)
        self.reject(fixture, 'source paragraph anchor mismatch')

    def test_legacy_unit_field_rejects_random_or_nonstring_values(self):
        for value in ('F' * 64, '', None, True, 1, UNIT_HASH + '0'):
            with self.subTest(value=value):
                fixture = self.fixture()
                fixture.change(0, source_critical_sha256=value)
                self.reject(fixture, 'source paragraph anchor mismatch')

    def test_explicit_unit_field_must_match_for_both_hash_semantics(self):
        for source_hash in (UNIT_HASH, PARAGRAPH_HASH):
            for value in ('F' * 64, PARAGRAPH_HASH, None, True, ''):
                with self.subTest(source_hash=source_hash, value=value):
                    fixture = self.fixture()
                    fixture.change(0, source_critical_sha256=source_hash, source_unit_critical_sha256=value)
                    self.reject(fixture, 'explicit source unit anchor mismatch')

    def test_missing_anchor_or_base_group_fields_rejects_legacy_unit_spelling(self):
        for field in ('source_anchors', 'base_commit', 'base_file_bytes', 'base_file_sha256'):
            with self.subTest(field=field):
                fixture = self.fixture()
                self.edit(fixture, lambda change: change.pop(field))
                self.reject(fixture, 'complete observed V04 source/base identity')

    def test_base_commit_alone_does_not_enable_unrelated_unit_hash_shape(self):
        fixture = Fixture()
        fixture.change(1, base_commit='e' * 40, source_critical_sha256=UNIT_HASH)
        self.reject(fixture, 'source paragraph anchor mismatch')

    def test_anchor_exact_shape_required_before_unit_hash_compatibility(self):
        for anchors in (None, [], [{}], [{}, {}], [{'source_paragraph_id': UNIT + '-P0001', 'source_line': 100, 'critical_sha256': PARAGRAPH_HASH, 'patch_ids': [], 'extra': 'unsafe'}]):
            with self.subTest(anchors=anchors):
                fixture = self.fixture()
                fixture.change(0, source_anchors=anchors)
                self.reject(fixture, 'one exact V04 source anchor')

    def test_each_anchor_identity_must_match_before_unit_hash_compatibility(self):
        for field, value in (('source_paragraph_id', UNIT + '-P0002'), ('source_line', 999), ('source_line', True), ('critical_sha256', UNIT_HASH), ('critical_sha256', 'F' * 64), ('critical_sha256', None), ('patch_ids', ['fake']), ('patch_ids', None)):
            with self.subTest(field=field, value=value):
                fixture = self.fixture()
                self.edit(fixture, lambda change: change['source_anchors'][0].update({field: value}))
                self.reject(fixture, 'V04 source anchor')

    def test_target_source_unit_binding_cannot_be_weakened(self):
        for updates in ({'sourceIDs': [UNIT + '-P0002']}, {'target': UNIT + '-T9999'}, {'source_unit_id': 'SU-000002'}):
            with self.subTest(updates=updates):
                fixture = self.fixture()
                fixture.change(0, **updates)
                self.reject(fixture, 'binding|unit identity')

    def test_target_segment_ids_explicit_alias_must_match_exactly(self):
        for value in ([], [UNIT + '-T0002'], [UNIT + '-T0001', UNIT + '-T0001'], UNIT + '-T0001', None):
            with self.subTest(value=value):
                fixture = self.fixture()
                fixture.change(0, target_segment_ids=value)
                self.reject(fixture, 'explicit target segment IDs mismatch')

    def test_current_base_identities_remain_exact(self):
        for field, value in (('base_file_bytes', 1), ('base_file_bytes', True), ('base_file_sha256', 'F' * 64), ('base_file_sha256', None), ('base_git_blob', 'f' * 40), ('base_git_blob', 'not-oid'), ('base_git_blob', None)):
            with self.subTest(field=field, value=value):
                fixture = self.fixture()
                fixture.change(0, **{field: value})
                self.reject(fixture, 'current target base identity|explicit target base Git identity')

    def test_unsupported_extra_base_file_identity_still_rejected(self):
        fixture = self.fixture()
        fixture.change(0, base_file_other='ignored-identity-not-allowed')
        self.reject(fixture, 'unsupported explicit base file identity')

    def test_base_commit_revision_syntax_and_correspondence_required(self):
        for value in ('d' * 40, 'not-oid', '', None, True):
            with self.subTest(value=value):
                fixture = self.fixture()
                fixture.change(0, base_commit=value)
                self.reject(fixture, 'revision provenance conflict')

    def test_base_commit_cannot_contradict_canonical_revision(self):
        fixture = self.fixture()
        fixture.change(0, base_git_revision='d' * 40)
        self.reject(fixture, 'revision provenance conflict')

    def test_canonical_base_revision_cannot_hide_bad_legacy_alias(self):
        fixture = Fixture().make_V04()
        fixture.change(0, base_commit='d' * 40)
        self.reject(fixture, 'revision provenance conflict')

    def test_each_old_and_new_before_after_hash_checked(self):
        for field in ('before_sha256', 'after_sha256', 'before_utf8_sha256', 'after_utf8_sha256'):
            for value in ('F' * 64, None, True, ''):
                with self.subTest(field=field, value=value):
                    fixture = self.fixture()
                    fixture.change(0, **{field: value})
                    self.reject(fixture, 'explicit ' + field + ' mismatch')

    def test_hash_aliases_cannot_hide_changed_before_string(self):
        fixture = self.fixture()
        text = 'Different old prose.'
        fixture.change(0, before=text, before_sha256=b.sha(text.encode()), before_utf8_sha256=b.sha(text.encode()))
        self.reject(fixture, 'exact typed before content')

    def test_explicit_source_text_and_nested_source_conflicts_still_rejected(self):
        fixture = self.fixture()
        fixture.change(0, zh_critical='different source')
        self.reject(fixture, 'explicit critical source text mismatch')
        fixture = self.fixture()
        fixture.change(0, source={'path': fixture.index['files']['paragraphs']['path'], 'selector': {'paragraph_id': UNIT + '-P0001'}, 'critical_sha256': UNIT_HASH, 'zh_critical': '源文', 'patch_ids': []})
        self.reject(fixture, 'explicit source content mismatch')

    def test_target_unit_hash_itself_must_match_authenticated_source(self):
        fixture = self.fixture()
        doc = fixture.doc(TARGET)
        doc['source_critical_sha256'] = 'F' * 64
        fixture.put(TARGET, doc)
        fixture.ai['target_bases'] = [fixture.evidence(TARGET)]
        for ordinal, component in enumerate(fixture.components):
            prefix = 'fixture/' + component['component_id']
            inputs = fixture.doc(prefix + '/P/input-locks.json')
            inputs['current'] = [fixture.evidence(TARGET)]
            fixture.put(prefix + '/P/input-locks.json', inputs)
            fixture.selected_edges[ordinal]['producer_inputs'] = [fixture.evidence(TARGET)]
            fixture.seal_component(ordinal)
        self.reject(fixture, 'target source unit basis mismatch')


if __name__ == '__main__':
    unittest.main(verbosity=2)
