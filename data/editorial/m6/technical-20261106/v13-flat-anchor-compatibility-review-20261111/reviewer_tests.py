"""Independent narrow review. Real V13 data is metadata-only, never prepared.

The imported repository Fixture is explicitly synthetic: fake P/C/A, one fake
unit/two paragraphs, local temporary files inside this review directory. The
author's focused tests and old test suites are not imported or executed.
"""
import ast
import copy
import difflib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CANDIDATE = HERE.with_name('v13-flat-anchor-compatibility-candidate-20261111')
ACTIVE = REPO / 'scripts/optimized_translation/combined_adjudication.py'
FIXED_HEAD = 'e87ecafe2c00697d2f956533750a9a41609488f2'
ACTIVE_SHA = '034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2'
CANDIDATE_SHA = '8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde'
PATCH_SHA = '99bf45f64167b552d5ff5963f3889468da0cd80a8bb062d6b5bb6395f470fd10'
sys.path.insert(0, str(ACTIVE.parent))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


old = load('review_v13_old', ACTIVE)
new = load('review_v13_new', CANDIDATE / 'combined_adjudication.py')
import mainline_bridge as b
import test_combined_adjudication as fixture

PREPARES = 0
IDENTITIES = []


def prepare(f, reader):
    global PREPARES
    PREPARES += 1
    with mock.patch.object(fixture, 'c', reader):
        return f.prepare()


def make_flat(*, canonical=False):
    """Independent fixture construction with a nonempty, ordered patch list."""
    f = fixture.Fixture()
    f.source['paragraphs'][0]['patch_ids'] = ['synthetic-z', 'synthetic-a']
    path = f.index['files']['paragraphs']['path']
    raw = b'\n'.join(b.canonical(row) for row in f.source['paragraphs']) + b'\n'
    f.data[path] = raw
    row = {'commit': f.commit, 'path': path, 'git_blob': f.ref(path),
           'bytes': len(raw), 'sha256': b.sha(raw)}
    f.index['files']['paragraphs'] = {
        **row, 'ranges': {fixture.UNIT: {'offset': 0, 'bytes': len(raw),
                                         'sha256': b.sha(raw), 'rows': 2}}}
    f.admitted = {row['path']: row for row in f.index['files'].values()}
    f.ai['source_inputs'] = [f.evidence(row['path']) for row in f.index['files'].values()]
    for ordinal, component in enumerate(f.components):
        path = component['change_file']['path']
        delta = f.doc(path)
        delta['base_git_revision'] = 'e' * 40 if ordinal == 0 else f.commit
        source = f.source['paragraphs'][ordinal]
        target = f.evidence(fixture.TARGET)
        ch = delta['changes'][0]
        ch.update(source_line=source['source_line'],
                  source_critical_sha256=source['critical_sha256'],
                  source_patch_ids=list(source['patch_ids']),
                  base_git_revision=delta['base_git_revision'],
                  base_git_blob=f.ref(fixture.TARGET),
                  base_file_bytes=target['bytes'], base_file_sha256=target['sha256'])
        if canonical:
            ch['patch_ids'] = list(ch['source_patch_ids'])
        f.put(path, delta)
        f.seal_component(ordinal)
    return f


def edit(f, changes=None, remove=None):
    path = f.components[0]['change_file']['path']
    delta = f.doc(path)
    ch = delta['changes'][0]
    if remove:
        del ch[remove]
    ch.update(changes or {})
    f.put(path, delta)
    f.seal_component(0)
    return f


class Review(unittest.TestCase):
    def reject(self, f, text, reader=new):
        with self.assertRaisesRegex(b.Rejected, text):
            prepare(f, reader)

    def test_01_exact_identity_and_semantic_minimality(self):
        before = ACTIVE.read_bytes()
        after = (CANDIDATE / 'combined_adjudication.py').read_bytes()
        patch = (CANDIDATE / 'candidate.patch').read_bytes()
        self.assertEqual((len(before), sha(before)), (71422, ACTIVE_SHA))
        self.assertEqual((len(after), sha(after)), (74278, CANDIDATE_SHA))
        self.assertEqual((len(patch), sha(patch)), (3839, PATCH_SHA))
        at_head = subprocess.check_output(
            ['git', 'show', FIXED_HEAD + ':scripts/optimized_translation/combined_adjudication.py'], cwd=REPO)
        self.assertEqual(at_head, before)
        generated = ''.join(difflib.unified_diff(before.decode().splitlines(True),
                              after.decode().splitlines(True),
                              fromfile='a/scripts/optimized_translation/combined_adjudication.py',
                              tofile='b/scripts/optimized_translation/combined_adjudication.py')).encode()
        self.assertEqual(patch, generated)
        self.assertEqual(sum(line.startswith('+') and not line.startswith('+++')
                             for line in patch.decode().splitlines()), 50)
        self.assertFalse(any(line.startswith('-') and not line.startswith('---')
                             for line in patch.decode().splitlines()))
        old_ast, new_ast = ast.parse(before), ast.parse(after)
        functions = [n for n in new_ast.body if isinstance(n, ast.FunctionDef)
                     and n.name == '_flat_patch_view']
        self.assertEqual(len(functions), 1)
        new_ast.body.remove(functions[0])
        changed = next(n for n in new_ast.body if isinstance(n, ast.FunctionDef)
                       and n.name == 'prepare_combined_adjudication')
        calls = [n for n in ast.walk(changed) if isinstance(n, ast.Assign)
                 and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
                 and n.value.func.id == '_flat_patch_view']
        self.assertEqual(len(calls), 1)
        for n in ast.walk(changed):
            if hasattr(n, 'body') and isinstance(n.body, list) and calls[0] in n.body:
                pos = n.body.index(calls[0])
                self.assertEqual(n.body[pos - 1].value.func.id, '_nested_base_view')
                n.body.remove(calls[0])
                break
        self.assertEqual(ast.dump(old_ast), ast.dump(new_ast))
        subprocess.run(['git', 'apply', '--check', str(CANDIDATE / 'candidate.patch')],
                       cwd=REPO, check=True, capture_output=True)
        identity = json.loads((CANDIDATE / 'identity.json').read_bytes())
        self.assertEqual(len(identity['artifacts']), 9)
        for row in identity['artifacts'] + identity['frozen_input_identities']:
            raw = (REPO / row['path']).read_bytes()
            self.assertEqual((len(raw), sha(raw)), (row['bytes'], row['sha256']))
            IDENTITIES.append(row)

    def test_02_actual_five_are_metadata_only_exact_views(self):
        path = REPO / 'data/editorial/m6/v13/volume-producer-continued-20261111/changes.json'
        raw = path.read_bytes()
        self.assertEqual((len(raw), sha(raw)),
                         (11423, '23b843a9bfb3ebe7ed9c393ecbc62ab4fa086d870789f40e688cf9310c207735'))
        delta = b.strict_json(raw)
        self.assertEqual(len(delta['changes']), 5)
        for ch in delta['changes']:
            with self.subTest(path=ch['path']):
                original = copy.deepcopy(ch)
                self.assertNotIn('patch_ids', ch)
                self.assertNotIn('base_target', ch)
                self.assertEqual(ch['source_patch_ids'], [])
                nested = new._nested_base_view(ch, delta['base_git_revision'])
                view = new._flat_patch_view(nested, delta['base_git_revision'])
                self.assertEqual(ch, original)
                self.assertEqual(view, {**original, 'patch_ids': []})

    def test_03_nonempty_patch_gap_is_exact_canonical_equivalent(self):
        self.reject(make_flat(), 'complete observed V04', old)
        canonical = make_flat(canonical=True)
        left, left_patches = prepare(canonical, old)
        f = make_flat()
        original = copy.deepcopy(f.data)
        f.read_paths.clear()
        right, right_patches = prepare(f, new)
        for key in ('changes', 'target_outputs', 'role_ids', 'source_selected_bytes',
                    'historical_target_provenance', 'formal_installation', 'new_approval',
                    'native_pending_resolution', 'recursive_history_revalidation'):
            self.assertEqual(left[key], right[key], key)
        self.assertEqual(left_patches, right_patches)
        self.assertEqual(f.data, original)
        self.assertEqual(f.git_calls, [])
        self.assertTrue(set(f.admitted).isdisjoint(f.read_paths))
        self.assertFalse(any(p.startswith('MUST-NOT-READ') for p in f.read_paths))
        self.assertEqual([r['base_git_revision_provenance'] for r in right['changes']],
                         ['e' * 40, f.commit])
        for component, provenance in zip(f.components, right['components']):
            self.assertEqual(provenance['change_file'], f.evidence(component['change_file']['path']))

    def test_04_source_patch_order_and_unit_hash_cannot_replace_paragraph_anchor(self):
        for updates, label in (
            ({'source_patch_ids': ['synthetic-a', 'synthetic-z']}, 'explicit source patch identity'),
            ({'source_critical_sha256': fixture.UNIT_HASH}, 'source paragraph anchor'),
            ({'source_line': 101}, 'explicit source line'),
            ({'source_paragraph_ids': [fixture.UNIT + '-P0002']}, 'exact target and source'),
        ):
            with self.subTest(updates=updates):
                self.reject(edit(make_flat(), updates), label)

    def test_05_partial_and_mixed_groups_remain_closed(self):
        for field in ('source_patch_ids', 'base_git_blob', 'base_git_revision'):
            with self.subTest(missing=field):
                self.reject(edit(make_flat(), remove=field), 'complete')
        for updates in ({'base_commit': 'e' * 40}, {'target': fixture.UNIT + '-T0001'},
                        {'source_ids': [fixture.UNIT + '-P0001']}):
            with self.subTest(mixed=updates):
                self.reject(edit(make_flat(), updates), 'complete unmixed')

    def test_06_existing_protocol_views_bypass_without_new_interpretation(self):
        f = make_flat(canonical=True)
        ch = f.doc(f.components[0]['change_file']['path'])['changes'][0]
        revision = ch['base_git_revision']
        for old_shape in (ch, {'source_patch_ids': []},
                          {'source_anchors': [], 'source_patch_ids': [], 'base_git_revision': revision}):
            with self.subTest(keys=sorted(old_shape)):
                self.assertIs(new._flat_patch_view(old_shape, revision), old_shape)
        nested = copy.deepcopy(ch)
        del nested['patch_ids']
        nested['base_target'] = {'commit': revision, 'path': nested['path'],
                                 'git_blob': nested.pop('base_git_blob'),
                                 'bytes': nested.pop('base_file_bytes'),
                                 'sha256': nested.pop('base_file_sha256')}
        old_view = old._nested_base_view(nested, revision)
        new_view = new._nested_base_view(nested, revision)
        self.assertEqual(old_view, new_view)
        self.assertIs(new._flat_patch_view(new_view, revision), new_view)

    def test_07_frozen_roles_acceptance_and_current_target_still_bind(self):
        f = make_flat()
        clock_path = f.components[0]['counter_output_lock']['path']
        clock = f.doc(clock_path)
        clock['producer_task_id'] = '/root/not_this_producer'
        f.put(clock_path, clock)
        f.seal_component(0)
        self.reject(f, 'C-to-P locked identity')
        f = make_flat()
        f.a['candidate']['new_local_holds'] = 1
        f.seal_a()
        self.reject(f, 'pending A requirements')
        f = make_flat()
        f.components[0]['accepted_change_pointers'] *= 2
        f.seal_a()
        self.reject(f, 'all exact component changes')
        self.reject(edit(make_flat(), {'base_file_sha256': 'f' * 64}), 'current target base identity')
        self.reject(edit(make_flat(), {'base_git_blob': 'f' * 40}), 'target base Git identity')


class Result(unittest.TextTestResult):
    subcases = 0

    def addSubTest(self, test, subtest, err):
        self.subcases += 1
        super().addSubTest(test, subtest, err)


if __name__ == '__main__':
    temp_root = HERE / '.synthetic-fixture-temp'
    temp_root.mkdir(exist_ok=False)
    previous = tempfile.tempdir
    tempfile.tempdir = str(temp_root)
    stream = io.StringIO()
    start = time.monotonic()
    head_before = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO).decode().strip()
    try:
        selection = (unittest.TestSuite(Review(name) for name in sys.argv[1:]) if sys.argv[1:]
                     else unittest.defaultTestLoader.loadTestsFromTestCase(Review))
        result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=Result).run(selection)
    finally:
        tempfile.tempdir = previous
        temp_root.rmdir()
    output = {'reviewer_task_id': '/root/continue_m6_correction/review_v13_anchor_compatibility',
              'fixed_HEAD': FIXED_HEAD, 'observed_HEAD_before': head_before,
              'observed_HEAD_after': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO).decode().strip(),
              'selected_methods': sys.argv[1:] or 'all 7 independent review methods',
              'tests': result.testsRun, 'subcases': result.subcases,
              'failures': len(result.failures), 'errors': len(result.errors),
              'passed': result.wasSuccessful(), 'run_count': 1,
              'synthetic_prepare_calls': PREPARES, 'actual_prepare_calls': 0,
              'actual_source_container_reads': 0, 'elapsed_seconds': time.monotonic() - start,
              'identity_rows_verified': len(IDENTITIES),
              'not_run': ['author test group', 'old suites', 'real prepare', 'formal QA',
                          'real source read', 'native', 'cold', 'sourcehash', 'replay',
                          'application', 'installation', 'commit', 'upload']}
    (HERE / 'review-test-results.txt').write_text(stream.getvalue(), encoding='utf-8')
    (HERE / 'review-test-results.json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(output, indent=2))
    print(stream.getvalue())
    raise SystemExit(0 if result.wasSuccessful() else 1)
