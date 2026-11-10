"""Independent narrow synthetic review; no real A, QA, prepare, tree, or install.

Portable: pass --repository R and optional --candidate-modules D. The original
baseline is read from its exact pinned Git revision; no author fixture is imported.
After installing this exact candidate, omit --candidate-modules to test R directly.
"""
import argparse
import copy
import pathlib
import sys
import subprocess
import types
import unittest

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules')
args, remainder = parser.parse_known_args()
sys.argv = [sys.argv[0], *remainder]
repo = pathlib.Path(args.repository).resolve()
mods = repo / 'scripts/optimized_translation'
proposal = pathlib.Path(args.candidate_modules).resolve() if args.candidate_modules else mods
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(proposal), str(mods)]
import mainline_bridge as b
import combined_adjudication as candidate
assert pathlib.Path(candidate.__file__).resolve() == proposal / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == mods / 'mainline_bridge.py'
baseline_ref = 'ebeb1e88a76b5088b9d53142773bc9957bde04f2'
baseline_path = 'scripts/optimized_translation/combined_adjudication.py'
baseline_raw = subprocess.check_output(['git', '-C', str(repo), 'show', baseline_ref + ':' + baseline_path])
assert b.sha(baseline_raw) == '3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0'
original = types.ModuleType('independent_original_combined')
original.__file__ = 'git:' + baseline_ref + ':' + baseline_path
exec(compile(baseline_raw, original.__file__, 'exec'), original.__dict__)
assert b.sha((proposal / 'combined_adjudication.py').read_bytes()) == 'ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6'

U = 'SU-000099'
T = 'translation/en/units/' + U + '.json'
P = 'review/synthetic/P/title-change.json'
S = 'review/synthetic/source-units.jsonl'
MISSING = object()


class Case:
    def __init__(self):
        heading = '第99章 合成测试'
        self.unit = dict(source_unit_id=U, source_line_start=999, title_zh='合成测试',
                         heading_critical=heading, source_anchor_sha256=b.sha(heading.encode()),
                         critical_sha256='e' * 64, patch_ids=[])
        self.document = dict(source_critical_sha256='e' * 64)
        self.change = dict(path=T, pointer='/chapter_title_en', source_unit_id=U,
                           source_heading_anchor=U+'#heading', source_line=999,
                           source_title_zh='合成测试', heading_critical=heading,
                           source_anchor_sha256=self.unit['source_anchor_sha256'],
                           source_unit_critical_sha256='e' * 64,
                           base_git_revision='a' * 40, base_file_bytes=77,
                           base_file_sha256='d' * 64, base_git_blob='b' * 40,
                           before='Before', after='After',
                           before_utf8_sha256=b.sha(b'Before'), after_utf8_sha256=b.sha(b'After'),
                           reason='Synthetic review only.')
        self.target_base = dict(path=T, bytes=77, sha256='d' * 64)
        self.source_row = dict(path=S, bytes=55, sha256='c' * 64)
        self.pedges = {T: self.target_base, S: self.source_row}
        self.pointer_selection = ['/changes/0']
        self.counter_selects = True
        self.p_declares = True

    def read(self, module=candidate):
        delta = dict(schema_version=1, role='producer', producer_task_id='/root/review_synthetic_p',
                     base_git_revision='a'*40, changes=[self.change])
        row = dict(path=P, bytes=len(b.canonical(delta)), sha256=b.sha(b.canonical(delta)))

        class Snap:
            def doc(self, path):
                assert path == P
                return copy.deepcopy(delta)
            def verify(self, supplied):
                assert supplied == row
            def ref(self, path):
                assert path == T
                return 'b' * 40
        component = dict(title_change_file=row, accepted_title_change_pointers=self.pointer_selection)
        plock = {'candidate': {'title_change_file': row}} if self.p_declares else {}
        result = module._title_delta(Snap(), component, plock, {P: row}, self.pedges,
                                     {P: row} if self.counter_selects else {}, {T: self.target_base},
                                     {'files': {'units': self.source_row}}, '/root/review_synthetic_p', set())
        return module._title_operation(result[1], self.unit, self.document)


def outcome(case, module=candidate):
    try:
        return ('accepted', case.read(module))
    except b.Rejected as error:
        return ('rejected', str(error))


class IndependentTitleMetadataReview(unittest.TestCase):
    def test_01_baseline_control_and_optional_acceptance(self):
        f = Case()
        self.assertEqual(outcome(f), outcome(f, original))
        f.change['patch_ids'] = []
        self.assertEqual(outcome(f)[0], 'accepted')
        self.assertEqual(outcome(f, original), ('rejected', 'exact observed title fields; no segment or source mutation'))

    def test_02_all_required_keys_and_unknown_keys_are_closed(self):
        keys = list(Case().change)
        for key in keys:
            f = Case(); f.change['patch_ids'] = []; del f.change[key]
            with self.subTest(missing=key):
                self.assertEqual(outcome(f), ('rejected', 'exact observed title fields; no segment or source mutation'))
        for key in ('patch_id', 'source_patch_ids', 'heading_patch_ids', 'patch_ids ', 'patch_ids_extra', 'before_present'):
            f = Case(); f.change.update(patch_ids=[], **{key: []})
            with self.subTest(unknown=key):
                self.assertEqual(outcome(f)[0], 'rejected')

    def test_03_candidate_and_source_require_exact_container_and_members(self):
        class Strings(str): pass
        class Lists(list): pass
        values = (None, '', 'p', 0, False, {}, (), Lists(),
                  [''], [False], [1], [None], [[]], [{}], [Strings('p')], ['p', 'p'])
        for side in ('candidate', 'source'):
            for value in values:
                f = Case(); f.change['patch_ids'] = []
                if side == 'candidate': f.change['patch_ids'] = value
                else: f.unit['patch_ids'] = value
                with self.subTest(side=side, value=repr(value)):
                    self.assertEqual(outcome(f), ('rejected', 'title heading patch IDs require unique nonempty strings in a list'))

    def test_04_order_case_and_every_metadata_identity_must_match(self):
        for selected in ([], ['h1'], ['h1', 'h3'], ['h2', 'h1'], ['H1', 'h2'], ['h1', 'h2', 'body']):
            f = Case(); f.unit['patch_ids'] = ['h1', 'h2']; f.change['patch_ids'] = selected
            with self.subTest(selected=selected):
                self.assertEqual(outcome(f), ('rejected', 'title heading patch identity mismatch'))
        f = Case(); f.unit['patch_ids'] = ['h1', 'h2']; f.change['patch_ids'] = ['h1', 'h2']
        self.assertEqual(outcome(f)[0], 'accepted')

    def test_05_heading_only_and_no_new_id_naming_rule(self):
        for heading in ([], ['h1'], ['文化修订/甲', ' ']):
            f = Case(); f.unit.update(patch_ids=heading, evidence_patch_ids=[*heading, 'body'],
                                     paragraphs=[{'patch_ids': ['body']}])
            f.change['patch_ids'] = list(heading)
            self.assertEqual(outcome(f)[0], 'accepted')
            f.change['patch_ids'] = [*heading, 'body']
            self.assertEqual(outcome(f), ('rejected', 'title heading patch identity mismatch'))

    def test_06_optional_metadata_cannot_bypass_original_guards(self):
        mutations = {
            'pointer': '/segments/0/en', 'path': 'translation/en/units/SU-000100.json',
            'source_unit_id': 'SU-000100', 'source_heading_anchor': U+'-P0001',
            'source_line': True, 'source_title_zh': '不匹配', 'heading_critical': '不匹配',
            'source_anchor_sha256': '0'*64, 'source_unit_critical_sha256': '0'*64,
            'base_git_revision': '0'*40, 'base_file_bytes': True,
            'base_file_sha256': '0'*64, 'base_git_blob': '0'*40,
            'before_utf8_sha256': '0'*64, 'after_utf8_sha256': '0'*64,
        }
        for key, value in mutations.items():
            legacy = Case(); legacy.change[key] = value
            explicit = copy.deepcopy(legacy); explicit.change['patch_ids'] = []
            with self.subTest(key=key):
                expected = outcome(legacy, original)
                self.assertEqual(expected[0], 'rejected')
                self.assertEqual(outcome(legacy), expected)
                self.assertEqual(outcome(explicit), expected)

    def test_07_selection_and_direct_edges_remain_required(self):
        for kind in ('counter', 'producer_declaration', 'pointer_empty', 'pointer_duplicate', 'target_edge', 'source_edge'):
            legacy = Case()
            if kind == 'counter': legacy.counter_selects = False
            elif kind == 'producer_declaration': legacy.p_declares = False
            elif kind == 'pointer_empty': legacy.pointer_selection = []
            elif kind == 'pointer_duplicate': legacy.pointer_selection *= 2
            elif kind == 'target_edge': del legacy.pedges[T]
            else: del legacy.pedges[S]
            explicit = copy.deepcopy(legacy); explicit.change['patch_ids'] = []
            with self.subTest(kind=kind):
                expected = outcome(legacy, original)
                self.assertEqual(expected[0], 'rejected')
                self.assertEqual(outcome(explicit), expected)

    def test_08_legacy_metadata_absence_behavior_and_no_mutation(self):
        for metadata in (MISSING, None, ['duplicate', 'duplicate']):
            f = Case()
            if metadata is MISSING: del f.unit['patch_ids']
            else: f.unit['patch_ids'] = metadata
            before = copy.deepcopy(f.__dict__)
            self.assertEqual(outcome(f), outcome(f, original))
            self.assertEqual(outcome(f)[0], 'accepted')
            self.assertEqual(f.__dict__, before)
            f.change['patch_ids'] = []
            self.assertEqual(outcome(f)[0], 'rejected')

    def test_09_normalized_operation_contains_no_metadata_write(self):
        f = Case(); f.unit['patch_ids'] = ['h1']; f.change['patch_ids'] = ['h1']
        before = copy.deepcopy(f.__dict__)
        self.assertEqual(f.read(), {'op':'replace', 'pointer':'/chapter_title_en',
                                   'before_present':True, 'before':'Before',
                                   'after_present':True, 'after':'After'})
        self.assertEqual(f.__dict__, before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
