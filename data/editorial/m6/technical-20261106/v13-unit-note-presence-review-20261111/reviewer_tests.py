"""Independent bounded note-presence review, not a volume preparation.

One exact-HEAD target metadata pass and small in-memory synthetic documents.
No project pipeline, source reader, QA, real/synthetic prepare or writer runs.
The isolated apply slice observes fake staged/installed bytes only; it does not
call the real apply function or fabricate literary P/C/A evidence.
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
import time
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CANDIDATE = HERE.with_name('v13-unit-note-presence-candidate-20261111')
ACTIVE = REPO.parent / 'volume-scope-candidate-20261110/receive_volume.py'
HEAD = 'cd2c87203f8b46f1da775a4ac1ab866f24c46e4d'
UNITS = ['SU-%06d' % n for n in range(1992, 2080)]
PATHS = ['translation/en/units/' + u + '.json' for u in UNITS]
OBSERVED = json.loads((CANDIDATE / 'observed-note-presence.json').read_bytes())
METADATA = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old = load('independent_notes_old', ACTIVE)
new = load('independent_notes_new', CANDIDATE / 'receive_volume.py')
OLD_TEXT, NEW_TEXT = ACTIVE.read_text(), (CANDIDATE / 'receive_volume.py').read_text()
OLD_AST, NEW_AST = ast.parse(OLD_TEXT), ast.parse(NEW_TEXT)
OLD_FUNCS = {n.name: n for n in OLD_AST.body if isinstance(n, ast.FunctionDef)}
NEW_FUNCS = {n.name: n for n in NEW_AST.body if isinstance(n, ast.FunctionDef)}


def fake_context(reader, *, scope='TR-V13', volume='V13', fmt=None):
    """Synthetic globals only, never a real or approved reception contract."""
    reader.CONTRACT = {'format': fmt or reader.CONTRACT_FORMAT}
    reader.SCOPE_ID, reader.VOLUME_ID = scope, volume
    reader.UNIT_IDS, reader.UNIT_PATHS = UNITS[:], PATHS[:]
    reader.COUNTS = {'paragraphs': 88, 'present_segment_notes': 0}


def fake_documents():
    present = set(OBSERVED['present_unit_notes'])
    docs = []
    for i, u in enumerate(UNITS):
        d = {'source_unit_id': u, 'status': 'draft',
             'segments': [{'en': 'Synthetic only.', 'target_segment_id': u + '-T0001',
                           'source_paragraph_ids': [u + '-P0001']}]}
        if u in present:
            d['notes'] = '' if i == 0 else 'Synthetic ' + u + '\r\n中文 café'
        docs.append(d)
    return docs


class StripWiring(ast.NodeTransformer):
    def visit_Assign(self, node):
        if any(isinstance(t, ast.Name) and t.id == 'unit_note_baseline' for t in node.targets):
            return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        node = self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == 'unit_invariants':
            node.keywords = [kw for kw in node.keywords if kw.arg != 'note_baseline']
        return node


class Review(unittest.TestCase):
    def setUp(self):
        fake_context(old)
        fake_context(new)

    def test_01_exact_patch_and_all_unrelated_code_preserved(self):
        left, right = ACTIVE.read_bytes(), (CANDIDATE / 'receive_volume.py').read_bytes()
        patch = (CANDIDATE / 'candidate.patch').read_bytes()
        self.assertEqual((len(left), sha(left)),
                         (120197, 'c3107590ac9827f1a0f92a12a165f59128adcc6f6c6101e39543fb8c7ec01cef'))
        self.assertEqual((len(right), sha(right)),
                         (121624, 'd52aad98eddbfb014f515c29af35d7d525ff892acb3155a14058e1f8a8f0b1cd'))
        self.assertEqual((len(patch), sha(patch)),
                         (4018, 'c7c684a445e7845c4ef501273b6e14b6fa21c2b19d34bc7fb5dee6316adc051f'))
        generated = ''.join(difflib.unified_diff(left.decode().splitlines(True),
                              right.decode().splitlines(True),
                              fromfile='a/receive_volume.py', tofile='b/receive_volume.py')).encode()
        self.assertEqual(patch, generated)
        self.assertEqual((sum(x.startswith('+') and not x.startswith('+++') for x in patch.decode().splitlines()),
                          sum(x.startswith('-') and not x.startswith('---') for x in patch.decode().splitlines())), (27, 6))
        identity = json.loads((CANDIDATE / 'identity.json').read_bytes())
        self.assertEqual(len(identity['artifacts']), 10)
        for row in identity['artifacts']:
            raw = (REPO / row['path']).read_bytes()
            self.assertEqual((len(raw), sha(raw)), (row['bytes'], row['sha256']))
        modified = copy.deepcopy(NEW_AST)
        for i, node in enumerate(modified.body):
            if isinstance(node, ast.FunctionDef):
                if node.name == 'unit_invariants':
                    modified.body[i] = copy.deepcopy(OLD_FUNCS[node.name])
                elif node.name in ('prepare', 'apply'):
                    modified.body[i] = StripWiring().visit(node)
        self.assertEqual(ast.dump(OLD_AST), ast.dump(modified))
        subprocess.run(['patch', '--dry-run', '-p1', '--input', str(CANDIDATE / 'candidate.patch')],
                       cwd=ACTIVE.parent, capture_output=True, check=True)

    def test_02_exact_HEAD_actual_metadata_census_without_note_values(self):
        expressions = [HEAD + ':' + path for path in PATHS]
        raw = subprocess.check_output(['git', 'cat-file', '--batch'],
                                      input=('\n'.join(expressions) + '\n').encode(), cwd=REPO)
        stream = io.BytesIO(raw)
        present, missing, types, target_bytes, empty = [], [], {}, 0, 0
        for u in UNITS:
            header = stream.readline().decode().split()
            self.assertEqual(header[1], 'blob')
            size = int(header[2])
            payload = stream.read(size)
            self.assertEqual(stream.read(1), b'\n')
            doc = new.js(payload)
            target_bytes += size
            self.assertEqual(doc['source_unit_id'], u)
            if 'notes' in doc:
                present.append(u)
                name = type(doc['notes']).__name__
                types[name] = types.get(name, 0) + 1
                empty += doc['notes'] == ''
            else:
                missing.append(u)
        self.assertEqual(stream.read(), b'')
        self.assertEqual((len(present), len(missing), types), (53, 35, {'str': 53}))
        self.assertEqual(present, OBSERVED['present_unit_notes'])
        self.assertEqual(missing, OBSERVED['missing_unit_notes'])
        self.assertEqual(UNITS, OBSERVED['source_unit_ids'])
        METADATA.update(fixed_HEAD=HEAD, units=88, present=53, missing=35,
                        present_value_types=types, empty_present_values=empty,
                        selected_target_document_bytes_read=target_bytes,
                        actual_source_container_reads=0, note_values_saved=False)

    def test_03_full_string_scope_and_default_differentials(self):
        baseline = fake_documents()
        original = copy.deepcopy(baseline)
        new.unit_invariants(copy.deepcopy(baseline), note_baseline=baseline)
        self.assertEqual(baseline, original)
        missing = next(i for i, d in enumerate(baseline) if 'notes' not in d)
        mutations = []
        swapped = copy.deepcopy(baseline)
        swapped[1]['notes'], swapped[2]['notes'] = swapped[2]['notes'], swapped[1]['notes']
        mutations.append(('same-presence string relocation', swapped))
        decomposed = copy.deepcopy(baseline)
        decomposed[1]['notes'] = decomposed[1]['notes'].replace('é', 'e\u0301')
        mutations.append(('unicode normalization changes complete value', decomposed))
        added_empty = copy.deepcopy(baseline)
        added_empty[missing]['notes'] = ''
        mutations.append(('missing is not empty', added_empty))
        dropped_empty = copy.deepcopy(baseline)
        del dropped_empty[0]['notes']
        mutations.append(('empty remains present', dropped_empty))
        for label, docs in mutations:
            with self.subTest(mutation=label):
                with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
                    new.unit_invariants(docs, note_baseline=baseline)
        for label, supplied in (('short', baseline[:-1]), ('reordered', baseline[::-1])):
            with self.subTest(baseline=label):
                with self.assertRaisesRegex(RuntimeError, 'ordered complete V13'):
                    new.unit_invariants(baseline, note_baseline=supplied)
        for reader in (old, new):
            with self.assertRaisesRegex(RuntimeError, 'complete unit notes'):
                reader.unit_invariants(baseline)
        for label, context in (('other ordinary scope', {'scope': 'TR-V08', 'volume': 'V08'}),
                               ('narrow format', {'fmt': new.NARROW_CONTRACT_FORMAT})):
            with self.subTest(ineligible=label):
                fake_context(new, **context)
                with self.assertRaisesRegex(RuntimeError, 'only for exact whole V13'):
                    new.unit_invariants(baseline, note_baseline=baseline)
        fake_context(new)
        null = copy.deepcopy(baseline)
        null[0]['notes'] = None
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            new.unit_invariants(null, note_baseline=null)

    def test_04_apply_baseline_capture_and_real_callback_read_shape_in_memory(self):
        fn = NEW_FUNCS['apply']
        capture = next(n for n in fn.body if isinstance(n, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == 'unit_note_baseline' for t in n.targets))
        staged = next(n for n in fn.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'staged_docs' for t in n.targets))
        check = fn.body[fn.body.index(staged) + 1]
        callback = next(n for n in fn.body if isinstance(n, ast.FunctionDef)
                        and n.name == 'verify_exact_install')
        install = next(n for n in fn.body if isinstance(n, ast.Try))
        self.assertLess(fn.body.index(capture), fn.body.index(staged))
        self.assertLess(fn.body.index(staged), fn.body.index(install))
        self.assertEqual(ast.unparse(capture.value),
                         "[snapshot.doc(path) for path in UNIT_PATHS] if SCOPE_ID == 'TR-V13' else None")
        writes = [n for n in ast.walk(fn) if isinstance(n, ast.Name)
                  and n.id == 'unit_note_baseline' and isinstance(n.ctx, ast.Store)]
        self.assertEqual(len(writes), 1)
        baseline = fake_documents()
        installed = copy.deepcopy(baseline)
        for doc in installed:
            doc['status'] = 'approved'
        current = {path: json.dumps(doc, ensure_ascii=False).encode()
                   for path, doc in zip(PATHS, installed)}

        class FakeSnapshot:
            reads = []
            docs = copy.deepcopy(baseline)
            def doc(self, path):
                self.reads.append(path)
                return copy.deepcopy(self.docs[PATHS.index(path)])

        class FakeFile:
            def __init__(self, path):
                self.path = path
            def read_bytes(self):
                return current[self.path]

        snapshot = FakeSnapshot()
        # Exact AST observations only. The complete callback's payload, subject,
        # receipt, source and other checks are statically unchanged, not run.
        note_callback = copy.deepcopy(callback)
        self.assertIsInstance(note_callback.body[0], ast.For)
        note_callback.body = note_callback.body[1:3]
        mini = ast.FunctionDef(name='_isolated_apply_note_observation',
            args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]),
            body=[copy.deepcopy(capture), copy.deepcopy(staged), copy.deepcopy(check), note_callback,
                  ast.parse('return verify_exact_install, unit_note_baseline').body[0]],
            decorator_list=[])
        namespace = dict(snapshot=snapshot, UNIT_PATHS=PATHS, SCOPE_ID='TR-V13',
                         unit_invariants=new.unit_invariants, js=new.js,
                         payloads=current.copy(), repo=None, live=lambda repo, rel: FakeFile(rel))
        # Staging indexes payloads by live() keys, so use path strings for that
        # expression and a dedicated fake-read path in the extracted callback.
        namespace['live'] = lambda repo, rel: rel
        for n in ast.walk(note_callback):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'live':
                n.func.id = 'installed_live'
        namespace['installed_live'] = lambda repo, rel: FakeFile(rel)
        module = ast.Module(body=[mini], type_ignores=[])
        exec(compile(ast.fix_missing_locations(module), '<isolated-fake-apply-notes>', 'exec'), namespace)
        verify, captured = namespace['_isolated_apply_note_observation']()
        self.assertIn('unit_note_baseline', verify.__code__.co_freevars)
        self.assertEqual(snapshot.reads, PATHS)
        self.assertEqual(captured, baseline)
        verify()
        # Change fake post-install bytes and even the fake Snapshot backing data.
        # The captured pre-install list must still reject this complete-string drift.
        bad = copy.deepcopy(installed[1])
        bad['notes'] = bad['notes'].replace('\r\n', '\n')
        current[PATHS[1]] = json.dumps(bad, ensure_ascii=False).encode()
        snapshot.docs[1] = copy.deepcopy(bad)
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            verify()
        self.assertEqual(snapshot.reads, PATHS)
        self.assertEqual(captured, baseline)


class Result(unittest.TextTestResult):
    subcases = 0
    def addSubTest(self, test, subtest, err):
        self.subcases += 1
        super().addSubTest(test, subtest, err)


if __name__ == '__main__':
    start, stream = time.monotonic(), io.StringIO()
    before = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO).decode().strip()
    # Parent confirmed normal concurrent HEAD movement. Real metadata still
    # comes only from the exact assigned Git revision; code identities are
    # checked independently. Do not replay history or re-run prior checks.
    if subprocess.check_output(['git', 'cat-file', '-t', HEAD], cwd=REPO).strip() != b'commit':
        raise RuntimeError('Assigned exact Git revision is unavailable')
    result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=Result).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Review))
    summary = {'reviewer_task_id': '/root/continue_m6_correction/review_v13_anchor_compatibility',
               'fixed_HEAD': HEAD, 'observed_HEAD_before': before,
               'observed_HEAD_after': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO).decode().strip(),
               'tests': result.testsRun, 'subcases': result.subcases,
               'failures': len(result.failures), 'errors': len(result.errors),
               'passed': result.wasSuccessful(), 'run_count': 1,
               'elapsed_seconds': time.monotonic() - start, 'actual_metadata': METADATA,
               'real_prepare_calls': 0, 'synthetic_prepare_calls': 0,
               'real_or_synthetic_apply_calls': 0, 'actual_source_container_reads': 0,
               'QA_calls': 0, 'formal_writes': 0,
               'not_run': ['author 9-method group', 'flat-anchor tests', 'old suites',
                           'real source', 'pipeline', 'prepare', 'apply', 'QA', 'native',
                           'cold', 'sourcehash', 'replay', 'installation', 'commit', 'upload']}
    (HERE / 'review-test-results.json').write_text(json.dumps(summary, indent=2) + '\n')
    (HERE / 'review-test-results.txt').write_text(stream.getvalue())
    print(json.dumps(summary, indent=2))
    print(stream.getvalue())
    raise SystemExit(0 if result.wasSuccessful() else 1)
