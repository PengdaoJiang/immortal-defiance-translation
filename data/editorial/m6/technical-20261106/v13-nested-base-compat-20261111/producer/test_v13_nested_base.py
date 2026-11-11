"""Complete observed V13 identity group, using tiny synthetic P/C/A only."""
import copy
import unittest
from unittest import mock

import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH


class V13NestedBaseTests(unittest.TestCase):
    def fixture(self):
        fixture = Fixture()
        for ordinal, component in enumerate(fixture.components):
            path = component['change_file']['path']
            delta = fixture.doc(path)
            revision = 'e' * 40 if ordinal == 0 else fixture.commit
            delta['base_git_revision'] = revision
            delta['changes'][0].update(
                source_line=100 + ordinal, source_critical_sha256=PARAGRAPH_HASH,
                source_patch_ids=[], base_git_revision=revision,
                base_target={**fixture.evidence(TARGET), 'commit': revision},
                source_critical_zh='Documentation only, not a source reader.')
            fixture.put(path, delta)
            fixture.seal_component(ordinal)
        return fixture

    def edit(self, fixture, edit):
        path = fixture.components[0]['change_file']['path']
        delta = fixture.doc(path)
        edit(delta)
        fixture.put(path, delta)
        fixture.seal_component(0)
        return fixture

    def reject(self, fixture, text='.'):
        with self.assertRaisesRegex(b.Rejected, text):
            fixture.prepare()

    def test_nested_complete_identity_preserves_bytes_roles_delta_and_result(self):
        fixture = self.fixture()
        before = copy.deepcopy(fixture.data)
        fixture.read_paths.clear()
        with mock.patch.object(fixture, 'git', side_effect=AssertionError('no old Git reads')):
            plan, patches = fixture.prepare()
        self.assertEqual(fixture.data, before)
        expected = b.strict_json(before[TARGET])
        expected['segments'][0]['en'] = 'First accepted.'
        expected['segments'][1]['en'] = 'Second accepted.'
        self.assertEqual(b.strict_json(patches[TARGET]), expected)
        self.assertEqual([row['delta_path'] for row in plan['changes']],
                         ['fixture/old/P/changes.json', 'fixture/local/P/changes.json'])
        self.assertEqual([row['delta_pointer'] for row in plan['changes']], ['/changes/0'] * 2)
        self.assertEqual([row['producer_task_id'] for row in plan['changes']],
                         ['/root/old_p', '/root/local_p'])
        self.assertEqual([row['base_git_revision_provenance'] for row in plan['changes']],
                         ['e' * 40, fixture.commit])
        self.assertTrue(all(row['historical_base_object_read'] is False for row in plan['changes']))
        for flag in ('new_approval', 'formal_installation', 'native_pending_resolution',
                     'recursive_history_revalidation'):
            self.assertFalse(plan[flag])
        self.assertTrue(set(fixture.admitted).isdisjoint(fixture.read_paths))

    def test_missing_required_group_fields_rejected(self):
        for field in ('path', 'source_paragraph_ids', 'source_line', 'source_critical_sha256',
                      'source_patch_ids', 'target_segment_id', 'base_git_revision', 'base_target'):
            with self.subTest(field=field):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0].pop(field))
                self.reject(fixture, 'complete.*source/base')

    def test_missing_or_extra_nested_fields_rejected(self):
        for field in ('commit', 'path', 'git_blob', 'bytes', 'sha256', 'extra'):
            with self.subTest(field=field):
                fixture = self.fixture()
                def edit(delta):
                    descriptor = delta['changes'][0]['base_target']
                    if field == 'extra':
                        descriptor[field] = 'not recognized'
                    else:
                        del descriptor[field]
                self.edit(fixture, edit)
                self.reject(fixture, 'exact V13 nested base_target')

    def test_nested_descriptor_wrong_container_rejected(self):
        for value in (None, [], True, 'descriptor'):
            with self.subTest(value=value):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0].update(base_target=value))
                self.reject(fixture, 'exact V13 nested base_target')

    def test_commit_missing_malformed_wrong_or_boolean_rejected(self):
        for location in ('delta', 'change', 'nested'):
            for value in (None, True, 'not-oid', 'd' * 40):
                with self.subTest(location=location, value=value):
                    fixture = self.fixture()
                    def edit(delta):
                        if location == 'delta':
                            if value is None:
                                del delta['base_git_revision']
                            else:
                                delta['base_git_revision'] = value
                        elif location == 'change':
                            delta['changes'][0]['base_git_revision'] = value
                        else:
                            delta['changes'][0]['base_target']['commit'] = value
                    self.edit(fixture, edit)
                    self.reject(fixture, 'revision provenance')

    def test_historical_commit_provenance_does_not_claim_current_commit(self):
        fixture = self.fixture()
        plan, _ = fixture.prepare()
        self.assertNotEqual(plan['changes'][0]['base_git_revision_provenance'], fixture.commit)
        self.assertEqual(fixture.git_calls, [])

    def test_nested_path_type_and_exact_path_mismatch_rejected(self):
        for value in (None, True, 1, '../outside.json', 'translation/en/units/SU-000002.json'):
            with self.subTest(value=value):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0]['base_target'].update(path=value))
                self.reject(fixture, 'exact change path')

    def test_nested_content_identity_type_and_value_rejected(self):
        variants = {'git_blob': (None, True, 'not-oid', 'f' * 40),
                    'bytes': (None, True, '123', -1, 0, 1),
                    'sha256': (None, True, 'not-sha', 'f' * 64)}
        for field, values in variants.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    fixture = self.fixture()
                    self.edit(fixture, lambda d: d['changes'][0]['base_target'].update({field: value}))
                    self.reject(fixture, 'identity types|base identity|base Git identity')

    def test_source_identity_wrong_types_rejected(self):
        variants = {'source_paragraph_ids': (None, True, 'paragraph', [], [True], ['a', 'b']),
                    'target_segment_id': (None, True, 1, ''),
                    'source_line': (None, True, '100', -1, 0),
                    'source_critical_sha256': (None, True, 'not-sha'),
                    'source_patch_ids': (None, True, 'patch', [True], [1], [''], ['a', 'a'])}
        for field, values in variants.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    fixture = self.fixture()
                    self.edit(fixture, lambda d: d['changes'][0].update({field: value}))
                    self.reject(fixture, 'nested source.*identity types')

    def test_selected_source_line_hash_paragraph_TID_and_patch_conflicts_rejected(self):
        for field, value, message in (
                ('source_line', 999, 'explicit source line'),
                ('source_critical_sha256', 'f' * 64, 'source paragraph anchor'),
                ('source_critical_sha256', UNIT_HASH, 'source paragraph anchor'),
                ('source_paragraph_ids', [UNIT + '-P0002'], 'exact target and source'),
                ('target_segment_id', UNIT + '-T0002', 'exact target and source'),
                ('source_patch_ids', ['not-selected'], 'source patch identity')):
            with self.subTest(field=field, value=value):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0].update({field: value}))
                self.reject(fixture, message)

    def test_mixed_flat_aliases_rejected_even_when_matching(self):
        fixture = self.fixture()
        change = fixture.doc(fixture.components[0]['change_file']['path'])['changes'][0]
        aliases = {'base_git_blob': change['base_target']['git_blob'],
                   'base_file_bytes': change['base_target']['bytes'],
                   'base_file_sha256': change['base_target']['sha256'],
                   'base_commit': change['base_git_revision'], 'patch_ids': []}
        for field, matching in aliases.items():
            for value in (matching, 'conflict'):
                with self.subTest(field=field, value=value):
                    fixture = self.fixture()
                    self.edit(fixture, lambda d: d['changes'][0].update({field: value}))
                    self.reject(fixture, 'complete unmixed')

    def test_other_mixed_or_unknown_identity_shapes_rejected(self):
        for field, value in (('source_anchors', []), ('sourceIDs', [UNIT + '-P0001']),
                             ('source_ids', [UNIT + '-P0001']), ('paragraph_id', UNIT + '-P0001'),
                             ('source', {}), ('target', {}), ('target_baseline', {}),
                             ('target_segment_ids', [UNIT + '-T0001']),
                             ('base_file_unknown', 'unknown'), ('base_other', {})):
            with self.subTest(field=field):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0].update({field: value}))
                self.reject(fixture, 'complete unmixed')

    def test_current_A_base_and_current_git_blob_remain_authority(self):
        fixture = self.fixture()
        document = fixture.doc(TARGET)
        document['notes'] = 'different bytes, selected as current by A and P'
        fixture.put(TARGET, document)
        fixture.ai['target_bases'] = [fixture.evidence(TARGET)]
        for ordinal, component in enumerate(fixture.components):
            path = 'fixture/' + component['component_id'] + '/P/input-locks.json'
            inputs = fixture.doc(path)
            inputs['current'] = [fixture.evidence(TARGET)]
            fixture.put(path, inputs)
            fixture.selected_edges[ordinal]['producer_inputs'] = [fixture.evidence(TARGET)]
            fixture.seal_component(ordinal)
        self.reject(fixture, 'current target base identity')

    def test_before_after_presence_operation_checks_not_bypassed(self):
        for updates, message in (({'before': 'wrong'}, 'before'),
                                 ({'op': 'remove'}, 'replace only'),
                                 ({'before_present': False}, 'presence semantics'),
                                 ({'after_present': False}, 'presence semantics')):
            with self.subTest(updates=updates):
                fixture = self.fixture()
                self.edit(fixture, lambda d: d['changes'][0].update(updates))
                self.reject(fixture, message)

    def test_missing_note_add_semantics_preserved(self):
        fixture = self.fixture()
        self.edit(fixture, lambda d: d['changes'][0].update(
            pointer='/segments/0/notes', field='notes', op='add',
            before_present=False, before=None, after_present=True, after='new note'))
        plan, patches = fixture.prepare()
        self.assertEqual(b.strict_json(patches[TARGET])['segments'][0]['notes'], 'new note')
        self.assertEqual(plan['changes'][0]['operation'], 'add')
        self.assertFalse(plan['changes'][0]['before_present'])
        self.assertFalse(plan['changes'][0]['native_mutation_supported'])

    def test_representative_complete_flat_source_base_unchanged(self):
        fixture = self.fixture()
        for ordinal, component in enumerate(fixture.components):
            path = component['change_file']['path']
            delta = fixture.doc(path)
            change = delta['changes'][0]
            descriptor = change.pop('base_target')
            change.update(base_git_blob=descriptor['git_blob'], base_file_bytes=descriptor['bytes'],
                          base_file_sha256=descriptor['sha256'], patch_ids=change['source_patch_ids'])
            fixture.put(path, delta)
            fixture.seal_component(ordinal)
        before = copy.deepcopy(fixture.data)
        plan, patches = fixture.prepare()
        self.assertEqual(fixture.data, before)
        self.assertEqual(len(plan['changes']), 2)
        self.assertEqual(len(patches), 1)
        for field in ('patch_ids', 'source_line', 'source_critical_sha256', 'base_git_blob'):
            with self.subTest(missing_flat=field):
                bad = self.fixture()
                path = bad.components[0]['change_file']['path']
                delta = bad.doc(path)
                delta['changes'][0] = copy.deepcopy(fixture.doc(path)['changes'][0])
                del delta['changes'][0][field]
                bad.put(path, delta)
                bad.seal_component(0)
                self.reject(bad, 'complete observed V04')

    def test_partial_revision_group_without_nested_still_rejected(self):
        fixture = Fixture()
        self.edit(fixture, lambda d: (d.update(base_git_revision='e' * 40),
                                     d['changes'][0].update(base_git_revision='e' * 40)))
        self.reject(fixture, 'complete observed V04')

    def test_documentary_text_cannot_override_wrong_authoritative_hash(self):
        fixture = self.fixture()
        self.edit(fixture, lambda d: d['changes'][0].update(
            source_critical_zh='源文', source_critical_sha256='f' * 64))
        self.reject(fixture, 'source paragraph anchor')

    def test_memory_view_does_not_mutate_original_or_hash_case(self):
        fixture = self.fixture()
        delta = fixture.doc(fixture.components[0]['change_file']['path'])
        change = delta['changes'][0]
        change['base_target']['sha256'] = change['base_target']['sha256'].upper()
        original = copy.deepcopy(change)
        view = c._nested_base_view(change, delta['base_git_revision'])
        self.assertEqual(change, original)
        self.assertNotIn('patch_ids', change)
        self.assertNotIn('base_file_bytes', change)
        self.assertEqual(view['base_file_sha256'], original['base_target']['sha256'])
        fixture = self.fixture()
        self.edit(fixture, lambda d: d['changes'][0]['base_target'].update(
            sha256=d['changes'][0]['base_target']['sha256'].upper()))
        fixture.prepare()


if __name__ == '__main__':
    unittest.main(verbosity=2)
