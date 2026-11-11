"""Independent bounded V12 technical review. No installation, QA or Git writes.

Load only the independently replayed module, reuse synthetic fixture machinery,
and optionally consume the real frozen A with current Git authority and one
authenticated source-range read. Never create candidate trees or body files.
"""
import argparse
from collections import Counter
import copy
import importlib.util
import json
import pathlib
import sys
import unittest
from unittest import mock

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate', required=True)
parser.add_argument('--source-index')
parser.add_argument('--head')
parser.add_argument('--actual', action='store_true')
args = parser.parse_args()
repo = pathlib.Path(args.repository).resolve()
sys.path.insert(0, str(repo / 'scripts/optimized_translation'))
spec = importlib.util.spec_from_file_location('combined_adjudication', args.candidate)
c = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = c
spec.loader.exec_module(c)
import mainline_bridge as b
import scoped_source as source
from test_combined_adjudication import Fixture, ROOT, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH


def edit(f, callback, i=0):
    path = f.components[i]['change_file']['path']
    d = f.doc(path)
    callback(d['changes'][0])
    f.put(path, d)
    f.seal_component(i)
    return f


def flat():
    f = Fixture()
    for i in range(2):
        path = f.components[i]['change_file']['path']
        d = f.doc(path)
        d['base_git_revision'] = f.commit
        d['changes'][0].update(
            base_git_revision=f.commit,
            base_file_bytes=f.evidence(TARGET)['bytes'],
            base_file_sha256=f.evidence(TARGET)['sha256'],
            base_git_blob=f.ref(TARGET), source_line=100+i, patch_ids=[],
            source_critical_sha256=PARAGRAPH_HASH,
            before_utf8_sha256=b.sha(d['changes'][0]['before'].encode()),
            after_utf8_sha256=b.sha(d['changes'][0]['after'].encode()))
        f.put(path, d)
        f.seal_component(i)
    return f


def refresh_base(f):
    base = f.evidence(TARGET)
    f.ai['target_bases'] = [base]
    for i, comp in enumerate(f.components):
        p = 'fixture/' + comp['component_id'] + '/P/input-locks.json'
        d = f.doc(p)
        d['current'] = [base]
        f.put(p, d)
        f.selected_edges[i]['producer_inputs'] = [base]
        edit(f, lambda ch: ch.update(base_file_bytes=base['bytes'],
             base_file_sha256=base['sha256'], base_git_blob=f.ref(TARGET)), i)
    return f


def note(f, **updates):
    def convert(ch):
        ch.update(pointer='/segments/0/notes', field='notes', op='add',
                  before_present=False, before=None, after_present=True,
                  after='Independent complete note.', before_utf8_sha256=None,
                  before_sha256=None,
                  after_utf8_sha256=b.sha('Independent complete note.'.encode()))
        ch.update(updates)
    return edit(f, convert)


class IndependentBoundaryTests(unittest.TestCase):
    def rejected(self, f, pattern='.'):
        with self.assertRaisesRegex(b.Rejected, pattern):
            f.prepare()

    def test_flat_success_preserves_every_other_field_and_own_originals(self):
        f = flat()
        old = copy.deepcopy(f.data)
        expected = f.doc(TARGET)
        expected['segments'][0]['en'] = 'First accepted.'
        expected['segments'][1]['en'] = 'Second accepted.'
        plan, payload = f.prepare()
        self.assertEqual(old, f.data)
        self.assertEqual(expected, b.strict_json(payload[TARGET]))
        self.assertEqual(len(plan['changes']), 2)
        self.assertEqual(f.git_calls, [])
        self.assertTrue(all(x['historical_base_object_read'] is False for x in plan['changes']))

    def test_all_nine_flat_group_members_individually_required(self):
        for field in ('source_paragraph_ids', 'source_critical_sha256', 'source_line',
                      'patch_ids', 'target_segment_id', 'base_git_revision',
                      'base_git_blob', 'base_file_bytes', 'base_file_sha256'):
            with self.subTest(field=field):
                f = flat()
                edit(f, lambda ch: ch.pop(field))
                self.rejected(f, 'complete observed V04')

    def test_flat_cannot_hide_invalid_explicit_nested_anchor(self):
        for value in (None, [], [{}], [{}, {}]):
            with self.subTest(value=value):
                f = flat()
                f.change(0, source_anchors=value)
                self.rejected(f, 'one exact V04 source anchor')

    def test_nested_anchor_cannot_hide_invalid_flat_assertion(self):
        for updates in ({'source_line': True}, {'source_line': 101},
                        {'patch_ids': None}, {'patch_ids': ['wrong']},
                        {'source_critical_sha256': 'F'*64}):
            with self.subTest(updates=updates):
                f = Fixture().make_V04()
                f.change(0, **updates)
                self.rejected(f, 'source')

    def test_flat_unit_hash_does_not_gain_v07_anchor_privilege(self):
        f = flat()
        f.change(0, source_critical_sha256=UNIT_HASH,
                 source_unit_critical_sha256=UNIT_HASH)
        self.rejected(f, 'source paragraph anchor mismatch')

    def test_matching_legacy_aliases_work_but_one_conflict_rejects(self):
        aliases = dict(sourceIDs=[UNIT+'-P0001'], source_ids=[UNIT+'-P0001'],
                       paragraph_id=UNIT+'-P0001', target=UNIT+'-T0001',
                       target_segment_ids=[UNIT+'-T0001'], base_commit='1'*40)
        f = flat()
        f.change(0, **aliases)
        f.prepare()
        for key in aliases:
            with self.subTest(key=key):
                f = flat()
                bad = copy.deepcopy(aliases)
                bad[key] = ['wrong'] if type(bad[key]) is list else 'wrong'
                f.change(0, **bad)
                self.rejected(f)

    def test_current_base_values_and_git_are_not_provenance_only(self):
        for updates in ({'base_file_bytes': True}, {'base_file_bytes': 0},
                        {'base_file_sha256': '0'*64}, {'base_git_blob': '0'*40},
                        {'base_git_revision': '0'*40}, {'base_file_unchecked': 1}):
            with self.subTest(updates=updates):
                f = flat()
                f.change(0, **updates)
                self.rejected(f)

    def test_missing_note_null_before_aliases_accept_exactly(self):
        f = note(flat())
        before = copy.deepcopy(f.data)
        plan, payload = f.prepare()
        self.assertEqual(before, f.data)
        ch = plan['changes'][0]
        self.assertEqual(ch['operation'], 'add')
        self.assertIs(ch['before_present'], False)
        self.assertIsNone(ch['before_sha256'])
        self.assertIs(ch['native_mutation_supported'], False)
        self.assertEqual(b.strict_json(payload[TARGET])['segments'][0]['notes'],
                         'Independent complete note.')

    def test_missing_note_cannot_hide_nonnull_or_bad_hash_alias(self):
        for key, value in (('before_utf8_sha256', b.sha(b'')),
                           ('before_sha256', b.sha(b'')),
                           ('after_utf8_sha256', None), ('after_sha256', None),
                           ('after_sha256', 'F'*64)):
            with self.subTest(key=key):
                self.rejected(note(flat(), **{key: value}), 'explicit .* mismatch')

    def test_actual_existing_note_null_empty_and_string_cannot_claim_missing(self):
        for value in (None, '', 'existing'):
            with self.subTest(value=value):
                f = flat()
                d = f.doc(TARGET)
                d['segments'][0]['notes'] = value
                f.put(TARGET, d)
                refresh_base(f)
                note(f)
                self.rejected(f, 'content presence changed')

    def test_present_null_note_replace_cannot_borrow_missing_hash_exception(self):
        f = flat()
        d = f.doc(TARGET)
        d['segments'][0]['notes'] = None
        f.put(TARGET, d)
        refresh_base(f)
        note(f, op='replace', before_present=True)
        self.rejected(f, 'explicit .* mismatch')

    def test_bad_note_operation_or_presence_never_reaches_null_exception(self):
        for updates in ({'op': 'replace'}, {'before_present': True},
                        {'before': ''}, {'after_present': False},
                        {'before_present': 0}, {'after': None}):
            with self.subTest(updates=updates):
                self.rejected(note(flat(), **updates))

    def test_P_C_A_linkage_still_enforced_for_flat(self):
        f = flat()
        f.components[0]['producer_task_id'] = '/root/not_selected_P'
        f.seal_a()
        self.rejected(f, 'identity correspondence')
        f = flat()
        f.components[0]['accepted_change_pointers'] = []
        f.seal_a()
        self.rejected(f, 'all exact component changes accepted')
        f = flat()
        f.components[0]['counter_reviewer_task_id'] = f.components[0]['producer_task_id']
        f.seal_a()
        self.rejected(f, 'three distinct')

    def test_unselected_history_and_invalid_binding_path_remain_unread(self):
        f = flat()
        f.change(0, pointer='/segments/0/source_paragraph_ids')
        self.rejected(f, 'scoped segment content')
        self.assertFalse(any(p.startswith('MUST-NOT-READ') for p in f.read_paths))


def actual_probe():
    lock = 'data/editorial/m6/v12/adjudication-1793-1808-continuation-20261111/output-locks.json'
    index_sha = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
    units = ['SU-%06d' % n for n in range(1793, 1809)]
    class ReadOnlySnapshot(b.Snapshot):
        def __init__(self):
            self.git_calls = Counter()
            self.paths_read = set()
            super().__init__(repo, args.head, args.source_index, index_sha)
        def git(self, *words):
            assert words[0] in ('cat-file', 'ls-tree', 'rev-parse'), words
            if words[0] == 'cat-file':
                assert words[1] in ('-t', 'blob'), words
            self.git_calls[words[0]] += 1
            return super().git(*words)
        def read(self, path):
            assert path not in source.KNOWN_BASIS, 'full-source read forbidden'
            self.paths_read.add(path)
            return super().read(path)
    s = ReadOnlySnapshot()
    a = s.doc(lock)
    protected = {lock, *[r['path'] for r in a['outputs']]}
    frozen_changes = []
    for comp in a['candidate']['components']:
        for role in ('producer', 'counter'):
            p = comp[role + '_output_lock']['path']
            protected.add(p)
            root = s.doc(p)
            protected.update(r['path'] for r in root.get('files', root.get('outputs')))
        frozen_changes.extend(s.doc(comp['change_file']['path'])['changes'])
    ai = s.doc(next(r['path'] for r in a['outputs'] if r['path'].endswith('/input-locks.json')))
    protected.update(r['path'] for r in ai['target_bases'])
    protected.add('scripts/optimized_translation/combined_adjudication.py')
    before = {p: b.sha((repo/p).read_bytes()) for p in sorted(protected)}
    assert all(before[p] == b.sha(s.read(p)) for p in protected), 'worktree original differs from selected Git bytes'
    captured = []
    original_read = source.read
    def once(*pos, **kw):
        assert not captured, 'source second pass forbidden'
        result = original_read(*pos, **kw)
        captured.append(result)
        return result
    with mock.patch.object(c.source, 'read', side_effect=once) as read:
        plan, payload = c.prepare_combined_adjudication(s, lock, args.source_index, index_sha)
        assert read.call_count == 1 and read.call_args.args[3] == units
    ps = {p['paragraph_id']: p for p in captured[0]['paragraphs']}
    us = {u['source_unit_id']: u for u in captured[0]['units']}
    assert len(ps) == 879 and len(us) == 16
    expected = {p: s.doc(p) for p in plan['scope_units']}
    fields = Counter()
    changed = set()
    for ch in frozen_changes:
        path = ch['path']
        _, _, ordinal, field = ch['pointer'].split('/')
        target = expected[path]['segments'][int(ordinal)]
        assert (field in target) is ch['before_present']
        assert target.get(field) == ch['before']
        p = ps[ch['source_paragraph_ids'][0]]
        assert p['source_unit_id'] == pathlib.Path(path).stem
        assert ch['source_line'] == p['source_line'] and ch['patch_ids'] == p['patch_ids']
        assert ch['source_critical_sha256'].lower() == p['critical_sha256'].lower()
        assert ch['source_critical_sha256'].lower() != us[p['source_unit_id']]['critical_sha256'].lower()
        assert ch['target_segment_id'] == target['target_segment_id']
        assert ch['source_paragraph_ids'] == target['source_paragraph_ids']
        target[field] = ch['after']
        fields[field] += 1
        changed.add(path)
    assert fields == {'en': 7, 'notes': 1}
    assert set(payload) == changed and len(payload) == 5
    assert len(plan['components']) == 2 and len(plan['changes']) == 8
    for path in plan['scope_units']:
        actual = b.strict_json(payload[path]) if path in payload else s.doc(path)
        assert actual == expected[path], path
    notes = [x for x in plan['changes'] if x['field_kind'] == 'notes']
    assert len(notes) == 1 and notes[0]['operation'] == 'add'
    assert notes[0]['before_present'] is False and notes[0]['before_sha256'] is None
    assert notes[0]['native_mutation_supported'] is False
    assert all(x['historical_base_object_read'] is False for x in plan['changes'])
    assert plan['historical_target_provenance'] == []
    for key in ('formal_installation', 'new_approval', 'native_pending_resolution',
                'recursive_history_revalidation'):
        assert plan[key] is False
    assert {p: b.sha((repo/p).read_bytes()) for p in protected} == before
    s.unchanged_head()
    return dict(head=s.commit, candidate_sha256=b.sha(pathlib.Path(args.candidate).read_bytes()),
                final_A_sha256=before[lock], protected_files=len(protected),
                protected_file_sha256=before, exact_original_bytes_unchanged=True,
                protected_worktree_bytes_match_selected_Git=True,
                components=2, scope_units=16, paragraphs=879, operations=8,
                en_replacements=7, missing_note_additions=1, in_memory_payloads=5,
                exact_changed_set_and_all_target_documents_verified=True,
                source_range_reads=1, source_selected_bytes=plan['source_selected_bytes'],
                git_read_calls=dict(s.git_calls), historical_target_reads=0,
                formal_prepare_calls=0, QA_calls=0, candidate_tree_calls=0,
                body_writes=0, Git_writes=0, native_calls=0, whole_source_hashes=0,
                recursive_history_reads=0, remote_operations=0,
                note_native_mutation_supported=False)


if args.actual:
    print(json.dumps(actual_probe(), ensure_ascii=False, indent=2))
else:
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(IndependentBoundaryTests))
    sys.exit(not result.wasSuccessful())
