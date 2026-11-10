"""Focused independent r1->r2 review: two exact V09 note guards only.

Does not execute previous tests, combined prepare, actual QA, or installation.
Previous independent invented-fixture definitions are reused by AST extraction.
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

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--author', required=True)
parser.add_argument('--review', required=True)
args, remaining = parser.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
R, A, V = (pathlib.Path(getattr(args, k)).resolve() for k in ('repository', 'author', 'review'))
O = V / 'r2'
prefix = pathlib.Path(sys._xoptions['pycache_prefix'])
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix.is_absolute()
assert prefix == prefix.resolve() and not prefix.exists() and not prefix.is_symlink()
assert not prefix.is_relative_to(R) and not any(p.is_symlink() for p in prefix.parents)
sys.path.insert(0, str(R / 'scripts/optimized_translation'))
import mainline_bridge as b

PINS = []
STATS = {'scope_contract_rejections': 0, 'census_rejections': 0, 'synthetic_qa_validator_rejections': 0,
         'old_14_or_19_scopes_executed': False, 'combined_reader_imported': False,
         'real_prepare_QA_install_executed': False, 'literary_judgment_made': False}


def pin(path, label):
    raw = path.read_bytes()
    PINS.append({'path': label, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    return raw


r1raw = pin(A / 'receive_title_aware_rolling_slices_20261110.py', 'A/receive_title_aware_rolling_slices_20261110.py')
r2raw = pin(A / 'r2/receive_title_aware_rolling_slices_20261110.py', 'A/r2/receive_title_aware_rolling_slices_20261110.py')
authorpins = pin(A / 'r2/PINS.json', 'A/r2/PINS.json')
priorpins = pin(V / 'PINS.json', 'V/PINS.json')
priorreport = pin(V / 'REPORT.md', 'V/REPORT.md')
supportraw = pin(V / 'independent_scope_review.py', 'V/independent_scope_review.py')
pin(R / 'scripts/optimized_translation/mainline_bridge.py', 'R/scripts/optimized_translation/mainline_bridge.py')
ptree = ast.parse(supportraw)


def receiver(raw, name):
    tree = ast.parse(raw)
    funcs = {'scope_for', 'strict_count', 'check_scope_input', 'census', 'validate_qa'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in funcs or
             isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == 'SLICES' for x in n.targets)]
    ns = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), name, 'exec'), ns)
    return tree, ns


r1tree, old = receiver(r1raw, 'pinned-r1')
r2tree, new = receiver(r2raw, 'pinned-r2')
# Only these pure in-memory fixture functions/constants are selected. No imports,
# load_functions calls, prior test class, test runner, or metadata writer executes.
fixture_names = {'SyntheticSnapshot', 'operation', 'invented', 'outcome', 'qa_fixture'}
constant_names = {'V07', 'V09', 'V08', 'TITLE_PATH', 'NOTE_PATH', 'NOTE_POINTER', 'NOTE', 'FINAL_PATH', 'COMMIT', 'FINAL'}
nodes = []
for n in ptree.body:
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in fixture_names:
        nodes.append(n)
    elif isinstance(n, ast.Assign):
        names = {x.id for x in ast.walk(n.targets[0]) if isinstance(x, ast.Name)}
        if names and names <= constant_names:
            nodes.append(n)
fixture_ns = {'b': b, 'copy': copy, 'pathlib': pathlib, 'new': new}
exec(compile(ast.Module(body=nodes, type_ignores=[]), 'previous-independent-fixture-definitions-only', 'exec'), fixture_ns)
V09 = fixture_ns['V09']; NOTE_PATH = fixture_ns['NOTE_PATH']; FINAL_PATH = fixture_ns['FINAL_PATH']
NOTE19 = 'Invented complete P19 note α. The two possible readings remain unresolved. End.'
NOTE_SELECTION = [{'path': NOTE_PATH, 'pointer': '/segments/18/notes'}, {'path': NOTE_PATH, 'pointer': '/segments/38/notes'}]


def fixture():
    before, after, ops, c = fixture_ns['invented'](V09)
    after[NOTE_PATH]['segments'][18]['notes'] = NOTE19
    ops.append(fixture_ns['operation'](NOTE_PATH, '/segments/18/notes', 'notes', None, NOTE19))
    c['notes_additions'] = 2
    c['accepted_note_additions'] = copy.deepcopy(NOTE_SELECTION)
    c['preserved_missing_segment_notes'] = 847
    return before, after, ops, c


def outcome(function, *values):
    return fixture_ns['outcome'](function, *values)


class FocusedR2Review(unittest.TestCase):
    def reject(self, fn, *values, bucket='census_rejections'):
        result = outcome(fn, *values)
        self.assertEqual(result[0], 'rejected', result)
        STATS[bucket] += 1

    def test_01_exact_pins_and_two_line_restoration(self):
        self.assertEqual((len(r1raw), b.sha(r1raw)), (37213, '04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb'))
        self.assertEqual((len(r2raw), b.sha(r2raw)), (37398, '287bee8c9a801f9a9e2aefe5d9b90f0c7d49ef136d62a9e1b852f7a26a641cd0'))
        self.assertEqual(b.sha(authorpins), '04db742d99d4ed9c76e50c6e7a8ebc86f0f34dd8db73ee345c3cf862edee06fc')
        self.assertEqual(b.sha(priorpins), '469b1ef1a8def37660e6fce4332e56d05e0c2a6709c202242acdb229d4f27953')
        self.assertEqual(b.sha(priorreport), '3c83cf019b0496aae77ed37f0fbf2b26ede0c353acd4720bc2fc3f06e1beba9c')
        left, right = r1raw.splitlines(keepends=True), r2raw.splitlines(keepends=True)
        self.assertEqual(len(left), len(right))
        changed = [i + 1 for i in range(len(left)) if left[i] != right[i]]
        self.assertEqual(changed, [135, 160])
        restored = right[:]
        for number in changed:
            restored[number - 1] = left[number - 1]
        self.assertEqual(b''.join(restored), r1raw)
        self.assertEqual(ast.dump(ast.parse(b''.join(restored)), include_attributes=False), ast.dump(r1tree, include_attributes=False))
        changed_domains = []
        self.assertEqual(len(r1tree.body), len(r2tree.body))
        for oldnode, newnode in zip(r1tree.body, r2tree.body):
            if ast.dump(oldnode, include_attributes=False) != ast.dump(newnode, include_attributes=False):
                changed_domains.append(newnode.name)
        self.assertEqual(changed_domains, ['check_scope_input', 'census'])
        STATS.update(changed_source_lines=changed, changed_ast_domains=changed_domains,
                     restore_two_lines_exact_r1_bytes=True, restore_two_lines_exact_r1_AST=True)

    def test_02_positive_double_note_full_scope_and_nine_anchors(self):
        before, after, ops, c = fixture()
        new['check_scope_input'](fixture_ns['SyntheticSnapshot'](), V09, c, FINAL_PATH)
        proof = new['census'](before, after, ops, c)
        self.assertEqual(len(ops), 9)
        for key, expected in [('scope_units', 16), ('scope_paragraphs', 856), ('en_changes', 7), ('notes_additions', 2),
                              ('unchanged_en_paragraphs', 849), ('preserved_missing_segment_notes', 847), ('preserved_present_segment_notes', 7)]:
            self.assertEqual(proof[key], expected)
        self.assertNotIn('title_changes', c)
        for i in (18, 38):
            self.assertNotIn('notes', before[NOTE_PATH]['segments'][i])
            self.assertEqual(after[NOTE_PATH]['segments'][i]['en'], before[NOTE_PATH]['segments'][i]['en'])
        qa = fixture_ns['qa_fixture'](before, c)
        self.assertEqual(qa['candidate_source_anchors_checked'], 9)
        new['validate_qa'](qa, c, before)
        STATS['positive_proof'] = proof

    def test_03_exact_two_note_contract_negative_matrix(self):
        *_, c = fixture()
        for value in (0, 1, 3, True, 2.0):
            bad = copy.deepcopy(c); bad['notes_additions'] = value
            self.reject(new['check_scope_input'], fixture_ns['SyntheticSnapshot'](), V09, bad, FINAL_PATH, bucket='scope_contract_rejections')
        for selection in [[], NOTE_SELECTION[:1], NOTE_SELECTION[1:], list(reversed(NOTE_SELECTION)), NOTE_SELECTION + [NOTE_SELECTION[0]],
            [{'path': NOTE_PATH, 'pointer': '/segments/19/notes'}, NOTE_SELECTION[1]],
            [NOTE_SELECTION[0], {'path': NOTE_PATH, 'pointer': '/segments/37/notes'}],
            [{'path': 'translation/en/units/SU-001140.json', 'pointer': '/segments/18/notes'}, NOTE_SELECTION[1]],
            [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}, NOTE_SELECTION[1]]]:
            bad = copy.deepcopy(c); bad['accepted_note_additions'] = selection
            self.reject(new['check_scope_input'], fixture_ns['SyntheticSnapshot'](), V09, bad, FINAL_PATH, bucket='scope_contract_rejections')
        for value in (0, 1):
            bad = copy.deepcopy(c); bad['title_changes'] = value
            self.reject(new['check_scope_input'], fixture_ns['SyntheticSnapshot'](), V09, bad, FINAL_PATH, bucket='scope_contract_rejections')
        bad = copy.deepcopy(c); del bad['accepted_note_additions']
        self.reject(new['check_scope_input'], fixture_ns['SyntheticSnapshot'](), V09, bad, FINAL_PATH, bucket='scope_contract_rejections')

    def test_04_prior_single_note_no_longer_admitted_at_either_boundary(self):
        before, after, ops, c = fixture_ns['invented'](V09)
        # Prior acceptance is inherited, not retested. Only new rejection runs.
        self.reject(new['check_scope_input'], fixture_ns['SyntheticSnapshot'](), V09, c, FINAL_PATH, bucket='scope_contract_rejections')
        self.reject(new['census'], before, after, ops, c)
        _, _, _, c2 = fixture()
        self.reject(new['census'], before, after, ops, c2)
        bb, aa, both, cc = fixture()
        self.reject(new['census'], bb, aa, both[:-1], cc)
        # Omit the inherited P39 while keeping the new P19.
        self.reject(new['census'], bb, aa, [x for x in both if x['pointer'] != '/segments/38/notes'], cc)

    def test_05_each_full_typed_note_rejects_wrong_operation_presence_hash_and_payload(self):
        before, after, ops, c = fixture()
        for pointer in ('/segments/18/notes', '/segments/38/notes'):
            index = next(i for i, x in enumerate(ops) if x['pointer'] == pointer)
            seg = int(pointer.split('/')[2])
            for key, value in [('operation', 'replace'), ('operation', 'remove'), ('before_present', True), ('before_present', None),
                               ('after_present', False), ('after_present', 1), ('before_sha256', '0' * 64), ('after_sha256', '0' * 64), ('field_kind', 'en')]:
                badops = copy.deepcopy(ops); badops[index][key] = value
                self.reject(new['census'], before, after, badops, c)
            for value in (None, '', ' ', after[NOTE_PATH]['segments'][seg]['notes'][:-1]):
                badafter = copy.deepcopy(after); badafter[NOTE_PATH]['segments'][seg]['notes'] = value
                self.reject(new['census'], before, badafter, ops, c)
            for value in (None, '', 'present original note'):
                badbefore = copy.deepcopy(before); badbefore[NOTE_PATH]['segments'][seg]['notes'] = value
                self.reject(new['census'], badbefore, after, ops, c)
            self.reject(new['census'], before, after, ops + [copy.deepcopy(ops[index])], c)
            badafter = copy.deepcopy(after); badafter[NOTE_PATH]['segments'][seg]['en'] += ' unaccepted joint change'
            self.reject(new['census'], before, badafter, ops, c)

    def test_06_wrong_pointer_third_note_and_counts_still_rejected(self):
        before, after, ops, c = fixture()
        for original, moved in [(18, 19), (38, 37)]:
            badafter = copy.deepcopy(after); badops = copy.deepcopy(ops); badc = copy.deepcopy(c)
            text = badafter[NOTE_PATH]['segments'][original].pop('notes')
            badafter[NOTE_PATH]['segments'][moved]['notes'] = text
            for row in badops:
                if row['pointer'] == '/segments/%d/notes' % original:
                    row['pointer'] = '/segments/%d/notes' % moved
            for row in badc['accepted_note_additions']:
                if row['pointer'] == '/segments/%d/notes' % original:
                    row['pointer'] = '/segments/%d/notes' % moved
            self.reject(new['census'], before, badafter, badops, badc)
        third = copy.deepcopy(after); third[NOTE_PATH]['segments'][20]['notes'] = 'Invented third complete note.'
        thirdops = ops + [fixture_ns['operation'](NOTE_PATH, '/segments/20/notes', 'notes', None, third[NOTE_PATH]['segments'][20]['notes'])]
        badc = copy.deepcopy(c); badc['notes_additions'] = 3; badc['preserved_missing_segment_notes'] = 846
        badc['accepted_note_additions'].append({'path': NOTE_PATH, 'pointer': '/segments/20/notes'})
        self.reject(new['census'], before, third, thirdops, badc)
        for key, value in [('notes_additions', 1), ('preserved_missing_segment_notes', 848), ('preserved_present_segment_notes', 8),
                           ('scope_paragraphs', 855), ('en_changes', 9)]:
            badc = copy.deepcopy(c); badc[key] = value
            self.reject(new['census'], before, after, ops, badc)
        qa = fixture_ns['qa_fixture'](before, c)
        for value in (8, 10, True):
            badqa = copy.deepcopy(qa); badqa['candidate_source_anchors_checked'] = value
            self.reject(new['validate_qa'], badqa, c, before, bucket='synthetic_qa_validator_rejections')

    def test_07_affected_joint_and_existing_note_fields_are_not_replaceable(self):
        before, after, ops, c = fixture()
        last = c['scope_units'][-1]
        for i in range(7):
            bad = copy.deepcopy(after); del bad[last]['segments'][i]['notes']
            self.reject(new['census'], before, bad, ops, c)
        for path, mutate in [(NOTE_PATH, lambda d: d.update(notes='changed unit note')),
            (NOTE_PATH, lambda d: d.update(status='accepted')), (NOTE_PATH, lambda d: d.update(chapter_title_en='changed title')),
            (NOTE_PATH, lambda d: d['segments'][18].update(target_segment_id='wrong')),
            (NOTE_PATH, lambda d: d['segments'][38].update(source_paragraph_ids=['wrong'])),
            (NOTE_PATH, lambda d: d['presentation']['keep'].append('changed'))]:
            bad = copy.deepcopy(after); mutate(bad[path])
            self.reject(new['census'], before, bad, ops, c)

    def test_08_exact_P19_root_identity_only_no_literary_or_C_A_re_read(self):
        path = R / 'data/editorial/m6/v09/revision-1141-p19-continuation-20261110/output-locks.json'
        raw = pin(path, 'R/data/editorial/m6/v09/revision-1141-p19-continuation-20261110/output-locks.json')
        self.assertEqual((len(raw), b.sha(raw)), (7303, 'c68cdb01f134edfecacd377c1bd0bcf8223081bb556fc94b5211a614b86ec827'))
        root = json.loads(raw)
        self.assertEqual(root['operation_counts']['combined_en_replacements'], 7)
        self.assertEqual(root['operation_counts']['combined_notes_additions'], 2)
        self.assertEqual(root['operation_counts']['combined_field_operations'], 9)
        self.assertEqual(root['joint_carrier']['pointer'], '/segments/18/notes')
        STATS['P19_root_identity_only_verified'] = True
        STATS['P19_own_literary_outputs_or_actual_C_A_read'] = False


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FocusedR2Review))
    assert not prefix.exists() and not prefix.is_symlink()
    STATS.update(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors), successful=result.wasSuccessful(),
                 launch_pycache_prefix=str(prefix), pycache_prefix_remains_absent=True, recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (O / 'TEST_SUMMARY.json').write_text(json.dumps(STATS, ensure_ascii=False, indent=2) + '\n')
    (O / 'INPUT_PINS.json').write_text(json.dumps(PINS, ensure_ascii=False, indent=2) + '\n')
    print('FOCUSED_R2_SUMMARY ' + json.dumps(STATS, ensure_ascii=False, sort_keys=True))
    sys.exit(0 if result.wasSuccessful() else 1)
