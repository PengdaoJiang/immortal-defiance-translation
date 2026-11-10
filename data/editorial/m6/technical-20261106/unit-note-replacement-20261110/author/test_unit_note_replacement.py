"""Bounded invented fixtures only; never real literary reader/QA/install/Git."""
import ast
import argparse
import copy
import hashlib
import importlib.util
import json
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--baseline-receiver', required=True)
parser.add_argument('--candidate-directory', default=str(HERE))
args, remaining = parser.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
REPO = pathlib.Path(args.repository).resolve()
CANDIDATES = pathlib.Path(args.candidate_directory).resolve()
BASELINE_RECEIVER = pathlib.Path(args.baseline_receiver).resolve()
PREFIX = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and PREFIX
assert pathlib.Path(PREFIX).is_absolute() and not pathlib.Path(PREFIX).exists()
sys.path[:0] = [str(CANDIDATES), str(REPO / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
import scoped_source as source
import check_role_draft as draft
from test_combined_adjudication import Fixture, ROOT, UNIT, TARGET, UNIT_HASH
import test_content_changes
import test_role_draft
# Existing draft fixtures only; route their checker to the candidate explicitly.
test_role_draft.m = draft

receiver_path = CANDIDATES / 'receive_rolling_slices.py'
receiver_tree = ast.parse(receiver_path.read_bytes())
FUNCTIONS = {'strict_count', 'slice_config', 'scope_for', 'check_operation_scope', 'check_scope_input', 'census', 'validate_qa'}
nodes = [n for n in receiver_tree.body if isinstance(n, ast.FunctionDef) and n.name in FUNCTIONS or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets)]
r = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(receiver_path), 'exec'), r)
SLICE = 'v04-353-368'
PATH = 'translation/en/units/SU-000353.json'
PARAGRAPH = 'SU-000353-P0001'


class Synthetic(Fixture):
    def __init__(self):
        super().__init__()
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        self.source = {'units': [], 'paragraphs': []}
        self.bases = {}
        for number in range(353, 369):
            unit = 'SU-%06d' % number
            digest = b.sha(('invented full unit ' + unit).encode()).upper()
            self.source['units'].append({'source_unit_id': unit, 'critical_sha256': digest})
            segments = []
            for index in range(72 if number == 368 else 67):
                pid = unit + '-P%04d' % (index + 1)
                text = 'Invented Chinese source ' + pid
                phash = b.sha(text.encode()).upper()
                self.source['paragraphs'].append({'paragraph_id': pid, 'source_unit_id': unit,
                    'critical_sha256': phash, 'diplomatic_sha256': phash, 'zh_critical': text,
                    'zh_diplomatic': text, 'source_line': number * 100 + index + 1, 'patch_ids': []})
                seg = {'target_segment_id': unit + '-T%04d' % (index + 1),
                       'source_paragraph_ids': [pid], 'en': 'Complete invented English ' + pid}
                if index in (14, 15, 16): seg['notes'] = (None, '', 'Retained complete segment note')[index - 14]
                if index == 20: seg['presentation'] = {'retained': 'complete presentation'}
                segments.append(seg)
            path = 'translation/en/units/' + unit + '.json'
            self.put(path, {'schema_version': 1, 'source_unit_id': unit, 'source_critical_sha256': digest,
                'chapter_title_en': 'Retained invented title ' + unit, 'notes': 'Original complete unit note.\nOriginal reference path.',
                'status': 'draft', 'segments': segments})
            self.bases[path] = self.evidence(path)
        for kind in ('units', 'paragraphs'):
            path = self.index['files'][kind]['path']
            self.data[path] = b'\n'.join(b.canonical(row) for row in self.source[kind]) + b'\n'
            self.admitted.pop(path)
            self.index['files'][kind] = {**self.evidence(path), 'ranges': {}}
        self.admitted = {row['path']: row for row in self.index['files'].values()}
        self.current = [*self.bases.values(), *[self.evidence(row['path']) for row in self.index['files'].values()]]
        self.put('fixture/old/P/input-locks.json', {'producer_task_id': '/root/old_p', 'current': self.current})
        self.selected_edges[0]['producer_inputs'] = self.current
        before = self.doc(PATH)['notes']; after = before + '\nComplete invented narrow correction.'
        para = self.source['paragraphs'][0]
        self.note = {'path': PATH, 'pointer': '/notes', 'target_unit_id': 'SU-000353', 'source_unit_id': 'SU-000353',
            'source_unit_critical_sha256': self.doc(PATH)['source_critical_sha256'], 'source_paragraph_ids': [PARAGRAPH],
            'source_anchors': [{'source_paragraph_id': PARAGRAPH, 'source_line': para['source_line'],
                'critical_sha256': para['critical_sha256'], 'patch_ids': []}],
            'base_git_revision': 'e' * 40, 'base_file_bytes': self.bases[PATH]['bytes'],
            'base_file_sha256': self.bases[PATH]['sha256'], 'base_git_blob': self.bases[PATH]['git_blob'],
            'op': 'replace', 'before_present': True, 'before': before, 'after_present': True, 'after': after,
            'before_utf8_sha256': b.sha(before.encode()), 'after_utf8_sha256': b.sha(after.encode())}
        changes = []
        for index in (0, 1, 2):
            seg = self.doc(PATH)['segments'][index]
            changes.append({'path': PATH, 'pointer': '/segments/%d/en' % index,
                'target_segment_id': seg['target_segment_id'], 'source_paragraph_ids': seg['source_paragraph_ids'],
                'before': seg['en'], 'after': seg['en'] + ' changed'})
        self.delta = {'producer_task_id': '/root/old_p', 'base_git_revision': 'e' * 40, 'change_count': 4,
                      'changes': changes + [self.note]}
        self.ai.update(target_bases=list(self.bases.values()), source_inputs=[self.evidence(row['path']) for row in self.index['files'].values()], interfaces=[])
        self.components[0]['accepted_change_pointers'] = ['/changes/%d' % i for i in range(4)]
        self.seal()

    def seal(self):
        self.put('fixture/old/P/changes.json', self.delta)
        self.seal_component(0)
        self.seal_a()

    def prepare(self):
        selected = copy.deepcopy(self.source)
        selected.update(read_bytes=sum(row['bytes'] for row in self.index['files'].values()), index_bytes=123)
        with mock.patch.object(c, '_index', return_value=self.index), mock.patch.object(c.source, 'read', return_value=selected) as reader:
            result = c.prepare_combined_adjudication(self, ROOT, '/NEVER-OPEN-SOURCE', '0' * 64)
            reader.assert_called_once()
        return result

    def states(self):
        plan, patches = self.prepare()
        before = {path: self.doc(path) for path in self.bases}
        after = {path: b.strict_json(patches[path]) if path in patches else copy.deepcopy(before[path]) for path in self.bases}
        contract = {'slice': SLICE, 'scope_units': list(self.bases), 'scope_paragraphs': 1077,
            'en_changes': 3, 'changed_unit_files': 1, 'preserved_present_segment_notes': 48,
            'preserved_missing_segment_notes': 1029, 'notes_additions': 0,
            'unit_note_replacements': 1, 'accepted_unit_note_replacements': [{'path': PATH, 'pointer': '/notes'}]}
        return plan, before, after, contract



def memory_prepare(fixture):
    selected = copy.deepcopy(fixture.source)
    selected.update(read_bytes=123, index_bytes=123)
    with mock.patch.object(c, '_index', return_value=fixture.index), mock.patch.object(c.source, 'read', return_value=selected):
        return c.prepare_combined_adjudication(fixture, ROOT, '/NEVER-OPEN-SOURCE', '0' * 64)


def qa(before):
    return {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False,
        'entry_authorized': False, 'errors': [], 'warnings': [], 'calls': 1, 'translation_files': 16,
        'candidate_source_anchors_checked': 4, 'candidate_paragraph_anchors_checked': 3,
        'candidate_title_anchors_checked': 0, 'candidate_unit_note_anchors_checked': 1,
        'source_selected_bytes': 123, 'source_index_bytes': 123, 'status_counts': {'draft': 16},
        'scope_units': [pathlib.PurePosixPath(p).stem for p in before],
        'files': [{'source_unit_id': d['source_unit_id'], 'status': 'draft', 'complete_source_coverage': True,
                  'title_translated': True, 'segments': len(d['segments']), 'source_paragraphs_covered': len(d['segments']),
                  'source_paragraphs_total': len(d['segments']), 'nonempty_english_segments': len(d['segments']), 'empty_english_segments': 0} for d in before.values()]}


class UnitNoteTests(unittest.TestCase):
    def test_complete_16_unit_1077_paragraph_scope_and_separate_accounting(self):
        f = Synthetic(); originals = copy.deepcopy(f.data)
        plan, before, after, contract = f.states()
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'], proof['unit_note_replacements'], proof['notes_additions']), (16, 1077, 3, 1, 0))
        self.assertEqual(source.candidate_source_anchors([plan], f.source), {'candidate_source_anchors_checked': 4, 'candidate_paragraph_anchors_checked': 3, 'candidate_title_anchors_checked': 0, 'candidate_unit_note_anchors_checked': 1})
        r['validate_qa'](qa(before), contract, before)
        note = plan['changes'][-1]
        self.assertEqual((note['field_kind'], note['pointer'], note['target']), ('unit_notes', '/notes', 'SU-000353'))
        self.assertFalse(note['native_mutation_supported'])
        self.assertEqual(f.data, originals)
        self.assertEqual(sum(len(d['segments']) for d in before.values()), 1077)
        self.assertFalse(any(p.startswith('MUST-NOT-READ') for p in f.read_paths))

    def test_reject_wrong_identity_base_hash_presence_and_types(self):
        variants = [('target_unit_id', 'SU-000354'), ('source_unit_id', 'SU-000354'),
            ('source_unit_critical_sha256', 'f' * 64), ('base_file_bytes', 1), ('base_file_sha256', 'f' * 64),
            ('base_git_blob', 'f' * 40), ('base_git_revision', 'f' * 40), ('before_utf8_sha256', 'f' * 64),
            ('after_utf8_sha256', 'f' * 64), ('before_present', False), ('after_present', False),
            ('before_present', 1), ('after_present', 1), ('op', 'add'), ('op', 'remove'),
            ('before', None), ('after', None), ('before', ''), ('after', ''), ('before', ' '), ('after', []),
            ('target_segment_id', 'SU-000353-T0001'), ('field', 'notes'), ('reason', 'not admitted operation metadata')]
        for key, value in variants:
            with self.subTest(key=key, value=value):
                f = Synthetic(); f.note[key] = value; f.seal()
                with self.assertRaises(b.Rejected): f.prepare()

    def test_reject_affected_anchor_conflicts(self):
        for key, value in [('source_paragraph_id', PARAGRAPH + 'wrong'), ('source_line', 1), ('source_line', True), ('critical_sha256', 'f' * 64), ('patch_ids', ['wrong']), ('extra', 'wrong')]:
            with self.subTest(key=key):
                f = Synthetic(); f.note['source_anchors'][0][key] = value; f.seal()
                with self.assertRaises(b.Rejected): f.prepare()
        for key, value in [('source_anchors', []), ('source_anchors', [None]), ('source_paragraph_ids', []), ('source_paragraph_ids', ['SU-000354-P0001'])]:
            f = Synthetic(); f.note[key] = value; f.seal()
            with self.assertRaises(b.Rejected): f.prepare()

    def test_missing_full_value_and_actual_typed_before_rejected(self):
        f = Synthetic(); f.note['before'] = 'Incomplete substring'; f.note['before_utf8_sha256'] = b.sha(f.note['before'].encode()); f.seal()
        with self.assertRaisesRegex(b.Rejected, 'exact typed before'): f.prepare()
        for removed in ('base_git_blob', 'before_utf8_sha256', 'source_unit_critical_sha256'):
            f = Synthetic(); del f.note[removed]; f.seal()
            with self.assertRaises(b.Rejected): f.prepare()

    def test_missing_selected_P_source_edge_rejected(self):
        for kind in ('units', 'paragraphs'):
            f = Synthetic(); missing = f.index['files'][kind]['path']
            current = [row for row in f.current if row['path'] != missing]
            f.put('fixture/old/P/input-locks.json', {'producer_task_id': '/root/old_p', 'current': current})
            f.selected_edges[0]['producer_inputs'] = current; f.seal()
            with self.assertRaisesRegex(b.Rejected, 'directly select authenticated source'): f.prepare()

    def test_normalized_anchor_recheck_rejects_tamper(self):
        f = Synthetic(); plan, _ = f.prepare()
        for key, value in [('target', 'SU-000354'), ('source_critical_sha256', 'f' * 64), ('source_unit_critical_sha256', 'f' * 64), ('field_kind', 'notes'), ('pointer', '/segments/0/notes')]:
            bad = copy.deepcopy(plan); bad['changes'][-1][key] = value
            with self.assertRaises(b.Rejected): source.candidate_source_anchors([bad], f.source)

    def test_census_inverse_rejects_all_unselected_unit_fields(self):
        f = Synthetic(); plan, before, after, contract = f.states()
        for key, value in [('chapter_title_en', 'wrong'), ('source_unit_id', 'SU-000354'), ('source_critical_sha256', 'f' * 64), ('status', 'accepted'), ('extra', 'wrong')]:
            bad = copy.deepcopy(after); bad[PATH][key] = value
            with self.assertRaises(b.Rejected): r['census'](before, bad, plan['changes'], contract)
        for key, value in [('target_segment_id', 'wrong'), ('source_paragraph_ids', []), ('presentation', {}), ('notes', 'unselected')]:
            bad = copy.deepcopy(after); bad[PATH]['segments'][20][key] = value
            with self.assertRaises(b.Rejected): r['census'](before, bad, plan['changes'], contract)

    def test_census_rejects_bad_unit_note_values_and_mixed_accounting(self):
        f = Synthetic(); plan, before, after, contract = f.states()
        for value in (None, '', ' ', [], 'wrong'):
            bad = copy.deepcopy(after); bad[PATH]['notes'] = value
            with self.assertRaises(b.Rejected): r['census'](before, bad, plan['changes'], contract)
        bad = copy.deepcopy(after); del bad[PATH]['notes']
        with self.assertRaises(b.Rejected): r['census'](before, bad, plan['changes'], contract)
        for key, value in [('unit_note_replacements', 0), ('notes_additions', 1), ('en_changes', 4), ('accepted_unit_note_replacements', [{'path': PATH, 'pointer': '/segments/0/notes'}])]:
            bad = copy.deepcopy(contract); bad[key] = value
            with self.assertRaises(b.Rejected): r['census'](before, after, plan['changes'], bad)
        bad = copy.deepcopy(plan['changes']); bad[-1]['field_kind'] = 'notes'
        with self.assertRaises(b.Rejected): r['census'](before, after, bad, contract)

    def test_one_completed_QA_full_scope_and_separate_anchor_counts(self):
        _, before, _, contract = Synthetic().states()
        for key, value in [('calls', 0), ('calls', 2), ('translation_files', 15), ('candidate_source_anchors_checked', 3), ('candidate_paragraph_anchors_checked', 4), ('candidate_unit_note_anchors_checked', 0), ('candidate_title_anchors_checked', 1)]:
            bad = qa(before); bad[key] = value
            with self.assertRaises(b.Rejected): r['validate_qa'](bad, contract, before)
        bad = qa(before); bad['files'].pop()
        with self.assertRaises(b.Rejected): r['validate_qa'](bad, contract, before)

    def test_exact_scope_contract_and_external_final_A_identity(self):
        f = Synthetic(); plan, _, _, contract = f.states()
        contract.update(format='m6-next-slice-reception-scope/v1', base_commit=f.commit, scope_previously_counted=False,
                        final_a_lock=f.evidence(ROOT), role_ids=plan['role_ids'])
        r['check_scope_input'](f, SLICE, contract, ROOT)
        for key, value in [('base_commit', 'f' * 40), ('scope_previously_counted', True), ('unit_note_replacements', True)]:
            bad = copy.deepcopy(contract); bad[key] = value
            with self.assertRaises(b.Rejected): r['check_scope_input'](f, SLICE, bad, ROOT)
        bad = copy.deepcopy(contract); bad['final_a_lock']['sha256'] = 'f' * 64
        with self.assertRaises(b.Rejected): r['check_scope_input'](f, SLICE, bad, ROOT)

    def test_only_local_draft_shape_no_dependencies(self):
        note = Synthetic().note
        def mutate(root, own):
            own['changes.json']['base_git_revision'] = 'e' * 40
            own['changes.json']['changes'] = [copy.deepcopy(note)]
        test_role_draft.DraftTests().run_case(mutate=mutate)
        def bad_mutate(root, own):
            mutate(root, own); own['changes.json']['changes'][0]['target_segment_id'] = 'SU-000353-T0001'
        test_role_draft.DraftTests().run_case(mutate=bad_mutate, expected='exact unit-note fields')

    def test_old_two_component_en_and_anchors_unchanged(self):
        f = Fixture(); plan, patches = memory_prepare(f)
        self.assertEqual([row['field_kind'] for row in plan['changes']], ['en', 'en'])
        self.assertEqual(b.strict_json(patches[TARGET])['notes'], 'retained-unit-note')
        self.assertEqual(source.candidate_source_anchors([plan], f.source), {'candidate_source_anchors_checked': 2, 'candidate_paragraph_anchors_checked': 2, 'candidate_title_anchors_checked': 0})

    def test_old_separate_title_operation_unchanged(self):
        tree = ast.parse((REPO / 'scripts/optimized_translation/test_title_reception.py').read_bytes())
        fixture_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'TitleFixture')
        env = dict(globals())
        exec(compile(ast.Module(body=[fixture_class], type_ignores=[]), 'existing-synthetic-title-fixture', 'exec'), env)
        f = env['TitleFixture'](); plan, patches = memory_prepare(f)
        self.assertEqual(plan['changes'][-1]['field_kind'], 'chapter_title_en')
        self.assertEqual(b.strict_json(patches[TARGET])['chapter_title_en'], 'New Synthetic Title')
        self.assertEqual(source.candidate_source_anchors([plan], f.source), {'candidate_source_anchors_checked': 3, 'candidate_paragraph_anchors_checked': 2, 'candidate_title_anchors_checked': 1})

    def test_old_segment_note_addition_and_replacement_census_unchanged(self):
        for replacement in (False, True):
            f = Fixture(); index = 1 if replacement else 0
            pointer = '/segments/%d/notes' % index
            before_value = 'retained-segment-note' if replacement else None
            f.change(index, pointer=pointer, field='notes', op='replace' if replacement else 'add',
                     before_present=replacement, before=before_value, after_present=True, after='Complete revised segment note')
            plan, patches = memory_prepare(f)
            self.assertEqual(plan['changes'][index]['field_kind'], 'notes')
            before = {TARGET: f.doc(TARGET)}; after = {TARGET: b.strict_json(patches[TARGET])}
            selection = [{'path': TARGET, 'pointer': pointer}]
            config = {'volume': 'v01', 'first': 1, 'last': 1, 'previous': 0,
                      'note_replacements' if replacement else 'note_additions': selection}
            contract = {'slice': 'v01-1-1', 'scope_units': [TARGET], 'scope_paragraphs': 2, 'en_changes': 1,
                        'changed_unit_files': 1, 'preserved_missing_segment_notes': int(replacement),
                        'preserved_present_segment_notes': int(not replacement), 'notes_additions': int(not replacement),
                        'accepted_note_replacements' if replacement else 'accepted_note_additions': selection}
            if replacement: contract['note_replacements'] = 1
            with mock.patch.dict(r['SLICES'], {'v01-1-1': config}):
                proof = r['census'](before, after, plan['changes'], contract)
            self.assertEqual(proof['en_changes'], 1)
            self.assertNotIn('unit_note_replacements', proof)
            self.assertEqual(source.candidate_source_anchors([plan], f.source)['candidate_source_anchors_checked'], 2)

    def test_unit_note_operation_cannot_create_or_replace_missing_null_empty(self):
        for original in (None, '', [], 'MISSING'):
            f = Synthetic(); doc = f.doc(PATH)
            if original == 'MISSING': del doc['notes']
            else: doc['notes'] = original
            f.put(PATH, doc)
            f.bases[PATH] = f.evidence(PATH); f.ai['target_bases'] = list(f.bases.values())
            f.current = [*f.bases.values(), *[f.evidence(row['path']) for row in f.index['files'].values()]]
            f.put('fixture/old/P/input-locks.json', {'producer_task_id': '/root/old_p', 'current': f.current})
            f.selected_edges[0]['producer_inputs'] = f.current
            f.note.update(base_file_bytes=f.bases[PATH]['bytes'], base_file_sha256=f.bases[PATH]['sha256'], base_git_blob=f.bases[PATH]['git_blob'])
            f.seal()
            with self.assertRaises(b.Rejected): f.prepare()

    def test_unit_note_duplicate_and_unselected_change_rejected(self):
        f = Synthetic(); f.delta['changes'].append(copy.deepcopy(f.note)); f.delta['change_count'] += 1
        f.components[0]['accepted_change_pointers'].append('/changes/4'); f.seal()
        with self.assertRaisesRegex(b.Rejected, 'duplicate or overlapping'): f.prepare()
        f = Synthetic(); plan, before, after, contract = f.states()
        other = list(before)[1]; after[other]['notes'] += ' unselected'
        with self.assertRaises(b.Rejected): r['census'](before, after, plan['changes'], contract)

    def test_guard_protections_and_install_QA_zero_unchanged(self):
        base = ast.parse(BASELINE_RECEIVER.read_bytes())
        def named(tree, name):
            return next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Assign)) and (getattr(n, 'name', None) == name or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)))
        for name in ('PROTECTED', 'preflight', 'require_fresh_external_pycache', 'pinned', 'semantic_plan', 'checked_totals'):
            self.assertEqual(ast.dump(named(base, name)), ast.dump(named(receiver_tree, name)))
        install = named(receiver_tree, 'install')
        self.assertIn("'QA_calls_added_at_install': 0", ast.unparse(install))
        self.assertNotIn('validate_translation_units', ast.unparse(install))
        self.assertEqual(b.FIELD.pattern, r'/segments/(0|[1-9][0-9]*)/(en|notes)\Z')
        self.assertFalse(PREFIX and pathlib.Path(PREFIX).exists())


    def test_unchanged_role_source_and_QA_call_protections(self):
        def definitions(tree):
            return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
        for filename, changed in [('combined_adjudication.py', {'prepare_combined_adjudication'}),
                                  ('scoped_source.py', {'candidate_source_anchors', 'qa'})]:
            old = ast.parse((REPO / 'scripts/optimized_translation' / filename).read_bytes())
            new = ast.parse((CANDIDATES / filename).read_bytes())
            before = definitions(old); after = definitions(new)
            for name in set(before) - changed:
                self.assertEqual(ast.dump(before[name]), ast.dump(after[name]), (filename, name))
            if filename == 'scoped_source.py':
                for name in ('SOURCE_FILES', 'SOURCE_GUARDS', 'KNOWN_BASIS'):
                    def constant(tree):
                        return next(node for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets))
                    self.assertEqual(ast.dump(constant(old)), ast.dump(constant(new)))
                def calls(tree):
                    return [ast.dump(node) for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'validate_translation_units']
                self.assertEqual(calls(old), calls(new)); self.assertEqual(len(calls(new)), 1)
        old_draft = definitions(ast.parse((REPO / 'scripts/optimized_translation/check_role_draft.py').read_bytes()))
        new_draft = definitions(ast.parse((CANDIDATES / 'check_role_draft.py').read_bytes()))
        self.assertEqual(ast.dump(old_draft['main']), ast.dump(new_draft['main']))
        old_read = next(node for node in ast.walk(old_draft['check']) if isinstance(node, ast.FunctionDef) and node.name == 'read')
        new_read = next(node for node in ast.walk(new_draft['check']) if isinstance(node, ast.FunctionDef) and node.name == 'read')
        self.assertEqual(ast.dump(old_read), ast.dump(new_read))


def load_tests(loader, tests, pattern):
    tests.addTests(loader.loadTestsFromModule(test_content_changes))
    tests.addTests(loader.loadTestsFromModule(test_role_draft))
    return tests


if __name__ == '__main__':
    unittest.main(verbosity=2)
