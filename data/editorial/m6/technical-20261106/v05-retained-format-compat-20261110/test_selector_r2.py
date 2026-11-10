#!/usr/bin/env python3
"""Narrow selector revision only. No project imports, source-corpus reads or QA.

The 19 r1 helper groups are reused by exact static homology. These new tests
read real Git delta/target bytes and vary only in-memory selector arguments.
No reception contract, C/A artifact, preparation or installation is generated.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', required=True, type=Path)
parser.add_argument('--head', required=True)
args = parser.parse_args()
R = args.repo.resolve(strict=True)
O = Path(__file__).resolve().parent
R1 = O.parent / 'receive_volume.py'
R2 = O / 'receive_volume.py'
D056 = R / 'data/editorial/m6/technical-20261106/v05-frozen-format-compat-20261110/receive_volume.py'
REVIEW = O.parent.parent / 'v05-retained-format-review-20261110/legacy-selector-differential.json'
SHA = lambda raw: hashlib.sha256(raw).hexdigest()
assert SHA(R1.read_bytes()) == '1e488329e277bf8b338721adb0811edf409e3430be21785189a4f8295347193e'
assert SHA(D056.read_bytes()) == 'd056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14'
assert SHA(REVIEW.read_bytes()) == '76ef8a261b7e722e292c969569526152cf3a349b5bb10470843f927b353443c2'
prefix = sys._xoptions.get('pycache_prefix')
assert '-B' in sys.orig_argv and sys.dont_write_bytecode and prefix == sys.pycache_prefix
assert Path(prefix).is_absolute() and not Path(prefix).exists() and not Path(prefix).is_symlink()
assert not Path(prefix).resolve().is_relative_to(R)
assert all(not p.is_symlink() for p in Path(prefix).parents)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


OLD, FIRST, FIXED = [load('pure_' + str(i), p) for i, p in enumerate((D056, R1, R2))]
assert not any(k in sys.modules for k in ('mainline_bridge', 'scoped_source', 'scripts.novel_pipeline'))
# External receiver modules import standard library only; no project imports.
FIXED.require_fresh_external_pycache(R)
assert SHA((R.parent / 'pinned-source-index-v2.json').read_bytes()) == FIXED.INDEX_SHA


class GitBytes:
    """Test-only read-only Git byte view, not a replacement production Snapshot."""
    def __init__(self, commit):
        self.commit = commit
        self.cache = {}
        self.overrides = {}
        self.verified = []
    def git(self, *arguments):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
        return subprocess.check_output(['git', '-C', str(R), *arguments], env=env)
    def ref(self, path):
        assert type(path) is str and not path.startswith('/') and '\\' not in path
        assert all(p not in ('', '.', '..') for p in path.split('/'))
        raw = self.git('ls-tree', '-z', self.commit, '--', path).rstrip(b'\0')
        meta, name = raw.split(b'\t')
        mode, kind, oid = meta.decode().split()
        assert mode == '100644' and kind == 'blob' and name.decode() == path
        return oid
    def read(self, path):
        if path not in self.cache:
            oid = self.ref(path)
            raw = self.git('cat-file', 'blob', oid)
            assert hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest() == oid
            self.cache[path] = raw
        return self.cache[path]
    def doc(self, path):
        return self.overrides[path] if path in self.overrides else FIXED.js(self.read(path))
    def verify(self, row):
        raw = self.read(row['path'])
        assert len(raw) == row['bytes'] and SHA(raw) == row['sha256'].lower()
        self.verified.append(row['path'])


CURRENT = GitBytes(args.head)
RESULTS = []
BROKEN = []
BASES = {}
V05_INPUT = 'data/editorial/m6/v05/volume-adjudication-20261110/input-locks.json'
V05_ROOT = V05_INPUT.replace('input-locks', 'output-locks')
assert SHA(CURRENT.read(V05_ROOT)) == 'eb66f2601c260b89b99494c93b7b01736ed8736c740a9fed14589dc64280837d'
assert SHA(CURRENT.read(V05_INPUT)) == 'd5aeb485f72b65d9f4cac34636031cf70af4f1980b69edd0a05c45cbc26f6235'


def actual(volume):
    input_path = 'data/editorial/m6/%s/volume-adjudication-20261110/input-locks.json' % volume
    manifest = CURRENT.doc(input_path)
    pointer = '/retained_86_installed_changes/files' if volume == 'v03' else '/installed_delta_preservation_checks'
    row = copy.deepcopy(FIXED.json_pointer(manifest, pointer)[0])
    view = GitBytes(manifest['fixed_git_revision'])
    delta = view.doc(row['path'])
    changes = delta if type(delta) is list else delta['changes']
    indices = row.get('selected_array_indices', list(range(row.get('verified_installed_after_count', 0))))
    paths = list(dict.fromkeys(changes[i].get('path', changes[i].get('target_path')) for i in indices))
    documents = [view.doc(p) for p in paths]
    root = CURRENT.doc(input_path.replace('input-locks', 'output-locks'))
    return view, input_path, pointer, row, paths, documents, root, len(indices)


def evaluate(module, view, input_path, pointer, row, paths, documents, root, count, volume, role_index=2):
    module.UNIT_PATHS = list(paths)
    module.VOLUME_ID = volume
    module.ROLE_INPUT_PATHS = [input_path] * 3
    module.COUNTS = {'retained_installed_afters': count}
    module.CONTRACT = {'retained_selection': {'role_input_index': role_index, 'pointer': pointer},
                       'superseded_afters': []}
    # Only this selected manifest field is replaced, in memory, as in review B1.
    manifest = {}
    node = manifest
    tokens = pointer[1:].split('/')
    for token in tokens[:-1]:
        node[token] = {}
        node = node[token]
    node[tokens[-1]] = [row]
    view.overrides[input_path] = manifest
    view.verified = []
    try:
        paths = module.verify_retained_afters(view, R, documents, documents, [], root)
        return {'accepted': True, 'paths': paths, 'verified_calls': len(view.verified)}
    except (RuntimeError, ValueError, AssertionError, TypeError, KeyError, IndexError) as error:
        return {'accepted': False, 'exception': type(error).__name__, 'message': str(error),
                'verified_calls': len(view.verified)}


class SelectorRevisionTests(unittest.TestCase):
    def test_exact_source_delta_and_all_other_code_preserved(self):
        old = R1.read_text()
        before = """        nested = type(row) is dict and 'delta_file' in row
        forms.add(nested)
        if nested:
            need(VOLUME_ID == 'V05' and selection == {'role_input_index': 2,
                 'pointer': '/installed_delta_preservation_checks'}, 'supported exact V05 retained manifest')
"""
        after = """        nested = (VOLUME_ID == 'V05' and selection == {'role_input_index': 2,
                  'pointer': '/installed_delta_preservation_checks'})
        forms.add(nested)
        if nested:
"""
        self.assertEqual(old.count(before), 1)
        self.assertEqual(R2.read_text(), old.replace(before, after))
        # Every helper and all QA/apply/source/atomic code has exact source-byte identity.
        def nodes(path):
            text = path.read_text()
            lines = text.splitlines(keepends=True)
            return {n.name: ''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
                    if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        left, right = nodes(R1), nodes(R2)
        self.assertEqual(left.keys(), right.keys())
        for name in left:
            if name != 'verify_retained_afters':
                self.assertEqual(left[name], right[name], name)

    def test_review_exact_six_legacy_cases(self):
        reviewed = json.loads(REVIEW.read_bytes())['results']
        for volume in ('v02', 'v03'):
            view, input_path, pointer, original, paths, docs, root, count = actual(volume)
            for case, extra in (('unmodified_actual', None),
                    ('flat_with_nonidentity_delta_file_metadata', 'historical display label'),
                    ('flat_with_same_identity_delta_file', {k: original[k] for k in ('path', 'bytes', 'sha256')})):
                row = copy.deepcopy(original)
                if case != 'unmodified_actual':
                    row['delta_file'] = extra
                outcomes = {name: evaluate(module, view, input_path, pointer, row, paths, docs, root, count,
                                           volume.upper()) for name, module in
                            (('d056', OLD), ('r1', FIRST), ('r2', FIXED))}
                with self.subTest(volume=volume, case=case):
                    self.assertTrue(outcomes['d056']['accepted'])
                    self.assertTrue(outcomes['r2']['accepted'])
                    self.assertEqual(outcomes['r2'], outcomes['d056'])
                    self.assertEqual(outcomes['r1']['accepted'], case == 'unmodified_actual')
                    prior = next(r for r in reviewed if r['volume'] == volume and r['case'] == case)
                    self.assertEqual(outcomes['r1']['accepted'], prior['candidate']['accepted'])
                    self.assertEqual(count, prior['selected_count'])
                RESULTS.append({'volume': volume, 'case': case, 'actual_delta': original['path'],
                                'selected_count': count, **outcomes})

    def test_context_dimensions_not_metadata_value_blacklist(self):
        view, input_path, pointer, original, paths, docs, root, count = actual('v02')
        # Any delta_file value remains irrelevant to an otherwise valid old flat row
        # when any one of the three required controlled-context dimensions differs.
        contexts = [('V02', 2, '/installed_delta_preservation_checks'),
                    ('V05', 1, '/installed_delta_preservation_checks'),
                    ('V05', 2, '/legacy_flat_files')]
        for volume, index, location in contexts:
            for extra in (None, False, [], {}, 'arbitrary value', {'path': 'unrelated display path'}):
                row = {**original, 'delta_file': extra}
                old = evaluate(OLD, view, input_path, location, row, paths, docs, root, count, volume, index)
                new = evaluate(FIXED, view, input_path, location, row, paths, docs, root, count, volume, index)
                with self.subTest(context=(volume, index, location), extra=extra):
                    self.assertTrue(old['accepted'])
                    self.assertEqual(new, old)

    def test_controlled_nested_damage_rejected_before_any_flat_fallback(self):
        manifest = FIXED.js(CURRENT.read(V05_INPUT))
        original = copy.deepcopy(manifest['installed_delta_preservation_checks'][0])
        identity = original['delta_file']
        delta = CURRENT.doc(identity['path'])
        indices = [int(p.split('/')[-1]) for p in original['selected_en_change_selectors']]
        paths = list(dict.fromkeys(delta['changes'][i].get('path', delta['changes'][i].get('target_path'))
                                   for i in indices))
        docs = [CURRENT.doc(p) for p in paths]
        root = CURRENT.doc(V05_ROOT)
        flat = {**identity, 'verified_installed_after_count': len(indices)}
        cases = []
        for field in original:
            row = copy.deepcopy(original)
            del row[field]
            cases.append(('missing_' + field, row))
        cases.extend([('nested_plus_flat_identity', {**original, **identity}),
                      ('nested_plus_flat_count', {**original, 'verified_installed_after_count': len(indices)}),
                      ('flat_without_delta_file', flat),
                      ('flat_with_descriptor', {**flat, 'delta_file': identity}),
                      ('flat_with_metadata', {**flat, 'delta_file': 'historical display label'})])
        for name, row in cases:
            result = evaluate(FIXED, CURRENT, V05_INPUT, '/installed_delta_preservation_checks', row,
                              paths, docs, root, len(indices), 'V05')
            with self.subTest(case=name):
                self.assertFalse(result['accepted'])
                self.assertEqual(result['message'], 'exact frozen nested retained row fields')
                self.assertEqual(result['verified_calls'], 0)
            BROKEN.append({'case': name, **result})

    def test_controlled_selector_truth_table_and_real_V05_valid_row_homology(self):
        function = next(n for n in ast.parse(R2.read_text()).body
                        if isinstance(n, ast.FunctionDef) and n.name == 'verify_retained_afters')
        assignment = next(n for n in ast.walk(function) if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'nested' for t in n.targets))
        expression = compile(ast.Expression(assignment.value), '<actual-r2-selector>', 'eval')
        for volume in ('V05', 'V03'):
            for index in (2, 1):
                for pointer in ('/installed_delta_preservation_checks', '/other'):
                    self.assertEqual(eval(expression, {'VOLUME_ID': volume, 'selection': {
                        'role_input_index': index, 'pointer': pointer}}),
                        volume == 'V05' and index == 2 and pointer == '/installed_delta_preservation_checks')
        # Valid real V05 rows remain on the same strict helper branch as r1.
        manifest = FIXED.js(CURRENT.read(V05_INPUT))
        self.assertEqual(len(manifest['installed_delta_preservation_checks']), 12)
        for row in manifest['installed_delta_preservation_checks']:
            self.assertIn('delta_file', row)
            self.assertEqual(FIRST.nested_retained_selection(row), FIXED.nested_retained_selection(row))


suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelectorRevisionTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert not Path(prefix).exists()
assert SHA(R1.read_bytes()) == '1e488329e277bf8b338721adb0811edf409e3430be21785189a4f8295347193e'
assert SHA(D056.read_bytes()) == 'd056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14'
assert not any(k in sys.modules for k in ('mainline_bridge', 'scoped_source', 'scripts.novel_pipeline'))
evidence = {'test_head': args.head, 'fresh_absent_pycache_prefix': prefix, 'never_created': True,
    'd056_sha256': SHA(D056.read_bytes()), 'r1_sha256': SHA(R1.read_bytes()), 'r2_sha256': SHA(R2.read_bytes()),
    'project_imports': False, 'source_corpus_reads': False, 'formal_prepare_QA_install': False,
    'six_review_regressions': RESULTS, 'controlled_nested_damage': BROKEN,
    'unittest_groups': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
    'r1_19_groups_reused_not_rerun': True}
(O / 'selector-evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in evidence.items() if k not in ('six_review_regressions', 'controlled_nested_damage')}, sort_keys=True))
raise SystemExit(0 if result.wasSuccessful() else 1)
