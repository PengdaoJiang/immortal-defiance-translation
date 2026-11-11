#!/usr/bin/env python3
"""Bounded AST/predicate review only. Never import or run the receiver/pipeline."""
import ast
import copy
import csv
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RECEIVER = REPO.parent / 'volume-scope-candidate-20261110/receive_volume.py'
CANDIDATE = HERE.parent / 'approved-alignment-order-candidate-20261111'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(node):
    return ast.dump(node, include_attributes=False)


def expression(node, values):
    # Only the selected, inspected expression executes. Neither module imports.
    namespace = {'__builtins__': {'len': len, 'all': all, 'set': set, 'range': range, 'sum': sum}}
    namespace.update(values)
    return eval(compile(ast.Expression(copy.deepcopy(node)), '<predicate-only>', 'eval'), namespace, namespace)


def function(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)


def alignment_need(tree):
    return next(node for node in ast.walk(function(tree, 'prepare_narrow'))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == 'need' and len(node.args) == 2
                and isinstance(node.args[1], ast.Constant)
                and node.args[1].value == 'entire original scope alignment must already be approved')


before_raw = RECEIVER.read_bytes()
metadata_raw = (CANDIDATE / 'candidate.json').read_bytes()
metadata = json.loads(metadata_raw)
patch_raw = (CANDIDATE / 'receiver.patch').read_bytes()
before = before_raw.decode('utf-8')
old = "[r['source_unit_id'] for r in selected_rows] == UNIT_IDS"
new = "{r['source_unit_id'] for r in selected_rows} == set(UNIT_IDS)"
assert before.count(old) == 1
after = before.replace(old, new, 1)
after_raw = after.encode('utf-8')
assert len(after_raw) - len(before_raw) == 5
assert len(before_raw) == metadata['before_bytes'] == 106057
assert digest(before_raw) == metadata['before_sha256']
assert len(after_raw) == metadata['candidate_bytes'] == 106062
assert digest(after_raw) == metadata['candidate_sha256']
assert digest(patch_raw) == metadata['patch_sha256']
assert ''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                                  fromfile='receive_volume.py', tofile='receive_volume.py')) == patch_raw.decode()

before_ast, after_ast = ast.parse(before), ast.parse(after)
old_need, new_need = alignment_need(before_ast), alignment_need(after_ast)
old_predicate, new_predicate = old_need.args[0], new_need.args[0]
assert isinstance(old_predicate, ast.BoolOp) and isinstance(new_predicate, ast.BoolOp)
assert len(old_predicate.values) == len(new_predicate.values) == 3
assert dump(old_predicate.values[0]) == dump(new_predicate.values[0])
assert dump(old_predicate.values[2]) == dump(new_predicate.values[2])
assert dump(new_predicate.values[1]) == dump(ast.parse(new, mode='eval').body)
reverted_ast = copy.deepcopy(after_ast)
alignment_need(reverted_ast).args[0] = copy.deepcopy(old_predicate)
assert dump(reverted_ast) == dump(before_ast), 'no other AST change permitted'

configure = function(after_ast, 'configure_narrow')
units_expr = next(node.value for node in configure.body if isinstance(node, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == 'units' for t in node.targets))
assert dump(units_expr) == dump(ast.parse("['SU-%06d' % n for n in range(644, 875)]", mode='eval').body)
unit_ids = expression(units_expr, {})
counts_expr = next(node.comparators[0] for node in ast.walk(configure)
                   if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name)
                   and node.left.id == 'counts' and isinstance(node.comparators[0], ast.Dict))
counts = ast.literal_eval(counts_expr)
assert len(unit_ids) == len(set(unit_ids)) == counts['units'] == 231
assert any(isinstance(node, ast.Compare) and dump(node) == dump(ast.parse(
    "amendment['source_unit_ids'] == ['SU-000874']", mode='eval').body) for node in ast.walk(configure))

prepare = function(after_ast, 'prepare_narrow')
selection = next(node.value for node in prepare.body if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'selected_rows' for t in node.targets))
affected_selection = next(node for node in ast.walk(prepare) if isinstance(node, ast.ListComp)
                          and isinstance(node.generators[0].iter, ast.Name)
                          and node.generators[0].iter.id == 'selected_rows'
                          and node is not new_predicate.values[1].left)
assert dump(affected_selection) == dump(ast.parse(
    "[r for r in selected_rows if r['source_unit_id'] in CONTRACT['amendment']['source_unit_ids']]",
    mode='eval').body)
uses = sorted(node.lineno for node in ast.walk(prepare)
              if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
              and node.id == 'selected_rows')
assert uses == [1514, 1514, 1515, 1546], uses
assert sum(isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == 'status_rows'
           for node in ast.walk(prepare)) == 1

header = ('source_unit_id', 'volume_id', 'declared_chapter', 'translation_status',
          'source_critical_sha256', 'updated_at', 'notes')
with (REPO / 'data/alignment/status.tsv').open(encoding='utf-8', newline='') as handle:
    reader = csv.DictReader(handle, delimiter='\t')
    assert tuple(reader.fieldnames) == header
    # Retain only scope metadata, not source prose or the historical full table.
    actual = [dict(row) for row in reader if row['source_unit_id'] in unit_ids]
assert len(actual) == len({row['source_unit_id'] for row in actual}) == 231
assert actual[0]['source_unit_id'] == metadata['first_physical_id'] == 'SU-000652'
assert unit_ids[0] == metadata['first_canonical_id'] == 'SU-000644'
canonical = sorted(actual, key=lambda row: row['source_unit_id'])
assert [row['source_unit_id'] for row in canonical] == unit_ids
base = {'UNIT_IDS': unit_ids, 'COUNTS': counts, 'VOLUME_ID': 'V07'}
tests = []


def check(name, rows, expected_old, expected_new):
    scope_rows = expression(selection, dict(base, status_rows=rows))
    values = dict(base, selected_rows=scope_rows)
    old_result = expression(old_predicate, values)
    new_result = expression(new_predicate, values)
    assert old_result is expected_old and new_result is expected_new, name
    tests.append({'case': name, 'selected_count': len(scope_rows),
                  'selected_unique_ids': len({r['source_unit_id'] for r in scope_rows}),
                  'old': old_result, 'candidate': new_result, 'pass': True})


check('actual_231_noncanonical_physical_order', actual, False, True)
check('canonical_231', canonical, True, True)
check('reverse_231', list(reversed(canonical)), False, True)
duplicate_missing = copy.deepcopy(canonical)
duplicate_missing[-1] = copy.deepcopy(duplicate_missing[-2])
check('duplicate_plus_missing_same_count_231', duplicate_missing, False, False)
check('missing_one_230', canonical[:-1], False, False)
check('extra_in_scope_duplicate_232', canonical + [copy.deepcopy(canonical[-1])], False, False)
wrong_member = copy.deepcopy(canonical)
wrong_member[-1]['source_unit_id'] = 'SU-000875'
check('wrong_member_replaces_required_id', wrong_member, False, False)
for field, value in [('volume_id', 'V08'), ('translation_status', 'draft')]:
    changed = copy.deepcopy(canonical)
    changed[0][field] = value
    check('wrong_' + field, changed, False, False)
check('empty', [], False, False)
outside = dict(canonical[-1], source_unit_id='SU-000875')
check('unselected_outside_scope_row_remains_irrelevant', canonical + [outside], True, True)

affected_tests = []
for name, rows in [('actual', actual), ('canonical', canonical), ('reverse', list(reversed(canonical)))]:
    selected = expression(affected_selection, dict(base, selected_rows=rows,
        CONTRACT={'amendment': {'source_unit_ids': ['SU-000874']}}))
    assert len(selected) == 1 and selected[0] == next(r for r in actual if r['source_unit_id'] == 'SU-000874')
    affected_tests.append({'case': name, 'ids': [r['source_unit_id'] for r in selected], 'pass': True})

qa_predicate = function(after_ast, 'narrow_qa').body[0].value.args[0]
qa_file = {'source_unit_id': 'SU-000874', 'source_paragraphs_total': 57,
           'source_paragraphs_covered': 57, 'complete_source_coverage': True,
           'empty_english_segments': 0, 'title_translated': True}
qa = {'valid': True, 'translation_files': 1, 'status_counts': {'approved': 1}, 'files': [qa_file]}
qa_values = {'qa': qa, 'CONTRACT': {'amendment': {'source_unit_ids': ['SU-000874']}}}
# This is only the existing assertion expression with synthetic metadata, NOT QA.
assert expression(qa_predicate, qa_values) is True
wrong_qa = copy.deepcopy(qa)
wrong_qa['files'][0]['source_unit_id'] = 'SU-000644'
assert expression(qa_predicate, dict(qa_values, qa=wrong_qa)) is False

result = {
    'reviewer_task_id': '/root/continue_m6_correction/review_v07_alignment_order',
    'mode': 'AST and pure predicate only; no receiver/pipeline import or prepare/QA execution',
    'identities': {'before_bytes': len(before_raw), 'before_sha256': digest(before_raw),
                   'candidate_bytes': len(after_raw), 'candidate_sha256': digest(after_raw),
                   'patch_sha256': digest(patch_raw), 'candidate_json_sha256': digest(metadata_raw)},
    'only_ast_change': 'alignment ordered list equality -> exact set equality',
    'delta_bytes': len(after_raw) - len(before_raw),
    'fixed_scope': {'units': 231, 'unique': 231, 'first': unit_ids[0], 'last': unit_ids[-1]},
    'actual_metadata': {'selected_rows': len(actual), 'unique_ids': len({r['source_unit_id'] for r in actual}),
                        'first_physical': actual[0]['source_unit_id'],
                        'all_approved': all(r['translation_status'] == 'approved' for r in actual),
                        'all_volume_v07': all(r['volume_id'] == 'V07' for r in actual)},
    'predicate_tests': tests, 'affected_qa_status_selection_tests': affected_tests,
    'synthetic_existing_narrow_qa_assertion': {'accept_exact_SU874': True, 'reject_wrong_id': True},
    'selected_rows_load_lines': uses,
    'real_prepare_calls': 0, 'real_qa_calls': 0, 'formal_writes': 0,
    'source_corpus_reads': 0, 'source_rehash_calls': 0,
    'limits': ['No full prepare/apply or actual QA was run.',
               'No frozen P/C/A, literary text, source content or source index was read or changed.',
               'No cold/native admission, old suite, whole repository mirror, commit or remote action.'],
    'pass': True,
}
(HERE / 'test-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'pass': True, 'predicate_cases': len(tests), 'affected_selection_cases': len(affected_tests),
                  'candidate_sha256': digest(after_raw)}, ensure_ascii=False))
