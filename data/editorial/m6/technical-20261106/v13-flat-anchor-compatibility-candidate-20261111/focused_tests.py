"""One bounded synthetic run plus metadata-only views of five frozen changes.

No real prepare, source container, target file, Git write, install, QA or native
route. Only candidate-directory temporary files are used by the tiny fixture.
"""
import copy
import hashlib
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
SCRIPTS = REPO / 'scripts/optimized_translation'
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


baseline = load('flat_anchor_baseline', SCRIPTS / 'combined_adjudication.py')
c = load('combined_adjudication', HERE / 'combined_adjudication.py')
import mainline_bridge as b
import test_combined_adjudication as fixture_module
from test_combined_adjudication import Fixture, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH

PREPARES = 0
REQUIRED = ('path', 'source_paragraph_ids', 'source_line',
            'source_critical_sha256', 'source_patch_ids', 'target_segment_id',
            'base_git_revision', 'base_git_blob', 'base_file_bytes', 'base_file_sha256')


def flat_fixture():
    f = Fixture()
    for ordinal, component in enumerate(f.components):
        path = component['change_file']['path']
        d = f.doc(path)
        revision = 'e' * 40 if ordinal == 0 else f.commit
        d['base_git_revision'] = revision
        d['changes'][0].update(
            source_line=100 + ordinal, source_critical_sha256=PARAGRAPH_HASH,
            source_patch_ids=[], base_git_revision=revision,
            base_git_blob=f.ref(TARGET), base_file_bytes=f.evidence(TARGET)['bytes'],
            base_file_sha256=f.evidence(TARGET)['sha256'])
        f.put(path, d)
        f.seal_component(ordinal)
    return f


def edit(f, fn):
    path = f.components[0]['change_file']['path']
    d = f.doc(path)
    fn(d['changes'][0])
    f.put(path, d)
    f.seal_component(0)
    return f


def prepare(f, reader=c):
    global PREPARES
    PREPARES += 1
    with mock.patch.object(fixture_module, 'c', reader):
        return f.prepare()


def sample():
    f = flat_fixture()
    d = f.doc(f.components[0]['change_file']['path'])
    return d['changes'][0], d['base_git_revision']


def old_fixture(kind):
    if kind == 'legacy':
        return Fixture()
    if kind == 'V04':
        return Fixture().make_V04()
    f = flat_fixture()
    for ordinal, component in enumerate(f.components):
        path = component['change_file']['path']
        d = f.doc(path)
        change = d['changes'][0]
        if kind == 'nested':
            change['base_target'] = {
                'commit': change['base_git_revision'], 'path': change['path'],
                'git_blob': change.pop('base_git_blob'),
                'bytes': change.pop('base_file_bytes'),
                'sha256': change.pop('base_file_sha256')}
        else:
            change['patch_ids'] = change['source_patch_ids']
            if kind == 'canonical':
                del change['source_patch_ids']
        f.put(path, d)
        f.seal_component(ordinal)
    return f


class FocusedTests(unittest.TestCase):
    def reject(self, f, text='.'):
        with self.assertRaisesRegex(b.Rejected, text):
            prepare(f)

    def test_01_actual_five_metadata_views_only(self):
        path = REPO / 'data/editorial/m6/v13/volume-producer-continued-20261111/changes.json'
        raw = path.read_bytes()
        self.assertEqual(len(raw), 11423)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         '23b843a9bfb3ebe7ed9c393ecbc62ab4fa086d870789f40e688cf9310c207735')
        d = b.strict_json(raw)
        self.assertEqual(len(d['changes']), 5)
        for ordinal, change in enumerate(d['changes']):
            with self.subTest(actual_metadata=ordinal):
                original = copy.deepcopy(change)
                self.assertNotIn('base_target', change)
                self.assertNotIn('patch_ids', change)
                self.assertEqual(change['source_patch_ids'], [])
                view = c._flat_patch_view(change, d['base_git_revision'])
                self.assertEqual(change, original)
                self.assertEqual(view, {**original, 'patch_ids': []})

    def test_02_baseline_rejects_gap_candidate_preserves_exact_synthetic_result(self):
        with self.assertRaisesRegex(b.Rejected, 'complete observed V04'):
            prepare(flat_fixture(), baseline)
        f = flat_fixture()
        original = copy.deepcopy(f.data)
        f.read_paths.clear()  # Exclude fixture construction from prepare-only observation.
        plan, patches = prepare(f)
        self.assertEqual(f.data, original)
        expected = b.strict_json(original[TARGET])
        expected['segments'][0]['en'] = 'First accepted.'
        expected['segments'][1]['en'] = 'Second accepted.'
        self.assertEqual(b.strict_json(patches[TARGET]), expected)
        self.assertEqual([r['delta_pointer'] for r in plan['changes']], ['/changes/0'] * 2)
        self.assertEqual([r['producer_task_id'] for r in plan['changes']],
                         ['/root/old_p', '/root/local_p'])
        self.assertEqual([r['base_git_revision_provenance'] for r in plan['changes']],
                         ['e' * 40, f.commit])
        self.assertEqual(f.git_calls, [])
        for flag in ('new_approval', 'formal_installation', 'native_pending_resolution',
                     'recursive_history_revalidation'):
            self.assertFalse(plan[flag])
        self.assertTrue(all(r['historical_base_object_read'] is False for r in plan['changes']))
        self.assertTrue(set(f.admitted).isdisjoint(f.read_paths))

    def test_03_existing_canonical_matching_dual_nested_V04_legacy_unchanged(self):
        for kind in ('canonical', 'canonical_matching_dual', 'nested', 'V04', 'legacy'):
            with self.subTest(existing_protocol=kind):
                left, lp = prepare(old_fixture(kind), baseline)
                right, rp = prepare(old_fixture(kind))
                left.pop('prepare_seconds')
                right.pop('prepare_seconds')
                self.assertEqual(left, right)
                self.assertEqual(lp, rp)

    def test_04_each_required_key_missing_rejected(self):
        for field in REQUIRED:
            with self.subTest(missing=field):
                self.reject(edit(flat_fixture(), lambda ch: ch.pop(field)))

    def test_05_strict_base_and_source_types_rejected(self):
        variants = {
            'path': (True, '../outside.json'),
            'base_git_revision': (True, 'bad', 'd' * 40),
            'base_git_blob': (True, 'bad'),
            'base_file_bytes': (True, -1, '10'),
            'base_file_sha256': (True, 'bad'),
            'source_paragraph_ids': (True, [], [True], ['', 'x']),
            'target_segment_id': (True, ''),
            'source_line': (True, 0, '100'),
            'source_critical_sha256': (True, 'bad'),
            'source_patch_ids': (True, None, {}, 'patch', [True], [1], [''], ['a', 'a'])}
        original, revision = sample()
        for field, values in variants.items():
            for value in values:
                with self.subTest(type_field=field, value=value):
                    change = {**original, field: value}
                    with self.assertRaises(b.Rejected):
                        c._flat_patch_view(change, revision)
        with self.assertRaisesRegex(b.Rejected, 'revision provenance'):
            c._flat_patch_view(original, None)

    def test_06_new_branch_mixed_alias_and_unknown_base_rejected(self):
        original, revision = sample()
        aliases = {'sourceIDs': original['source_paragraph_ids'],
                   'source_ids': original['source_paragraph_ids'],
                   'paragraph_id': original['source_paragraph_ids'][0],
                   'source': {}, 'target': original['target_segment_id'],
                   'target_baseline': {}, 'target_segment_ids': [original['target_segment_id']],
                   'base_commit': revision, 'base_file_unknown': 'unknown', 'base_other': {}}
        for field, matching in aliases.items():
            for value in (matching, 'conflict'):
                with self.subTest(mixed_field=field, value=value):
                    with self.assertRaisesRegex(b.Rejected, 'complete unmixed'):
                        c._flat_patch_view({**original, field: value}, revision)

    def test_07_authenticated_source_and_target_correspondence_not_relaxed(self):
        variants = (
            ('source_line', 999, 'explicit source line'),
            ('source_critical_sha256', UNIT_HASH, 'source paragraph anchor'),
            ('source_patch_ids', ['not-selected'], 'explicit source patch'),
            ('source_paragraph_ids', [UNIT + '-P0002'], 'exact target and source'),
            ('target_segment_id', UNIT + '-T0002', 'exact target and source'),
            ('source_unit_id', 'SU-000002', 'explicit change unit'),
            ('source_unit_critical_sha256', 'f' * 64, 'explicit source unit'))
        for field, value, message in variants:
            with self.subTest(binding=field):
                self.reject(edit(flat_fixture(), lambda ch: ch.update({field: value})), message)

    def test_08_current_base_file_SHA_blob_and_delta_revision_not_relaxed(self):
        for field, value, message in (
                ('base_file_bytes', 1, 'current target base'),
                ('base_file_sha256', 'f' * 64, 'current target base'),
                ('base_git_blob', 'f' * 40, 'base Git identity'),
                ('base_git_revision', 'd' * 40, 'revision provenance')):
            with self.subTest(base=field):
                self.reject(edit(flat_fixture(), lambda ch: ch.update({field: value})), message)

    def test_09_canonical_conflicting_patch_alias_still_rejected(self):
        f = old_fixture('canonical_matching_dual')
        self.reject(edit(f, lambda ch: ch.update(source_patch_ids=['conflict'])),
                    'source patch identity')

    def test_10_responsibility_and_complete_pointer_coverage_still_rejected(self):
        f = flat_fixture()
        f.components[0]['counter_reviewer_task_id'] = f.components[0]['producer_task_id']
        f.seal_a()
        self.reject(f, 'three distinct')
        f = flat_fixture()
        f.components[0]['accepted_change_pointers'] = []
        f.seal_a()
        self.reject(f, 'all exact component changes')

    def test_11_before_and_operation_still_rejected(self):
        self.reject(edit(flat_fixture(), lambda ch: ch.update(before='wrong')), 'before')
        self.reject(edit(flat_fixture(), lambda ch: ch.update(op='remove')), 'replace only')

    def test_12_memory_view_preserves_hash_case_and_well_typed_patch_list(self):
        change, revision = sample()
        change['base_file_sha256'] = change['base_file_sha256'].upper()
        change['source_patch_ids'] = ['synthetic-patch']
        original = copy.deepcopy(change)
        view = c._flat_patch_view(change, revision)
        self.assertEqual(change, original)
        self.assertEqual(view, {**original, 'patch_ids': ['synthetic-patch']})


class CountResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.subcases = 0

    def addSubTest(self, test, subtest, err):
        self.subcases += 1
        super().addSubTest(test, subtest, err)


if __name__ == '__main__':
    temp_root = HERE / '.fixture-temp'
    temp_root.mkdir(exist_ok=False)
    previous = tempfile.tempdir
    tempfile.tempdir = str(temp_root)
    stream = io.StringIO()
    started = time.monotonic()
    try:
        result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=CountResult).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(FocusedTests))
    finally:
        tempfile.tempdir = previous
        temp_root.rmdir()
    (HERE / 'test-results.txt').write_text(stream.getvalue())
    report = {
        'author_task_id': '/root/continue_m6_correction/prepare_v13_anchor_compatibility',
        'scope': '12 focused tests; five actual metadata-only normalizations plus tiny synthetic P/C/A',
        'tests': result.testsRun, 'subcases': result.subcases,
        'failures': len(result.failures), 'errors': len(result.errors),
        'passed': result.wasSuccessful(), 'synthetic_prepare_calls': PREPARES,
        'actual_prepare_calls': 0, 'actual_source_container_reads': 0,
        'elapsed_seconds': time.monotonic() - started,
        'run_count': 1,
        'not_run': ['old full suite', 'real candidate prepare', 'real source', 'QA',
                    'native', 'cold/sourcehash', 'install', 'commit', 'upload']}
    (HERE / 'test-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not result.wasSuccessful():
        print(stream.getvalue())
        raise SystemExit(1)
