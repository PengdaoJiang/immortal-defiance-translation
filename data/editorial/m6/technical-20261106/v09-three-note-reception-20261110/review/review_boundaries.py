"""Independent technical-only review. No actual P/C/A/prepare/QA/install calls."""
import ast
import copy
import difflib
import hashlib
import importlib.util
import json
import pathlib
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
HOME = HERE.parent
CANDIDATE = HOME / 'v09-three-note-reception-20261110/receive_rolling_slices.py'
BASE = HOME / 'advance-following-outlet-reception-20261110/receive_rolling_slices.py'
AUTHOR_TEST = CANDIDATE.parent / 'test_three_note_boundaries.py'
SCOPE = 'v09-1147-1162'
SELECTED = [
    {'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'},
    {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'},
    {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'},
]
sha = lambda raw: hashlib.sha256(raw).hexdigest()
def identity(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': sha(raw)}
raws = {'base': BASE.read_bytes(), 'candidate': CANDIDATE.read_bytes()}
assert identity(BASE) == {'bytes': 37729, 'sha256': '05f7ced79af8743f760276a29cfebf1eec430ba4eb6a7ff1b41f894f35aee026'}
assert identity(CANDIDATE) == {'bytes': 39034, 'sha256': 'c1f6dfd7f8a015f5db193be74825d98f23e523e1841e0579eda1c30c1dbe3572'}
texts = {k: v.decode() for k, v in raws.items()}
trees = {k: ast.parse(v) for k, v in texts.items()}
def functions(which):
    lines = texts[which].splitlines(keepends=True)
    return {n.name: ''.join(lines[n.lineno - 1:n.end_lineno]).encode() for n in trees[which].body if isinstance(n, ast.FunctionDef)}
fns = {k: functions(k) for k in raws}
assert fns['base'].keys() == fns['candidate'].keys()
changed = [n for n in fns['base'] if fns['base'][n] != fns['candidate'][n]]
assert changed == ['check_scope_input', 'census']
unchanged = [n for n in fns['base'] if n not in changed]
assert len(unchanged) == 15
def slice_node(which):
    return next(n for n in trees[which].body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))
old_scope_node, new_scope_node = slice_node('base'), slice_node('candidate')
old_scopes, new_scopes = ast.literal_eval(old_scope_node.value), ast.literal_eval(new_scope_node.value)
assert len(old_scopes) == 25 and len(new_scopes) == 26
assert new_scopes.pop(SCOPE) == {'volume': 'v09', 'first': 1147, 'last': 1162, 'previous': 1146}
assert new_scopes == old_scopes
# Check every old literal row's exact bytes, not just dict value equality.
old_rows = texts['base'].splitlines(keepends=True)[old_scope_node.lineno:old_scope_node.end_lineno - 1]
new_rows = texts['candidate'].splitlines(keepends=True)[new_scope_node.lineno:new_scope_node.end_lineno - 1]
assert new_rows[:-1] == old_rows and len(old_rows) == 25

# Derive and validate all edits independently from line opcodes. Reversing them
# must reproduce the full base, including module-level code and all whitespace.
base_lines, candidate_lines = [texts[k].splitlines(keepends=True) for k in ('base', 'candidate')]
edits = [op for op in difflib.SequenceMatcher(a=base_lines, b=candidate_lines, autojunk=False).get_opcodes() if op[0] != 'equal']
assert len(edits) == 5
assert [e[0] for e in edits] == ['insert', 'replace', 'insert', 'replace', 'insert']
for tag, i, j, x, y in edits:
    added = ''.join(candidate_lines[x:y])
    removed = ''.join(base_lines[i:j])
    assert SCOPE in added
    if tag == 'insert':
        assert not removed
    else:
        assert len(base_lines[i:j]) == len(candidate_lines[x:y]) == 1
        if 'if selected in' in added:
            assert added.replace(", 'v09-1147-1162'", '') == removed
        else:
            assert added.replace(" or scope_contract.get('slice') == 'v09-1147-1162'", '') == removed
restored = list(candidate_lines)
for tag, i, j, x, y in reversed(edits):
    restored[x:y] = base_lines[i:j]
assert ''.join(restored).encode() == raws['base']
(HERE / 'independent-diff.patch').write_text(''.join(difflib.unified_diff(base_lines, candidate_lines, fromfile='base/receive_rolling_slices.py', tofile='candidate/receive_rolling_slices.py')))

source_inputs = [p for p in CANDIDATE.parent.iterdir() if p.is_file()] + [BASE]
project_modules = list((HOME / 'latest-main/scripts/optimized_translation').glob('*.py'))
snap_before = {str(p): identity(p) for p in source_inputs + project_modules}
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
m = load('reviewed_v09_three_note_receiver', CANDIDATE)
old = load('baseline_v09_three_note_receiver', BASE)
assert not pathlib.Path(sys._xoptions['pycache_prefix']).exists()

# Test only the real scope-input prefix; do not create or emulate an A or roles.
fn = copy.deepcopy(next(n for n in trees['candidate'].body if isinstance(n, ast.FunctionDef) and n.name == 'check_scope_input'))
stop = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Subscript) and ast.unparse(n.value) == "contract['final_a_lock']")
fn.body = fn.body[:stop] + [ast.Return(value=ast.Constant(value='PREFIX_ONLY'))]
space = dict(vars(m))
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[])), '<independent-real-prefix-no-A>', 'exec'), space)
prefix = space['check_scope_input']

results = []
def yes(name, fn):
    value = fn()
    results.append({'case': name, 'outcome': 'PASS'})
    return value
def no(name, fn):
    try:
        fn()
    except m.b.Rejected as exc:
        results.append({'case': name, 'outcome': 'REJECTED_AS_REQUIRED', 'reason': str(exc)})
    else:
        raise AssertionError('unexpected acceptance: ' + name)

def fixture(scope_name=SCOPE, selected=None):
    paths = m.scope_for(scope_name)
    selected = copy.deepcopy(SELECTED if selected is None else selected)
    before = {}
    for unit, path in enumerate(paths):
        segments = [{'en': 'ONLY SYNTHETIC EN %d/%d' % (unit, i), 'source_paragraph_ids': ['SYNTHETIC-P%d' % i], 'target_segment_id': 'SYNTHETIC-T%d' % i, 'presentation': {'literal': 'SYNTHETIC'}} for i in range(60)]
        for i, value in enumerate([None, '', [], {}, 'SYNTHETIC OLD NOTE']):
            segments[i]['notes'] = copy.deepcopy(value)
        before[path] = {'status': 'draft', 'chapter_title_en': 'SYNTHETIC TITLE %d' % unit, 'notes': ['SYNTHETIC UNIT NOTE'], 'source_unit_id': 'SYNTHETIC UNIT', 'segments': segments}
    after = copy.deepcopy(before)
    operations = []
    for number, row in enumerate(selected):
        index = int(row['pointer'].split('/')[2])
        note = 'SYNTHETIC complete note #%d: α e\u0301.\nFull second line, with trailing space. ' % number
        after[row['path']]['segments'][index]['notes'] = note
        operations.append({**row, 'field_kind': 'notes', 'operation': 'add', 'before_present': False, 'after_present': True, 'before_sha256': None, 'after_sha256': sha(note.encode())})
    paragraphs = sum(len(v['segments']) for v in before.values())
    present = sum('notes' in s for v in before.values() for s in v['segments'])
    contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': 'SYNTHETIC-PREFIX-ONLY-NOT-COMMIT', 'slice': scope_name, 'scope_units': paths, 'scope_paragraphs': paragraphs, 'en_changes': 0, 'changed_unit_files': len({r['path'] for r in selected}), 'preserved_missing_segment_notes': paragraphs - present - len(selected), 'preserved_present_segment_notes': present, 'notes_additions': len(selected), 'scope_previously_counted': False, 'final_a_lock': None, 'role_ids': None}
    if selected:
        contract['accepted_note_additions'] = selected
    return before, after, operations, contract

basic = fixture()
snap = types.SimpleNamespace(commit=basic[3]['base_commit'])
yes('exact_three_scope_prefix_no_A_or_roles', lambda: prefix(snap, SCOPE, copy.deepcopy(basic[3]), None))
proof = yes('all_full_note_bytes_and_960_unchanged_en_preserved', lambda: m.census(*copy.deepcopy(basic)))
assert proof['scope_paragraphs'] == proof['unchanged_en_paragraphs'] == 960
assert proof['notes_additions'] == proof['changed_unit_files'] == 3

def mutate_census(mutator):
    args = copy.deepcopy(basic)
    mutator(*args)
    return lambda: m.census(*args)
def mutate_prefix(mutator):
    c = copy.deepcopy(basic[3]); mutator(c)
    return lambda: prefix(snap, SCOPE, c, None)

def zero_notes(l, r, ops, c):
    r.clear(); r.update(copy.deepcopy(l)); ops.clear()
    c.update(notes_additions=0, changed_unit_files=0, preserved_missing_segment_notes=c['preserved_missing_segment_notes'] + 3, accepted_note_additions=[])
no('self_consistent_zero_note_census_bypass', mutate_census(zero_notes))
no('zero_note_scope_contract', mutate_prefix(lambda c: c.update(notes_additions=0, accepted_note_additions=[])))
no('selection_duplicate_with_three_ops', mutate_census(lambda l, r, o, c: c['accepted_note_additions'].__setitem__(1, copy.deepcopy(c['accepted_note_additions'][0]))))
no('operation_duplicate', mutate_census(lambda l, r, o, c: o.append(copy.deepcopy(o[0]))))
no('selection_outside_1162', mutate_census(lambda l, r, o, c: c['accepted_note_additions'][2].update(path='translation/en/units/SU-001163.json')))
no('selection_wrong_segment', mutate_prefix(lambda c: c['accepted_note_additions'][0].update(pointer='/segments/49/notes')))
no('scope_reversed', mutate_census(lambda l, r, o, c: c.update(scope_units=list(reversed(c['scope_units'])))))
no('operation_dropped', mutate_census(lambda l, r, o, c: o.pop()))
for key, value in [('en_changes', False), ('notes_additions', 3.0), ('changed_unit_files', True), ('scope_paragraphs', True), ('preserved_present_segment_notes', False)]:
    no('census_strict_type_%s_%s' % (key, type(value).__name__), mutate_census(lambda l, r, o, c, k=key, v=value: c.update({k: v})))
    no('prefix_strict_type_%s_%s' % (key, type(value).__name__), mutate_prefix(lambda c, k=key, v=value: c.update({k: v})))
for key, value in [('before_present', 0), ('after_present', 1)]:
    no('operation_presence_not_bool_' + key, mutate_census(lambda l, r, o, c, k=key, v=value: o[0].update({k: v})))
first = SELECTED[0]['path']
for value in [None, '', [], {}]:
    no('selected_old_notes_present_' + repr(value), mutate_census(lambda l, r, o, c, v=value: l[first]['segments'][48].update(notes=v)))
for label, value in [('empty', ''), ('whitespace', ' \n\t'), ('null', None), ('list', ['SYNTHETIC'])]:
    def invalid_note(l, r, o, c, v=value):
        r[first]['segments'][48]['notes'] = v
        o[0]['after_sha256'] = sha(v.encode()) if type(v) is str else '0' * 64
    no('full_new_note_' + label, mutate_census(invalid_note))
def body_truncate(l, r, o, c):
    r[first]['segments'][48]['notes'] = r[first]['segments'][48]['notes'].split('\n')[0]
no('note_full_body_hash_cannot_use_truncated_body', mutate_census(body_truncate))
no('note_unicode_normalization_changes_bytes', mutate_census(lambda l, r, o, c: r[first]['segments'][48].update(notes=r[first]['segments'][48]['notes'].replace('e\u0301', 'é'))))
no('missing_to_null_unselected_notes', mutate_census(lambda l, r, o, c: r[first]['segments'][6].update(notes=None)))
no('present_null_to_missing_unselected_notes', mutate_census(lambda l, r, o, c: r[first]['segments'][0].pop('notes')))
no('present_list_note_body_changed', mutate_census(lambda l, r, o, c: r[first]['segments'][2].update(notes=['SYNTHETIC NEW'])))
no('unit_notes_changed', mutate_census(lambda l, r, o, c: r[first].update(notes=['SYNTHETIC ALTERED'])))
no('unit_extra_property_hidden_payload', mutate_census(lambda l, r, o, c: r[first].update(unknown_payload='SYNTHETIC EXTRA')))
no('segment_extra_property_hidden_payload', mutate_census(lambda l, r, o, c: r[first]['segments'][48].update(unknown_payload='SYNTHETIC EXTRA')))
no('title_presence_added', mutate_census(lambda l, r, o, c: l[first].pop('chapter_title_en')))
for field, value in [('en', 'SYNTHETIC CHANGED EN'), ('source_paragraph_ids', ['SYNTHETIC CHANGED SOURCE']), ('target_segment_id', 'SYNTHETIC CHANGED TID'), ('presentation', {'changed': True})]:
    no('inverse_restore_catches_' + field, mutate_census(lambda l, r, o, c, k=field, v=value: r[first]['segments'][48].update({k: v})))
no('status_promotion', mutate_census(lambda l, r, o, c: r[first].update(status='approved')))
no('title_field_even_zero', mutate_prefix(lambda c: c.update(title_changes=0)))
def declared_extra_en(l, r, o, c):
    previous = l[first]['segments'][9]['en']; current = 'SYNTHETIC DECLARED EN CHANGE'
    r[first]['segments'][9]['en'] = current
    o.append({'path': first, 'pointer': '/segments/9/en', 'field_kind': 'en', 'operation': 'replace', 'before_present': True, 'after_present': True, 'before_sha256': sha(previous.encode()), 'after_sha256': sha(current.encode())})
no('fully_declared_extra_en_with_contract_still_zero', mutate_census(declared_extra_en))
def declared_extra_en_count(l, r, o, c):
    declared_extra_en(l, r, o, c); c['en_changes'] = 1
no('fully_declared_extra_en_with_contract_increased', mutate_census(declared_extra_en_count))
def declared_title(l, r, o, c):
    previous = l[first]['chapter_title_en']; current = 'SYNTHETIC DECLARED TITLE CHANGE'
    r[first]['chapter_title_en'] = current; c['title_changes'] = 1
    o.append({'path': first, 'pointer': '/chapter_title_en', 'field_kind': 'chapter_title_en', 'operation': 'replace', 'before_present': True, 'after_present': True, 'before_sha256': sha(previous.encode()), 'after_sha256': sha(current.encode())})
no('fully_declared_extra_title_and_contract', mutate_census(declared_title))

# Three small differential smoke cases supplement the byte identity proof. They
# are not reruns of any old complete scope acceptance or runtime suite.
old_case_data = [
    ('v07-708-723', []),
    ('v09-1131-1146', [{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/18/notes'}, {'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}]),
    ('v08-907-922', [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}]),
]
for name, selected in old_case_data:
    data = fixture(name, selected)
    if name == 'v08-907-922':
        data[3]['title_changes'] = 1
        path = selected[0]['path']
        previous, current = data[0][path]['chapter_title_en'], 'SYNTHETIC OLD-SCOPE CHANGED TITLE'
        data[1][path]['chapter_title_en'] = current
        data[2].append({'path': path, 'pointer': '/chapter_title_en', 'field_kind': 'chapter_title_en', 'operation': 'replace', 'before_present': True, 'after_present': True, 'before_sha256': sha(previous.encode()), 'after_sha256': sha(current.encode())})
    def compare(data=data):
        assert old.census(*copy.deepcopy(data)) == m.census(*copy.deepcopy(data))
    yes('old_scope_differential_smoke_' + name, compare)

# Audit and replay the author's 113 new-boundary tests without changing its
# source, candidate directory, or VALIDATION.json. Only its output expression
# is redirected in-memory to this review directory.
author_text = AUTHOR_TEST.read_text()
author_tree = ast.parse(author_text)
redirected = 0
for node in ast.walk(author_tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'write_text' and isinstance(node.func.value, ast.BinOp) and ast.unparse(node.func.value) == "HERE / 'VALIDATION.json'":
        node.func.value = ast.Call(func=ast.Attribute(value=ast.Name(id='pathlib', ctx=ast.Load()), attr='Path', ctx=ast.Load()), args=[ast.Constant(value=str(HERE / 'AUTHOR_REPLAY_VALIDATION.json'))], keywords=[])
        redirected += 1
assert redirected == 1
author_ns = {'__file__': str(AUTHOR_TEST), '__name__': 'audited_author_tests_not_main'}
exec(compile(ast.fix_missing_locations(author_tree), str(AUTHOR_TEST), 'exec'), author_ns)
assert author_ns['report']['test_counts'] == {'passed': 3, 'rejected_as_required': 110, 'total': 113}
assert {str(p): identity(p) for p in source_inputs + project_modules} == snap_before
assert not pathlib.Path(sys._xoptions['pycache_prefix']).exists()
# Parent supplied this real first-frozen producer root after dispatch. Only
# identities, scope/count summaries and operation metadata are examined here.
p_root = HOME / 'latest-main/data/editorial/m6/v09/read-1147-1162-continuation-20261110/output-locks.json'
assert identity(p_root) == {'bytes': 5667, 'sha256': 'e17fe425998e7d49c089d3211a2c3b3c97ac3e6e84cecc45f097cf91b8df9c55'}
p = json.loads(p_root.read_bytes())
assert p['unit_range'] == [1147, 1162]
assert p['candidate_summary']['note_additions'] == 3
assert p['candidate_summary']['english_body_changes'] == p['candidate_summary']['title_changes'] == 0
assert p['candidate_summary']['english_bodies_preserved'] == 995
change_row = next(row for row in p['outputs'] if row['path'].endswith('/changes.json'))
change_path = HOME / 'latest-main' / change_row['path']
assert identity(change_path) == {k: change_row[k] for k in ('bytes', 'sha256')}
p_changes = json.loads(change_path.read_bytes())['changes']
assert [{'path': r['path'], 'pointer': r['pointer']} for r in p_changes] == SELECTED
assert all(r['field_kind'] == r['field'] == 'notes' and r['op'] == 'add' and r['before_present'] is False and r['after_present'] is True and r['before_sha256'] is None for r in p_changes)
p_metadata = {'root_path': p_root.relative_to(HOME / 'latest-main').as_posix(), 'root_identity': identity(p_root), 'actual_producer': p['producer_task_id'], 'unit_range': p['unit_range'], 'summary': p['candidate_summary'], 'changes_path': change_row['path'], 'changes_identity': identity(change_path), 'operation_metadata': [{k: r[k] for k in ('path', 'pointer', 'field', 'field_kind', 'op', 'before_present', 'after_present', 'before_sha256')} for r in p_changes], 'literary_body_or_note_review': False, 'acceptance_claimed': False}
report = {
    'status': 'PASS',
    'reviewer': '/root/advance_translation_m6/review_v09_note_reception',
    'formal_outlet': '/root/advance_translation_m6',
    'base': identity(BASE), 'candidate': identity(CANDIDATE),
    'scope': SCOPE, 'previous': 1146, 'note_addresses': SELECTED,
    'old_scope_literal_rows_byte_identical': 25,
    'unchanged_function_source_with_line_endings': {n: {'bytes': len(fns['base'][n]), 'sha256': sha(fns['base'][n])} for n in unchanged},
    'changed_functions': changed, 'only_five_bounded_edits': True,
    'independent_full_inverse_recovers_base_bytes': True,
    'synthetic_proof': proof,
    'independent_cases': {'positive': sum(r['outcome'] == 'PASS' for r in results), 'required_rejections': sum(r['outcome'] == 'REJECTED_AS_REQUIRED' for r in results), 'total': len(results)},
    'tests': results,
    'author_test_identity': identity(AUTHOR_TEST),
    'author_113_replay': author_ns['report']['test_counts'],
    'real_first_frozen_P_metadata_only': p_metadata,
    'source_inputs_and_project_modules_unchanged': snap_before,
    'boundaries': {'scope_prefix_only_before_A': True, 'real_A_or_roles_fabricated': False, 'actual_preflight_prepare_QA_install_calls': 0, 'formal_project_writes': 0, 'old_full_runtime_suite_reruns': 0, 'native_or_remote_writes': 0, 'literary_acceptance_claimed': False},
    'launch': {'dont_write_bytecode': sys.dont_write_bytecode, 'fresh_external_prefix': sys._xoptions['pycache_prefix'], 'prefix_remains_absent': True},
}
(HERE / 'INDEPENDENT_VALIDATION.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': report['status'], 'candidate': report['candidate'], 'independent_cases': report['independent_cases'], 'author_113_replay': report['author_113_replay']}, ensure_ascii=False))
