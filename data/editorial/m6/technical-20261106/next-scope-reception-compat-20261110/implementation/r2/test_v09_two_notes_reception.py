"""Only affected V09 two-note synthetic tests, with exact r1 source proof.

No old 14-test/all-scope suite is run. Supply the unchanged r1 support test file
explicitly, along with repository, r2 receiver and r1 baseline receiver paths.
"""
import argparse
import ast
import copy
import importlib.util
import pathlib
import sys
import unittest

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--receiver', required=True)
parser.add_argument('--baseline', required=True)
parser.add_argument('--r1-support', required=True)
args, remaining = parser.parse_known_args()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
assert not pathlib.Path(prefix).is_relative_to(pathlib.Path(args.repository).resolve())
sys.argv = [sys.argv[0], '--repository', args.repository, '--receiver', args.receiver,
            '--baseline', args.baseline, *remaining]
spec = importlib.util.spec_from_file_location('unchanged_r1_fixture_support', args.r1_support)
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
# Importing r1 defines its tests but does not load or execute their suite.
b, r, old_r = support.b, support.r, support.old_r
V09, NOTE_PATH = support.V09, support.NOTE_PATH
SELECTED_NOTES = [{'path': NOTE_PATH, 'pointer': '/segments/18/notes'},
                  {'path': NOTE_PATH, 'pointer': '/segments/38/notes'}]
NOTE19 = 'Complete invented disclosure of an unresolved source phrase and a contextual English choice.'


def two_component_fixture():
    f = support.ScopeFixture(V09)
    predecessor_originals = {path: raw for path, raw in f.data.items() if path.startswith('fixture/old/')}
    current = copy.deepcopy(f.selected_edges[0]['producer_inputs'])
    segment = f.doc(NOTE_PATH)['segments'][18]
    change = {'path': NOTE_PATH, 'pointer': '/segments/18/notes', 'field': 'notes',
        'target_segment_id': segment['target_segment_id'],
        'source_paragraph_ids': segment['source_paragraph_ids'], 'op': 'add',
        'before_present': False, 'before': None, 'after_present': True, 'after': NOTE19,
        'joint_carrier': {'target_segment_id': segment['target_segment_id'],
            'source_paragraph_ids': segment['source_paragraph_ids'],
            'en_unchanged': segment['en'], 'notes_after': NOTE19, 'inseparable': True,
            'condition': 'Invented successor full English and full note are selected together.'}}
    f.put('fixture/local/P/input-locks.json', {'producer_task_id': '/root/old_p', 'current': current})
    f.put('fixture/local/P/changes.json', {'producer_task_id': '/root/old_p', 'change_count': 1, 'changes': [change]})
    f.put('fixture/local/P/output-locks.json', {'producer_task_id': '/root/old_p', 'outputs': []})
    f.put('fixture/local/C/input-locks.json', {'counter_reviewer_task_id': '/root/old_c',
        'producer_task_id': '/root/old_p', 'exact_producer': []})
    f.put('fixture/local/C/output-locks.json', {'counter_reviewer_task_id': '/root/old_c',
        'producer_task_id': '/root/old_p', 'files': []})
    f.components.append({'component_id': 'local', 'producer_task_id': '/root/old_p',
        'counter_reviewer_task_id': '/root/old_c',
        'producer_output_lock': f.evidence('fixture/local/P/output-locks.json'),
        'counter_output_lock': f.evidence('fixture/local/C/output-locks.json'),
        'change_file': f.evidence('fixture/local/P/changes.json'),
        'accepted_change_pointers': ['/changes/0']})
    f.selected_edges.append({'component_id': 'local', 'producer_inputs': current, 'counter_inputs': []})
    f.seal_component(1)
    assert all(f.data[path] == raw for path, raw in predecessor_originals.items())
    before, after, plan, contract = f.reception()
    contract.update(notes_additions=2, accepted_note_additions=copy.deepcopy(SELECTED_NOTES),
                    preserved_missing_segment_notes=847)
    assert all(f.data[path] == raw for path, raw in predecessor_originals.items())
    return f, (before, after, plan, contract)


class V09TwoNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture, cls.good = two_component_fixture()

    def case(self):
        return copy.deepcopy(self.good)

    def test_two_existing_component_plan_preserves_original_seven_en_and_both_full_carriers(self):
        before, after, plan, contract = self.case()
        r['check_scope_input'](self.fixture, V09, contract, support.ROOT)
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'],
            proof['notes_additions'], proof['unchanged_en_paragraphs'],
            proof['preserved_missing_segment_notes'], proof['preserved_present_segment_notes']),
            (16, 856, 7, 2, 849, 847, 7))
        self.assertNotIn('title_changes', proof)
        self.assertEqual(len(plan['components']), 2)
        self.assertEqual(len(plan['role_ids']), 3)
        self.assertEqual(len(plan['changes']), 9)
        self.assertEqual(sum(row['field_kind'] == 'en' for row in plan['changes']), 7)
        self.assertEqual(set(plan['target_outputs']), {next(iter(before)), NOTE_PATH})
        for index, note in ((18, NOTE19), (38, support.NOTE)):
            self.assertNotIn('notes', before[NOTE_PATH]['segments'][index])
            self.assertEqual(after[NOTE_PATH]['segments'][index]['notes'], note)
            self.assertEqual(before[NOTE_PATH]['segments'][index]['en'], after[NOTE_PATH]['segments'][index]['en'])
        self.assertTrue(all(not row['native_mutation_supported'] for row in plan['changes'] if row['field_kind'] == 'notes'))
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in self.fixture.read_paths))
        self.assertEqual(self.fixture.git_calls, [])

    def test_contract_requires_exact_ordered_two_note_selection_and_no_title(self):
        _, _, _, contract = self.case()
        for mutation in ('p39_only', 'p19_only', 'zero', 'three', 'boolean', 'reversed', 'duplicate',
                         'third_selection', 'wrong_path', 'wrong_pointer', 'v08_note', 'missing_selection',
                         'title_zero', 'title_one'):
            bad = copy.deepcopy(contract)
            if mutation in ('p39_only', 'p19_only'):
                bad['notes_additions'] = 1
                bad['accepted_note_additions'] = [copy.deepcopy(SELECTED_NOTES[int(mutation == 'p39_only')])]
            elif mutation in ('zero', 'three', 'boolean'):
                bad['notes_additions'] = {'zero': 0, 'three': 3, 'boolean': True}[mutation]
            elif mutation == 'reversed': bad['accepted_note_additions'].reverse()
            elif mutation == 'duplicate': bad['accepted_note_additions'][1] = copy.deepcopy(SELECTED_NOTES[0])
            elif mutation == 'third_selection': bad['accepted_note_additions'].append({'path': NOTE_PATH, 'pointer': '/segments/19/notes'})
            elif mutation == 'wrong_path': bad['accepted_note_additions'][0]['path'] = next(iter(contract['scope_units']))
            elif mutation == 'wrong_pointer': bad['accepted_note_additions'][0]['pointer'] = '/segments/19/notes'
            elif mutation == 'v08_note': bad['accepted_note_additions'][0] = {'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}
            elif mutation == 'missing_selection': del bad['accepted_note_additions']
            else: bad['title_changes'] = int(mutation == 'title_one')
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['check_scope_input'](self.fixture, V09, bad, support.ROOT)

    def test_old_single_p39_candidate_is_now_rejected_by_both_boundaries(self):
        before, after, plan, contract = self.case()
        del after[NOTE_PATH]['segments'][18]['notes']
        plan['changes'] = [row for row in plan['changes'] if row['pointer'] != '/segments/18/notes']
        contract.update(notes_additions=1, accepted_note_additions=[copy.deepcopy(SELECTED_NOTES[1])],
                        preserved_missing_segment_notes=848)
        old_r['check_scope_input'](self.fixture, V09, contract, support.ROOT)
        self.assertEqual(old_r['census'](before, after, plan['changes'], contract)['notes_additions'], 1)
        with self.assertRaises(b.Rejected): r['check_scope_input'](self.fixture, V09, contract, support.ROOT)
        with self.assertRaises(b.Rejected): r['census'](before, after, plan['changes'], contract)

    def test_each_note_rejects_replace_remove_wrong_presence_hash_and_partial_payload(self):
        for index in (18, 38):
            for mutation in ('replace', 'remove', 'before_present', 'after_present', 'before_hash',
                             'after_hash', 'omitted', 'partial', 'empty', 'null', 'duplicate'):
                before, after, plan, contract = self.case()
                note = next(row for row in plan['changes'] if row['pointer'] == '/segments/%d/notes' % index)
                if mutation in ('replace', 'remove'): note['operation'] = mutation
                elif mutation == 'before_present': note['before_present'] = True
                elif mutation == 'after_present': note['after_present'] = False
                elif mutation == 'before_hash': note['before_sha256'] = 'f' * 64
                elif mutation == 'after_hash': note['after_sha256'] = 'f' * 64
                elif mutation == 'omitted': del after[NOTE_PATH]['segments'][index]['notes']
                elif mutation in ('partial', 'empty', 'null'):
                    after[NOTE_PATH]['segments'][index]['notes'] = {'partial': 'Partial note', 'empty': '', 'null': None}[mutation]
                else: plan['changes'].append(copy.deepcopy(note))
                with self.subTest(index=index, mutation=mutation), self.assertRaises(b.Rejected):
                    r['census'](before, after, plan['changes'], contract)

    def test_no_third_note_or_self_consistent_unselected_pointer_can_be_added(self):
        for mutation in ('third_note', 'third_operation', 'relocate19', 'relocate39'):
            before, after, plan, contract = self.case()
            if mutation.startswith('relocate'):
                index = 18 if mutation == 'relocate19' else 38
                note = next(row for row in plan['changes'] if row['pointer'] == '/segments/%d/notes' % index)
                after[NOTE_PATH]['segments'][19]['notes'] = after[NOTE_PATH]['segments'][index].pop('notes')
                note['pointer'] = '/segments/19/notes'
            else:
                after[NOTE_PATH]['segments'][19]['notes'] = 'Third complete invented note'
                if mutation == 'third_operation':
                    note = copy.deepcopy(next(row for row in plan['changes'] if row['field_kind'] == 'notes'))
                    note.update(pointer='/segments/19/notes', after_sha256=b.sha(b'Third complete invented note'))
                    plan['changes'].append(note)
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], contract)

    def test_counts_cannot_mix_notes_with_en_or_reuse_old_missing_count(self):
        for field, value in (('en_changes', 8), ('en_changes', 9), ('notes_additions', 1),
                             ('notes_additions', 3), ('scope_paragraphs', 855),
                             ('preserved_missing_segment_notes', 848), ('preserved_present_segment_notes', 8),
                             ('changed_unit_files', 1)):
            before, after, plan, contract = self.case(); contract[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], contract)

    def test_two_new_notes_preserve_full_english_existing_notes_and_entire_unit(self):
        for mutation in ('english19', 'english39', 'existing_null', 'existing_empty', 'existing_string',
                         'unit_note', 'title', 'source', 'tid', 'presentation', 'status'):
            before, after, plan, contract = self.case(); en_path = next(iter(before))
            if mutation.startswith('english'):
                after[NOTE_PATH]['segments'][18 if mutation == 'english19' else 38]['en'] += ' extra'
            elif mutation.startswith('existing'):
                index = {'existing_null': 10, 'existing_empty': 11, 'existing_string': 12}[mutation]
                after[en_path]['segments'][index]['notes'] = 'changed'
            elif mutation == 'unit_note': after[NOTE_PATH]['notes'] += ' extra'
            elif mutation == 'title': after[NOTE_PATH]['chapter_title_en'] += ' extra'
            elif mutation == 'source': after[NOTE_PATH]['source_critical_sha256'] = 'f' * 64
            elif mutation == 'tid': after[NOTE_PATH]['segments'][18]['target_segment_id'] = 'wrong'
            elif mutation == 'presentation': after[NOTE_PATH]['segments'][18]['presentation'] = {'invented': True}
            else: after[NOTE_PATH]['status'] = 'approved'
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], contract)

    def test_nine_source_anchors_and_existing_qa_contract_count_two_notes_once(self):
        before, _, plan, contract = self.case()
        self.assertEqual(support.source.candidate_source_anchors([plan], self.fixture.source),
            {'candidate_source_anchors_checked': 9, 'candidate_paragraph_anchors_checked': 9,
             'candidate_title_anchors_checked': 0})
        qa = support.qa_result(before, contract)
        self.assertEqual(qa['candidate_source_anchors_checked'], 9)
        r['validate_qa'](qa, contract, before)
        for field, value in (('candidate_source_anchors_checked', 8), ('candidate_source_anchors_checked', 10),
                             ('translation_files', 15), ('calls', 2)):
            bad = copy.deepcopy(qa); bad[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(b.Rejected):
                r['validate_qa'](bad, contract, before)

    def test_exact_two_v09_guard_source_replacements_restore_the_entire_r1(self):
        before = pathlib.Path(args.baseline).read_text().splitlines(keepends=True)
        after = pathlib.Path(args.receiver).read_text().splitlines(keepends=True)
        self.assertEqual(len(before), len(after))
        different = [index for index, pair in enumerate(zip(before, after)) if pair[0] != pair[1]]
        self.assertEqual(len(different), 2)
        for index in different:
            self.assertIn('b.need(', after[index])
            self.assertIn("'translation/en/units/SU-001141.json'", before[index])
            self.assertIn("'pointer': '/segments/38/notes'", before[index])
            self.assertNotIn("'pointer': '/segments/18/notes'", before[index])
            self.assertIn("'pointer': '/segments/18/notes'", after[index])
            self.assertIn("'pointer': '/segments/38/notes'", after[index])
            after[index] = before[index]
        self.assertEqual(''.join(after), ''.join(before))
        def normalized(tree):
            tree = copy.deepcopy(tree)
            for name in ('check_scope_input', 'census'):
                function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
                prior = next(node for node in support.baseline_ast.body if isinstance(node, ast.FunctionDef) and node.name == name)
                if name == 'check_scope_input':
                    target = next(node for node in ast.walk(function) if isinstance(node, ast.If)
                        and ast.unparse(node.test) == "selected == 'v09-1131-1146'")
                    source = next(node for node in ast.walk(prior) if isinstance(node, ast.If)
                        and ast.unparse(node.test) == "selected == 'v09-1131-1146'")
                else:
                    target = next(node for node in ast.walk(function) if isinstance(node, ast.If)
                        and ast.unparse(node.test) == "scope_contract.get('slice') == 'v09-1131-1146'")
                    source = next(node for node in ast.walk(prior) if isinstance(node, ast.If)
                        and ast.unparse(node.test) == "scope_contract.get('slice') == 'v09-1131-1146'")
                self.assertEqual(len(target.body), 1)
                target.body = copy.deepcopy(source.body)
            return ast.dump(tree, include_attributes=False)
        self.assertEqual(normalized(support.candidate_ast), ast.dump(support.baseline_ast, include_attributes=False))
        # This proves every other scope, including V07/V08 branches, and all
        # code/QA/atomic writer/launch protections remain exact without reruns.


if __name__ == '__main__':
    unittest.main(verbosity=2)
