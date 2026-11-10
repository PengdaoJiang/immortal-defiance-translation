"""Pure synthetic reception tests. No real P/C/A, prepare, QA, Git or install."""
import argparse
import ast
import builtins
import copy
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import types
import unittest
from unittest import mock

parser = argparse.ArgumentParser()
for name in ('repository', 'receiver', 'baseline'): parser.add_argument('--' + name, required=True)
args = parser.parse_args()
R, RECEIVER, BASE = (pathlib.Path(getattr(args, key)).resolve() for key in ('repository', 'receiver', 'baseline'))
assert '-B' in sys.orig_argv and sys.flags.dont_write_bytecode
prefix = pathlib.Path(sys._xoptions['pycache_prefix'])
assert prefix.is_absolute() and not prefix.exists() and not prefix.is_symlink()
sys.path.insert(0, str(R / 'scripts/optimized_translation'))
import mainline_bridge as b
import scoped_source as source

reads = []
def read(path):
    raw = path.read_bytes()
    reads.append({'path': path.name, 'bytes': len(raw), 'sha256': b.sha(raw)})
    return ast.parse(raw, filename=str(path))

tree, baseline = read(RECEIVER), read(BASE)
assert reads[1]['bytes'] == 39449 and reads[1]['sha256'] == '0da548c900240a6e22683ff4e26bb1bc7cb3fd9ff2c6566eece7f31a051a1ff1'
names = {'strict_count', 'scope_for', 'check_scope_input', 'census', 'validate_qa', 'checked_totals'}
constants = {'SLICES', 'SUMMARY', 'CONTINUATION', 'COUNT_KEYS'}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in constants for t in n.targets)]
r = dict(b=b, copy=copy, re=re, pathlib=pathlib)
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(RECEIVER), 'exec'), r)
SLICE = 'v06-586-601'
PATH = 'translation/en/units/SU-000589.json'
POINTER = '/segments/42/notes'
SELECTION = [{'path': PATH, 'pointer': POINTER}]
EVIDENCE = {'commit': '1'*40, 'path': 'synthetic/A/output-locks.json', 'bytes': 1, 'sha256': 'f'*64, 'git_blob': '2'*40}

class Snapshot:
    commit = EVIDENCE['commit']
    def verify(self, row): b.need(row == EVIDENCE, 'synthetic exact evidence')
    def evidence(self, path): return EVIDENCE

def fixture(en_count=36):
    before = {}
    for number in range(586, 602):
        path = 'translation/en/units/SU-%06d.json' % number
        before[path] = {'status': 'draft', 'chapter_title_en': 'Invented title', 'notes': 'Invented complete unit note',
                        'segments': [{'en': 'Invented old %d/%d' % (number, j), 'source_paragraph_ids': ['invented-%d-%d' % (number, j)], 'presentation': {'invented': True}} for j in range(79 if number == 601 else 60)]}
    for number in range(586, 589): before['translation/en/units/SU-%06d.json' % number]['segments'][0]['notes'] = 'Invented retained note %d' % number
    before[PATH]['segments'][42]['notes'] = 'Invented complete OLD note; exact suffix.\n'
    after = copy.deepcopy(before)
    changes = []
    def change(path, index, field, value):
        old = before[path]['segments'][index][field]
        after[path]['segments'][index][field] = value
        changes.append({'path': path, 'pointer': '/segments/%d/%s' % (index, field), 'field_kind': field,
                        'operation': 'replace', 'before_present': True, 'after_present': True,
                        'before_sha256': b.sha(old.encode()), 'after_sha256': b.sha(value.encode()),
                        'source_ids': ['invented-%d-%d' % (int(path[-11:-5]), index)], 'source_critical_sha256': 'f'*64})
    change(PATH, 42, 'notes', 'Invented complete NEW note.\n')
    first = next(iter(before))
    for index in range(en_count): change(first, index, 'en', 'Invented accepted %d' % index)
    contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': Snapshot.commit, 'slice': SLICE,
                'scope_units': list(before), 'scope_paragraphs': 979, 'en_changes': en_count,
                'changed_unit_files': 2 if en_count else 1, 'preserved_missing_segment_notes': 975,
                'preserved_present_segment_notes': 3, 'notes_additions': 0, 'note_replacements': 1,
                'accepted_note_replacements': copy.deepcopy(SELECTION), 'scope_previously_counted': False,
                'final_a_lock': copy.deepcopy(EVIDENCE), 'role_ids': ['/root/synthetic_P', '/root/synthetic_C', '/root/synthetic_A']}
    return before, after, changes, contract

def qa_for(before, contract):
    return {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False,
            'entry_authorized': False, 'errors': [], 'warnings': [], 'calls': 1, 'translation_files': 16,
            'candidate_source_anchors_checked': contract['en_changes'] + 1,
            'source_selected_bytes': 1, 'source_index_bytes': 1, 'status_counts': {'draft': 16},
            'scope_units': [pathlib.PurePosixPath(p).stem for p in before],
            'files': [{'source_unit_id': pathlib.PurePosixPath(p).stem, 'status': 'draft',
                       'complete_source_coverage': True, 'title_translated': True, 'segments': len(doc['segments']),
                       'source_paragraphs_covered': len(doc['segments']), 'source_paragraphs_total': len(doc['segments']),
                       'nonempty_english_segments': len(doc['segments']), 'empty_english_segments': 0} for p, doc in before.items()]}

class ReplacementTests(unittest.TestCase):
    def reject(self, values):
        with self.assertRaises(b.Rejected): r['census'](*values)

    def test_exact_complete_replacement_keeps_four_note_census_separate(self):
        before, after, changes, contract = fixture()
        old = copy.deepcopy((before, after, changes, contract))
        r['check_scope_input'](Snapshot(), SLICE, contract, EVIDENCE['path'])
        proof = r['census'](before, after, changes, contract)
        self.assertEqual((before, after, changes, contract), old)
        for key, value in [('en_changes', 36), ('notes_additions', 0), ('note_replacements', 1), ('preserved_present_segment_notes', 3), ('original_present_segment_notes', 4), ('preserved_missing_segment_notes', 975), ('unchanged_en_paragraphs', 943)]: self.assertEqual(proof[key], value)
        self.assertEqual(proof['accepted_note_replacements'], SELECTION)
        self.assertEqual(r['SLICES'][SLICE]['previous'], 585)

    def test_en_count_is_rederived_not_preapproved_as_36(self):
        values = fixture(0)
        r['check_scope_input'](Snapshot(), SLICE, values[3], EVIDENCE['path'])
        self.assertEqual(r['census'](*values)['en_changes'], 0)

    def test_missing_null_empty_and_nonstring_before_or_after_rejected(self):
        for side in (0, 1):
            for value in (None, '', ' \n', [], {}, 0, False, 'MISSING'):
                with self.subTest(side=side, value=value):
                    values = fixture(); segment = values[side][PATH]['segments'][42]
                    if value == 'MISSING': del segment['notes']
                    else: segment['notes'] = value
                    for index, key in [(0, 'before_sha256'), (1, 'after_sha256')]:
                        v = values[index][PATH]['segments'][42].get('notes')
                        values[2][0][key] = b.sha(v.encode()) if type(v) is str else None
                    self.reject(values)

    def test_whole_note_hashes_presence_and_operation_exact(self):
        for key, options in {'before_sha256': [None, 'f'*64, 'B'*64], 'after_sha256': [None, '0'*64, 'bad'], 'before_present': [False, 1, None], 'after_present': [False, 1, None], 'operation': ['add', 'remove', None]}.items():
            for value in options:
                with self.subTest(key=key, value=value):
                    values = fixture(); values[2][0][key] = value; self.reject(values)
        values = fixture(); values[1][PATH]['segments'][42]['notes'] = values[0][PATH]['segments'][42]['notes']; self.reject(values)

    def test_wrong_address_duplicate_omission_or_unselected_change_rejected(self):
        for mutation in ('wrong_path', 'wrong_pointer', 'child_pointer', 'duplicate', 'omitted', 'second_note'):
            with self.subTest(mutation=mutation):
                values = fixture(); row = values[2][0]
                if mutation == 'wrong_path': row['path'] = 'translation/en/units/SU-000590.json'
                elif mutation == 'wrong_pointer': row['pointer'] = '/segments/43/notes'
                elif mutation == 'child_pointer': row['pointer'] += '/0'
                elif mutation == 'duplicate': values[2].append(copy.deepcopy(row))
                elif mutation == 'omitted': values[2].pop(0)
                else: values[1][next(iter(values[0]))]['segments'][0]['notes'] += ' extra'
                self.reject(values)

    def test_reverse_restores_every_unselected_field(self):
        for field in ('unit_note', 'title', 'source', 'presentation', 'status', 'segment_extra', 'unit_extra', 'unselected_en'):
            values = fixture(); doc = values[1][PATH]; segment = doc['segments'][42]
            if field == 'unit_note': doc['notes'] += ' extra'
            elif field == 'title': doc['chapter_title_en'] += ' extra'
            elif field == 'source': segment['source_paragraph_ids'] = ['wrong']
            elif field == 'presentation': segment['presentation']['invented'] = False
            elif field == 'status': doc['status'] = 'accepted'
            elif field == 'segment_extra': segment['unknown'] = 1
            elif field == 'unit_extra': doc['unknown'] = 1
            else: segment['en'] += ' extra'
            with self.subTest(field=field): self.reject(values)

    def test_unselected_null_empty_and_missing_presence_are_preserved(self):
        values = fixture(); first = next(iter(values[0]))
        for side in (0, 1): values[side][first]['segments'][0]['notes'] = None
        r['census'](*values)
        for side in (0, 1): values[side][first]['segments'][0]['notes'] = ''
        r['census'](*values)
        del values[1][first]['segments'][0]['notes']; self.reject(values)

    def test_contract_exact_keys_counts_selection_final_A_and_roles(self):
        contract = fixture()[3]
        mutations = [('note_replacements', x) for x in (None, False, True, 0, 2)] + [('accepted_note_replacements', x) for x in (None, [], SELECTION*2, [{'path': PATH, 'pointer': '/segments/41/notes'}])] + [('notes_additions', 1), ('title_changes', 1), ('accepted_note_additions', SELECTION), ('scope_previously_counted', True), ('role_ids', ['/root/P']*3)]
        for key, value in mutations:
            bad = copy.deepcopy(contract)
            if value is None: bad.pop(key)
            else: bad[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(b.Rejected): r['check_scope_input'](Snapshot(), SLICE, bad, EVIDENCE['path'])
        for key in ('commit', 'path', 'sha256', 'git_blob', 'bytes'):
            bad = copy.deepcopy(contract); bad['final_a_lock'][key] = 2 if key == 'bytes' else 'wrong'
            with self.subTest(final_A=key), self.assertRaises(b.Rejected): r['check_scope_input'](Snapshot(), SLICE, bad, EVIDENCE['path'])

    def test_legacy_scopes_cannot_receive_replacement_fields(self):
        for selected in r['SLICES']:
            if selected == SLICE: continue
            values = fixture(); values[3]['slice'] = selected
            with self.subTest(slice=selected): self.reject(values)

    def test_QA_counts_replacement_as_paragraph_operation_once(self):
        before, _, changes, contract = fixture(); qa = qa_for(before, contract)
        r['validate_qa'](qa, contract, before)
        anchors = source.candidate_source_anchors([{'changes': changes}], {'units': [], 'paragraphs': [{'paragraph_id': c['source_ids'][0], 'critical_sha256': 'F'*64} for c in changes]})
        self.assertEqual(anchors['candidate_paragraph_anchors_checked'], 37)
        for key, value in [('candidate_source_anchors_checked', 36), ('candidate_source_anchors_checked', 38), ('calls', 2), ('valid', False)]:
            bad = copy.deepcopy(qa); bad[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(b.Rejected): r['validate_qa'](bad, contract, before)

    def test_totals_keep_seven_additions_and_only_exact_boundary_changes(self):
        proof = r['census'](*fixture())
        text = '本轮本地累计600单元、35000源段；按全书120697源段计落稿覆盖%.2f%%；实际900处en改动、7处完整notes新增。\nV06已装至585；保留所有其它句子。\n' % (100*35000/120697)
        raw = text.encode()
        class SummarySnapshot:
            commit = Snapshot.commit
            content = raw
            def verify(self, row): pass
            def read(self, path): return self.content
        totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': Snapshot.commit, 'units': 600, 'paragraphs': 35000, 'en_changes': 900, 'notes_additions': 7, 'continuation_evidence': {'path': r['CONTINUATION']}}
        after, updated = r['checked_totals'](SummarySnapshot(), totals, raw, SLICE, proof)
        self.assertEqual(after, {'units': 616, 'paragraphs': 35979, 'en_changes': 936, 'notes_additions': 7})
        self.assertIn('7处完整notes新增。', updated)
        self.assertIn('V06已装至601；保留所有其它句子。', updated)
        for bad in (text.replace('585', '601'), text.replace('585', '5850'), text+'V06已装至585'):
            snapshot = SummarySnapshot(); snapshot.content = bad.encode()
            with self.subTest(text=bad), self.assertRaisesRegex(b.Rejected, 'rolling boundary'): r['checked_totals'](snapshot, totals, bad.encode(), SLICE, proof)

    def test_install_records_separate_replacements_without_installing(self):
        proof = r['census'](*fixture())
        install = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        nodes = [n for n in install.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('record', 'extra') or isinstance(n, ast.If) and "state['proof'].get('note_replacements', 0)" == ast.unparse(n.test) and not any(isinstance(x, ast.Subscript) and ast.unparse(x).startswith("proof['native_projection']") for x in ast.walk(n))]
        ns = {'state': {'proof': proof, 'technical': 'synthetic/evidence', 'installation': 'synthetic/install', 'totals_before': {}, 'totals_after': {'units': 616, 'paragraphs': 35979, 'en_changes': 936, 'notes_additions': 7}}, 'args': types.SimpleNamespace(slice=SLICE, plan_sha256='f'*64), 'when': 'synthetic UTC', 'OUTLET': '/root/advance_translation_m6', 'plan': {'adjudication': EVIDENCE, 'role_ids': fixture()[3]['role_ids']}, 's': Snapshot(), 'json': json, 'COUNT_KEYS': r['COUNT_KEYS']}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), '<synthetic-record-only>', 'exec'), ns)
        self.assertIn('4 originally present segment notes; 1 exact complete existing-note replacements', ns['record'].decode())
        self.assertIn('3 retained complete notes and 975 retained missing keys', ns['record'].decode())
        self.assertIn('7 complete-note additions', ns['extra'])
        self.assertIn('Complete existing-note replacements in this scope: 1', ns['extra'])
        self.assertIn(POINTER, ns['extra'])

    def test_mechanical_checks_perform_zero_data_IO(self):
        values = fixture(); qa = qa_for(values[0], values[3])
        with mock.patch.object(pathlib.Path, 'open', side_effect=AssertionError('unexpected file I/O')), mock.patch.object(builtins, 'open', side_effect=AssertionError('unexpected file I/O')), mock.patch.object(subprocess, 'check_output', side_effect=AssertionError('unexpected process I/O')):
            r['check_scope_input'](Snapshot(), SLICE, values[3], EVIDENCE['path'])
            r['census'](*values)
            r['validate_qa'](qa, values[3], values[0])

    def test_unchanged_guards_preflight_totals_and_atomic_writer(self):
        old_defs = {n.name: ast.dump(n) for n in baseline.body if isinstance(n, ast.FunctionDef)}
        new_defs = {n.name: ast.dump(n) for n in tree.body if isinstance(n, ast.FunctionDef)}
        changed = {name for name in old_defs if old_defs[name] != new_defs[name]}
        self.assertEqual(changed, {'check_scope_input', 'census', 'validate_qa', 'install'})
        old_nodes = [n for n in baseline.body if not isinstance(n, ast.FunctionDef) and not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))]
        new_nodes = [n for n in tree.body if not isinstance(n, ast.FunctionDef) and not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))]
        self.assertEqual(ast.dump(ast.Module(body=old_nodes, type_ignores=[])), ast.dump(ast.Module(body=new_nodes, type_ignores=[])))
        old_install = next(n for n in baseline.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        new_install = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        def writer_tail(node): return [ast.dump(n) for n in node.body[next(i for i,n in enumerate(node.body) if isinstance(n, ast.Expr) and "'clean prestate immediately before sole writer'" in ast.unparse(n)):]]
        self.assertEqual(writer_tail(old_install), writer_tail(new_install))
        old_map = next(n.value for n in baseline.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))
        self.assertEqual({k:v for k,v in r['SLICES'].items() if k != SLICE}, ast.literal_eval(old_map))

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ReplacementTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({'explicit_test_source_reads': reads, 'explicit_test_source_read_bytes': sum(x['bytes'] for x in reads), 'synthetic_units': 16, 'synthetic_paragraphs': 979, 'synthetic_document_bytes_in_memory': sum(len(b.canonical(d)) for d in fixture()[0].values()), 'mechanical_data_file_reads': 0, 'mechanical_data_file_writes': 0, 'prepare_calls': 0, 'real_QA_calls': 0, 'Git_calls': 0, 'install_calls': 0, 'pycache_prefix_exists': prefix.exists()}, sort_keys=True))
    sys.exit(not result.wasSuccessful())
