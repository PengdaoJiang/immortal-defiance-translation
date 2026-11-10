"""Independent synthetic-only scope/census tests; never call P/C/A, QA or install.

The scope contract is tested only up to (not including) the final-A reader.
No A file, A identity, role claim or literary candidate is fabricated.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import pathlib
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent / 'advance-following-outlet-reception-20261110/receive_rolling_slices.py'
CANDIDATE = HERE / 'receive_rolling_slices.py'
BASE_SHA = '05f7ced79af8743f760276a29cfebf1eec430ba4eb6a7ff1b41f894f35aee026'
SCOPE = 'v09-1147-1162'
SELECTION = [
    {'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'},
    {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'},
    {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'},
]
EXPECTED_SCOPE = ['translation/en/units/SU-%06d.json' % n for n in range(1147, 1163)]
sha = lambda raw: hashlib.sha256(raw).hexdigest()
base_raw, candidate_raw = BASE.read_bytes(), CANDIDATE.read_bytes()
assert sha(base_raw) == BASE_SHA
base, candidate = base_raw.decode(), candidate_raw.decode()
base_ast, candidate_ast = ast.parse(base), ast.parse(candidate)

def assignment(tree, name):
    return next(n.value for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))

old_slices = ast.literal_eval(assignment(base_ast, 'SLICES'))
new_slices = ast.literal_eval(assignment(candidate_ast, 'SLICES'))
assert new_slices.pop(SCOPE) == {'volume': 'v09', 'first': 1147, 'last': 1162, 'previous': 1146}
assert new_slices == old_slices
old_functions = {n.name: ast.get_source_segment(base, n) for n in base_ast.body if isinstance(n, ast.FunctionDef)}
new_functions = {n.name: ast.get_source_segment(candidate, n) for n in candidate_ast.body if isinstance(n, ast.FunctionDef)}
assert old_functions.keys() == new_functions.keys()
changed_functions = [name for name in old_functions if old_functions[name] != new_functions[name]]
assert changed_functions == ['check_scope_input', 'census']
# Explicit inverse: these five bounded edits must recover every base byte.
registration = "    'v09-1147-1162': {'volume': 'v09', 'first': 1147, 'last': 1162, 'previous': 1146},\n"
contract_branch = "    elif selected == 'v09-1147-1162':\n        b.need(contract['en_changes'] == 0 and contract['notes_additions'] == 3 and contract['accepted_note_additions'] == [{'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'}, {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'}, {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'}], 'only explicitly selected complete V09 SU1147 P49, SU1148 P14 and SU1160 P25 missing-note additions; no en changes')\n"
census_branch = "        elif scope_contract.get('slice') == 'v09-1147-1162':\n            b.need(scope == scope_for('v09-1147-1162') and scope_contract.get('en_changes') == 0 and 'title_changes' not in scope_contract and scope_contract.get('notes_additions') == 3 and selected_notes == [{'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'}, {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'}, {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'}], 'only exact explicitly selected V09 SU1147 P49, SU1148 P14 and SU1160 P25 note scope; no en/title changes')\n"
restored = candidate
for fragment in [registration, contract_branch, census_branch]:
    assert restored.count(fragment) == 1
    restored = restored.replace(fragment, '', 1)
new_tuple = "if selected in ('v08-907-922', 'v09-1131-1146', 'v09-1147-1162'):"
old_tuple = "if selected in ('v08-907-922', 'v09-1131-1146'):"
new_condition = "if selected_notes or scope_contract.get('notes_additions', 0) or scope_contract.get('slice') == 'v09-1147-1162':"
old_condition = "if selected_notes or scope_contract.get('notes_additions', 0):"
assert restored.count(new_tuple) == restored.count(new_condition) == 1
restored = restored.replace(new_tuple, old_tuple).replace(new_condition, old_condition)
assert restored.encode() == base_raw
function_proof = {name: {'base_sha256': sha(old_functions[name].encode()), 'candidate_sha256': sha(new_functions[name].encode()), 'byte_identical': old_functions[name] == new_functions[name]} for name in old_functions}

def need_calls(tree):
    return sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == 'b' and n.func.attr == 'need' for n in ast.walk(tree))
assert need_calls(candidate_ast) == need_calls(base_ast) + 2
project_paths = [HERE.parent / 'latest-main/scripts/optimized_translation' / n for n in ['combined_adjudication.py', 'mainline_bridge.py', 'entry.py']]
project_hashes_before = {str(p.relative_to(HERE.parent / 'latest-main')): sha(p.read_bytes()) for p in project_paths}
# The candidate enforces the fresh-prefix launch guard before any project import.
spec = importlib.util.spec_from_file_location('synthetic_three_note_receiver', CANDIDATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
assert module.require_fresh_external_pycache() == sys._xoptions['pycache_prefix']
assert not pathlib.Path(sys._xoptions['pycache_prefix']).exists()
assert module.scope_for(SCOPE) == EXPECTED_SCOPE
assert module.addresses(SCOPE) == ('data/editorial/m6/v09/installation-1147-1162-continuation-20261110.md', 'data/editorial/m6/technical-20261106/v09-1147-1162-reception-20261110')
# Compile the unchanged real scope prefix plus new guard, stopping before final A.
fn = copy.deepcopy(next(n for n in candidate_ast.body if isinstance(n, ast.FunctionDef) and n.name == 'check_scope_input'))
stop = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Subscript) and isinstance(n.value.value, ast.Name) and n.value.value.id == 'contract' and isinstance(n.value.slice, ast.Constant) and n.value.slice.value == 'final_a_lock')
fn.name = 'check_scope_prefix_only'
fn.body = fn.body[:stop] + [ast.Return(value=ast.Constant(value=True))]
namespace = dict(vars(module))
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[])), '<synthetic-scope-prefix-only>', 'exec'), namespace)
check_scope_prefix = namespace[fn.name]

# All document values below are intentionally synthetic, not repository prose.
before = {}
for offset, path in enumerate(EXPECTED_SCOPE):
    segments = [{'en': 'SYNTHETIC English %d/%d' % (offset, i), 'source_paragraph_id': 'SYNTHETIC-%d-%d' % (offset, i), 'term_ids': ['SYNTHETIC-TERM'], 'presentation': {'literal': i}} for i in range(63 if offset < 3 else 62)]
    segments[0]['notes'] = [None, '', [], {}, 'SYNTHETIC retained complete note'][offset % 5]
    before[path] = {'status': 'draft', 'chapter_title_en': 'SYNTHETIC title %d' % offset, 'notes': 'SYNTHETIC complete unit note', 'source_binding': {'synthetic': offset}, 'segments': segments}
after = copy.deepcopy(before)
changes = []
for row in SELECTION:
    index = int(row['pointer'].split('/')[2])
    note = 'SYNTHETIC complete note at ' + row['pointer'] + ' in ' + row['path']
    after[row['path']]['segments'][index]['notes'] = note
    changes.append({**row, 'field_kind': 'notes', 'operation': 'add', 'before_present': False, 'after_present': True, 'before_sha256': None, 'after_sha256': sha(note.encode())})
contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': 'SYNTHETIC-SCOPE-ONLY-NOT-A-COMMIT', 'slice': SCOPE, 'scope_units': EXPECTED_SCOPE, 'scope_paragraphs': 995, 'en_changes': 0, 'changed_unit_files': 3, 'preserved_missing_segment_notes': 976, 'preserved_present_segment_notes': 16, 'notes_additions': 3, 'scope_previously_counted': False, 'accepted_note_additions': SELECTION, 'final_a_lock': None, 'role_ids': None}
# None placeholders are never read: this test intentionally ends before A/roles.
snapshot = types.SimpleNamespace(commit=contract['base_commit'])
results = []

def passed(name, callback):
    callback()
    results.append({'case': name, 'result': 'PASS'})

def rejected(name, callback):
    try:
        callback()
    except module.b.Rejected:
        results.append({'case': name, 'result': 'REJECTED_AS_REQUIRED'})
    else:
        raise AssertionError('incorrectly accepted: ' + name)

def scope_with(mutator):
    value = copy.deepcopy(contract); mutator(value)
    return lambda: check_scope_prefix(snapshot, SCOPE, value, None)

def census_with(mutator):
    left, right, operations, value = copy.deepcopy((before, after, changes, contract))
    mutator(left, right, operations, value)
    return lambda: module.census(left, right, operations, value)

passed('exact_three_scope_prefix_only_no_A', lambda: check_scope_prefix(snapshot, SCOPE, copy.deepcopy(contract), None))
proof = module.census(before, after, changes, contract)
assert proof == {'scope_paragraphs': 995, 'en_changes': 0, 'changed_unit_files': 3, 'preserved_missing_segment_notes': 976, 'preserved_present_segment_notes': 16, 'notes_additions': 3, 'scope_units': 16, 'unchanged_en_paragraphs': 995, 'unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved': True}
results.append({'case': 'exact_three_census_995_en_16_titles_preserved', 'result': 'PASS'})
for value in [-1, 0, 1, 2, 4, 99, True, 3.0, None]:
    rejected('scope_notes_count_' + repr(value), scope_with(lambda c, v=value: c.update(notes_additions=v)))
    rejected('census_notes_count_' + repr(value), census_with(lambda l, r, o, c, v=value: c.update(notes_additions=v)))
for value in [1, -1, True, 0.0]:
    rejected('scope_en_count_' + repr(value), scope_with(lambda c, v=value: c.update(en_changes=v)))
    rejected('census_en_count_' + repr(value), census_with(lambda l, r, o, c, v=value: c.update(en_changes=v)))
for value in [0, 1]:
    rejected('scope_title_field_' + repr(value), scope_with(lambda c, v=value: c.update(title_changes=v)))
    rejected('census_title_field_' + repr(value), census_with(lambda l, r, o, c, v=value: c.update(title_changes=v)))
selections = {'empty': [], 'two': SELECTION[:2], 'four': SELECTION + [{'path': EXPECTED_SCOPE[0], 'pointer': '/segments/47/notes'}], 'reordered': list(reversed(SELECTION)), 'duplicate': [SELECTION[0], SELECTION[0], SELECTION[2]], 'tuple': tuple(SELECTION)}
for label, value in selections.items():
    rejected('scope_selected_' + label, scope_with(lambda c, v=value: c.update(accepted_note_additions=v)))
    rejected('census_selected_' + label, census_with(lambda l, r, o, c, v=value: c.update(accepted_note_additions=v)))
for field, value in [('path', EXPECTED_SCOPE[2]), ('path', 'translation/en/units/SU-001146.json'), ('path', 'translation/en/units/SU-001163.json'), ('pointer', '/segments/47/notes'), ('pointer', '/segments/048/notes'), ('pointer', '/segments/48/en'), ('extra', True)]:
    label = 'selection_%s_%s' % (field, str(value).replace('/', '_'))
    def mutate(c, key=field, val=value): c['accepted_note_additions'][0][key] = val
    rejected('scope_' + label, scope_with(mutate))
    rejected('census_' + label, census_with(lambda l, r, o, c, f=mutate: f(c)))
for label, mutate in [('missing_selection', lambda c: c.pop('accepted_note_additions')), ('extra_contract_key', lambda c: c.update(extra=True)), ('wrong_slice', lambda c: c.update(slice='v09-1147-1163')), ('wrong_base', lambda c: c.update(base_commit='SYNTHETIC-OTHER')), ('already_counted', lambda c: c.update(scope_previously_counted=True)), ('reversed_scope', lambda c: c.update(scope_units=list(reversed(EXPECTED_SCOPE)))), ('short_scope', lambda c: c.update(scope_units=EXPECTED_SCOPE[:-1]))]:
    rejected('scope_' + label, scope_with(mutate))
# Even a self-consistent zero-note operation set must not skip the new guard.
rejected('census_zero_note_bypass', census_with(lambda l, r, o, c: (r.clear(), r.update(copy.deepcopy(l)), o.clear(), c.update(accepted_note_additions=[], notes_additions=0, changed_unit_files=0, preserved_missing_segment_notes=979))))
for field, value in [('operation', 'replace'), ('operation', 'remove'), ('before_present', True), ('before_present', None), ('after_present', False), ('after_present', None), ('before_sha256', '0' * 64), ('after_sha256', '0' * 64), ('field_kind', 'en'), ('path', EXPECTED_SCOPE[3]), ('pointer', '/segments/47/notes')]:
    rejected('operation_%s_%s' % (field, value), census_with(lambda l, r, o, c, k=field, v=value: o[0].update({k: v})))
for field in ['before_present', 'after_present', 'after_sha256']:
    rejected('operation_missing_' + field, census_with(lambda l, r, o, c, k=field: o[0].pop(k)))
rejected('operation_duplicate', census_with(lambda l, r, o, c: o.append(copy.deepcopy(o[0]))))
rejected('operation_missing_one', census_with(lambda l, r, o, c: o.pop()))
for value in ['', ' \n\t', None, [], {}]:
    def replace_new(l, r, o, c, v=value):
        r[SELECTION[0]['path']]['segments'][48]['notes'] = v
        o[0]['after_sha256'] = sha(v.encode()) if type(v) is str else '0' * 64
    rejected('new_note_invalid_' + repr(value), census_with(replace_new))
for value in [None, '', 'SYNTHETIC existing', [], {}]:
    rejected('selected_before_key_present_' + repr(value), census_with(lambda l, r, o, c, v=value: l[SELECTION[0]['path']]['segments'][48].update(notes=v)))
for label, mutate in [('unselected_note_add', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][1].update(notes='SYNTHETIC forbidden')), ('retained_null_note_changed', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][0].update(notes='SYNTHETIC forbidden')), ('retained_note_removed', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][0].pop('notes')), ('new_note_removed', lambda l, r, o, c: r[SELECTION[0]['path']]['segments'][48].pop('notes')), ('en_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][2].update(en='SYNTHETIC changed')), ('title_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]].update(chapter_title_en='SYNTHETIC changed')), ('unit_notes_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]].update(notes='SYNTHETIC changed')), ('source_binding_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]].update(source_binding={})), ('TID_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][2].update(term_ids=[])), ('presentation_edit', lambda l, r, o, c: r[EXPECTED_SCOPE[0]]['segments'][2].update(presentation={})), ('status_promotion', lambda l, r, o, c: r[EXPECTED_SCOPE[0]].update(status='accepted'))]:
    rejected('census_' + label, census_with(mutate))
for key in ['scope_paragraphs', 'changed_unit_files', 'preserved_missing_segment_notes', 'preserved_present_segment_notes']:
    rejected('census_count_' + key, census_with(lambda l, r, o, c, k=key: c.update({k: c[k] + 1})))
# Exercise only the newly registered rolling boundary using a synthetic summary.
class SyntheticContinuationSnapshot:
    commit = 'SYNTHETIC-CONTINUATION-NOT-A-COMMIT'
    def __init__(self, raw): self.raw = raw
    def verify(self, row): assert row == {'path': module.CONTINUATION, 'synthetic_only': True}
    def read(self, path): assert path == module.CONTINUATION; return self.raw

def total_case(marker):
    text = '本轮本地累计1000单元、60000源段；按全书120697源段计落稿覆盖49.71%；实际100处en改动、2处完整notes新增。\n' + marker + '\nSYNTHETIC untouched dispatch text\n'
    raw = text.encode()
    snap = SyntheticContinuationSnapshot(raw)
    totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': snap.commit, 'units': 1000, 'paragraphs': 60000, 'en_changes': 100, 'notes_additions': 2, 'continuation_evidence': {'path': module.CONTINUATION, 'synthetic_only': True}}
    return module.checked_totals(snap, totals, raw, SCOPE, proof)
totals, updated = total_case('V09已装至1146')
assert totals == {'units': 1016, 'paragraphs': 60995, 'en_changes': 100, 'notes_additions': 5}
assert 'V09已装至1162' in updated and 'SYNTHETIC untouched dispatch text' in updated
results.append({'case': 'new_previous1146_boundary_and_exact_note_totals', 'result': 'PASS'})
for marker in ['V09已装至1130', 'V09已装至11460', 'V09已装至1146 V09已装至1146', 'V09已装至1146 V09已装至1162', 'V09已装至1162']:
    rejected('boundary_reject_' + marker, lambda m=marker: total_case(m))
project_hashes_after = {str(p.relative_to(HERE.parent / 'latest-main')): sha(p.read_bytes()) for p in project_paths}
assert project_hashes_before == project_hashes_after
assert BASE.read_bytes() == base_raw
assert not pathlib.Path(sys._xoptions['pycache_prefix']).exists()
report = {'status': 'PASS_SYNTHETIC_NEW_BOUNDARIES_ONLY', 'base': {'bytes': len(base_raw), 'sha256': sha(base_raw)}, 'candidate': {'bytes': len(candidate_raw), 'sha256': sha(candidate_raw)}, 'scope': SCOPE, 'literal_previous': 1146, 'selected_note_addresses': SELECTION, 'old_slices_byte_values_identical': len(old_slices), 'unchanged_functions': [n for n in old_functions if n not in changed_functions], 'changed_functions': changed_functions, 'explicit_five_edit_inverse_recovers_every_base_byte': True, 'b_need_calls': {'base': need_calls(base_ast), 'candidate': need_calls(candidate_ast), 'only_two_added_guards': True}, 'function_source_identities': function_proof, 'unchanged_project_module_sha256': project_hashes_after, 'new_scope_synthetic_census': proof, 'test_counts': {'passed': sum(r['result'] == 'PASS' for r in results), 'rejected_as_required': sum(r['result'] == 'REJECTED_AS_REQUIRED' for r in results), 'total': len(results)}, 'tests': results, 'coverage_limit': 'Scope-input prefix stops before final-A identity and role checks; those unchanged tails and all preflight/QA/prepare/install/rollback functions are byte-identical. No full reception check is claimed.', 'real_P_C_A_prepare_QA_install': 0, 'fabricated_A_artifacts': 0, 'old_scope_runtime_suites_rerun': 0, 'literary_acceptance_added': False, 'formal_project_writes': 0, 'native_remote_writes': 0, 'launch': {'dont_write_bytecode': sys.dont_write_bytecode, 'fresh_external_pycache_prefix': sys._xoptions['pycache_prefix'], 'prefix_still_absent': True}}
(HERE / 'VALIDATION.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'base', 'candidate', 'old_slices_byte_values_identical', 'changed_functions', 'test_counts', 'real_P_C_A_prepare_QA_install', 'fabricated_A_artifacts', 'formal_project_writes']}, ensure_ascii=False))
