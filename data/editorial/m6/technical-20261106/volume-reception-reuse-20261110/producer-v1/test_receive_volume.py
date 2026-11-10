"""Focused parameterization/refusal tests only; synthetic prose, no project imports."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('candidate_volume_receiver', HERE / 'receive_volume.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def row(path, raw=b'synthetic'):
    return {'path': path, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


def contract(volume='V03', units=None, paragraphs=3, changed=1, present=1, retained=0):
    units = units or ['SU-000126', 'SU-000127']
    roles = []
    for name in ('producer', 'counter', 'adjudication'):
        base = 'data/editorial/m6/%s/volume-%s-SYNTHETIC/' % (volume.lower(), name)
        roles.append({'task_id': '/synthetic/' + name,
                      'output_lock': row(base + 'output-locks.json'),
                      'input_lock': row(base + 'input-locks.json')})
    return {'format': v.CONTRACT_FORMAT, 'formal_writer_task_id': v.WRITER, 'head': '1' * 40,
            'pipeline_code': {'scripts_tree': '2' * 40, 'source_files': 2, 'source_bytes': 10},
            'scope': {'scope_id': 'TR-' + volume, 'kind': 'volume', 'volume_id': volume,
                      'source_unit_ids': units},
            'counts': {'units': len(units), 'paragraphs': paragraphs, 'changed_en': changed,
                       'changed_unit_files': 1 if changed else 0, 'present_segment_notes': present,
                       'missing_segment_notes': paragraphs - present, 'retained_installed_afters': retained},
            'base_subject_sha256': 'A' * 64, 'final_subject_sha256': 'B' * 64,
            'roles': roles, 'receipt_ids': ['RCP-20990101-0001', 'RCP-20990101-0002', 'RCP-20990101-0003'],
            'created_at': '2099-01-01T00:00:00Z', 'contexts': ['isolated-context', 'blind-review', 'full-context'],
            'stage_notes': 'Synthetic testing only, never a real approval.',
            'receipt_notes': ['Synthetic P', 'Synthetic C', 'Synthetic A'],
            'retained_selection': {'role_input_index': 2, 'pointer': '/retained'},
            'superseded_afters': []}


def documents():
    def segment(n, index, text):
        return {'target_segment_id': 'SU-%06d-T%04d' % (n, index),
                'source_paragraph_ids': ['SU-%06d-P%04d' % (n, index)], 'en': text}
    a = {'source_unit_id': 'SU-000126', 'status': 'draft', 'chapter_title_en': '',
         'notes': '', 'other': None, 'segments': [segment(126, 1, 'old'), segment(126, 2, 'keep')]}
    a['segments'][1]['notes'] = None
    b = {'source_unit_id': 'SU-000127', 'status': 'draft', 'chapter_title_en': 'Synthetic',
         'notes': 'unit note', 'segments': [segment(127, 1, 'retained')]}
    return [a, b]


def accepted(old='old', new='new'):
    return {'path': 'translation/en/units/SU-000126.json', 'pointer': '/segments/0/en',
            'field_kind': 'en', 'operation': 'replace', 'before_present': True, 'after_present': True,
            'target': 'SU-000126-T0001', 'source_ids': ['SU-000126-P0001'],
            'before_sha256': v.sha(old.encode()), 'after_sha256': v.sha(new.encode())}


class FakeSnapshot:
    def __init__(self, docs):
        self.raw = {path: (value.encode() if isinstance(value, str) else v.json_bytes(value))
                    for path, value in docs.items()}
        self.reads, self.verifications = [], []
    def read(self, path):
        self.reads.append(path)
        return self.raw[path]
    def doc(self, path): return v.js(self.read(path))
    def ref(self, path): return row(path, self.raw[path])['git_blob']
    def verify(self, identity):
        self.verifications.append(identity['path'])
        raw = self.read(identity['path'])
        if len(raw) != identity['bytes'] or v.sha(raw) != identity['sha256'].lower():
            raise RuntimeError('synthetic exact row drift')


class ParameterTests(unittest.TestCase):
    def setUp(self): v.configure(contract())
    def test_actual_volume_parameter_ranges_and_counts(self):
        for volume, first, last, paragraphs, notes in [('V02', 57, 125, 3541, 21),
                                                     ('V03', 126, 185, 4164, 2),
                                                     ('V05', 388, 451, 4000, 0)]:
            # V05 numerical scope here is deliberately synthetic, not authority.
            c = contract(volume, ['SU-%06d' % i for i in range(first, last + 1)], paragraphs,
                         changed=0, present=notes)
            v.configure(c)
            self.assertEqual(len(v.ALLOW), len(c['scope']['source_unit_ids']) + 3)
            self.assertEqual(v.SCOPE_ID, 'TR-' + volume)
            self.assertEqual(v.COUNTS['paragraphs'], paragraphs)
    def test_unknown_volume_contract_extra_or_duplicate_key_rejected(self):
        for change in [lambda c: c.update(extra=1), lambda c: c.update(format='unknown'),
                       lambda c: c['scope'].update(volume_id='V04'),
                       lambda c: c['scope']['source_unit_ids'].reverse()]:
            c = contract(); change(c)
            with self.assertRaises((RuntimeError, ValueError)): v.configure(c)
        with self.assertRaises(RuntimeError): v.js(b'{"a":1,"a":2}')
    def test_strict_bool_counts_ids_context_time_and_identity(self):
        mutations = [lambda c: c['counts'].update(changed_en=True),
                     lambda c: c['counts'].update(missing_segment_notes=0),
                     lambda c: c['roles'][1].update(task_id=c['roles'][0]['task_id']),
                     lambda c: c['roles'][0]['output_lock'].update(path='../escape/output-locks.json'),
                     lambda c: c['roles'][0]['output_lock'].update(bytes=False),
                     lambda c: c['receipt_ids'].__setitem__(1, c['receipt_ids'][0]),
                     lambda c: c['contexts'].__setitem__(1, 'unknown'),
                     lambda c: c.update(created_at='2099-01-01T00:00:00'),
                     lambda c: c.update(base_subject_sha256='a' * 64)]
        for mutate in mutations:
            c = contract(); mutate(c)
            with self.subTest(mutate=mutate):
                with self.assertRaises((RuntimeError, ValueError)): v.configure(c)
    def test_configuration_detaches_caller_mutations(self):
        c = contract(); v.configure(c); c['counts']['changed_en'] = 99
        self.assertEqual(v.CONTRACT['counts']['changed_en'], 1)
    def test_zero_changes_and_exact_en_changes(self):
        before = documents(); after = copy.deepcopy(before); after[0]['segments'][0]['en'] = 'new'
        v.unit_invariants(before); v.unit_invariants(after)
        v.census(before, after, [accepted()], {v.UNIT_PATHS[0]: b'synthetic expected payload'})
        c = contract(changed=0); c['final_subject_sha256'] = c['base_subject_sha256']; v.configure(c)
        v.census(before, copy.deepcopy(before), [], {})
    def test_unknown_operation_notes_title_source_tid_order_status_refused(self):
        for mutate in [lambda d: d[0].update(chapter_title_en='changed'),
                       lambda d: d[0].pop('notes'), lambda d: d[0].update(status='approved'),
                       lambda d: d[0]['segments'][1].pop('notes'),
                       lambda d: d[0]['segments'][1].update(notes=''),
                       lambda d: d[0]['segments'][0].update(target_segment_id='other'),
                       lambda d: d[0]['segments'][0].update(source_paragraph_ids=['other']),
                       lambda d: d[0]['segments'].reverse()]:
            before = documents(); after = copy.deepcopy(before)
            after[0]['segments'][0]['en'] = 'new'; mutate(after)
            with self.assertRaises(RuntimeError): v.census(before, after, [accepted()], {v.UNIT_PATHS[0]: b'x'})
        for mutate in [lambda x: x.update(operation='add'), lambda x: x.update(field_kind='notes'),
                       lambda x: x.update(before_present=1), lambda x: x.update(after_sha256='0' * 64)]:
            change = accepted(); mutate(change)
            after = documents(); after[0]['segments'][0]['en'] = 'new'
            with self.assertRaises(RuntimeError): v.census(documents(), after, [change], {v.UNIT_PATHS[0]: b'x'})
    def test_extra_missing_duplicate_or_wrong_patch_rejected(self):
        before = documents(); after = copy.deepcopy(before); after[0]['segments'][0]['en'] = 'new'
        for changes, patches in [([], {}), ([accepted(), accepted()], {v.UNIT_PATHS[0]: b'x'}),
                                 ([accepted()], {}), ([accepted()], {v.UNIT_PATHS[1]: b'x'})]:
            with self.assertRaises(RuntimeError): v.census(before, after, changes, patches)
    def test_singleton_source_mapping_must_not_be_skipped(self):
        text = (HERE / 'receive_volume.py').read_text()
        self.assertIn("all(len(s['source_paragraph_ids']) == 1", text)
    def test_json_pointer_strictness(self):
        self.assertEqual(v.json_pointer({'a/b': [{'~x': 4}]}, '/a~1b/0/~0x'), 4)
        for pointer in ['a', '/a~2b', '/a~1b/00', '/absent']:
            with self.assertRaises((RuntimeError, IndexError)): v.json_pointer({'a/b': [1]}, pointer)
    def test_observed_retained_field_and_historical_V03_address_forms(self):
        c = {'target_path': v.UNIT_PATHS[0], 'target_json_pointer': '/segments/0/en', 'field': 'en',
             'target_segment_id': 'SU-000126-T0001', 'sourceIDs': ['SU-000126-P0001'], 'after': 'old'}
        self.assertEqual(v.retained_address(c, documents()), (v.UNIT_PATHS[0], '/segments/0/en', 0))
        c = {'path': v.UNIT_PATHS[0], 'pointer': '/segments/0/en', 'field': 'en',
             'paragraph_id': 'SU-000126-P0001', 'after': 'old',
             'target': {'reader': 'git-show', 'revision': '1' * 40, 'path': v.UNIT_PATHS[0],
                        'bytes': 10, 'sha256': 'A' * 64}}
        self.assertEqual(v.retained_address(c, documents()), (v.UNIT_PATHS[0], '/segments/0/en', 0))
        for mutate in [lambda c: c.update(field='notes'), lambda c: c.update(json_pointer='/segments/1/en'),
                       lambda c: c.update(source_ids=['wrong']), lambda c: c['target'].update(reader='unknown')]:
            changed = copy.deepcopy(c); mutate(changed)
            with self.assertRaises(RuntimeError): v.retained_address(changed, documents())
    def test_other_work_package_and_selected_non_m6_preserved(self):
        before = {'schema_version': 1, 'packages': [{'scope_id': 'TR-V%02d' % i, 'm5': {'a': 1},
                  'm6': {'status': 'not-started'}, 'notes': ''} for i in range(1, 14)] +
                  [{'scope_id': 'TR-META', 'm5': {'a': 1}, 'm6': {'status': 'approved'}, 'notes': ''}]}
        stage = dict(zip(sorted(v.STAGE_KEYS), range(len(v.STAGE_KEYS))))
        after = copy.deepcopy(before); after['packages'][2]['m6'] = stage
        v.control_invariants(before, after, stage)
        for mutate in [lambda a: a['packages'][0]['m6'].update(status='approved'),
                       lambda a: a['packages'][2]['m5'].update(a=2),
                       lambda a: a['packages'][2].update(notes='changed'),
                       lambda a: a['packages'].reverse(), lambda a: a.update(schema_version=2)]:
            changed = copy.deepcopy(after); mutate(changed)
            with self.assertRaises(RuntimeError): v.control_invariants(before, changed, stage)


class RetainedTests(unittest.TestCase):
    def fixture(self, *, successor=False, style='selected'):
        c = contract(changed=1 if successor else 0, retained=1)
        delta_path = 'data/editorial/m6/v03/SYNTHETIC/changes.json'
        old = {'path': 'translation/en/units/SU-000126.json', 'target_segment_id': 'SU-000126-T0001',
               'source_paragraph_ids': ['SU-000126-P0001'], 'before': 'prior', 'after': 'old'}
        delta = [old] if style == 'selected' else {'changes': [dict(old, pointer='/segments/0/en')]}
        snap = FakeSnapshot({delta_path: delta})
        selection = row(delta_path, snap.raw[delta_path])
        if style == 'selected': selection.update(array_locator='root', selected_array_indices=[0])
        else: selection.update(verified_installed_after_count=1)
        manifest_path = c['roles'][2]['input_lock']['path']
        snap.raw[manifest_path] = v.json_bytes({'retained': [selection]})
        aroot = {'outputs': []}
        if successor:
            carrier = 'data/editorial/m6/v03/volume-adjudication-SYNTHETIC/adjudication.md'
            text = 'SYNTHETIC: explicitly supersede the old installed after by this exact selected en successor.'
            snap.raw[carrier] = text.encode()
            aroot['outputs'].append(row(carrier, text.encode()))
            c['superseded_afters'] = [{'delta_path': delta_path, 'change_index': 0,
                                      'a_output_path': carrier, 'excerpt': text}]
        v.configure(c)
        before, after = documents(), documents()
        if successor: after[0]['segments'][0]['en'] = 'new'
        return snap, before, after, [accepted()] if successor else [], aroot, selection
    def test_both_observed_retained_selectors_and_no_recursion(self):
        for style in ('selected', 'count'):
            snap, before, after, changes, root, selection = self.fixture(style=style)
            paths = v.verify_retained_afters(snap, Path('/unused'), before, after, changes, root)
            self.assertEqual(paths, [selection['path']])
            self.assertEqual(set(snap.reads), {v.ROLE_INPUT_PATHS[2], selection['path']})
    def test_exact_final_A_successor_permitted_with_explicit_disposition(self):
        snap, before, after, changes, root, _ = self.fixture(successor=True)
        paths = v.verify_retained_afters(snap, Path('/unused'), before, after, changes, root)
        self.assertEqual(len(paths), 2)
    def test_missing_disposition_or_non_A_carrier_refused(self):
        for mutate in [lambda: v.CONTRACT.update(superseded_afters=[]),
                       lambda: v.CONTRACT['superseded_afters'][0].update(excerpt='not in the original'),
                       lambda: v.CONTRACT['superseded_afters'][0].update(a_output_path='not-a-output.md')]:
            snap, before, after, changes, root, _ = self.fixture(successor=True); mutate()
            with self.assertRaises(RuntimeError): v.verify_retained_afters(snap, Path('/unused'), before, after, changes, root)
    def test_lost_current_after_extra_exception_or_wrong_candidate_refused(self):
        for case in ('lost baseline', 'no accepted change', 'unused exception', 'wrong successor'):
            snap, before, after, changes, root, _ = self.fixture(successor=True)
            if case == 'lost baseline': before[0]['segments'][0]['en'] = 'lost'
            elif case == 'no accepted change': changes = []
            elif case == 'unused exception': after = copy.deepcopy(before)
            else: changes[0]['after_sha256'] = '0' * 64
            with self.assertRaises(RuntimeError): v.verify_retained_afters(snap, Path('/unused'), before, after, changes, root)
    def test_unknown_selector_bool_index_alias_drift_and_delta_hash_refused(self):
        for case in ('unknown selector', 'bool index', 'delta drift', 'conflicting alias', 'duplicate selection'):
            snap, before, after, changes, root, selected = self.fixture()
            manifest = v.js(snap.raw[v.ROLE_INPUT_PATHS[2]])
            if case == 'unknown selector': manifest['retained'][0]['array_locator'] = '/unknown'
            elif case == 'bool index': manifest['retained'][0]['selected_array_indices'] = [True]
            elif case == 'duplicate selection': manifest['retained'].append(copy.deepcopy(manifest['retained'][0]))
            elif case == 'delta drift': snap.raw[selected['path']] += b' '
            else:
                delta = v.js(snap.raw[selected['path']]); delta[0]['target_path'] = 'other'
                snap.raw[selected['path']] = v.json_bytes(delta)
                identity = row(selected['path'], snap.raw[selected['path']])
                manifest['retained'][0].update(identity)
            snap.raw[v.ROLE_INPUT_PATHS[2]] = v.json_bytes(manifest)
            with self.assertRaises(RuntimeError): v.verify_retained_afters(snap, Path('/unused'), before, after, changes, root)


class LaunchTests(unittest.TestCase):
    def test_unsafe_launch_fails_before_project_import(self):
        code = ('import importlib.util, pathlib; '
                's=importlib.util.spec_from_file_location("v", %r); '
                'v=importlib.util.module_from_spec(s); s.loader.exec_module(v); '
                'v.require_fresh_external_pycache(pathlib.Path(%r))' %
                (str(HERE / 'receive_volume.py'), str(HERE.parent / 'latest-main')))
        result = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('launch needs -B and a fresh external pycache_prefix', result.stderr)
        self.assertNotIn('mainline_bridge', result.stderr)
    def test_fresh_prefix_guard_and_changed_or_existing_prefix(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            self.assertEqual(v.require_fresh_external_pycache(root), sys.pycache_prefix)
            with patch.object(sys, 'pycache_prefix', str(root)):
                with self.assertRaises(RuntimeError): v.require_fresh_external_pycache(root)
            (root / 'scripts' / 'legacy.pyc').write_bytes(b'synthetic')
            with self.assertRaises(RuntimeError): v.require_fresh_external_pycache(root)
    def test_code_bootstrap_external_pin_and_untracked_or_changed_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / 'scripts').mkdir()
            raw = b'# synthetic\n'; (root / 'scripts' / 'a.py').write_bytes(raw)
            blob = row('scripts/a.py', raw)['git_blob']
            expected = {'scripts_tree': '2' * 40, 'source_files': 1, 'source_bytes': len(raw)}
            def git(repo, *args):
                if args == ('rev-parse', 'HEAD'): return ('1' * 40).encode()
                if args[0] == 'ls-tree': return ('100644 blob %s\tscripts/a.py\0' % blob).encode()
                return ('2' * 40).encode()
            with patch.object(v, 'git_read', git):
                self.assertEqual(v.bootstrap_code(root, '1' * 40, expected), expected)
                with self.assertRaises(RuntimeError): v.bootstrap_code(root, '1' * 40, dict(expected, source_bytes=1))
                (root / 'scripts' / 'extra.py').write_bytes(b'# extra')
                with self.assertRaises(RuntimeError): v.bootstrap_code(root, '1' * 40, expected)
                (root / 'scripts' / 'a.py').write_bytes(b'# changed')
                with self.assertRaises(RuntimeError): v.bootstrap_code(root, '1' * 40, expected)
    def test_default_prepare_one_QA_existing_writer_no_extra_modes(self):
        source = (HERE / 'receive_volume.py').read_text(); tree = ast.parse(source)
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
        self.assertEqual(sum(n.func.attr == 'validate_translation_units' for n in calls), 1)
        apply = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'apply')
        self.assertNotIn('validate_translation_units', ast.unparse(apply))
        self.assertEqual(sum(n.func.attr == '_install_with_evidence_handoff' for n in calls), 1)
        self.assertNotIn('entry.main(', source)
        output = subprocess.run([sys.executable, '-B', '-X', 'pycache_prefix=' + sys.pycache_prefix,
                                 str(HERE / 'receive_volume.py'), '--help'], capture_output=True, text=True)
        self.assertEqual(output.returncode, 0)
        self.assertIn('--mode {prepare,apply}', output.stdout)
    def test_apply_without_parent_refused_before_reading_any_payload(self):
        from types import SimpleNamespace
        v.configure(contract())
        with self.assertRaisesRegex(RuntimeError, 'sole formal parent'):
            v.apply(SimpleNamespace(formal_writer_task_id='/not-parent'), Path('/unused'), Path('/unused'),
                    (None, None, None, None))


if __name__ == '__main__':
    unittest.main(verbosity=2)
