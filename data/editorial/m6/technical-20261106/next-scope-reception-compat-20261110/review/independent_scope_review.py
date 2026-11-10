"""Independent bounded technical review. No real P/C/A, prepare, QA or install.

All census/scope/totals/QA-validator inputs are invented. Only exact retained
producer originals are read for hash/address/operation-shape observations.
"""
import argparse
import ast
import copy
import datetime
import hashlib
import json
import pathlib
import re
import sys
import unittest

p = argparse.ArgumentParser()
p.add_argument('--repository', required=True)
p.add_argument('--author', required=True)
p.add_argument('--output', required=True)
args, remaining = p.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
R, A, O = (pathlib.Path(getattr(args, k)).resolve() for k in ('repository', 'author', 'output'))
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode == 1 and '-B' in sys.orig_argv
assert type(prefix) is str and pathlib.Path(prefix).is_absolute()
assert pathlib.Path(prefix) == pathlib.Path(prefix).resolve()
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
assert not pathlib.Path(prefix).is_relative_to(R)
assert not any(x.is_symlink() for x in pathlib.Path(prefix).parents)
sys.path.insert(0, str(R / 'scripts/optimized_translation'))
import mainline_bridge as b

CANDIDATE = A / 'receive_title_aware_rolling_slices_20261110.py'
BASELINE = R / 'data/editorial/m6/technical-20261106/v08-joint-reception-compat-20261110/implementation/receive_title_aware_rolling_slices_20261110.py'
EXPECTED_CANDIDATE = '04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb'
EXPECTED_BASELINE = '6a71f2322c2a5f734653d5d891d6a630123f3e3ed9095789595aee25beb56d79'
V07, V09, V08 = 'v07-692-707', 'v09-1131-1146', 'v08-907-922'
TITLE_PATH = 'translation/en/units/SU-000704.json'
NOTE_PATH, NOTE_POINTER = 'translation/en/units/SU-001141.json', '/segments/38/notes'
NOTE = 'Invented complete note: α and 本名 remain unresolved. End of complete note.'
FINAL_PATH = 'synthetic-only/A/output-locks.json'
COMMIT = 'a' * 40
FINAL = {'commit': COMMIT, 'path': FINAL_PATH, 'bytes': 41, 'sha256': 'b' * 64, 'git_blob': 'c' * 40}
INPUT_PINS = []
STATS = {'legacy_scopes': [], 'legacy_contract_differentials': 0, 'legacy_census_differentials': 0,
         'new_contract_rejections': 0, 'new_census_rejections': 0, 'synthetic_validator_rejections': 0,
         'frozen_P_observations': [], 'formal_prepare_QA_install_calls': 0, 'project_writes': 0}


def pin(path):
    raw = path.read_bytes()
    name = ('R/' + path.relative_to(R).as_posix()) if path.is_relative_to(R) else ('A/' + path.relative_to(A).as_posix())
    result = {'path': name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
    if result not in INPUT_PINS:
        INPUT_PINS.append(result)
    return raw


def load_functions(path):
    text = pin(path).decode()
    tree = ast.parse(text)
    names = {'strict_count', 'scope_for', 'addresses', 'check_scope_input', 'census', 'validate_qa', 'checked_totals', 'require_fresh_external_pycache'}
    constants = {'SLICES', 'COUNT_KEYS', 'SUMMARY', 'CONTINUATION'}
    body = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in names or
            isinstance(x, ast.Assign) and any(isinstance(y, ast.Name) and y.id in constants for y in x.targets)]
    ns = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib, 'sys': sys, 'REPO': R}
    exec(compile(ast.Module(body=body, type_ignores=[]), str(path), 'exec'), ns)
    return text, tree, ns


ctext, ctree, new = load_functions(CANDIDATE)
btext, btree, old = load_functions(BASELINE)
for path in ('scripts/optimized_translation/mainline_bridge.py', 'scripts/optimized_translation/combined_adjudication.py',
             'scripts/optimized_translation/scoped_source.py', 'scripts/optimized_translation/entry.py'):
    pin(R / path)
pin(A / 'PINS.json')


class SyntheticSnapshot:
    commit = COMMIT
    def __init__(self):
        self.checked = []
        self.data = {}
    def verify(self, row):
        self.checked.append(copy.deepcopy(row))
        b.need(row == FINAL or row == self.continuation, 'synthetic evidence mismatch')
    def evidence(self, path):
        b.need(path == FINAL_PATH, 'synthetic selected final A only')
        return copy.deepcopy(FINAL)
    def read(self, path):
        return self.data[path]


def operation(path, pointer, kind, before, after):
    return {'path': path, 'pointer': pointer, 'field_kind': kind,
            'operation': 'add' if kind == 'notes' else 'replace',
            'before_present': kind != 'notes', 'after_present': True,
            'before_sha256': None if kind == 'notes' else b.sha(before.encode()),
            'after_sha256': b.sha(after.encode())}


def invented(selected):
    scope = new['scope_for'](selected)
    total = 1010 if selected == V07 else (856 if selected == V09 else (56 * len(scope) if selected == V08 else 3 * len(scope)))
    q, rem = divmod(total, len(scope))
    before = {}
    for n, path in enumerate(scope):
        unit = pathlib.PurePosixPath(path).stem
        before[path] = {'schema_version': 1, 'source_unit_id': unit, 'source_critical_sha256': 'D' * 64,
            'chapter_title_en': 'Invented old heading ' + unit, 'status': 'draft',
            'notes': 'Complete invented unit note α ' + unit,
            'presentation': {'keep': [True, None, 'one\ntwo']}, 'segments': []}
        for i in range(q + (n < rem)):
            before[path]['segments'].append({'en': 'Invented whole English α %s %d' % (unit, i),
                'target_segment_id': '%s-T%04d' % (unit, i + 1),
                'source_paragraph_ids': ['%s-P%04d' % (unit, i + 1)], 'extra': {'preserve': [1, None, True]}})
    # Exact seven already-present note keys, including null and empty values.
    if selected == V09:
        for i, value in enumerate([None, '', 'Full α note.\nSecond line.', 'four', 'five', 'six', 'seven']):
            before[scope[-1]]['segments'][i]['notes'] = value
    after = copy.deepcopy(before)
    changes = []
    en_count = 37 if selected == V07 else (7 if selected == V09 else 2)
    for n in range(en_count):
        path, i = scope[n % len(scope)], n // len(scope)
        left = before[path]['segments'][i]['en']
        after[path]['segments'][i]['en'] = left + ' revised β.'
        changes.append(operation(path, '/segments/%d/en' % i, 'en', left, after[path]['segments'][i]['en']))
    title = selected in (V07, V08, 'v06-522-537')
    if title:
        path = TITLE_PATH if selected == V07 else scope[-1]
        left = before[path]['chapter_title_en']
        after[path]['chapter_title_en'] = left + ' revised β.'
        changes.append(operation(path, '/chapter_title_en', 'chapter_title_en', left, after[path]['chapter_title_en']))
    note = selected in (V09, V08)
    if note:
        path, pointer = (NOTE_PATH, NOTE_POINTER) if selected == V09 else ('translation/en/units/SU-000914.json', '/segments/53/notes')
        i = int(pointer.split('/')[2])
        assert 'notes' not in before[path]['segments'][i]
        after[path]['segments'][i]['notes'] = NOTE
        changes.append(operation(path, pointer, 'notes', None, NOTE))
    changed_files = sum(b.canonical(before[x]) != b.canonical(after[x]) for x in scope)
    present = sum('notes' in s for x in before.values() for s in x['segments'])
    contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': COMMIT, 'slice': selected,
        'scope_units': scope, 'scope_paragraphs': total, 'en_changes': en_count,
        'changed_unit_files': changed_files, 'preserved_missing_segment_notes': total - present - int(note),
        'preserved_present_segment_notes': present, 'notes_additions': int(note),
        'scope_previously_counted': False, 'final_a_lock': copy.deepcopy(FINAL),
        'role_ids': ['/synthetic-only/P', '/synthetic-only/C', '/synthetic-only/A']}
    if title:
        contract['title_changes'] = 1
    if note:
        contract['accepted_note_additions'] = [{'path': path, 'pointer': pointer}]
    return before, after, changes, contract


def outcome(function, *args):
    try:
        return ('accepted', function(*args))
    except b.Rejected as error:
        return ('rejected', str(error))


def qa_fixture(before, contract):
    # Flags are invented test inputs, not a real QA output or validation run.
    d = {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False,
         'entry_authorized': False, 'errors': [], 'warnings': [], 'calls': 1, 'translation_files': len(before),
         'candidate_source_anchors_checked': contract['en_changes'] + contract['notes_additions'] + contract.get('title_changes', 0),
         'source_selected_bytes': 1, 'source_index_bytes': 1, 'status_counts': {'draft': len(before)},
         'scope_units': [x['source_unit_id'] for x in before.values()], 'files': []}
    if contract.get('title_changes'):
        d.update(candidate_paragraph_anchors_checked=contract['en_changes'] + contract['notes_additions'], candidate_title_anchors_checked=1)
    for doc in before.values():
        length = len(doc['segments'])
        d['files'].append({'source_unit_id': doc['source_unit_id'], 'status': 'draft', 'complete_source_coverage': True,
            'title_translated': True, 'segments': length, 'source_paragraphs_covered': length,
            'source_paragraphs_total': length, 'nonempty_english_segments': length, 'empty_english_segments': 0})
    return d


class IndependentReview(unittest.TestCase):
    def rejected(self, function, *values, bucket='new_census_rejections'):
        result = outcome(function, *values)
        self.assertEqual(result[0], 'rejected', result)
        STATS[bucket] += 1

    def test_01_exact_external_pins_and_startup_guard(self):
        self.assertEqual(len(CANDIDATE.read_bytes()), 37213)
        self.assertEqual(b.sha(CANDIDATE.read_bytes()), EXPECTED_CANDIDATE)
        self.assertEqual(len(BASELINE.read_bytes()), 36125)
        self.assertEqual(b.sha(BASELINE.read_bytes()), EXPECTED_BASELINE)
        self.assertEqual(b.sha((A / 'PINS.json').read_bytes()), 'f80cf40e7f10fb122fc4c75e3468eb3f65da2687b094e8d292a666037b757486')
        self.assertEqual(new['require_fresh_external_pycache'](), prefix)

    def test_02_only_two_exact_scope_extensions(self):
        self.assertEqual(len(old['SLICES']), 19)
        self.assertEqual(set(new['SLICES']) - set(old['SLICES']), {V07, V09})
        for selected in old['SLICES']:
            self.assertEqual(new['SLICES'][selected], old['SLICES'][selected])
        for name, first, last, previous in [(V07, 692, 707, 691), (V09, 1131, 1146, 1130)]:
            self.assertEqual(new['SLICES'][name], {'volume': name[:3], 'first': first, 'last': last, 'previous': previous})
            self.assertEqual(new['scope_for'](name), ['translation/en/units/SU-%06d.json' % n for n in range(first, last + 1)])
            self.rejected(old['scope_for'], name)

    def test_03_positive_full_new_scopes(self):
        for selected, count, en, notes, anchors in [(V07, 1010, 37, 0, 38), (V09, 856, 7, 1, 8)]:
            with self.subTest(selected=selected):
                before, after, changes, contract = invented(selected)
                s = SyntheticSnapshot()
                new['check_scope_input'](s, selected, contract, FINAL_PATH)
                self.assertEqual(s.checked, [FINAL])
                proof = new['census'](before, after, changes, contract)
                self.assertEqual((proof['scope_units'], proof['scope_paragraphs'], proof['en_changes'], proof['notes_additions']), (16, count, en, notes))
                self.assertEqual(proof['unchanged_en_paragraphs'], count - en)
                qa = qa_fixture(before, contract)
                self.assertEqual(qa['candidate_source_anchors_checked'], anchors)
                new['validate_qa'](qa, contract, before)
                if notes:
                    self.assertEqual(before[NOTE_PATH]['segments'][38]['en'], after[NOTE_PATH]['segments'][38]['en'])
                    self.assertEqual(after[NOTE_PATH]['segments'][38]['notes'], NOTE)
                    self.assertEqual(proof['preserved_present_segment_notes'], 7)

    def test_04_scope_contract_negative_matrix(self):
        for selected in (V07, V09):
            *_, c = invented(selected)
            mutations = []
            for key in ('scope_paragraphs', 'en_changes', 'changed_unit_files', 'notes_additions', 'preserved_missing_segment_notes', 'preserved_present_segment_notes'):
                for value in (True, -1, 1.0):
                    bad = copy.deepcopy(c); bad[key] = value; mutations.append((key, bad))
            for key, value in [('base_commit', 'e' * 40), ('scope_previously_counted', True), ('role_ids', ['/same', '/same', '/A']),
                               ('scope_units', list(reversed(c['scope_units']))), ('changed_unit_files', 17), ('slice', V09 if selected == V07 else V07),
                               ('format', 'wrong'), ('unrequested', 1)]:
                bad = copy.deepcopy(c); bad[key] = value; mutations.append((key, bad))
            for key, value in ([('title_changes', 0), ('title_changes', 2), ('title_changes', True), ('notes_additions', 1), ('accepted_note_additions', [])] if selected == V07 else
                               [('title_changes', 1), ('notes_additions', 0), ('notes_additions', 2), ('accepted_note_additions', []),
                                ('accepted_note_additions', [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}]),
                                ('accepted_note_additions', [{'path': NOTE_PATH, 'pointer': '/segments/37/notes'}])]):
                bad = copy.deepcopy(c); bad[key] = value; mutations.append((key, bad))
            required = 'title_changes' if selected == V07 else 'accepted_note_additions'
            bad = copy.deepcopy(c); del bad[required]; mutations.append(('omitted', bad))
            for field in ('commit', 'path', 'bytes', 'sha256', 'git_blob'):
                bad = copy.deepcopy(c); bad['final_a_lock'][field] = 0; mutations.append(('final-A-' + field, bad))
            for name, bad in mutations:
                with self.subTest(selected=selected, mutation=name, value=repr(bad.get(name))):
                    self.rejected(new['check_scope_input'], SyntheticSnapshot(), selected, bad, FINAL_PATH, bucket='new_contract_rejections')

    def test_05_v07_title_path_hash_and_complete_set(self):
        before, after, changes, c = invented(V07)
        wrong = c['scope_units'][0]
        alt = copy.deepcopy(after); alt[TITLE_PATH]['chapter_title_en'] = before[TITLE_PATH]['chapter_title_en']
        alt[wrong]['chapter_title_en'] += ' wrong title'
        ops = copy.deepcopy(changes[:-1]) + [operation(wrong, '/chapter_title_en', 'chapter_title_en', before[wrong]['chapter_title_en'], alt[wrong]['chapter_title_en'])]
        self.rejected(new['census'], before, alt, ops, c)
        self.rejected(new['census'], before, after, changes[:-1], c)
        self.rejected(new['census'], before, after, changes + [copy.deepcopy(changes[-1])], c)
        for field, value in [('pointer', '/chapter_title_en/extra'), ('field_kind', 'en'), ('before_sha256', '0' * 64), ('after_sha256', '0' * 64)]:
            ops = copy.deepcopy(changes); ops[-1][field] = value
            self.rejected(new['census'], before, after, ops, c)
        alt = copy.deepcopy(after); alt[TITLE_PATH]['chapter_title_en'] += ' full title truncated?'
        self.rejected(new['census'], before, alt, changes, c)

    def test_06_v09_note_exact_path_and_no_v08_cross_scope(self):
        before, after, changes, c = invented(V09)
        for path, pointer in [(NOTE_PATH, '/segments/37/notes'), (c['scope_units'][0], NOTE_POINTER),
                              ('translation/en/units/SU-000914.json', '/segments/53/notes')]:
            cc = copy.deepcopy(c); cc['accepted_note_additions'] = [{'path': path, 'pointer': pointer}]
            self.rejected(new['census'], before, after, changes, cc)
        cc = copy.deepcopy(c); cc['slice'] = V08
        self.rejected(new['census'], before, after, changes, cc)
        for selected in (V07, 'v06-522-537', V08):
            bb, aa, ops, cc = invented(selected)
            cc['accepted_note_additions'] = [{'path': NOTE_PATH, 'pointer': NOTE_POINTER}]
            cc['notes_additions'] = 1
            self.rejected(new['check_scope_input'], SyntheticSnapshot(), selected, cc, FINAL_PATH, bucket='new_contract_rejections')
            self.rejected(new['census'], bb, aa, ops, cc)

    def test_07_typed_note_presence_complete_utf8_and_operation_matrix(self):
        before, after, changes, c = invented(V09)
        for field, value in [('operation', 'replace'), ('operation', 'add-suffix'), ('before_present', True), ('before_present', None),
                             ('after_present', False), ('after_present', 1), ('before_sha256', '0' * 64), ('after_sha256', '0' * 64),
                             ('field_kind', 'en'), ('pointer', '/segments/038/notes')]:
            ops = copy.deepcopy(changes); ops[-1][field] = value
            self.rejected(new['census'], before, after, ops, c)
        for value in (None, '', '  ', NOTE[:-1], [], {'note': NOTE}):
            aa = copy.deepcopy(after); aa[NOTE_PATH]['segments'][38]['notes'] = value
            self.rejected(new['census'], before, aa, changes, c)
        for value in (None, '', 'existing full note'):
            bb = copy.deepcopy(before); bb[NOTE_PATH]['segments'][38]['notes'] = value
            self.rejected(new['census'], bb, after, changes, c)
        self.rejected(new['census'], before, after, changes[:-1], c)
        self.rejected(new['census'], before, after, changes + [copy.deepcopy(changes[-1])], c)
        aa = copy.deepcopy(after); del aa[NOTE_PATH]['segments'][38]['notes']
        self.rejected(new['census'], before, aa, changes, c)
        aa = copy.deepcopy(after); aa[NOTE_PATH]['segments'][38]['en'] += ' unselected joint change'
        self.rejected(new['census'], before, aa, changes, c)

    def test_08_inverse_whole_unit_preservation_matrix(self):
        for selected in (V07, V09):
            before, after, ops, c = invented(selected)
            path = c['scope_units'][-1]
            mutations = [lambda d: d.update(notes='different unit note'), lambda d: d.update(status='approved'),
                lambda d: d.update(source_unit_id='SU-999999'), lambda d: d.update(source_critical_sha256='0' * 64),
                lambda d: d.update(schema_version=2), lambda d: d['presentation']['keep'].append('extra'),
                lambda d: d['segments'][9].update(target_segment_id='wrong'), lambda d: d['segments'][9].update(source_paragraph_ids=['wrong']),
                lambda d: d['segments'][9]['extra']['preserve'].append(2), lambda d: d['segments'][9].update(en='unselected changed'),
                lambda d: d['segments'][9].update(notes=None), lambda d: d['segments'].pop(),
                lambda d: d['segments'].append(copy.deepcopy(d['segments'][-1])),
                lambda d: d.update(chapter_title_en='unselected title')]
            for n, mutate in enumerate(mutations):
                aa = copy.deepcopy(after); mutate(aa[path])
                with self.subTest(selected=selected, mutation=n):
                    self.rejected(new['census'], before, aa, ops, c)
            if selected == V09:
                for i in range(7):
                    aa = copy.deepcopy(after); aa[path]['segments'][i]['notes'] = 'changed existing full note'
                    self.rejected(new['census'], before, aa, ops, c)
                    aa = copy.deepcopy(after); del aa[path]['segments'][i]['notes']
                    self.rejected(new['census'], before, aa, ops, c)

    def test_09_exact_counts_and_order(self):
        for selected in (V07, V09):
            before, after, ops, c = invented(selected)
            for key in ('scope_paragraphs', 'en_changes', 'changed_unit_files', 'preserved_missing_segment_notes', 'preserved_present_segment_notes', 'notes_additions'):
                for value in (c[key] + 1, c[key] - 1, True, float(c[key])):
                    cc = copy.deepcopy(c); cc[key] = value
                    self.rejected(new['census'], before, after, ops, cc)
            self.rejected(new['census'], dict(reversed(list(before.items()))), after, ops, c)
            self.rejected(new['census'], before, dict(reversed(list(after.items()))), ops, c)
            if selected == V07:
                cc = copy.deepcopy(c); cc['title_changes'] = 0
                self.rejected(new['census'], before, after, ops, cc)
            else:
                aa = copy.deepcopy(after); aa[c['scope_units'][0]]['chapter_title_en'] += ' extra title'
                extra = operation(c['scope_units'][0], '/chapter_title_en', 'chapter_title_en', before[c['scope_units'][0]]['chapter_title_en'], aa[c['scope_units'][0]]['chapter_title_en'])
                self.rejected(new['census'], before, aa, ops + [extra], c)

    def test_10_existing_qa_validator_invented_input_anchor_and_scope_guards(self):
        for selected in (V07, V09):
            before, _, _, c = invented(selected)
            qa = qa_fixture(before, c)
            for key, value in [('candidate_source_anchors_checked', qa['candidate_source_anchors_checked'] - 1), ('calls', 2),
                               ('translation_files', 15), ('warnings', ['unexpected']), ('errors', ['unexpected']), ('new_approval', True),
                               ('production_authorized', True), ('scope_units', list(reversed(qa['scope_units']))), ('source_index_bytes', 0)]:
                bad = copy.deepcopy(qa); bad[key] = value
                self.rejected(new['validate_qa'], bad, c, before, bucket='synthetic_validator_rejections')
            if selected == V07:
                for key in ('candidate_paragraph_anchors_checked', 'candidate_title_anchors_checked'):
                    bad = copy.deepcopy(qa); bad[key] -= 1
                    self.rejected(new['validate_qa'], bad, c, before, bucket='synthetic_validator_rejections')
            bad = copy.deepcopy(qa); bad['files'][-1]['segments'] -= 1
            self.rejected(new['validate_qa'], bad, c, before, bucket='synthetic_validator_rejections')

    def test_11_totals_once_only_and_exact_previous_boundaries(self):
        for selected in (V07, V09):
            before, after, ops, c = invented(selected)
            proof = new['census'](before, after, ops, c)
            totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': COMMIT,
                      'units': 1000, 'paragraphs': 60000, 'en_changes': 500, 'notes_additions': 2}
            item = new['SLICES'][selected]
            marker = 'V%s已装至%d' % (item['volume'][1:], item['previous'])
            text = '本轮本地累计1000单元、60000源段；保持其他说明按全书120697源段计落稿覆盖%.2f%%；实际500处en改动、2处完整notes新增。\n%s；unrelated dispatch text survives.\n' % (100 * 60000 / 120697, marker)
            s = SyntheticSnapshot(); raw = text.encode(); s.continuation = {'path': new['CONTINUATION'], 'bytes': len(raw), 'sha256': b.sha(raw)}
            totals['continuation_evidence'] = s.continuation
            s.data[new['CONTINUATION']] = raw
            actual, updated = new['checked_totals'](s, totals, raw, selected, proof)
            for key, delta in [('units', 16), ('paragraphs', c['scope_paragraphs']), ('en_changes', c['en_changes']), ('notes_additions', c['notes_additions'])]:
                self.assertEqual(actual[key], totals[key] + delta)
            self.assertIn('unrelated dispatch text survives.', updated)
            self.assertIn('V%s已装至%d' % (item['volume'][1:], item['last']), updated)
            for badtext in (text.replace(marker, marker + '0'), text + marker, text.replace(marker, 'V99已装至%d' % item['previous']), updated):
                badraw = badtext.encode(); s.data[new['CONTINUATION']] = badraw
                self.rejected(new['checked_totals'], s, totals, badraw, selected, proof)

    def test_12_all_19_legacy_scopes_bounded_differential(self):
        for selected in old['SLICES']:
            before, after, ops, c = invented(selected)
            self.assertEqual(old['scope_for'](selected), new['scope_for'](selected))
            self.assertEqual(old['addresses'](selected), new['addresses'](selected))
            self.assertEqual(outcome(old['check_scope_input'], SyntheticSnapshot(), selected, c, FINAL_PATH), outcome(new['check_scope_input'], SyntheticSnapshot(), selected, c, FINAL_PATH))
            STATS['legacy_contract_differentials'] += 1
            left = outcome(old['census'], before, after, ops, c); right = outcome(new['census'], before, after, ops, c)
            self.assertEqual(left[0], 'accepted'); self.assertEqual(b.canonical(left), b.canonical(right))
            STATS['legacy_census_differentials'] += 1
            for key, value in [('notes_additions', 2), ('accepted_note_additions', []), ('title_changes', 2), ('en_changes', True), ('scope_previously_counted', True), ('scope_units', list(reversed(c['scope_units'])))]:
                cc = copy.deepcopy(c); cc[key] = value
                left = outcome(old['check_scope_input'], SyntheticSnapshot(), selected, cc, FINAL_PATH)
                right = outcome(new['check_scope_input'], SyntheticSnapshot(), selected, cc, FINAL_PATH)
                self.assertEqual(left[0], 'rejected'); self.assertEqual(left, right)
                STATS['legacy_contract_differentials'] += 1
            for mutate in (lambda d: d.update(notes='unselected changed'), lambda d: d.update(status='approved'),
                           lambda d: d['segments'][-1].update(en='unselected changed'), lambda d: d['segments'][-1].update(notes='unselected note'),
                           lambda d: d['segments'][-1].update(source_paragraph_ids=['changed']), lambda d: d['presentation']['keep'].append('changed')):
                aa = copy.deepcopy(after); mutate(aa[c['scope_units'][-1]])
                left = outcome(old['census'], before, aa, ops, c); right = outcome(new['census'], before, aa, ops, c)
                self.assertEqual(left[0], 'rejected'); self.assertEqual(left, right)
                STATS['legacy_census_differentials'] += 1
            STATS['legacy_scopes'].append(selected)

    def test_13_complete_source_domain_and_unchanged_byte_guards(self):
        def domains(tree, text):
            result = {}
            for n, node in enumerate(tree.body):
                key = node.name if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else (node.targets[0].id if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) else '@%d' % n)
                result[key] = (ast.dump(node, include_attributes=False), ast.get_source_segment(text, node))
            return result
        bd, cd = domains(btree, btext), domains(ctree, ctext)
        self.assertEqual(set(bd), set(cd))
        changed_ast = {key for key in bd if bd[key][0] != cd[key][0]}
        changed_bytes = {key for key in bd if bd[key][1] != cd[key][1]}
        self.assertEqual(changed_ast, {'SLICES', 'check_scope_input', 'census'})
        self.assertEqual(changed_bytes, changed_ast)
        for name in ('PROTECTED', 'require_fresh_external_pycache', 'preflight', 'validate_qa', 'semantic_plan', 'install', 'plain_target', 'pinned'):
            self.assertEqual(bd[name], cd[name])
        STATS['changed_ast_and_source_domains'] = sorted(changed_ast)
        STATS['unchanged_top_level_domains'] = sorted(set(bd) - changed_ast)
        install = next(n for n in ctree.body if isinstance(n, ast.FunctionDef) and n.name == 'install')
        calls = [n for n in ast.walk(install) if isinstance(n, ast.Call)]
        self.assertEqual(sum(isinstance(n.func, ast.Attribute) and n.func.attr == '_install_with_evidence_handoff' for n in calls), 1)

    def test_14_frozen_P_own_output_hash_and_narrow_shape_observations(self):
        for volume, folder, expected_root, expected_en in [
            ('v07', 'read-692-707-continuation-20261110', '868a903aac9c46020a8254afe929ac6159bbd21bd0aea6745b7a430d0b4b0d42', 37),
            ('v09', 'read-1131-1146-continuation-20261110', '399d743aa8abb4486bafda22dc0db1aeeba7057aedb2266c24ec04b233f557da', 7)]:
            rootpath = R / ('data/editorial/m6/%s/%s/output-locks.json' % (volume, folder))
            rootraw = pin(rootpath); self.assertEqual(b.sha(rootraw), expected_root)
            root = b.strict_json(rootraw)
            for row in root['outputs']:
                raw = pin(R / row['path']); self.assertEqual(len(raw), row['bytes']); self.assertEqual(b.sha(raw), row['sha256'])
            base = rootpath.parent
            changes = b.strict_json((base / 'changes.json').read_bytes())['changes']
            notes = [x for x in changes if x.get('field_kind', x.get('field')) == 'notes' or x.get('pointer', '').endswith('/notes')]
            en = [x for x in changes if x not in notes]
            self.assertEqual(len(en), expected_en)
            observation = {'root': str(rootpath.relative_to(R)), 'root_sha256': expected_root, 'own_outputs_verified': len(root['outputs']),
                           'en_operations': len(en), 'note_operations': len(notes), 'actual_C_or_A_read': False}
            if volume == 'v07':
                titles = b.strict_json((base / 'title-change.json').read_bytes())['changes']
                self.assertEqual(len(titles), 1); self.assertEqual((titles[0]['path'], titles[0]['pointer']), (TITLE_PATH, '/chapter_title_en'))
                self.assertEqual(notes, [])
                observation.update(title_operations=1, scope_paragraphs_declared=root['candidate']['target_paragraph_count'])
                self.assertEqual(observation['scope_paragraphs_declared'], 1010)
            else:
                self.assertEqual(len(notes), 1); note = notes[0]
                self.assertEqual((note['path'], note['pointer'], note['op']), (NOTE_PATH, NOTE_POINTER, 'add'))
                self.assertIs(note['before_present'], False); self.assertIs(note['after_present'], True); self.assertIsNone(note['before_sha256'])
                self.assertEqual(b.sha(note['after'].encode()), note['after_sha256'])
                self.assertEqual(note['complete_carrier_before']['en'], note['complete_carrier_after']['en'])
                self.assertEqual(note['joint_carrier']['en_unchanged'], note['complete_carrier_before']['en'])
                self.assertEqual(note['joint_carrier']['notes_after'], note['after'])
                self.assertEqual(note['complete_carrier_after']['notes'], note['after'])
                self.assertIs(note['joint_carrier']['inseparable'], True)
                paragraphs = sum(x['paragraph_count'] for x in root['candidate_units'])
                self.assertEqual(paragraphs, 856)
                observation.update(title_operations=0, scope_paragraphs_declared=paragraphs, note_utf8_bytes=len(note['after'].encode()), note_sha256=note['after_sha256'], joint_full_english_unchanged=True)
            STATS['frozen_P_observations'].append(observation)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(IndependentReview)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
    STATS.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                 successful=result.wasSuccessful(), launch_pycache_prefix=prefix, pycache_prefix_still_absent=True,
                 timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 author_test_harness_executed=False, old_test_suites_executed=False,
                 real_final_A_read=False, candidate_sha256=EXPECTED_CANDIDATE, baseline_sha256=EXPECTED_BASELINE)
    (O / 'TEST_SUMMARY.json').write_text(json.dumps(STATS, ensure_ascii=False, indent=2) + '\n')
    (O / 'INPUT_PINS.json').write_text(json.dumps(INPUT_PINS, ensure_ascii=False, indent=2) + '\n')
    print('INDEPENDENT_REVIEW_SUMMARY ' + json.dumps(STATS, ensure_ascii=False, sort_keys=True))
    sys.exit(0 if result.wasSuccessful() else 1)
