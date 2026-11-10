#!/usr/bin/env python3
"""Pure retained-reader tests against frozen Git originals and bounded source.

No prepare, QA, receipt generation, new C/A, Git/index write or installation.
Corruption cases alter only in-memory arguments. The minimal helper globals are
not a reception contract and are never serialized or used for formal reception.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import unittest

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', required=True, type=Path)
parser.add_argument('--head', required=True)
parser.add_argument('--receiver', required=True, type=Path)
parser.add_argument('--baseline', required=True, type=Path)
args = parser.parse_args()
REPO = args.repo.resolve(strict=True)
OLD_SHA = 'd056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14'
CODE = {'scripts_tree': '27bedb90f2e8f0338699c17183c6e5a59a96cc15',
        'source_files': 76, 'source_bytes': 3111377}
INDEX = REPO.parent / 'pinned-source-index-v2.json'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
A_INPUT = 'data/editorial/m6/v05/volume-adjudication-20261110/input-locks.json'
A_ROOT = 'data/editorial/m6/v05/volume-adjudication-20261110/output-locks.json'
A_TEXT = 'data/editorial/m6/v05/volume-adjudication-20261110/adjudication.md'
A_INPUT_SHA = 'd5aeb485f72b65d9f4cac34636031cf70af4f1980b69edd0a05c45cbc26f6235'
A_ROOT_SHA = 'eb66f2601c260b89b99494c93b7b01736ed8736c740a9fed14589dc64280837d'
P_DELTA = 'data/editorial/m6/v05/volume-producer-20261110/changes.json'
ABSENT = object()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


assert hashlib.sha256(args.baseline.read_bytes()).hexdigest() == OLD_SHA
receiver = load('retained_successor', args.receiver)
baseline = load('retained_baseline', args.baseline)
# No project import occurs until the unchanged receiver admission checks pass.
receiver.require_fresh_external_pycache(REPO)
receiver.bootstrap_code(REPO, args.head, CODE)
sys.path[:0] = [str(REPO), str(REPO / 'scripts' / 'optimized_translation')]
import mainline_bridge as bridge
import scoped_source
assert Path(bridge.__file__).resolve() == REPO / 'scripts/optimized_translation/mainline_bridge.py'
assert Path(scoped_source.__file__).resolve() == REPO / 'scripts/optimized_translation/scoped_source.py'
SNAPSHOT = bridge.Snapshot(REPO, args.head, INDEX, INDEX_SHA)
assert len(INDEX.read_bytes()) == 539241
assert hashlib.sha256(SNAPSHOT.read(A_ROOT)).hexdigest() == A_ROOT_SHA
assert len(SNAPSHOT.read(A_ROOT)) == 9962
assert hashlib.sha256(SNAPSHOT.read(A_INPUT)).hexdigest() == A_INPUT_SHA
AROOT = SNAPSHOT.doc(A_ROOT)
for row in AROOT['outputs']:
    SNAPSHOT.verify(row)
AINPUT = SNAPSHOT.doc(A_INPUT)
ROWS = AINPUT['installed_delta_preservation_checks']
UNITS = AROOT['scope']['source_unit_ids']
PATHS = ['translation/en/units/' + u + '.json' for u in UNITS]
receiver.UNIT_PATHS = list(PATHS)
BASES = [SNAPSHOT.doc(p) for p in PATHS]
LITERARY = copy.deepcopy(BASES)
SOURCE = scoped_source.read(SNAPSHOT, INDEX, INDEX_SHA, UNITS)
BY_SOURCE = {p['paragraph_id']: p for p in SOURCE['paragraphs']}
assert len(SOURCE['paragraphs']) == 4267
P_IDENTITY = AROOT['candidate']['components'][0]['change_file']
SNAPSHOT.verify(P_IDENTITY)
P_CHANGES = SNAPSHOT.doc(P_DELTA)['changes']
assert AROOT['candidate']['components'][0]['accepted_change_pointers'] == [
    '/changes/%d' % i for i in range(68)]
CHANGES = []
for i, change in enumerate(P_CHANGES):
    path, pointer, segment = receiver.retained_address(change, BASES)
    old = BASES[PATHS.index(path)]['segments'][segment]
    assert old['en'] == change['before']
    assert old['target_segment_id'] == change['target_segment_id']
    assert change['before_utf8_sha256'] == receiver.sha(change['before'].encode())
    assert change['after_utf8_sha256'] == receiver.sha(change['after'].encode())
    source = BY_SOURCE[change['source_paragraph_ids'][0]]
    assert source['zh_critical'] == change['zh_critical']
    assert source['critical_sha256'] == change['source_anchors'][0]['critical_sha256']
    LITERARY[PATHS.index(path)]['segments'][segment]['en'] = change['after']
    CHANGES.append({'path': path, 'pointer': pointer, 'target': change['target_segment_id'],
        'source_ids': change['source_paragraph_ids'], 'before_sha256': change['before_utf8_sha256'],
        'after_sha256': change['after_utf8_sha256'], 'delta_path': P_DELTA, 'delta_pointer': '/changes/%d' % i})
TEXT = SNAPSHOT.read(A_TEXT).decode()
SUPERSESSIONS = []
for row in ROWS:
    SNAPSHOT.verify(row['delta_file'])
    for item in row['superseded_original_afters']:
        anchor = item['adjudication_section'].split('#')[1]
        start = TEXT.index('<a id="' + anchor + '"></a>')
        end = TEXT.find('<a id="', start + 1)
        if end == -1:
            end = TEXT.index('## 5.', start)
        SUPERSESSIONS.append({'delta_path': row['delta_file']['path'],
            'change_index': int(item['prior_change_selector'].rsplit('/', 1)[1]),
            'a_output_path': A_TEXT, 'excerpt': TEXT[start:end].strip()})
assert len(SUPERSESSIONS) == 4
print(json.dumps({'test_head': args.head, 'pipeline': CODE, 'source_index_sha256': INDEX_SHA,
    'source_scoped_read_bytes': SOURCE['read_bytes'], 'source_paragraphs': 4267,
    'receiver_sha256': receiver.sha(args.receiver.read_bytes()), 'baseline_sha256': OLD_SHA,
    'a_root_sha256': A_ROOT_SHA, 'a_input_sha256': A_INPUT_SHA,
    'side_effects': 'No reception prepare, QA, install, Git/index or frozen-domain write.'}, sort_keys=True), flush=True)


class ManifestView:
    """Only corruption tests replace an already-authenticated manifest in memory."""
    def __init__(self, snapshot, docs):
        self.snapshot, self.docs = snapshot, docs
    def doc(self, path):
        return self.docs[path] if path in self.docs else self.snapshot.doc(path)
    def __getattr__(self, name):
        return getattr(self.snapshot, name)


def state(module, rows=ROWS, supersessions=SUPERSESSIONS, count=89, paths=PATHS,
          volume='V05', input_path=A_INPUT, pointer='/installed_delta_preservation_checks'):
    module.UNIT_PATHS = list(paths)
    module.VOLUME_ID = volume
    module.ROLE_INPUT_PATHS = [None, None, input_path]
    module.COUNTS = {'retained_installed_afters': count}
    module.CONTRACT = {'retained_selection': {'role_input_index': 2, 'pointer': pointer},
                       'superseded_afters': copy.deepcopy(supersessions)}
    return ManifestView(SNAPSHOT, {input_path: {'installed_delta_preservation_checks': rows}})


def run(rows=ROWS, supersessions=SUPERSESSIONS, count=89, bases=BASES, literary=LITERARY,
        changes=CHANGES, aroot=AROOT, module=receiver, docs=None):
    snapshot = state(module, rows, supersessions, count)
    if docs:
        snapshot.docs.update(docs)
    return module.verify_retained_afters(snapshot, REPO, bases, literary, changes, aroot)


class RetainedFormatTests(unittest.TestCase):
    def setUp(self):
        state(receiver)

    def reject(self, **kwargs):
        with self.assertRaises((RuntimeError, ValueError, KeyError, IndexError, TypeError)):
            run(**kwargs)

    def changed_row(self, index, key, value):
        rows = copy.deepcopy(ROWS)
        if value is ABSENT:
            del rows[index][key]
        else:
            rows[index][key] = value
        return rows

    def test_actual_twelve_rows_89_unique_85_unchanged_four_successors_and_joint(self):
        paths = run()
        self.assertEqual(set(paths), {row['delta_file']['path'] for row in ROWS} | {A_TEXT})
        self.assertEqual(len(paths), 13)
        self.assertEqual(sum(r['selected_en_change_count'] for r in ROWS), 89)
        self.assertEqual(sum(r['retained_original_after_count'] for r in ROWS), 85)
        self.assertEqual(sum(len(r['superseded_original_afters']) for r in ROWS), 4)
        self.assertEqual(sum(len(r['joint_retained_en_notes']) for r in ROWS), 1)
        self.assertEqual(ROWS[4]['selected_en_change_selectors'], [])
        note = BASES[PATHS.index('translation/en/units/SU-000408.json')]['segments'][53]['notes']
        self.assertEqual(len(note.encode()), 730)
        self.assertEqual(receiver.sha(note.encode()), 'a26fb9de069b486d080ac00c54f11653579744aaa666c4f9e34ec40a1ca3ba34')

    def test_each_actual_row_individually(self):
        for row in ROWS:
            with self.subTest(path=row['delta_file']['path']):
                identity, indices, retained, replacements, joint = receiver.nested_retained_selection(row)
                self.assertEqual(identity, row['delta_file'])
                self.assertEqual(len(indices), row['selected_en_change_count'])
                self.assertEqual(len(retained), row['retained_original_after_count'])
                joint_seen = set()
                receiver.verify_joint_retention(SNAPSHOT.doc(identity['path']), joint,
                    BASES, LITERARY, indices, joint_seen)
                self.assertEqual(len(joint_seen), len(joint))

    def test_all_selected_frozen_role_and_delta_working_bytes_unchanged(self):
        roots = [A_ROOT] + [AROOT['candidate']['components'][0][name]['path']
                           for name in ('producer_output_lock', 'counter_output_lock')]
        paths = {r['delta_file']['path'] for r in ROWS}
        for path in roots:
            paths.add(path)
            root = SNAPSHOT.doc(path)
            for row in root.get('outputs', root.get('files', [])):
                SNAPSHOT.verify(row)
                paths.add(row['path'])
        for path in paths:
            self.assertEqual((REPO / path).read_bytes(), SNAPSHOT.read(path), path)
        self.assertEqual(len(paths), 25)

    def test_old_receiver_reproduces_exact_schema_blocker(self):
        with self.assertRaisesRegex(RuntimeError, 'retained exact delta row'):
            run(module=baseline)

    def test_no_original_functions_except_retained_reader_changed(self):
        old = ast.parse(args.baseline.read_bytes())
        new = ast.parse(args.receiver.read_bytes())
        original = {n.name: ast.dump(n) for n in old.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        successor = {n.name: ast.dump(n) for n in new.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        for name in original:
            if name != 'verify_retained_afters':
                self.assertEqual(original[name], successor[name], name)
        self.assertEqual(set(successor) - set(original),
            {'nested_retained_selection', 'verify_joint_retention', 'verify_nested_successor'})
        old_other = [ast.dump(n) for n in old.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        new_other = [ast.dump(n) for n in new.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        self.assertEqual(old_other, new_other)

    def test_all_nested_fields_required_and_unknown_or_flat_aliases_rejected(self):
        for i, row in enumerate(ROWS):
            for key in row:
                with self.subTest(row=i, missing=key):
                    self.reject(rows=self.changed_row(i, key, ABSENT))
        for key in ('path', 'bytes', 'sha256', 'selected_array_indices', 'array_locator',
                    'verified_installed_after_count', 'extra'):
            self.reject(rows=self.changed_row(0, key, ROWS[0]['delta_file'].get(key, 0)))
        for value in (None, [], 'wrong', {}):
            self.reject(rows=self.changed_row(0, 'delta_file', value))
        for key in ROWS[0]['delta_file']:
            for value in (ABSENT, None, True, 1.5, 'wrong'):
                rows = copy.deepcopy(ROWS)
                if value is ABSENT:
                    del rows[0]['delta_file'][key]
                else:
                    rows[0]['delta_file'][key] = value
                self.reject(rows=rows)

    def test_exact_delta_identity_no_substitute(self):
        for key, value in (('bytes', ROWS[0]['delta_file']['bytes'] + 1), ('sha256', '0' * 64),
                ('path', ROWS[1]['delta_file']['path']), ('path', '../outside.json'),
                ('path', '/absolute.json'), ('git_blob', '0' * 40)):
            rows = copy.deepcopy(ROWS)
            rows[0]['delta_file'][key] = value
            self.reject(rows=rows)

    def test_strict_counts_and_canonical_unique_selectors(self):
        for key in ('selected_en_change_count', 'original_after_matches_installed_count',
                    'retained_original_after_count'):
            for value in (-1, True, 5.0, '5', 0, 4, 6, None):
                self.reject(rows=self.changed_row(0, key, value))
        for key in ('selected_en_change_selectors', 'retained_original_after_selectors'):
            for value in (None, {}, '', [0], ['/changes/00'], ['/changes/+0'], ['/changes/-1'],
                    ['/changes/0/after'], ['/changes/~00'], ['/changes/0/'], ['/changes/999999'],
                    ['/changes/0'] * 5, ROWS[0][key][:-1]):
                self.reject(rows=self.changed_row(0, key, value))
        # Contradictory classification with individually matching count fields.
        rows = copy.deepcopy(ROWS)
        rows[7]['retained_original_after_selectors'].append('/changes/7')
        rows[7]['retained_original_after_count'] += 1
        self.reject(rows=rows)
        rows = copy.deepcopy(ROWS)
        rows[7]['superseded_original_afters'].pop()
        self.reject(rows=rows)

    def test_duplicate_delta_address_or_supersession_rejected(self):
        self.reject(rows=ROWS + [ROWS[0]])
        rows = copy.deepcopy(ROWS)
        rows[7]['superseded_original_afters'].append(rows[7]['superseded_original_afters'][0])
        self.reject(rows=rows)
        self.reject(supersessions=SUPERSESSIONS[:-1])
        self.reject(supersessions=SUPERSESSIONS + [{**SUPERSESSIONS[0], 'change_index': 0}])
        self.reject(count=90)
        self.reject(count=88)

    def test_A_declared_census_exact_manifest_and_missing_whole_joint_row_rejected(self):
        self.reject(rows=ROWS[:4] + ROWS[5:])
        for key, value in (('original_selected_changed_en', 90),
                ('verbatim_original_afters_retained', 84), ('explicit_complete_successors_accepted', True),
                ('exact_manifest', A_INPUT + '#/other'), ('joint_408_en_and_730byte_note_retained', False)):
            root = copy.deepcopy(AROOT)
            root['installed_delta_preservation'][key] = value
            self.reject(aroot=root)
        root = copy.deepcopy(AROOT)
        del root['installed_delta_preservation']
        self.reject(aroot=root)
        rows = copy.deepcopy(ROWS)
        rows[0] = {**rows[0]['delta_file'], 'array_locator': '/changes',
                   'selected_array_indices': list(range(5))}
        self.reject(rows=rows)

    def test_current_baseline_or_candidate_old_after_loss_rejected(self):
        for base in (True, False):
            documents = copy.deepcopy(BASES if base else LITERARY)
            documents[0]['segments'][36]['en'] += ' changed'
            self.reject(**({'bases': documents} if base else {'literary': documents}))
        self.reject(literary=BASES)

    def test_each_nested_supersession_field_required_and_bound(self):
        values = {'prior_delta_path': ROWS[0]['delta_file']['path'], 'prior_change_selector': '/changes/07',
            'prior_after_selector': '/changes/7/before', 'target_path': PATHS[0],
            'target_segment_id': 'SU-000424-T0020', 'target_pointer': '/segments/19/en',
            'prior_after_utf8_sha256': '0' * 64, 'new_delta_path': ROWS[0]['delta_file']['path'],
            'new_change_selector': '/changes/41', 'new_after_selector': '/changes/41/after',
            'new_after_utf8_sha256': '0' * 64, 'adjudication_section': 'adjudication.md#s424p35',
            'disposition': ''}
        for key, wrong in values.items():
            for value in (ABSENT, wrong):
                rows = copy.deepcopy(ROWS)
                if value is ABSENT:
                    del rows[7]['superseded_original_afters'][0][key]
                else:
                    rows[7]['superseded_original_afters'][0][key] = value
                with self.subTest(key=key, value=str(value)):
                    self.reject(rows=rows)

    def test_successor_requires_exact_accepted_delta_pointer_and_hashes(self):
        for key, value in (('before_sha256', '0' * 64), ('after_sha256', '0' * 64),
                ('delta_path', 'wrong.json'), ('delta_pointer', '/changes/41')):
            changes = copy.deepcopy(CHANGES)
            changes[40][key] = value
            self.reject(changes=changes)
        self.reject(changes=CHANGES[:40] + CHANGES[41:])
        for key, value in (('accepted_change_pointers', ['/changes/41']),):
            root = copy.deepcopy(AROOT)
            root['candidate']['components'][0][key] = value
            self.reject(aroot=root)
        root = copy.deepcopy(AROOT)
        root['candidate']['components'][0]['change_file']['sha256'] = '0' * 64
        self.reject(aroot=root)
        delta = SNAPSHOT.doc(P_DELTA)
        for key in ('before', 'after', 'before_utf8_sha256', 'after_utf8_sha256',
                    'pointer', 'target_segment_id', 'source_paragraph_ids'):
            modified = copy.deepcopy(delta)
            modified['changes'][40][key] = ('wrong' if key != 'source_paragraph_ids' else ['SU-000424-P0020'])
            self.reject(docs={P_DELTA: modified})

    def test_final_A_exact_full_section_and_own_output_required(self):
        for excerpt in ('接受完整after', SUPERSESSIONS[1]['excerpt'],
                SUPERSESSIONS[0]['excerpt'].split('\n\n裁定：')[0],
                SUPERSESSIONS[0]['excerpt'].replace('<a id="s424p19"></a>', ''),
                SUPERSESSIONS[0]['excerpt'] + '\nnot present in A',
                SUPERSESSIONS[0]['excerpt'].replace(P_CHANGES[40]['after'], 'wrong')):
            supersessions = copy.deepcopy(SUPERSESSIONS)
            supersessions[0]['excerpt'] = excerpt
            self.reject(supersessions=supersessions)
        for carrier in (A_INPUT, P_DELTA, 'data/unknown.md'):
            supersessions = copy.deepcopy(SUPERSESSIONS)
            supersessions[0]['a_output_path'] = carrier
            self.reject(supersessions=supersessions)
        root = copy.deepcopy(AROOT)
        root['outputs'][0]['sha256'] = '0' * 64
        self.reject(aroot=root)

    def test_joint_metadata_selectors_counts_and_identity_bound(self):
        joint = ROWS[4]['joint_retained_en_notes'][0]
        for key in joint:
            for value in (ABSENT, None, '' if key == 'disposition' else 'wrong'):
                rows = copy.deepcopy(ROWS)
                if value is ABSENT:
                    del rows[4]['joint_retained_en_notes'][0][key]
                else:
                    rows[4]['joint_retained_en_notes'][0][key] = value
                with self.subTest(key=key, value=str(value)):
                    self.reject(rows=rows)
        for key, value in (('complete_note_bytes', True), ('complete_note_bytes', 730.0),
                ('complete_note_bytes', 729), ('complete_note_sha256', '0' * 64),
                ('selector', '/changes/00'), ('target_en_pointer', '/segments/053/en')):
            rows = copy.deepcopy(ROWS)
            rows[4]['joint_retained_en_notes'][0][key] = value
            self.reject(rows=rows)
        rows = copy.deepcopy(ROWS)
        rows[4]['joint_retained_en_notes'].append(joint)
        self.reject(rows=rows)
        rows = copy.deepcopy(ROWS)
        rows[4]['joint_retained_en_notes'] = []
        self.reject(rows=rows)

    def test_joint_complete_en_note_presence_and_bindings_preserved(self):
        unit = PATHS.index('translation/en/units/SU-000408.json')
        for which in ('bases', 'literary'):
            for key, value in (('notes', ABSENT), ('notes', None), ('notes', ''),
                    ('notes', BASES[unit]['segments'][53]['notes'][:-1]), ('en', 'wrong'),
                    ('target_segment_id', 'SU-000408-T0055'),
                    ('source_paragraph_ids', ['SU-000408-P0055'])):
                documents = copy.deepcopy(BASES if which == 'bases' else LITERARY)
                if value is ABSENT:
                    del documents[unit]['segments'][53][key]
                else:
                    documents[unit]['segments'][53][key] = value
                self.reject(**{which: documents})
        path = ROWS[4]['delta_file']['path']
        original = SNAPSHOT.doc(path)
        for field, key, value in (('en', 'operation', 'replace'), ('en', 'before_present', 1),
                ('en', 'after_present', False), ('en', 'before', 'wrong'), ('en', 'after', 'wrong'),
                ('notes', 'operation', 'replace'), ('notes', 'before_present', True),
                ('notes', 'before', ''), ('notes', 'after_present', False), ('notes', 'after', 'wrong')):
            delta = copy.deepcopy(original)
            delta['changes'][0][field][key] = value
            self.reject(docs={path: delta})
        # Never add this joint row to the 89 changed-en selector list.
        rows = copy.deepcopy(ROWS)
        for k in ('selected_en_change_selectors', 'retained_original_after_selectors'):
            rows[4][k] = ['/changes/0']
        for k in ('selected_en_change_count', 'original_after_matches_installed_count', 'retained_original_after_count'):
            rows[4][k] = 1
        self.reject(rows=rows, count=90)

    def test_duplicate_JSON_keys_remain_rejected(self):
        for raw in ('{"delta_file":{},"delta_file":{}}', '{"count":1,"count":1}',
                    '{"selectors":["/changes/0"],"selectors":["/changes/1"]}'):
            with self.assertRaises(RuntimeError):
                receiver.js(raw)

    def test_new_nested_dialect_cannot_be_selected_from_other_volume_or_pointer(self):
        snapshot = state(receiver)
        receiver.VOLUME_ID = 'V02'
        with self.assertRaises(RuntimeError):
            receiver.verify_retained_afters(snapshot, REPO, BASES, LITERARY, CHANGES, AROOT)
        snapshot = state(receiver)
        receiver.CONTRACT['retained_selection']['role_input_index'] = 1
        receiver.ROLE_INPUT_PATHS[1] = A_INPUT
        with self.assertRaises(RuntimeError):
            receiver.verify_retained_afters(snapshot, REPO, BASES, LITERARY, CHANGES, AROOT)

    def test_actual_legacy_V02_complete_count_and_V03_root_array_unchanged(self):
        for volume, count, pointer in (('v02', 105, '/installed_delta_preservation_checks'),
                ('v03', 86, '/retained_86_installed_changes/files')):
            root_path = 'data/editorial/m6/%s/volume-adjudication-20261110/output-locks.json' % volume
            input_path = root_path.replace('output-locks', 'input-locks')
            manifest = SNAPSHOT.doc(input_path)
            original = bridge.Snapshot(REPO, manifest['fixed_git_revision'], INDEX, INDEX_SHA)
            root = SNAPSHOT.doc(root_path)
            paths = ['translation/en/units/' + u + '.json' for u in manifest['scope']['source_unit_ids']]
            documents = [original.doc(p) for p in paths]
            view = ManifestView(original, {input_path: manifest})
            outcomes = []
            for module in (baseline, receiver):
                state(module, count=count, paths=paths, volume=volume.upper(), input_path=input_path, pointer=pointer,
                      supersessions=[])
                outcomes.append(module.verify_retained_afters(view, REPO, documents, documents, [], root))
            self.assertEqual(outcomes[0], outcomes[1])
            self.assertEqual(len(outcomes[0]), len(receiver.json_pointer(manifest, pointer)))


suite = unittest.defaultTestLoader.loadTestsFromTestCase(RetainedFormatTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert not Path(sys.pycache_prefix).exists()
assert hashlib.sha256(args.baseline.read_bytes()).hexdigest() == OLD_SHA
assert hashlib.sha256((REPO / A_ROOT).read_bytes()).hexdigest() == A_ROOT_SHA
assert hashlib.sha256((REPO / A_INPUT).read_bytes()).hexdigest() == A_INPUT_SHA
print(json.dumps({'tests_run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
    'snapshot_read_bytes': SNAPSHOT.read_bytes, 'pycache_prefix_never_created': sys.pycache_prefix,
    'unchanged_frozen_P_C_A': 'Read-only; root/input identities rechecked. All non-reader receiver AST unchanged.'}, sort_keys=True), flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
