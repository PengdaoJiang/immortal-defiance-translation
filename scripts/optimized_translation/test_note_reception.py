"""Invented 16-unit/908-paragraph protocol fixtures, never real literary QA.

Run with explicit --repository and --receiver, both before and after retention.
No proposal-directory address is a permanent test dependency.
"""
import argparse
import ast
import copy
import pathlib
import sys
import unittest

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--receiver', required=True)
args, remaining = parser.parse_known_args()
repository = pathlib.Path(args.repository).resolve()
receiver = pathlib.Path(args.receiver).resolve()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
assert (repository / 'scripts/optimized_translation/test_title_reception.py').is_file()
sys.path.insert(0, str(repository / 'scripts/optimized_translation'))
# The existing test support consumes --receiver and leaves unittest arguments.
sys.argv = [sys.argv[0], '--receiver', str(receiver), *remaining]
import mainline_bridge as b
import scoped_source as source
from test_title_reception import TitleFixture, r, in_memory_prepare, receiver_ast
extra_names = {'SUMMARY', 'COUNT_KEYS', 'CONTINUATION'}
extra_nodes = [node for node in receiver_ast.body if isinstance(node, ast.FunctionDef) and node.name == 'checked_totals' or isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in extra_names for target in node.targets)]
exec(compile(ast.Module(body=extra_nodes, type_ignores=[]), str(receiver), 'exec'), r)

SLICE = 'v08-907-922'
NOTE_PATH = 'translation/en/units/SU-000914.json'
NOTE_POINTER = '/segments/53/notes'
TITLE_PATH = 'translation/en/units/SU-000912.json'
EN_PATH = 'translation/en/units/SU-000907.json'
NOTE = 'Complete invented uncertainty note. No replacement reading is supplied.'


class SyntheticV08(TitleFixture):
    def __init__(self):
        super().__init__()
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        self.source = {'units': [], 'paragraphs': []}
        self.bases = {}
        for number in range(907, 923):
            unit = 'SU-%06d' % number
            unit_hash = b.sha(('invented unit basis ' + unit).encode()).upper()
            heading = 'Invented heading ' + unit
            unit_row = {'source_unit_id': unit, 'critical_sha256': unit_hash,
                        'source_line_start': number * 100,
                        'title_zh': 'Invented title ' + unit,
                        'heading_critical': heading,
                        'source_anchor_sha256': b.sha(heading.encode()).upper()}
            self.source['units'].append(unit_row)
            segments = []
            for index in range(68 if number == 922 else 56):
                paragraph = unit + '-P%04d' % (index + 1)
                text = 'Invented source ' + paragraph
                digest = b.sha(text.encode()).upper()
                self.source['paragraphs'].append({'paragraph_id': paragraph,
                    'source_unit_id': unit, 'critical_sha256': digest,
                    'diplomatic_sha256': digest, 'zh_critical': text,
                    'zh_diplomatic': text, 'source_line': number * 100 + index + 1,
                    'patch_ids': []})
                segment = {'target_segment_id': unit + '-T%04d' % (index + 1),
                           'source_paragraph_ids': [paragraph],
                           'en': 'Invented old English ' + paragraph}
                if number == 907 and index in (14, 15, 16):
                    segment['notes'] = (None, '', 'Existing complete invented note.')[index - 14]
                segments.append(segment)
            path = 'translation/en/units/' + unit + '.json'
            self.put(path, {'schema_version': 1, 'source_unit_id': unit,
                           'source_critical_sha256': unit_hash, 'status': 'draft',
                           'chapter_title_en': 'Old invented title ' + unit,
                           'notes': 'Complete invented unit note.', 'segments': segments})
            self.bases[path] = self.evidence(path)
        for kind in ('units', 'paragraphs'):
            path = self.index['files'][kind]['path']
            self.data[path] = b'\n'.join(b.canonical(row) for row in self.source[kind]) + b'\n'
            self.admitted.pop(path)
            self.index['files'][kind] = {**self.evidence(path), 'ranges': {}}
        self.admitted = {row['path']: row for row in self.index['files'].values()}
        current = [*self.bases.values(), *[self.evidence(row['path']) for row in self.index['files'].values()]]
        self.put('fixture/old/P/input-locks.json', {'producer_task_id': '/root/old_p', 'current': current})
        self.selected_edges[0]['producer_inputs'] = current
        changes = []
        for index in range(13):
            segment = self.doc(EN_PATH)['segments'][index]
            changes.append({'path': EN_PATH, 'pointer': '/segments/%d/en' % index,
                            'target_segment_id': segment['target_segment_id'],
                            'source_paragraph_ids': segment['source_paragraph_ids'],
                            'before': segment['en'], 'after': segment['en'] + ' revised.'})
        segment = self.doc(NOTE_PATH)['segments'][53]
        changes.append({'path': NOTE_PATH, 'pointer': NOTE_POINTER,
                        'target_segment_id': segment['target_segment_id'],
                        'source_paragraph_ids': segment['source_paragraph_ids'],
                        'op': 'add', 'before_present': False, 'before': None,
                        'after_present': True, 'after': NOTE,
                        'joint_carrier': {'complete_en': segment['en'],
                                          'literary_condition': 'Invented complete English and note are one selected candidate.'}})
        self.put('fixture/old/P/changes.json', {'producer_task_id': '/root/old_p', 'change_count': len(changes), 'changes': changes})
        self.components[0]['accepted_change_pointers'] = ['/changes/%d' % index for index in range(len(changes))]
        self.ai['target_bases'] = list(self.bases.values())
        self.ai['source_inputs'] = [self.evidence(row['path']) for row in self.index['files'].values()]
        self.ai['interfaces'] = []
        unit_row = self.source['units'][5]
        base = self.bases[TITLE_PATH]
        before = self.doc(TITLE_PATH)['chapter_title_en']
        after = 'New complete invented title'
        change = {'path': TITLE_PATH, 'pointer': '/chapter_title_en',
                  'source_unit_id': 'SU-000912', 'source_heading_anchor': 'SU-000912#heading',
                  'source_line': unit_row['source_line_start'], 'source_title_zh': unit_row['title_zh'],
                  'heading_critical': unit_row['heading_critical'],
                  'source_anchor_sha256': unit_row['source_anchor_sha256'],
                  'source_unit_critical_sha256': unit_row['critical_sha256'],
                  'base_git_revision': 'e' * 40, 'base_file_bytes': base['bytes'],
                  'base_file_sha256': base['sha256'], 'base_git_blob': base['git_blob'],
                  'before': before, 'after': after,
                  'before_utf8_sha256': b.sha(before.encode()),
                  'after_utf8_sha256': b.sha(after.encode()), 'reason': 'invented test only'}
        self.put(self.title_path, {'schema_version': 1, 'role': 'producer',
                 'producer_task_id': '/root/old_p', 'base_git_revision': 'e' * 40,
                 'changes': [change]})
        # Existing support seals synthetic role locks. No real role original is read.
        self.seal_title()
        self.read_paths.clear()

    def reception(self):
        plan, patches = in_memory_prepare(self)
        before = {path: self.doc(path) for path in self.bases}
        after = {path: b.strict_json(patches[path]) if path in patches else copy.deepcopy(doc) for path, doc in before.items()}
        contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': self.commit,
                    'slice': SLICE, 'scope_units': list(before), 'scope_paragraphs': 908,
                    'en_changes': 13, 'title_changes': 1, 'changed_unit_files': 3,
                    'preserved_missing_segment_notes': 904, 'preserved_present_segment_notes': 3,
                    'notes_additions': 1, 'accepted_note_additions': [{'path': NOTE_PATH, 'pointer': NOTE_POINTER}],
                    'scope_previously_counted': False, 'final_a_lock': plan['adjudication'],
                    'role_ids': plan['role_ids']}
        return before, after, plan, contract


def qa_result(before):
    return {'valid': True, 'new_approval': False, 'validation_only': True,
            'production_authorized': False, 'entry_authorized': False, 'errors': [], 'warnings': [],
            'calls': 1, 'translation_files': 16, 'candidate_source_anchors_checked': 15,
            'candidate_paragraph_anchors_checked': 14, 'candidate_title_anchors_checked': 1,
            'source_selected_bytes': 100, 'source_index_bytes': 100, 'status_counts': {'draft': 16},
            'scope_units': [pathlib.PurePosixPath(path).stem for path in before],
            'files': [{'source_unit_id': doc['source_unit_id'], 'status': 'draft',
                       'complete_source_coverage': True, 'title_translated': True,
                       'segments': len(doc['segments']), 'source_paragraphs_covered': len(doc['segments']),
                       'source_paragraphs_total': len(doc['segments']),
                       'nonempty_english_segments': len(doc['segments']), 'empty_english_segments': 0}
                      for doc in before.values()]}


class NoteReceptionTests(unittest.TestCase):
    def test_existing_typed_add_body_and_title_form_one_exact_invented_plan(self):
        f = SyntheticV08(); before, after, plan, contract = f.reception()
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'], proof['notes_additions'], proof['title_changes']), (16, 908, 13, 1, 1))
        self.assertEqual(proof['unchanged_en_paragraphs'], 895)
        self.assertEqual(proof['preserved_missing_segment_notes'] + proof['preserved_present_segment_notes'] + proof['notes_additions'], 908)
        self.assertEqual(before[NOTE_PATH]['segments'][53]['en'], after[NOTE_PATH]['segments'][53]['en'])
        self.assertEqual(after[NOTE_PATH]['segments'][53]['notes'], NOTE)
        self.assertEqual(len(plan['changes']), 15)
        self.assertEqual(set(plan['target_outputs']), {EN_PATH, NOTE_PATH, TITLE_PATH})
        self.assertFalse(next(row for row in plan['changes'] if row['field_kind'] == 'notes')['native_mutation_supported'])
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))
        self.assertEqual(source.candidate_source_anchors([plan], f.source), {'candidate_source_anchors_checked': 15, 'candidate_paragraph_anchors_checked': 14, 'candidate_title_anchors_checked': 1})
        r['check_scope_input'](f, SLICE, contract, plan['adjudication']['path'])
        r['validate_qa'](qa_result(before), contract, before)

    def test_exact_notes_before_presence_full_hash_and_selection_are_required(self):
        before, after, plan, contract = SyntheticV08().reception()
        for mutation in ('selection_missing', 'selection_wrong', 'slice_wrong', 'duplicate', 'unselected', 'hash', 'replace', 'remove', 'before_present', 'before_hash', 'after_present', 'empty', 'null', 'note_missing'):
            old, new, changes, scope = copy.deepcopy((before, after, plan['changes'], contract))
            note = next(row for row in changes if row['field_kind'] == 'notes')
            if mutation == 'selection_missing': del scope['accepted_note_additions']
            elif mutation == 'selection_wrong': scope['accepted_note_additions'][0]['pointer'] = '/segments/52/notes'
            elif mutation == 'slice_wrong': scope['slice'] = 'v08-891-906'
            elif mutation == 'duplicate': changes.append(copy.deepcopy(note))
            elif mutation == 'unselected': new[NOTE_PATH]['segments'][52]['notes'] = 'unselected'
            elif mutation == 'hash': note['after_sha256'] = 'f' * 64
            elif mutation in ('replace', 'remove'): note['operation'] = mutation
            elif mutation == 'before_present': note['before_present'] = True
            elif mutation == 'before_hash': note['before_sha256'] = 'f' * 64
            elif mutation == 'after_present': note['after_present'] = False
            elif mutation == 'empty': new[NOTE_PATH]['segments'][53]['notes'] = ''; note['after_sha256'] = b.sha(b'')
            elif mutation == 'null': new[NOTE_PATH]['segments'][53]['notes'] = None
            else: del new[NOTE_PATH]['segments'][53]['notes']
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](old, new, changes, scope)

    def test_present_null_empty_and_string_notes_cannot_be_replaced_or_removed(self):
        before, after, plan, contract = SyntheticV08().reception()
        for index in (14, 15, 16):
            for remove in (False, True):
                new = copy.deepcopy(after)
                if remove: del new[EN_PATH]['segments'][index]['notes']
                else: new[EN_PATH]['segments'][index]['notes'] = 'changed'
                with self.subTest(index=index, remove=remove), self.assertRaises(b.Rejected):
                    r['census'](before, new, plan['changes'], contract)

    def test_note_only_file_and_whole_scope_count_cannot_be_lost_or_recounted_as_en(self):
        before, after, plan, contract = SyntheticV08().reception()
        for field, value in (('scope_paragraphs', 907), ('en_changes', 14), ('changed_unit_files', 2), ('notes_additions', 0), ('notes_additions', False), ('preserved_missing_segment_notes', 905), ('preserved_present_segment_notes', 4)):
            scope = copy.deepcopy(contract); scope[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], scope)

    def test_en_retention_is_not_an_en_revision_and_body_hashes_are_exact(self):
        before, after, plan, contract = SyntheticV08().reception()
        for mutation in ('extra_en', 'wrong_before_hash', 'wrong_after_hash', 'no_op'):
            new, changes = copy.deepcopy((after, plan['changes']))
            en = next(row for row in changes if row['field_kind'] == 'en')
            if mutation == 'extra_en': new[NOTE_PATH]['segments'][53]['en'] += ' unselected'
            elif mutation == 'wrong_before_hash': en['before_sha256'] = 'f' * 64
            elif mutation == 'wrong_after_hash': en['after_sha256'] = 'f' * 64
            else: new[EN_PATH]['segments'][0]['en'] = before[EN_PATH]['segments'][0]['en']
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, new, changes, contract)

    def test_title_source_bindings_status_presentation_and_unit_notes_are_preserved(self):
        before, after, plan, contract = SyntheticV08().reception()
        for mutation in ('title_missing', 'title_extra', 'source', 'tid', 'status', 'presentation', 'unit_note'):
            new, changes = copy.deepcopy((after, plan['changes']))
            if mutation == 'title_missing': changes.pop()
            elif mutation == 'title_extra': new[NOTE_PATH]['chapter_title_en'] += ' extra'
            elif mutation == 'source': new[NOTE_PATH]['source_critical_sha256'] = 'f' * 64
            elif mutation == 'tid': new[NOTE_PATH]['segments'][53]['target_segment_id'] = 'wrong'
            elif mutation == 'status': new[NOTE_PATH]['status'] = 'approved'
            elif mutation == 'presentation': new[NOTE_PATH]['segments'][53]['presentation'] = {'invented': True}
            else: new[NOTE_PATH]['notes'] = 'changed'
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, new, changes, contract)

    def test_scope_allows_only_the_one_explicit_v08_note_addition(self):
        f = SyntheticV08(); _, _, plan, contract = f.reception()
        for mutation in ('missing_selection', 'wrong_selection', 'empty_selection', 'extra_selection', 'missing_title', 'zero_title', 'two_notes', 'false_notes', 'old_scope'):
            scope = copy.deepcopy(contract); selected = SLICE
            if mutation == 'missing_selection': del scope['accepted_note_additions']
            elif mutation == 'wrong_selection': scope['accepted_note_additions'][0]['path'] = EN_PATH
            elif mutation == 'empty_selection': scope['accepted_note_additions'] = []
            elif mutation == 'extra_selection': scope['accepted_note_additions'].append({'path': NOTE_PATH, 'pointer': '/segments/52/notes'})
            elif mutation == 'missing_title': del scope['title_changes']
            elif mutation == 'zero_title': scope['title_changes'] = 0
            elif mutation == 'two_notes': scope['notes_additions'] = 2
            elif mutation == 'false_notes': scope['notes_additions'] = False
            else: selected = 'v08-891-906'; scope['slice'] = selected; scope['scope_units'] = r['scope_for'](selected)
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['check_scope_input'](f, selected, scope, plan['adjudication']['path'])

    def test_qa_counts_note_anchor_once_without_inventing_an_en_change(self):
        before, _, _, contract = SyntheticV08().reception()
        qa = qa_result(before)
        r['validate_qa'](qa, contract, before)
        for field, value in (('candidate_source_anchors_checked', 14), ('candidate_paragraph_anchors_checked', 13), ('candidate_title_anchors_checked', 0), ('calls', 2), ('translation_files', 15)):
            bad = copy.deepcopy(qa); bad[field] = value
            with self.subTest(field=field), self.assertRaises(b.Rejected): r['validate_qa'](bad, contract, before)

    def test_all_legacy_scope_maps_are_preserved_and_v08_boundary_is_exact(self):
        for name in ('v06-522-537', 'v04-273-288', 'v07-676-691', 'v08-891-906'):
            self.assertEqual(len(r['scope_for'](name)), 16)
        self.assertEqual(r['scope_for'](SLICE), ['translation/en/units/SU-%06d.json' % n for n in range(907, 923)])
        self.assertEqual(r['SLICES'][SLICE]['previous'], 906)

    def test_new_v04_and_v06_literal_maps_keep_the_en_only_contract(self):
        evidence = {'commit': '1' * 40, 'path': 'fixture/A/output-locks.json', 'bytes': 1,
                    'sha256': 'f' * 64, 'git_blob': '2' * 40}
        class S:
            commit = '1' * 40
            def verify(self, row): pass
            def evidence(self, path): return evidence
        for selected, first, last, previous in (('v04-289-304', 289, 304, 288), ('v06-538-553', 538, 553, 537)):
            self.assertEqual(r['scope_for'](selected), ['translation/en/units/SU-%06d.json' % n for n in range(first, last + 1)])
            self.assertEqual(r['SLICES'][selected]['previous'], previous)
            contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': S.commit,
                        'slice': selected, 'scope_units': r['scope_for'](selected), 'scope_paragraphs': 16,
                        'en_changes': 1, 'changed_unit_files': 1, 'preserved_missing_segment_notes': 16,
                        'preserved_present_segment_notes': 0, 'notes_additions': 0,
                        'scope_previously_counted': False, 'final_a_lock': evidence,
                        'role_ids': ['/root/a', '/root/p', '/root/c']}
            r['check_scope_input'](S(), selected, contract, evidence['path'])
            for mutation in ('title', 'notes', 'selection'):
                bad = copy.deepcopy(contract)
                if mutation == 'title': bad['title_changes'] = 1
                elif mutation == 'notes': bad['notes_additions'] = 1
                else: bad['accepted_note_additions'] = [{'path': NOTE_PATH, 'pointer': NOTE_POINTER}]
                with self.subTest(scope=selected, mutation=mutation), self.assertRaises(b.Rejected):
                    r['check_scope_input'](S(), selected, bad, evidence['path'])

    def test_single_existing_atomic_install_call_has_all_payloads_and_no_new_qa(self):
        install = next(n for n in receiver_ast.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        calls = [n for n in ast.walk(install) if isinstance(n, ast.Call)]
        self.assertEqual(sum(isinstance(n.func, ast.Attribute) and n.func.attr == '_install_with_evidence_handoff' for n in calls), 1)
        self.assertFalse(any(isinstance(n.func, ast.Attribute) and n.func.attr == 'validate_translation_units' for n in calls))
        self.assertIn("state['patches'].items()", ast.unparse(install))
        self.assertIn("state['proof']['notes_additions']", ast.unparse(install))

    def test_cumulative_totals_add_note_once_and_keep_the_old_boundary_rules(self):
        f = SyntheticV08(); before, after, plan, contract = f.reception()
        proof = r['census'](before, after, plan['changes'], contract)
        text = '本轮本地累计535单元、31708源段；按全书120697源段计落稿覆盖%.2f%%；实际800处en改动、4处完整notes新增。\nV08已装至906；保留其它调度文字。\n' % (100 * 31708 / 120697)
        raw = text.encode()
        class SummarySnapshot:
            commit = f.commit
            def verify(self, row): pass
            def read(self, path):
                self_path = r['CONTINUATION']
                assert path == self_path
                return raw
        totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': f.commit,
                  'units': 535, 'paragraphs': 31708, 'en_changes': 800, 'notes_additions': 4,
                  'continuation_evidence': {'path': r['CONTINUATION']}}
        updated, content = r['checked_totals'](SummarySnapshot(), totals, raw, SLICE, proof)
        self.assertEqual(updated, {'units': 551, 'paragraphs': 32616, 'en_changes': 813, 'notes_additions': 5})
        self.assertIn('V08已装至922；保留其它调度文字。', content)
        with self.assertRaises(b.Rejected): r['checked_totals'](SummarySnapshot(), totals, raw, SLICE, proof | {'scope_units': 9999})

    def test_installation_record_formats_all_counts_without_claiming_added_notes_unchanged(self):
        f = SyntheticV08(); before, after, plan, contract = f.reception()
        proof = r['census'](before, after, plan['changes'], contract)
        from types import SimpleNamespace
        import json
        namespace = {'args': SimpleNamespace(slice=SLICE, plan_sha256='f' * 64), 'when': 'synthetic UTC',
                     'OUTLET': '/root/continue_m6_reading', 'plan': plan, 's': SimpleNamespace(commit=f.commit),
                     'state': {'proof': proof, 'technical': 'synthetic/evidence', 'installation': 'synthetic/installation',
                               'totals_before': {}, 'totals_after': {'units': 551, 'paragraphs': 32616, 'en_changes': 813, 'notes_additions': 5}},
                     'json': json, 'COUNT_KEYS': r['COUNT_KEYS']}
        install = next(n for n in receiver_ast.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        expressions = {node.targets[0].id: node.value for node in install.body if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('record', 'extra')}
        record = eval(compile(ast.Expression(expressions['record']), str(receiver), 'eval'), namespace).decode()
        extra = eval(compile(ast.Expression(expressions['extra']), str(receiver), 'eval'), namespace)
        self.assertIn('13 accepted en replacements plus 1 exact title replacements and 1 complete missing-to-full-note additions', record)
        self.assertIn('904 unselected absent segment-note keys and 3 already-present complete segment notes', record)
        self.assertIn('1 exact title changes and 1 complete note additions', extra)
        self.assertNotIn('full notes unchanged', record)


if __name__ == '__main__':
    unittest.main(verbosity=2)
