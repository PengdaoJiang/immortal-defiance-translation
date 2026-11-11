"""One bounded differential note-presence run, with synthetic documents only.

Loads only the two receiver source files and the previously observed 88-ID note
census. Does not load project pipelines, prepare real/synthetic volumes, read
source containers, run QA, stage payloads or exercise a real writer.
"""
import ast
import copy
import importlib.util
import io
import json
import pathlib
import sys
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
BASELINE = REPO.parent / 'volume-scope-candidate-20261110/receive_volume.py'
OBSERVED = json.loads((HERE / 'observed-note-presence.json').read_text())


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old = load('note_presence_old_receiver', BASELINE)
new = load('note_presence_candidate_receiver', HERE / 'receive_volume.py')
OLD_TEXT = BASELINE.read_text()
NEW_TEXT = (HERE / 'receive_volume.py').read_text()
OLD_AST, NEW_AST = ast.parse(OLD_TEXT), ast.parse(NEW_TEXT)
OLD_FUNCS = {n.name: n for n in OLD_AST.body if isinstance(n, ast.FunctionDef)}
NEW_FUNCS = {n.name: n for n in NEW_AST.body if isinstance(n, ast.FunctionDef)}


def contract(volume='V13', units=None):
    units = units or OBSERVED['source_unit_ids']
    row = lambda path: {'path': path, 'bytes': 1, 'sha256': 'a' * 64, 'git_blob': 'b' * 40}
    return {'format': new.CONTRACT_FORMAT, 'formal_writer_task_id': new.WRITER,
        'head': 'c' * 40, 'pipeline_code': {'scripts_tree': 'd' * 40,
            'source_files': 1, 'source_bytes': 1},
        'scope': {'scope_id': 'TR-' + volume, 'kind': 'volume', 'volume_id': volume,
                  'source_unit_ids': list(units)},
        'counts': {'units': len(units), 'paragraphs': len(units), 'changed_en': 1,
            'changed_unit_files': 1, 'present_segment_notes': 1,
            'missing_segment_notes': len(units) - 1, 'retained_installed_afters': 0},
        'base_subject_sha256': 'A' * 64, 'final_subject_sha256': 'B' * 64,
        'roles': [{'task_id': '/root/synthetic_note_' + role,
            'output_lock': row('data/synthetic/' + role + '/output-locks.json'),
            'input_lock': row('data/synthetic/' + role + '/input-locks.json')}
            for role in ('p', 'c', 'a')],
        'receipt_ids': ['RCP-20260101-0101', 'RCP-20260101-0102', 'RCP-20260101-0103'],
        'created_at': '2026-01-01T00:00:00Z', 'contexts': ['full-context'] * 3,
        'stage_notes': 'Synthetic notes fixture only.', 'receipt_notes': ['Synthetic role.'] * 3,
        'retained_selection': {'role_input_index': 0, 'pointer': '/retained'},
        'superseded_afters': []}


def documents(units=None, all_present=False):
    units = units or OBSERVED['source_unit_ids']
    result = []
    for index, unit in enumerate(units):
        segment = {'target_segment_id': unit + '-T0001',
            'source_paragraph_ids': [unit + '-P0001'], 'en': 'Synthetic old.'}
        if index == 0:
            segment['notes'] = 'Synthetic retained segment note.'
        doc = {'source_unit_id': unit, 'status': 'draft', 'segments': [segment]}
        if all_present or unit in OBSERVED['present_unit_notes']:
            doc['notes'] = '' if index == 0 else 'Synthetic complete note ' + unit + '\n保留。'
        result.append(doc)
    return result


def configure_both(c):
    old.configure(copy.deepcopy(c))
    new.configure(copy.deepcopy(c))


def evaluate(node, namespace):
    module = ast.Module(body=[copy.deepcopy(node)], type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), '<isolated-note-wiring>', 'exec'), namespace)


def assignment(function):
    return next(n for n in ast.walk(NEW_FUNCS[function]) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'unit_note_baseline' for t in n.targets))


def calls(function):
    return [n for n in ast.walk(NEW_FUNCS[function]) if isinstance(n, ast.Expr)
            and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
            and n.value.func.id == 'unit_invariants']


class FocusedTests(unittest.TestCase):
    def setUp(self):
        configure_both(contract())
        self.base = documents()

    def test_01_exact_observed_53_35_shape_and_readonly_comparison(self):
        self.assertEqual(OBSERVED['source_unit_ids'], ['SU-%06d' % n for n in range(1992, 2080)])
        self.assertEqual((len(OBSERVED['present_unit_notes']), len(OBSERVED['missing_unit_notes'])), (53, 35))
        self.assertEqual(set(OBSERVED['present_unit_notes']) | set(OBSERVED['missing_unit_notes']),
                         set(OBSERVED['source_unit_ids']))
        self.assertTrue(set(OBSERVED['present_unit_notes']).isdisjoint(OBSERVED['missing_unit_notes']))
        self.assertEqual(OBSERVED['present_value_types'], {'str': 53})
        before = copy.deepcopy(self.base)
        with self.assertRaisesRegex(RuntimeError, 'complete unit notes'):
            old.unit_invariants(self.base)
        with self.assertRaisesRegex(RuntimeError, 'complete unit notes'):
            new.unit_invariants(self.base)  # No implicit relaxation without a baseline.
        new.unit_invariants(copy.deepcopy(self.base), note_baseline=self.base)
        self.assertEqual(self.base, before)
        self.assertEqual(sum('notes' in d for d in self.base), 53)
        self.assertIn('notes', self.base[0])
        self.assertEqual(self.base[0]['notes'], '')

    def test_02_added_dropped_changed_and_count_preserving_note_swap_rejected(self):
        present = next(i for i, d in enumerate(self.base) if 'notes' in d)
        missing = next(i for i, d in enumerate(self.base) if 'notes' not in d)
        variants = ('drop', 'add-empty', 'add-null', 'add-string', 'change', 'wrong-type', 'swap')
        for variant in variants:
            with self.subTest(note_mutation=variant):
                docs = copy.deepcopy(self.base)
                if variant in ('drop', 'swap'):
                    del docs[present]['notes']
                if variant in ('add-empty', 'swap'):
                    docs[missing]['notes'] = ''
                elif variant == 'add-null':
                    docs[missing]['notes'] = None
                elif variant == 'add-string':
                    docs[missing]['notes'] = 'new'
                elif variant == 'change':
                    docs[present]['notes'] = 'changed\ncomplete value'
                elif variant == 'wrong-type':
                    docs[present]['notes'] = False
                with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
                    new.unit_invariants(docs, note_baseline=self.base)

    def test_03_wrong_document_or_baseline_order_count_and_types_rejected(self):
        for label, docs in (('order', self.base[::-1]), ('count', self.base[:-1]),
                            ('duplicate', self.base[:-1] + [self.base[0]])):
            with self.subTest(documents=label):
                with self.assertRaisesRegex(RuntimeError, 'ordered exact target IDs'):
                    new.unit_invariants(docs, note_baseline=self.base)
        for label, baseline in (('order', self.base[::-1]), ('count', self.base[:-1]),
                                ('tuple', tuple(self.base)), ('non-dict', [None] * 88)):
            with self.subTest(baseline=label):
                with self.assertRaisesRegex(RuntimeError, 'ordered complete V13'):
                    new.unit_invariants(self.base, note_baseline=baseline)
        malformed = copy.deepcopy(self.base)
        malformed[0]['notes'] = None
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            new.unit_invariants(malformed, note_baseline=malformed)

    def test_04_segment_counts_and_note_census_unchanged(self):
        for variant in ('segment-add', 'segment-note-add', 'segment-note-drop'):
            with self.subTest(segment_mutation=variant):
                docs = copy.deepcopy(self.base)
                if variant == 'segment-add':
                    docs[0]['segments'].append(copy.deepcopy(docs[0]['segments'][0]))
                elif variant == 'segment-note-add':
                    docs[1]['segments'][0]['notes'] = 'added'
                else:
                    del docs[0]['segments'][0]['notes']
                for reader in (old, new):
                    with self.assertRaisesRegex(RuntimeError, 'segment count|segment note presence'):
                        if reader is new:
                            reader.unit_invariants(docs, note_baseline=self.base)
                        else:
                            reader.unit_invariants(docs)

    def test_05_ordinary_and_V07_default_all_present_behavior_unchanged(self):
        for volume in ('V02', 'V07', 'V08'):
            with self.subTest(default_volume=volume):
                units = ['SU-000101', 'SU-000102', 'SU-000103']
                configure_both(contract(volume, units))
                docs = documents(units, all_present=True)
                self.assertEqual(old.unit_invariants(docs), new.unit_invariants(docs))
                with self.assertRaisesRegex(RuntimeError, 'only for exact whole V13'):
                    new.unit_invariants(docs, note_baseline=docs)
                del docs[-1]['notes']
                for reader in (old, new):
                    with self.assertRaisesRegex(RuntimeError, 'complete unit notes'):
                        reader.unit_invariants(docs)
        configure_both(contract())
        with mock.patch.object(new, 'CONTRACT', {'format': new.NARROW_CONTRACT_FORMAT}):
            with self.assertRaisesRegex(RuntimeError, 'only for exact whole V13'):
                new.unit_invariants(self.base, note_baseline=self.base)
        with mock.patch.object(new, 'UNIT_IDS', OBSERVED['source_unit_ids'][:-1]), \
                mock.patch.dict(new.COUNTS, units=87, paragraphs=87):
            with self.assertRaisesRegex(RuntimeError, 'only for exact whole V13'):
                new.unit_invariants(self.base[:-1], note_baseline=self.base[:-1])

    def test_06_unchanged_functions_and_narrow_paths_exact(self):
        self.assertEqual(set(OLD_FUNCS), set(NEW_FUNCS))
        changed = {name for name in OLD_FUNCS if ast.get_source_segment(OLD_TEXT, OLD_FUNCS[name]) !=
                   ast.get_source_segment(NEW_TEXT, NEW_FUNCS[name])}
        self.assertEqual(changed, {'unit_invariants', 'prepare', 'apply'})
        self.assertTrue({'configure', 'configure_narrow', 'narrow_prestate', 'prepare_narrow',
                         'apply_narrow', 'census', 'check_guards'} <= set(OLD_FUNCS) - changed)
        self.assertEqual(ast.dump(OLD_FUNCS['unit_invariants'].body[-1]),
                         ast.dump(NEW_FUNCS['unit_invariants'].body[4].body[0]))
        for before, after in zip(OLD_FUNCS['unit_invariants'].body[:4], NEW_FUNCS['unit_invariants'].body[:4]):
            self.assertEqual(ast.dump(before), ast.dump(after))

    def test_07_prepare_apply_other_logic_exact_after_removing_note_wiring(self):
        class RemoveNoteWiring(ast.NodeTransformer):
            def visit_Assign(self, node):
                if any(isinstance(t, ast.Name) and t.id == 'unit_note_baseline' for t in node.targets):
                    return None
                return self.generic_visit(node)
            def visit_Call(self, node):
                node = self.generic_visit(node)
                if isinstance(node.func, ast.Name) and node.func.id == 'unit_invariants':
                    node.keywords = [kw for kw in node.keywords if kw.arg != 'note_baseline']
                return node
        for name in ('prepare', 'apply'):
            with self.subTest(unchanged_remainder=name):
                stripped = RemoveNoteWiring().visit(copy.deepcopy(NEW_FUNCS[name]))
                self.assertEqual(ast.dump(OLD_FUNCS[name]), ast.dump(stripped))

    def test_08_isolated_prepare_and_apply_call_wiring_uses_preinstall_snapshot(self):
        namespace = {'bases': self.base, 'literary': copy.deepcopy(self.base),
                     'SCOPE_ID': new.SCOPE_ID, 'unit_invariants': new.unit_invariants}
        evaluate(assignment('prepare'), namespace)
        self.assertIs(namespace['unit_note_baseline'], self.base)
        for call in calls('prepare'):
            evaluate(call, namespace)
        namespace['literary'][17]['notes'] = 'must remain absent'
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            evaluate(calls('prepare')[1], namespace)
        class Snapshot:
            def __init__(self, docs):
                self.docs = dict(zip(new.UNIT_PATHS, copy.deepcopy(docs)))
                self.reads = []
            def doc(self, path):
                self.reads.append(path)
                return copy.deepcopy(self.docs[path])
        snapshot = Snapshot(self.base)
        namespace = {'snapshot': snapshot, 'UNIT_PATHS': new.UNIT_PATHS, 'SCOPE_ID': new.SCOPE_ID,
                     'staged_docs': copy.deepcopy(self.base), 'installed_docs': copy.deepcopy(self.base),
                     'unit_invariants': new.unit_invariants}
        evaluate(assignment('apply'), namespace)
        self.assertEqual(snapshot.reads, new.UNIT_PATHS)
        self.assertIsNot(namespace['unit_note_baseline'], namespace['staged_docs'])
        for call in calls('apply'):
            evaluate(call, namespace)
        namespace['staged_docs'][17]['notes'] = ''
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            evaluate(calls('apply')[0], namespace)
        namespace['installed_docs'][0]['notes'] = 'changed after install'
        with self.assertRaisesRegex(RuntimeError, 'unit note value/presence'):
            evaluate(calls('apply')[1], namespace)
        self.assertEqual(snapshot.reads, new.UNIT_PATHS)  # Reuses captured pre-install baseline.

    def test_09_complete_document_census_and_lifecycle_inversion_still_preserve_notes(self):
        literary = copy.deepcopy(self.base)
        literary[0]['segments'][0]['en'] = 'Synthetic accepted.'
        left, right = self.base[0]['segments'][0], literary[0]['segments'][0]
        change = {'path': new.UNIT_PATHS[0], 'pointer': '/segments/0/en', 'field_kind': 'en',
            'operation': 'replace', 'before_present': True, 'after_present': True,
            'before_sha256': new.sha(left['en'].encode()), 'after_sha256': new.sha(right['en'].encode()),
            'target': left['target_segment_id'], 'source_ids': left['source_paragraph_ids']}
        patches = {new.UNIT_PATHS[0]: b'synthetic payload marker; census checks key set only'}
        for reader in (old, new):
            reader.census(self.base, literary, [change], patches)
            altered = copy.deepcopy(literary)
            altered[17]['notes'] = None
            with self.assertRaisesRegex(RuntimeError, 'unit changed outside accepted en'):
                reader.census(self.base, altered, [change], patches)
        loop = next(n for n in OLD_FUNCS['prepare'].body if isinstance(n, ast.For)
                    and ast.unparse(n.target) == '(old, new)')
        final = copy.deepcopy(literary)
        namespace = {'literary': literary, 'final': final, 'copy': copy, 'need': new.need}
        evaluate(loop, namespace)
        self.assertTrue(all(d['status'] == 'approved' for d in final))
        new.unit_invariants(final, note_baseline=self.base)
        final[17]['notes'] = ''
        with self.assertRaisesRegex(RuntimeError, 'lifecycle install changed more'):
            evaluate(loop, namespace)


class CountResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.subcases = 0
    def addSubTest(self, test, subtest, err):
        self.subcases += 1
        super().addSubTest(test, subtest, err)


if __name__ == '__main__':
    stream = io.StringIO()
    started = time.monotonic()
    result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=CountResult).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(FocusedTests))
    (HERE / 'test-results.txt').write_text(stream.getvalue())
    report = {'author_task_id': '/root/continue_m6_correction/prepare_v13_anchor_compatibility',
        'tests': result.testsRun, 'subcases': result.subcases, 'failures': len(result.failures),
        'errors': len(result.errors), 'passed': result.wasSuccessful(), 'run_count': 1,
        'elapsed_seconds': time.monotonic() - started,
        'scope': '53/35 synthetic note-presence fixture, exact existing-function differential, isolated AST call wiring',
        'actual_note_census_reused': True, 'actual_prepare_calls': 0, 'synthetic_prepare_calls': 0,
        'this_candidate_source_container_reads': 0,
        'prior_real_V13_preflight_source_read_acknowledged': True,
        'QA_calls': 0, 'formal_writes': 0,
        'not_run': ['flat 82 cases', 'old full suite', 'real prepare', 'project pipeline', 'source reader',
                    'QA', 'native', 'cold/sourcehash', 'install', 'commit', 'upload']}
    (HERE / 'test-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not result.wasSuccessful():
        print(stream.getvalue())
        raise SystemExit(1)
