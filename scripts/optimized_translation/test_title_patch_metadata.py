"""Pure synthetic tests: no repository reads, real A, QA, tree or install."""
import argparse
import copy
import pathlib
import sys
import unittest

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules')
arguments, unittest_arguments = parser.parse_known_args()
sys.argv = [sys.argv[0], *unittest_arguments]
R = pathlib.Path(arguments.repository).resolve()
MODULES = R / 'scripts/optimized_translation'
CANDIDATE = pathlib.Path(arguments.candidate_modules).resolve() if arguments.candidate_modules else MODULES
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(CANDIDATE), str(MODULES)]
import mainline_bridge as b
import combined_adjudication as c
assert pathlib.Path(c.__file__).resolve() == CANDIDATE / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == MODULES / 'mainline_bridge.py'

UNIT = 'SU-000001'
TARGET = 'translation/en/units/' + UNIT + '.json'
TITLE = 'synthetic/P/title-change.json'
SOURCE = 'synthetic/source-units.jsonl'


class SyntheticSnapshot:
    def __init__(self, document):
        self.document = document
        raw = b.canonical(document)
        self.row = {'path': TITLE, 'bytes': len(raw), 'sha256': b.sha(raw)}

    def doc(self, path):
        assert path == TITLE
        return copy.deepcopy(self.document)

    def verify(self, row):
        assert row == self.row

    def ref(self, path):
        assert path == TARGET
        return '1' * 40


class Fixture:
    def __init__(self):
        heading = '第1章 纯合成题名'
        self.source_unit = {'source_unit_id': UNIT, 'source_line_start': 12,
                            'title_zh': '纯合成题名', 'heading_critical': heading,
                            'source_anchor_sha256': b.sha(heading.encode()).upper(),
                            'critical_sha256': 'a' * 64, 'patch_ids': []}
        self.target_document = {'source_critical_sha256': 'a' * 64}
        self.change = {'path': TARGET, 'pointer': '/chapter_title_en',
                       'source_unit_id': UNIT, 'source_heading_anchor': UNIT + '#heading',
                       'source_line': 12, 'source_title_zh': '纯合成题名',
                       'heading_critical': heading,
                       'source_anchor_sha256': self.source_unit['source_anchor_sha256'],
                       'source_unit_critical_sha256': 'a' * 64,
                       'base_git_revision': '2' * 40, 'base_file_bytes': 123,
                       'base_file_sha256': 'b' * 64, 'base_git_blob': '1' * 40,
                       'before': 'Old synthetic title', 'after': 'New synthetic title',
                       'before_utf8_sha256': b.sha(b'Old synthetic title'),
                       'after_utf8_sha256': b.sha(b'New synthetic title'),
                       'reason': 'Pure synthetic compatibility test.'}
        self.bases = {TARGET: {'path': TARGET, 'bytes': 123, 'sha256': 'b' * 64}}
        self.index = {'files': {'units': {'path': SOURCE, 'bytes': 456, 'sha256': 'c' * 64}}}
        self.pedges = {TARGET: copy.deepcopy(self.bases[TARGET]), SOURCE: copy.deepcopy(self.index['files']['units'])}

    def read_delta(self):
        snapshot = SyntheticSnapshot({'schema_version': 1, 'role': 'producer',
                                      'producer_task_id': '/root/synthetic_p',
                                      'base_git_revision': '2' * 40,
                                      'changes': [self.change]})
        row = snapshot.row
        component = {'title_change_file': row, 'accepted_title_change_pointers': ['/changes/0']}
        plock = {'candidate': {'title_change_file': row}}
        return c._title_delta(snapshot, component, plock, {TITLE: row},
                              self.pedges, {TITLE: row}, self.bases,
                              self.index, '/root/synthetic_p', set())

    def operation(self):
        _, change = self.read_delta()
        return c._title_operation(change, self.source_unit, self.target_document)


class TitlePatchMetadataTests(unittest.TestCase):
    def reject(self, fixture, message):
        with self.assertRaisesRegex(b.Rejected, message):
            fixture.operation()

    def test_legacy_without_patch_ids_preserves_exact_operation(self):
        f = Fixture()
        del f.source_unit['patch_ids']
        self.assertEqual(f.operation(), {'op': 'replace', 'pointer': '/chapter_title_en',
                                        'before_present': True, 'before': f.change['before'],
                                        'after_present': True, 'after': f.change['after']})

    def test_explicit_empty_patch_ids_match_authenticated_empty_heading(self):
        f = Fixture(); f.change['patch_ids'] = []
        self.assertEqual(f.operation()['after'], 'New synthetic title')

    def test_nonempty_heading_patch_ids_match_in_exact_order(self):
        f = Fixture(); f.change['patch_ids'] = ['HEAD-1', 'HEAD-2']
        f.source_unit['patch_ids'] = ['HEAD-1', 'HEAD-2']
        self.assertEqual(f.operation()['op'], 'replace')

    def test_candidate_patch_ids_requires_exact_list(self):
        for value in (None, '', 'HEAD-1', {}, (), ('HEAD-1',), 0, False):
            with self.subTest(value=value):
                f = Fixture(); f.change['patch_ids'] = value
                self.reject(f, 'unique nonempty strings in a list')

    def test_candidate_members_require_nonempty_exact_strings(self):
        for value in ([''], [0], [False], [None], [[]], [{}], ['HEAD-1', None]):
            with self.subTest(value=value):
                f = Fixture(); f.change['patch_ids'] = value
                self.reject(f, 'unique nonempty strings in a list')

    def test_duplicate_candidate_patch_ids_refuse_even_if_source_matches(self):
        f = Fixture(); f.change['patch_ids'] = ['HEAD-1', 'HEAD-1']
        f.source_unit['patch_ids'] = ['HEAD-1', 'HEAD-1']
        self.reject(f, 'unique nonempty strings in a list')

    def test_authenticated_source_metadata_requires_exact_list(self):
        for value in (None, '', {}, (), [''], [False], [None], [[]], [{}], ['HEAD-1', 'HEAD-1']):
            with self.subTest(value=value):
                f = Fixture(); f.change['patch_ids'] = []
                f.source_unit['patch_ids'] = value
                self.reject(f, 'unique nonempty strings in a list')

    def test_missing_source_patch_metadata_refuses_explicit_candidate(self):
        f = Fixture(); f.change['patch_ids'] = []
        del f.source_unit['patch_ids']
        self.reject(f, 'unique nonempty strings in a list')

    def test_patch_ids_must_match_authenticated_heading(self):
        for candidate, source in (([], ['HEAD-1']), (['HEAD-1'], []),
                                  (['WRONG'], ['HEAD-1']),
                                  (['HEAD-2', 'HEAD-1'], ['HEAD-1', 'HEAD-2'])):
            with self.subTest(candidate=candidate, source=source):
                f = Fixture(); f.change['patch_ids'] = candidate
                f.source_unit['patch_ids'] = source
                self.reject(f, 'title heading patch identity mismatch')

    def test_body_patch_metadata_is_not_heading_patch_metadata(self):
        f = Fixture(); f.change['patch_ids'] = []
        f.source_unit['paragraphs'] = [{'paragraph_id': UNIT + '-P0001', 'patch_ids': ['BODY-1']}]
        f.source_unit['evidence_patch_ids'] = ['BODY-1']
        self.assertEqual(f.operation()['op'], 'replace')
        f.change['patch_ids'] = ['BODY-1']
        self.reject(f, 'title heading patch identity mismatch')

    def test_heading_plus_body_union_refuses(self):
        f = Fixture(); f.source_unit['patch_ids'] = ['HEAD-1']
        f.source_unit['paragraphs'] = [{'patch_ids': ['BODY-1']}]
        f.change['patch_ids'] = ['HEAD-1']
        self.assertEqual(f.operation()['op'], 'replace')
        f.change['patch_ids'] = ['HEAD-1', 'BODY-1']
        self.reject(f, 'title heading patch identity mismatch')

    def test_unknown_keys_still_refuse_with_and_without_patch_ids(self):
        for optional in (False, True):
            with self.subTest(optional=optional):
                f = Fixture(); f.change['unrecognized'] = []
                if optional: f.change['patch_ids'] = []
                self.reject(f, 'exact observed title fields')

    def test_alternate_patch_aliases_are_not_admitted(self):
        for key in ('source_patch_ids', 'heading_patch_ids', 'patch_id'):
            with self.subTest(key=key):
                f = Fixture(); f.change[key] = []
                self.reject(f, 'exact observed title fields')

    def test_required_title_fields_still_required(self):
        for key in ('reason', 'source_unit_id', 'source_heading_anchor',
                    'source_anchor_sha256', 'source_unit_critical_sha256',
                    'base_file_sha256', 'base_git_blob'):
            with self.subTest(key=key):
                f = Fixture(); f.change['patch_ids'] = []; del f.change[key]
                self.reject(f, 'exact observed title fields')

    def test_patch_metadata_does_not_allow_segment_or_source_mutation(self):
        for pointer in ('/segments/0/en', '/source_unit_id', '/chapter_title_zh'):
            with self.subTest(pointer=pointer):
                f = Fixture(); f.change.update(patch_ids=[], pointer=pointer)
                self.reject(f, 'exact observed title fields')

    def test_prior_heading_identity_guards_still_refuse(self):
        mutations = {'source_unit_id': 'SU-000002',
                     'source_heading_anchor': UNIT + '-P0001', 'source_line': 13,
                     'source_title_zh': '错误', 'heading_critical': '错误',
                     'source_anchor_sha256': '0' * 64,
                     'source_unit_critical_sha256': '0' * 64}
        for key, value in mutations.items():
            with self.subTest(key=key):
                f = Fixture(); f.change.update(patch_ids=[], **{key: value})
                self.reject(f, 'title .*')

    def test_before_after_hash_and_base_guards_still_refuse(self):
        mutations = {'base_git_revision': '3' * 40, 'base_file_bytes': 124,
                     'base_file_sha256': '0' * 64, 'base_git_blob': '0' * 40,
                     'before_utf8_sha256': '0' * 64, 'after_utf8_sha256': '0' * 64}
        for key, value in mutations.items():
            with self.subTest(key=key):
                f = Fixture(); f.change.update(patch_ids=[], **{key: value})
                self.reject(f, 'title .*')

    def test_authenticated_source_direct_edge_is_still_required(self):
        f = Fixture(); f.change['patch_ids'] = []; del f.pedges[SOURCE]
        self.reject(f, 'P must directly select authenticated source units original')

    def test_exact_heading_member_string_subclasses_do_not_slip_through(self):
        class StringSubclass(str): pass
        f = Fixture(); f.change['patch_ids'] = [StringSubclass('HEAD-1')]
        f.source_unit['patch_ids'] = ['HEAD-1']
        self.reject(f, 'unique nonempty strings in a list')

    def test_reader_does_not_mutate_synthetic_inputs(self):
        f = Fixture(); f.change['patch_ids'] = []
        original = copy.deepcopy(f.__dict__)
        f.operation()
        self.assertEqual(f.__dict__, original)


if __name__ == '__main__':
    unittest.main(verbosity=2)
