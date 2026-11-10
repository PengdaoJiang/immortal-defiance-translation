"""Portable invented-scope compatibility tests, not literary QA or acceptance.

Run with --repository, --receiver and --baseline. Only the repository's existing
in-memory fixture is reused. No real P/C/A is synthesized, prepared or installed.
"""
import argparse
import ast
import copy
import pathlib
import re
import sys
import unittest
from unittest import mock

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository', required=True)
parser.add_argument('--receiver', required=True)
parser.add_argument('--baseline', required=True)
args, remaining = parser.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
repository = pathlib.Path(args.repository).resolve()
receiver = pathlib.Path(args.receiver).resolve()
baseline = pathlib.Path(args.baseline).resolve()
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
assert not pathlib.Path(prefix).is_relative_to(repository)
sys.path.insert(0, str(repository / 'scripts/optimized_translation'))
import mainline_bridge as b
import combined_adjudication as combined
import scoped_source as source
from test_combined_adjudication import Fixture, ROOT


def receiver_functions(path):
    tree = ast.parse(path.read_text())
    functions = {'strict_count', 'scope_for', 'addresses', 'check_scope_input',
                 'census', 'validate_qa', 'checked_totals'}
    constants = {'SLICES', 'COUNT_KEYS', 'SUMMARY', 'CONTINUATION'}
    nodes = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name in functions
             or isinstance(node, ast.Assign) and any(isinstance(target, ast.Name)
                 and target.id in constants for target in node.targets)]
    namespace = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
    return tree, namespace


candidate_ast, r = receiver_functions(receiver)
baseline_ast, old_r = receiver_functions(baseline)
V07 = 'v07-692-707'
V09 = 'v09-1131-1146'
TITLE_PATH = 'translation/en/units/SU-000704.json'
NOTE_PATH = 'translation/en/units/SU-001141.json'
NOTE_POINTER = '/segments/38/notes'
NOTE = 'Complete invented uncertainty note. Neither possible reading is asserted.'


def in_memory_prepare(fixture):
    selected = copy.deepcopy(fixture.source)
    selected.update(read_bytes=sum(fixture.index['files'][kind]['bytes']
        for kind in ('units', 'paragraphs')), index_bytes=len(b.canonical(fixture.index)))
    with mock.patch.object(combined, '_index', return_value=fixture.index), \
         mock.patch.object(combined.source, 'read', return_value=selected) as read:
        result = combined.prepare_combined_adjudication(fixture, ROOT, '/not-opened', '0' * 64)
        read.assert_called_once_with(fixture, '/not-opened', '0' * 64,
            [pathlib.PurePosixPath(row['path']).stem for row in fixture.ai['target_bases']])
    return result


class ScopeFixture(Fixture):
    def __init__(self, selected):
        super().__init__()
        self.selected = selected
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        self.source = {'units': [], 'paragraphs': []}
        self.bases = {}
        first, last, count, tail = (692, 707, 63, 65) if selected == V07 else (1131, 1146, 53, 61)
        for number in range(first, last + 1):
            unit = 'SU-%06d' % number
            unit_hash = b.sha(('Invented unit basis ' + unit).encode()).upper()
            heading = 'Invented heading ' + unit
            self.source['units'].append({'source_unit_id': unit, 'critical_sha256': unit_hash,
                'source_line_start': number * 100, 'title_zh': 'Invented title ' + unit,
                'heading_critical': heading, 'source_anchor_sha256': b.sha(heading.encode()).upper()})
            segments = []
            for index in range(tail if number == last else count):
                paragraph = unit + '-P%04d' % (index + 1)
                text = 'Invented source ' + paragraph
                digest = b.sha(text.encode()).upper()
                self.source['paragraphs'].append({'paragraph_id': paragraph,
                    'source_unit_id': unit, 'critical_sha256': digest, 'diplomatic_sha256': digest,
                    'zh_critical': text, 'zh_diplomatic': text,
                    'source_line': number * 100 + index + 1, 'patch_ids': []})
                segment = {'target_segment_id': unit + '-T%04d' % (index + 1),
                    'source_paragraph_ids': [paragraph], 'en': 'Invented old English ' + paragraph}
                if selected == V09 and number == first and 10 <= index < 17:
                    segment['notes'] = (None, '', 'Complete existing invented note.')[min(index - 10, 2)]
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
        en_path = next(iter(self.bases))
        changes = []
        for index in range(37 if selected == V07 else 7):
            segment = self.doc(en_path)['segments'][index]
            changes.append({'path': en_path, 'pointer': '/segments/%d/en' % index,
                'target_segment_id': segment['target_segment_id'],
                'source_paragraph_ids': segment['source_paragraph_ids'],
                'before': segment['en'], 'after': segment['en'] + ' revised.'})
        if selected == V09:
            segment = self.doc(NOTE_PATH)['segments'][38]
            changes.append({'path': NOTE_PATH, 'pointer': NOTE_POINTER,
                'target_segment_id': segment['target_segment_id'],
                'source_paragraph_ids': segment['source_paragraph_ids'], 'op': 'add',
                'before_present': False, 'before': None, 'after_present': True, 'after': NOTE,
                'joint_carrier': {'en_unchanged': segment['en'], 'notes_after': NOTE,
                    'target_segment_id': segment['target_segment_id'],
                    'source_paragraph_ids': segment['source_paragraph_ids'], 'inseparable': True,
                    'condition': 'Invented whole English and whole note are selected together.'}})
        self.put('fixture/old/P/changes.json', {'producer_task_id': '/root/old_p',
            'change_count': len(changes), 'changes': changes})
        self.components[0]['accepted_change_pointers'] = ['/changes/%d' % index for index in range(len(changes))]
        self.ai.update(target_bases=list(self.bases.values()),
            source_inputs=[self.evidence(row['path']) for row in self.index['files'].values()], interfaces=[])
        self.seal_component(0)
        if selected == V07:
            self.title_path = 'fixture/old/P/title-change.json'
            unit_row = next(row for row in self.source['units'] if row['source_unit_id'] == 'SU-000704')
            base = self.bases[TITLE_PATH]
            before, after = self.doc(TITLE_PATH)['chapter_title_en'], 'New complete invented title'
            change = {'path': TITLE_PATH, 'pointer': '/chapter_title_en',
                'source_unit_id': 'SU-000704', 'source_heading_anchor': 'SU-000704#heading',
                'source_line': unit_row['source_line_start'], 'source_title_zh': unit_row['title_zh'],
                'heading_critical': unit_row['heading_critical'],
                'source_anchor_sha256': unit_row['source_anchor_sha256'],
                'source_unit_critical_sha256': unit_row['critical_sha256'],
                'base_git_revision': 'e' * 40, 'base_file_bytes': base['bytes'],
                'base_file_sha256': base['sha256'], 'base_git_blob': base['git_blob'],
                'before': before, 'after': after, 'before_utf8_sha256': b.sha(before.encode()),
                'after_utf8_sha256': b.sha(after.encode()), 'reason': 'Invented test only.'}
            self.put(self.title_path, {'schema_version': 1, 'role': 'producer',
                'producer_task_id': '/root/old_p', 'base_git_revision': 'e' * 40, 'changes': [change]})
            title = self.evidence(self.title_path)
            plock = self.doc('fixture/old/P/output-locks.json')
            plock['files'].append(title)
            plock['candidate'] = {'title_change_file': title}
            self.components[0]['producer_output_lock'] = self.put('fixture/old/P/output-locks.json', plock)
            inputs = self.doc('fixture/old/C/input-locks.json')
            inputs['exact_producer'][0] = self.components[0]['producer_output_lock']
            inputs['selected_title'] = [title]
            self.put('fixture/old/C/input-locks.json', inputs)
            clock = self.doc('fixture/old/C/output-locks.json')
            clock['files'] = [self.evidence('fixture/old/C/' + name)
                for name in ('input-locks.json', 'report.md', 'reading.md')]
            self.components[0]['counter_output_lock'] = self.put('fixture/old/C/output-locks.json', clock)
            self.components[0].update(title_change_file=title, accepted_title_change_pointers=['/changes/0'])
            self.selected_edges[0]['counter_inputs'].append(title)
            self.seal_a()
        self.read_paths.clear()

    def reception(self):
        plan, patches = in_memory_prepare(self)
        before = {path: self.doc(path) for path in self.bases}
        after = {path: b.strict_json(patches[path]) if path in patches else copy.deepcopy(doc)
                 for path, doc in before.items()}
        is_title = self.selected == V07
        contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': self.commit,
            'slice': self.selected, 'scope_units': list(before),
            'scope_paragraphs': 1010 if is_title else 856, 'en_changes': 37 if is_title else 7,
            'changed_unit_files': 2, 'preserved_missing_segment_notes': 1010 if is_title else 848,
            'preserved_present_segment_notes': 0 if is_title else 7, 'notes_additions': 0 if is_title else 1,
            'scope_previously_counted': False, 'final_a_lock': plan['adjudication'], 'role_ids': plan['role_ids']}
        if is_title:
            contract['title_changes'] = 1
        else:
            contract['accepted_note_additions'] = [{'path': NOTE_PATH, 'pointer': NOTE_POINTER}]
        return before, after, plan, contract


def qa_result(before, contract):
    paragraph_operations = contract['en_changes'] + contract['notes_additions']
    qa = {'valid': True, 'new_approval': False, 'validation_only': True,
        'production_authorized': False, 'entry_authorized': False, 'errors': [], 'warnings': [],
        'calls': 1, 'translation_files': len(before),
        'candidate_source_anchors_checked': paragraph_operations + contract.get('title_changes', 0),
        'source_selected_bytes': 100, 'source_index_bytes': 100, 'status_counts': {'draft': len(before)},
        'scope_units': [pathlib.PurePosixPath(path).stem for path in before],
        'files': [{'source_unit_id': doc['source_unit_id'], 'status': 'draft',
            'complete_source_coverage': True, 'title_translated': True, 'segments': len(doc['segments']),
            'source_paragraphs_covered': len(doc['segments']), 'source_paragraphs_total': len(doc['segments']),
            'nonempty_english_segments': len(doc['segments']), 'empty_english_segments': 0}
            for doc in before.values()]}
    if contract.get('title_changes'):
        qa.update(candidate_paragraph_anchors_checked=paragraph_operations,
                  candidate_title_anchors_checked=contract['title_changes'])
    return qa


def outcome(fn, *values):
    try:
        return ('ok', fn(*values))
    except b.Rejected as error:
        return ('rejected', str(error))


class NextScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = {selected: ScopeFixture(selected) for selected in (V07, V09)}
        cls.cases = {selected: fixture.reception() for selected, fixture in cls.fixtures.items()}

    def case(self, selected):
        return copy.deepcopy(self.cases[selected])

    def test_new_maps_and_exact_ordered_scope(self):
        for selected, first, last, previous in ((V07, 692, 707, 691), (V09, 1131, 1146, 1130)):
            self.assertEqual(r['SLICES'][selected], {'volume': selected[:3], 'first': first, 'last': last, 'previous': previous})
            self.assertEqual(r['scope_for'](selected), ['translation/en/units/SU-%06d.json' % n for n in range(first, last + 1)])
        self.assertEqual(set(r['SLICES']) - set(old_r['SLICES']), {V07, V09})

    def test_synthetic_complete_v07_plan_title_and_anchor_counts(self):
        before, after, plan, contract = self.case(V07)
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'], proof['title_changes'], proof['notes_additions']), (16, 1010, 37, 1, 0))
        self.assertEqual(proof['unchanged_en_paragraphs'], 973)
        self.assertEqual(set(plan['target_outputs']), {next(iter(before)), TITLE_PATH})
        self.assertEqual(source.candidate_source_anchors([plan], self.fixtures[V07].source), {
            'candidate_source_anchors_checked': 38, 'candidate_paragraph_anchors_checked': 37, 'candidate_title_anchors_checked': 1})
        r['check_scope_input'](self.fixtures[V07], V07, contract, ROOT)
        r['validate_qa'](qa_result(before, contract), contract, before)

    def test_synthetic_complete_v09_note_preserves_unchanged_joint_english(self):
        before, after, plan, contract = self.case(V09)
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'], proof['notes_additions']), (16, 856, 7, 1))
        self.assertNotIn('title_changes', proof)
        self.assertEqual((proof['unchanged_en_paragraphs'], proof['preserved_missing_segment_notes'], proof['preserved_present_segment_notes']), (849, 848, 7))
        self.assertEqual(before[NOTE_PATH]['segments'][38]['en'], after[NOTE_PATH]['segments'][38]['en'])
        self.assertEqual(after[NOTE_PATH]['segments'][38]['notes'], NOTE)
        self.assertEqual(set(plan['target_outputs']), {next(iter(before)), NOTE_PATH})
        self.assertFalse(next(row for row in plan['changes'] if row['field_kind'] == 'notes')['native_mutation_supported'])
        self.assertEqual(source.candidate_source_anchors([plan], self.fixtures[V09].source), {
            'candidate_source_anchors_checked': 8, 'candidate_paragraph_anchors_checked': 8, 'candidate_title_anchors_checked': 0})
        r['check_scope_input'](self.fixtures[V09], V09, contract, ROOT)
        r['validate_qa'](qa_result(before, contract), contract, before)

    def test_v07_requires_one_title_and_zero_notes_at_scope_boundary(self):
        _, _, _, contract = self.case(V07)
        for key, value in (('title_changes', None), ('title_changes', 0), ('title_changes', 2),
                           ('title_changes', True), ('notes_additions', 1),
                           ('accepted_note_additions', [])):
            bad = copy.deepcopy(contract)
            if value is None: del bad[key]
            else: bad[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(b.Rejected):
                r['check_scope_input'](self.fixtures[V07], V07, bad, ROOT)

    def test_v07_rejects_a_different_title_even_with_valid_hashes(self):
        before, after, plan, contract = self.case(V07)
        changes = plan['changes']
        title = next(row for row in changes if row['field_kind'] == 'chapter_title_en')
        other = 'translation/en/units/SU-000705.json'
        after[TITLE_PATH]['chapter_title_en'] = before[TITLE_PATH]['chapter_title_en']
        after[other]['chapter_title_en'] = 'Other fully hashed invented title'
        title.update(path=other, before_sha256=b.sha(before[other]['chapter_title_en'].encode()),
                     after_sha256=b.sha(after[other]['chapter_title_en'].encode()))
        with self.assertRaisesRegex(b.Rejected, 'V07 SU704 title'):
            r['census'](before, after, changes, contract)

    def test_title_cannot_be_dropped_rehashed_or_added_twice(self):
        for mutation in ('dropped', 'before_hash', 'after_hash', 'duplicate', 'second_title'):
            before, after, plan, contract = self.case(V07)
            title = next(row for row in plan['changes'] if row['field_kind'] == 'chapter_title_en')
            if mutation == 'dropped': after[TITLE_PATH]['chapter_title_en'] = before[TITLE_PATH]['chapter_title_en']
            elif mutation == 'duplicate': plan['changes'].append(copy.deepcopy(title))
            elif mutation == 'second_title': after[next(iter(before))]['chapter_title_en'] += ' extra'
            else: title[mutation.replace('_hash', '_sha256')] = 'f' * 64
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], contract)

    def test_v09_requires_exact_note_selection_and_disallows_title_field(self):
        _, _, _, contract = self.case(V09)
        for mutation in ('missing', 'empty', 'other_path', 'other_pointer', 'v08_note',
                         'extra', 'zero', 'false', 'two', 'title_zero', 'title_one'):
            bad = copy.deepcopy(contract)
            if mutation == 'missing': del bad['accepted_note_additions']
            elif mutation == 'empty': bad['accepted_note_additions'] = []
            elif mutation == 'other_path': bad['accepted_note_additions'][0]['path'] = next(iter(bad['scope_units']))
            elif mutation == 'other_pointer': bad['accepted_note_additions'][0]['pointer'] = '/segments/37/notes'
            elif mutation == 'v08_note': bad['accepted_note_additions'] = [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}]
            elif mutation == 'extra': bad['accepted_note_additions'] *= 2
            elif mutation in ('zero', 'false', 'two'): bad['notes_additions'] = {'zero': 0, 'false': False, 'two': 2}[mutation]
            else: bad['title_changes'] = int(mutation == 'title_one')
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['check_scope_input'](self.fixtures[V09], V09, bad, ROOT)

    def test_v09_rejects_note_omission_partial_null_empty_wrong_hash_or_wrong_presence(self):
        for mutation in ('missing_note', 'partial', 'null', 'empty', 'hash', 'replace', 'remove',
                         'before_present', 'after_present', 'before_hash', 'duplicate', 'unselected',
                         'selection_missing', 'selection_v08', 'wrong_scope', 'title'):
            before, after, plan, contract = self.case(V09)
            note = next(row for row in plan['changes'] if row['field_kind'] == 'notes')
            if mutation == 'missing_note': del after[NOTE_PATH]['segments'][38]['notes']
            elif mutation in ('partial', 'null', 'empty'): after[NOTE_PATH]['segments'][38]['notes'] = {'partial': 'Complete invented', 'null': None, 'empty': ''}[mutation]
            elif mutation == 'hash': note['after_sha256'] = 'f' * 64
            elif mutation in ('replace', 'remove'): note['operation'] = mutation
            elif mutation == 'before_present': note['before_present'] = True
            elif mutation == 'after_present': note['after_present'] = False
            elif mutation == 'before_hash': note['before_sha256'] = 'f' * 64
            elif mutation == 'duplicate': plan['changes'].append(copy.deepcopy(note))
            elif mutation == 'unselected': after[NOTE_PATH]['segments'][37]['notes'] = NOTE
            elif mutation == 'selection_missing': del contract['accepted_note_additions']
            elif mutation == 'selection_v08': contract['accepted_note_additions'] = [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}]
            elif mutation == 'wrong_scope': contract['scope_units'] = r['scope_for'](V07)
            else: after[NOTE_PATH]['chapter_title_en'] += ' extra'
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['census'](before, after, plan['changes'], contract)

    def test_inverse_census_preserves_all_unselected_fields_and_full_notes(self):
        for selected in (V07, V09):
            for mutation in ('unit_note', 'source', 'source_ids', 'tid', 'status', 'presentation',
                             'extra_en', 'note_remove', 'note_replace', 'joint_english'):
                if selected == V07 and mutation in ('note_remove', 'note_replace'): continue
                before, after, plan, contract = self.case(selected)
                path = next(iter(before)); segment = after[path]['segments'][20]
                if mutation == 'unit_note': after[path]['notes'] += ' changed'
                elif mutation == 'source': after[path]['source_critical_sha256'] = 'f' * 64
                elif mutation == 'source_ids': segment['source_paragraph_ids'] = ['wrong']
                elif mutation == 'tid': segment['target_segment_id'] = 'wrong'
                elif mutation == 'status': after[path]['status'] = 'approved'
                elif mutation == 'presentation': segment['presentation'] = {'invented': True}
                elif mutation == 'extra_en': after[path]['segments'][50]['en'] += ' extra'
                elif mutation == 'note_remove': del after[path]['segments'][10]['notes']
                elif mutation == 'note_replace': after[path]['segments'][11]['notes'] = 'changed'
                else:
                    carrier = NOTE_PATH if selected == V09 else TITLE_PATH
                    after[carrier]['segments'][38]['en'] += ' unselected'
                with self.subTest(selected=selected, mutation=mutation), self.assertRaises(b.Rejected):
                    r['census'](before, after, plan['changes'], contract)

    def test_counts_and_qa_anchor_totals_are_exact_for_each_new_scope(self):
        for selected in (V07, V09):
            before, after, plan, contract = self.case(selected)
            for key in ('scope_paragraphs', 'en_changes', 'changed_unit_files',
                        'preserved_missing_segment_notes', 'preserved_present_segment_notes'):
                bad = copy.deepcopy(contract); bad[key] += 1
                with self.subTest(selected=selected, count=key), self.assertRaises(b.Rejected):
                    r['census'](before, after, plan['changes'], bad)
            for key in ('candidate_source_anchors_checked', 'calls', 'translation_files'):
                qa = qa_result(before, contract); qa[key] += 1
                with self.subTest(selected=selected, qa=key), self.assertRaises(b.Rejected):
                    r['validate_qa'](qa, contract, before)
            if selected == V07:
                for key in ('candidate_paragraph_anchors_checked', 'candidate_title_anchors_checked'):
                    qa = qa_result(before, contract); qa[key] -= 1
                    with self.subTest(qa=key), self.assertRaises(b.Rejected): r['validate_qa'](qa, contract, before)

    def test_cumulative_totals_roll_each_new_boundary_once(self):
        for selected in (V07, V09):
            before, after, plan, contract = self.case(selected)
            proof = r['census'](before, after, plan['changes'], contract)
            row = r['SLICES'][selected]
            text = ('本轮本地累计600单元、35000源段；按全书120697源段计落稿覆盖%.2f%%；实际900处en改动、5处完整notes新增。\nV%s已装至%d；保留其它调度文字。\n'
                    % (100 * 35000 / 120697, row['volume'][1:], row['previous']))
            raw = text.encode()
            class Snapshot:
                commit = '1' * 40
                def verify(self, evidence): pass
                def read(self, path):
                    assert path == r['CONTINUATION']; return raw
            totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': Snapshot.commit,
                'units': 600, 'paragraphs': 35000, 'en_changes': 900, 'notes_additions': 5,
                'continuation_evidence': {'path': r['CONTINUATION']}}
            updated, content = r['checked_totals'](Snapshot(), totals, raw, selected, proof)
            self.assertEqual(updated, {'units': 616, 'paragraphs': 35000 + proof['scope_paragraphs'],
                'en_changes': 900 + proof['en_changes'], 'notes_additions': 5 + proof['notes_additions']})
            self.assertIn('V%s已装至%d；保留其它调度文字。' % (row['volume'][1:], row['last']), content)
            with self.assertRaises(b.Rejected):
                r['checked_totals'](Snapshot(), totals, content.encode(), selected, proof)

    def test_only_three_ast_domains_change_all_protections_identical(self):
        def domains(tree):
            result = {}
            for index, node in enumerate(tree.body):
                name = node.name if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else (
                    node.targets[0].id if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) else '@%d' % index)
                result[name] = ast.dump(node, include_attributes=False)
            return result
        old, new = domains(baseline_ast), domains(candidate_ast)
        self.assertEqual(set(old), set(new))
        self.assertEqual({key for key in old if old[key] != new[key]}, {'SLICES', 'check_scope_input', 'census'})
        install = next(node for node in candidate_ast.body if isinstance(node, ast.FunctionDef) and node.name == 'install')
        calls = [node for node in ast.walk(install) if isinstance(node, ast.Call)]
        self.assertEqual(sum(isinstance(node.func, ast.Attribute) and node.func.attr == '_install_with_evidence_handoff' for node in calls), 1)
        self.assertFalse(any(isinstance(node.func, ast.Attribute) and node.func.attr == 'validate_translation_units' for node in calls))

    def test_bounded_all_old_scopes_have_identical_contract_and_census_results(self):
        evidence = {'commit': '1' * 40, 'path': ROOT, 'bytes': 1, 'sha256': 'f' * 64, 'git_blob': '2' * 40}
        class Snapshot:
            commit = '1' * 40
            def verify(self, row): pass
            def evidence(self, path): return evidence
        for selected in old_r['SLICES']:
            self.assertEqual(r['SLICES'][selected], old_r['SLICES'][selected])
            self.assertEqual(r['scope_for'](selected), old_r['scope_for'](selected))
            self.assertEqual(r['addresses'](selected), old_r['addresses'](selected))
            scope = r['scope_for'](selected)
            before = {path: {'status': 'draft', 'chapter_title_en': 'Old title', 'notes': 'Complete unit note',
                'segments': [{'en': 'Old English'} for _ in range(56 if selected == 'v08-907-922' else 1)]} for path in scope}
            after = copy.deepcopy(before)
            after[scope[0]]['segments'][0]['en'] = 'New English'
            changes = [{'path': scope[0], 'pointer': '/segments/0/en', 'field_kind': 'en',
                'operation': 'replace', 'before_present': True, 'after_present': True,
                'before_sha256': b.sha(b'Old English'), 'after_sha256': b.sha(b'New English')}]
            title = selected in ('v06-522-537', 'v08-907-922')
            note = selected == 'v08-907-922'
            if title:
                after[scope[0]]['chapter_title_en'] = 'New title'
                changes.append({'path': scope[0], 'pointer': '/chapter_title_en', 'field_kind': 'chapter_title_en',
                    'operation': 'replace', 'before_present': True, 'after_present': True,
                    'before_sha256': b.sha(b'Old title'), 'after_sha256': b.sha(b'New title')})
            paragraphs = sum(len(doc['segments']) for doc in before.values())
            contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': Snapshot.commit,
                'slice': selected, 'scope_units': scope, 'scope_paragraphs': paragraphs, 'en_changes': 1,
                'changed_unit_files': 2 if note else 1, 'preserved_missing_segment_notes': paragraphs - int(note),
                'preserved_present_segment_notes': 0, 'notes_additions': int(note),
                'scope_previously_counted': False, 'final_a_lock': evidence,
                'role_ids': ['/root/invented_p', '/root/invented_c', '/root/invented_a']}
            if title: contract['title_changes'] = 1
            if note:
                note_path = 'translation/en/units/SU-000914.json'
                contract['accepted_note_additions'] = [{'path': note_path, 'pointer': '/segments/53/notes'}]
                after[note_path]['segments'][53]['notes'] = NOTE
                changes.append({'path': note_path, 'pointer': '/segments/53/notes', 'field_kind': 'notes',
                    'operation': 'add', 'before_present': False, 'after_present': True,
                    'before_sha256': None, 'after_sha256': b.sha(NOTE.encode())})
            with self.subTest(selected=selected):
                self.assertEqual(outcome(r['check_scope_input'], Snapshot(), selected, contract, ROOT),
                    outcome(old_r['check_scope_input'], Snapshot(), selected, contract, ROOT))
                self.assertEqual(outcome(r['census'], before, after, changes, contract),
                    outcome(old_r['census'], before, after, changes, contract))
                self.assertEqual(outcome(r['census'], before, after, changes, contract)[0], 'ok')
            for key, value in (('title_changes', 2), ('notes_additions', 2), ('accepted_note_additions', []),
                               ('en_changes', True), ('scope_previously_counted', True)):
                bad = copy.deepcopy(contract); bad[key] = value
                with self.subTest(selected=selected, key=key):
                    self.assertEqual(outcome(r['check_scope_input'], Snapshot(), selected, bad, ROOT),
                        outcome(old_r['check_scope_input'], Snapshot(), selected, bad, ROOT))
            for mutation in ('extra_en', 'unit_note', 'title', 'note'):
                bad = copy.deepcopy(after)
                if mutation == 'extra_en': bad[scope[-1]]['segments'][0]['en'] += ' extra'
                elif mutation == 'unit_note': bad[scope[-1]]['notes'] += ' extra'
                elif mutation == 'title': bad[scope[-1]]['chapter_title_en'] += ' extra'
                else: bad[scope[-1]]['segments'][0]['notes'] = 'extra'
                with self.subTest(selected=selected, mutation=mutation):
                    new_result = outcome(r['census'], before, bad, changes, contract)
                    self.assertEqual(new_result, outcome(old_r['census'], before, bad, changes, contract))
                    self.assertEqual(new_result[0], 'rejected')

    def test_existing_in_memory_reader_never_follows_recursive_history(self):
        for fixture in self.fixtures.values():
            self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in fixture.read_paths))
            self.assertEqual(fixture.git_calls, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
