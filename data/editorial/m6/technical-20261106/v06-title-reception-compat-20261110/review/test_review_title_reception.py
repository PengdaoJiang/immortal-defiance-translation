"""Independent, synthetic-only title review checks. No real A, QA or Git writes.

Run with --repository R --candidate-modules DIRECTORY --receiver FILE
--baseline-receiver FILE --scratch-root DIRECTORY. All locations are explicit: the test has no
permanent dependency on the producer's H/proposal layout.
"""
import argparse
import ast
import copy
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

parser = argparse.ArgumentParser(add_help=False)
for flag in ('repository', 'candidate-modules', 'receiver', 'baseline-receiver', 'scratch-root'):
    parser.add_argument('--' + flag, required=True)
ARGS, REST = parser.parse_known_args()
R = pathlib.Path(ARGS.repository).resolve()
MODULES = pathlib.Path(ARGS.candidate_modules).resolve()
RECEIVER = pathlib.Path(ARGS.receiver).resolve()
BASE_RECEIVER = pathlib.Path(ARGS.baseline_receiver).resolve()
WORK = pathlib.Path(ARGS.scratch_root).resolve()
assert WORK.is_dir()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists()
assert not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(MODULES), str(R / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
import scoped_source as source
from test_combined_adjudication import Fixture, ROOT, TARGET, UNIT, UNIT_HASH


def pure_prepare(f):
    selected = copy.deepcopy(f.source)
    selected.update(read_bytes=98765, index_bytes=12345)
    with mock.patch.object(c, '_index', return_value=f.index), mock.patch.object(c.source, 'read', return_value=selected):
        return c.prepare_combined_adjudication(f, ROOT, '/not-opened/synthetic', '0' * 64)


class SyntheticTitle(Fixture):
    """Fresh invented title fixture, using the established in-memory P/C/A store."""
    def __init__(self):
        super().__init__()
        self.title_path = 'fixture/old/P/title-change.json'
        unit = self.source['units'][0]
        unit.update(title_zh='测试题名', heading_critical='第1章 测试题名', source_line_start=99, patch_ids=[])
        unit['source_anchor_sha256'] = b.sha(unit['heading_critical'].encode()).upper()
        source_path = self.index['files']['units']['path']
        self.admitted.pop(source_path)
        self.data[source_path] = b.canonical(unit) + b'\n'
        self.index['files']['units'] = {**self.evidence(source_path), 'ranges': {}}
        self.admitted = {row['path']: row for row in self.index['files'].values()}
        target = self.doc(TARGET)
        target['chapter_title_en'] = 'Invented Old Title'
        self.put(TARGET, target)
        self.ai['target_bases'] = [self.evidence(TARGET)]
        self.ai['source_inputs'] = [self.evidence(row['path']) for row in self.index['files'].values()]
        for i in range(2):
            path = 'fixture/' + self.components[i]['component_id'] + '/P/input-locks.json'
            inputs = self.doc(path)
            inputs['current'] = [self.evidence(TARGET), self.evidence(source_path)]
            self.put(path, inputs)
            self.selected_edges[i]['producer_inputs'] = inputs['current']
            self.seal_component(i)
        base = self.evidence(TARGET)
        change = dict(path=TARGET, pointer='/chapter_title_en', source_unit_id=UNIT,
                      source_heading_anchor=UNIT+'#heading', source_line=99,
                      source_title_zh=unit['title_zh'], heading_critical=unit['heading_critical'],
                      source_anchor_sha256=unit['source_anchor_sha256'], source_unit_critical_sha256=UNIT_HASH,
                      base_git_revision='e'*40, base_file_bytes=base['bytes'], base_file_sha256=base['sha256'],
                      base_git_blob=base['git_blob'], before='Invented Old Title', after='Invented New Title',
                      before_utf8_sha256=b.sha(b'Invented Old Title'), after_utf8_sha256=b.sha(b'Invented New Title'),
                      reason='Invented technical fixture only.')
        self.put(self.title_path, dict(schema_version=1, role='producer', producer_task_id='/root/old_p',
                                     task_id='/root/old_p', base_git_revision='e'*40,
                                     status='Synthetic test only; no real approval.', changes=[change]))
        self.bind_title()

    def bind_title(self):
        self.seal_component(0)
        title = self.evidence(self.title_path)
        ppath = 'fixture/old/P/output-locks.json'
        plock = self.doc(ppath)
        plock['files'].append(title)
        # Unrelated legacy metadata remains legitimate and must not be erased.
        plock['candidate'] = {'title_change_file': title, 'legacy_metadata': {'preserved': True}}
        self.components[0]['producer_output_lock'] = self.put(ppath, plock)
        inputs = self.doc('fixture/old/C/input-locks.json')
        inputs['exact_producer'][0] = self.components[0]['producer_output_lock']
        inputs['reviewed_title'] = [title]
        self.put('fixture/old/C/input-locks.json', inputs)
        clock = self.doc('fixture/old/C/output-locks.json')
        clock['files'] = [self.evidence('fixture/old/C/' + name) for name in ('input-locks.json', 'report.md', 'reading.md')]
        self.components[0]['counter_output_lock'] = self.put('fixture/old/C/output-locks.json', clock)
        self.components[0].update(title_change_file=title, accepted_title_change_pointers=['/changes/0'])
        self.selected_edges[0]['counter_inputs'].append(title)
        self.seal_a()


def selected_receiver():
    parsed = ast.parse(RECEIVER.read_text())
    names = {'strict_count', 'scope_for', 'check_scope_input', 'census', 'validate_qa'}
    nodes = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name in names
             or isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in node.targets)]
    out = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(RECEIVER), 'exec'), out)
    return out


r = selected_receiver()


class IndependentReviewTests(unittest.TestCase):
    def test_legacy_P_candidate_metadata_and_notes_remain_compatible(self):
        f = Fixture()
        for i in range(2):
            path = 'fixture/' + f.components[i]['component_id'] + '/P/output-locks.json'
            root = f.doc(path)
            root['candidate'] = {'changed_titles_count': 0, 'legacy_metadata': ['notes', None, {'keep': True}]}
            f.put(path, root)
            f.seal_component(i)
        original = copy.deepcopy(f.data)
        plan, patches = pure_prepare(f)
        self.assertEqual(len(plan['changes']), 2)
        self.assertEqual(original, f.data)
        self.assertEqual(b.strict_json(patches[TARGET])['segments'][1]['notes'], 'retained-segment-note')

    def test_title_composes_with_old_note_add_remove_without_losing_presence(self):
        f = SyntheticTitle()
        for i, op in enumerate(('add', 'remove')):
            delta_path = 'fixture/' + f.components[i]['component_id'] + '/P/changes.json'
            delta = f.doc(delta_path)
            change = delta['changes'][0]
            change['pointer'] = '/segments/%d/notes' % i
            change['field'] = 'notes'
            change.update(op=op, before_present=i == 1, before='retained-segment-note' if i else None,
                          after_present=i == 0, after='New invented note' if i == 0 else None)
            f.put(delta_path, delta)
            f.seal_component(i)
        f.bind_title()
        original = copy.deepcopy(f.data)
        plan, patches = pure_prepare(f)
        result = b.strict_json(patches[TARGET])
        self.assertEqual(result['segments'][0]['notes'], 'New invented note')
        self.assertNotIn('notes', result['segments'][1])
        self.assertEqual(result['chapter_title_en'], 'Invented New Title')
        self.assertEqual([x['field_kind'] for x in plan['changes']], ['notes', 'notes', 'chapter_title_en'])
        self.assertEqual(source.candidate_source_anchors([plan], f.source)['candidate_source_anchors_checked'], 3)
        self.assertEqual(original, f.data)

    def test_new_title_integer_fields_do_not_accept_boolean_or_float(self):
        for field, values in [('schema_version', (True, 1.0)), ('source_line', (99.0, True)), ('base_file_bytes', (True,))]:
            for value in values:
                with self.subTest(field=field, value=value):
                    f = SyntheticTitle()
                    delta = f.doc(f.title_path)
                    (delta if field == 'schema_version' else delta['changes'][0])[field] = value
                    f.put(f.title_path, delta)
                    f.bind_title()
                    with self.assertRaises(b.Rejected): pure_prepare(f)

    def test_existing_A_counters_remain_strict_with_title(self):
        for key in ('new_mandatory_revisions', 'new_local_holds', 'extra_English_edits'):
            for value in (False, 0.0, 1):
                with self.subTest(key=key, value=value):
                    f = SyntheticTitle()
                    f.a['candidate'][key] = value
                    f.seal_a()
                    with self.assertRaises(b.Rejected): pure_prepare(f)

    def test_title_does_not_waive_A_author_status_or_role_distinctness(self):
        mutations = ('unfinished', 'false_confirmation', 'same_role')
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                f = SyntheticTitle()
                if mutation == 'unfinished': f.a['status'] = 'pending'
                elif mutation == 'false_confirmation': f.a['author_confirmation']['actual_final_literary_adjudication'] = False
                else: f.components[0]['counter_reviewer_task_id'] = f.a['adjudicator_task_id']
                f.seal_a()
                with self.assertRaises(b.Rejected): pure_prepare(f)

    def test_optional_title_selection_blob_is_checked_and_history_is_not_read(self):
        f = SyntheticTitle()
        f.components[0]['title_change_file'] = {**f.components[0]['title_change_file'], 'git_blob': 'f'*40}
        f.seal_a()
        with self.assertRaisesRegex(b.Rejected, 'Git identity'): pure_prepare(f)
        f = SyntheticTitle()
        f.components[0]['title_change_file'] = {**f.components[0]['title_change_file'], 'commit': 'f'*40, 'git_blob': f.ref(f.title_path)}
        f.seal_a()
        plan, _ = pure_prepare(f)
        self.assertFalse(f.git_calls)
        self.assertFalse(plan['changes'][-1]['historical_base_object_read'])

    def test_actual_QA_wrapper_passes_complete_final_payload_once_to_stub_validator(self):
        # This is a spy/stub pipeline, never the real pipeline validator or real A.
        f = SyntheticTitle()
        plan, patches = pure_prepare(f)
        selected = copy.deepcopy(f.source)
        selected.update(read_bytes=98765, index_bytes=12345)
        calls = []
        class Pipeline:
            @staticmethod
            def SourceUnit(**row): return row
            @staticmethod
            def Paragraph(**row): return row
            @staticmethod
            def Corpus(**values): return values
            @staticmethod
            def validate_translation_units(corpus, **kwargs):
                calls.append((corpus, kwargs))
                self.assertEqual(kwargs['pilot_entry_authorized'], False)
                self.assertEqual(kwargs['formal_entry_authorized'], False)
                self.assertEqual(kwargs['validation_only'], True)
                payload = b.strict_json((kwargs['translation_dir'] / (UNIT+'.json')).read_bytes())
                self.assertEqual(payload['chapter_title_en'], 'Invented New Title')
                self.assertEqual(payload['segments'][0]['en'], 'First accepted.')
                self.assertEqual(payload['segments'][1]['en'], 'Second accepted.')
                self.assertNotIn('notes', payload['segments'][0])
                self.assertEqual(payload['segments'][1]['notes'], 'retained-segment-note')
                self.assertEqual(len(corpus['paragraphs']), 2)
                return {'valid': True, 'validation_only': True}
        status = b'source_unit_id\tstatus\nSU-000001\tdraft\nSU-999999\tdraft\n'
        f.data['data/alignment/status.tsv'] = status
        with tempfile.TemporaryDirectory(prefix='stub-qa-', dir=WORK) as folder:
            actual_tempdir = tempfile.TemporaryDirectory
            def bounded_temp(*args, **kwargs):
                kwargs['dir'] = folder
                return actual_tempdir(*args, **kwargs)
            with mock.patch.object(source, 'read', return_value=selected), mock.patch('tempfile.TemporaryDirectory', side_effect=bounded_temp):
                result = source.qa(f, [plan], patches, Pipeline, '/not-opened', '0'*64, pathlib.Path(folder)/'QA.json')
            self.assertEqual(len(calls), 1)
            self.assertEqual(result['candidate_source_anchors_checked'], 3)
            self.assertEqual(result['candidate_paragraph_anchors_checked'], 2)
            self.assertEqual(result['candidate_title_anchors_checked'], 1)
            self.assertFalse(result['new_approval'])

    def test_receiver_rejects_second_unselected_title_and_complete_note_state_changes(self):
        f = SyntheticTitle()
        plan, patches = pure_prepare(f)
        other = 'translation/en/units/SU-000002.json'
        before = {TARGET: f.doc(TARGET), other: copy.deepcopy(f.doc(TARGET))}
        before[other]['source_unit_id'] = 'SU-000002'
        after = {TARGET: b.strict_json(patches[TARGET]), other: copy.deepcopy(before[other])}
        contract = dict(scope_units=list(before), scope_paragraphs=4, en_changes=2, title_changes=1,
                        changed_unit_files=1, preserved_missing_segment_notes=2,
                        preserved_present_segment_notes=2, notes_additions=0)
        r['census'](before, after, plan['changes'], contract)
        mutations = [lambda d: d[other].update(chapter_title_en='Not selected'),
                     lambda d: d[other].update(notes=None),
                     lambda d: d[other]['segments'][0].update(notes=''),
                     lambda d: d[other]['segments'][1].pop('notes'),
                     lambda d: d[other]['segments'][0].update(presentation={'kind':'invented'}),
                     lambda d: d[other]['segments'][0].update(source_paragraph_ids=['wrong']),
                     lambda d: d[other]['segments'][0].update(target_segment_id='wrong')]
        for i, change in enumerate(mutations):
            altered = copy.deepcopy(after); change(altered)
            with self.subTest(mutation=i), self.assertRaises(b.Rejected): r['census'](before, altered, plan['changes'], contract)

    def test_receiver_preflight_all_guards_and_atomic_writer_code_are_inherited(self):
        old = ast.parse(BASE_RECEIVER.read_text())
        new = ast.parse(RECEIVER.read_text())
        functions = lambda tree: {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        old_f, new_f = functions(old), functions(new)
        # The complete preflight body, including rebind, payload/tree identity,
        # clean worktree/index checks and protection map is byte-semantically unchanged.
        for name in old_f.keys() - {'scope_for','check_scope_input','census','validate_qa','install'}:
            self.assertEqual(ast.dump(old_f[name]), ast.dump(new_f[name]), name)
        def install_without_readable_records(node):
            result = copy.deepcopy(node)
            result.body = [n for n in result.body if not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ('record','extra') for t in n.targets))]
            return ast.dump(result)
        self.assertEqual(install_without_readable_records(old_f['install']), install_without_readable_records(new_f['install']))
        def mappings(tree):
            node = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))
            return ast.literal_eval(node.value)
        old_map, new_map = mappings(old), mappings(new)
        self.assertEqual({k:v for k,v in new_map.items() if k != 'v06-522-537'}, old_map)
        self.assertEqual(new_map['v06-522-537'], dict(volume='v06', first=522, last=537, previous=521))


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], *REST], verbosity=2)
