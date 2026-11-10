"""Independent bounded review. AST-extracted pure functions, no project imports."""
import ast
import builtins
import copy
import hashlib
import io
import json
import pathlib
import re
import sys
import time
import types
from unittest import mock

START = time.perf_counter()
HERE = pathlib.Path(__file__).resolve().parent
HOME = HERE.parent
REPO = HOME / 'latest-main'
INPUTS = []


def read(path):
    raw = path.read_bytes()
    INPUTS.append({'path': str(path.relative_to(HOME)), 'bytes': len(raw),
                   'sha256': hashlib.sha256(raw).hexdigest()})
    return raw


base_raw = read(HOME / 'advance-586-note-and-next-scopes-reception-20261110/receive_rolling_slices.py')
candidate_raw = read(HOME / 'configured-reception-20261110/receive_rolling_slices.py')
patch_raw = read(HOME / 'configured-reception-20261110/SCOPE.patch')
title_plans = []
for scope in ('v06-522-537', 'v08-907-922'):
    raw = read(REPO / ('data/editorial/m6/technical-20261106/%s-reception-20261110/plan.json' % scope))
    plan = json.loads(raw)
    title_plans.append((scope, [{'path': row['path'], 'pointer': row['pointer']}
                              for row in plan['changes'] if row['field_kind'] == 'chapter_title_en']))


def need(ok, text):
    if not ok:
        raise ValueError(text)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


trees = [ast.parse(raw) for raw in (base_raw, candidate_raw)]
funcs = [{node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)} for tree in trees]
changed = {'scope_for', 'addresses', 'check_scope_input', 'census'}
added = {'slice_config', 'check_operation_scope'}
assert set(funcs[1]) - set(funcs[0]) == added
assert set(funcs[0]) - set(funcs[1]) == set()
assert {name for name in funcs[0] if ast.dump(funcs[0][name]) != ast.dump(funcs[1][name])} == changed
unchanged = sorted(set(funcs[0]) - changed)


def not_edit(node):
    return not (isinstance(node, ast.FunctionDef) and node.name in changed | added
                or isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in node.targets))


assert [ast.dump(n) for n in trees[0].body if not_edit(n)] == [ast.dump(n) for n in trees[1].body if not_edit(n)]
for name in changed | added:
    assert not any(isinstance(n, ast.Constant) and isinstance(n.value, str)
                   and re.search(r'v\d\d-\d+-\d+', n.value) for n in ast.walk(funcs[1][name]))

# Reconstruct the exact advertised source from the zero-context patch.
old_lines = base_raw.decode().splitlines(keepends=True)
patch_lines = patch_raw.decode().splitlines(keepends=True)
out = []
position = 0
i = 2
added_lines = removed_lines = 0
while i < len(patch_lines):
    h = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n', patch_lines[i])
    assert h, patch_lines[i]
    first, length = int(h[1]), int(h[2] or 1)
    at = first if length == 0 else first - 1
    out.extend(old_lines[position:at]); position = at
    i += 1
    removed = inserted = 0
    while i < len(patch_lines) and not patch_lines[i].startswith('@@ '):
        line = patch_lines[i]
        if line.startswith('-'):
            assert old_lines[position] == line[1:]
            position += 1; removed += 1
        elif line.startswith('+'):
            out.append(line[1:]); inserted += 1
        else:
            raise AssertionError('unexpected patch line')
        i += 1
    assert removed == length and inserted == int(h[4] or 1)
    removed_lines += removed; added_lines += inserted
out.extend(old_lines[position:])
assert ''.join(out).encode() == candidate_raw


def namespace(tree):
    slices = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))
    names = {'strict_count', 'slice_config', 'scope_for', 'check_operation_scope', 'census', 'check_scope_input'}
    ns = {'SLICES': slices, 'copy': copy, 're': re,
          'b': types.SimpleNamespace(need=need, sha=sha, canonical=canonical,
                                    safe_path=lambda p: p, OID=re.compile('[0-9a-f]{40}'))}
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<independent-pure-functions>', 'exec'), ns)
    return ns


old, new = (namespace(t) for t in trees)
assert set(old['SLICES']) == set(new['SLICES']) and len(new['SLICES']) == 34
assert {k: {f: v[f] for f in ('volume', 'first', 'last', 'previous')} for k, v in new['SLICES'].items()} == old['SLICES']
for scope, choices in title_plans:
    assert new['SLICES'][scope]['title_replacements'] == choices

cases = []


def rejected(label, action):
    try:
        action()
    except (ValueError, TypeError, KeyError, IndexError):
        cases.append(label)
    else:
        raise AssertionError('unexpected acceptance: ' + label)


def unit(n, count=1):
    return {'source_unit_id': 'SU-%06d' % n, 'status': 'draft', 'chapter_title_en': 'Old title',
            'notes': {'unit': 'preserved'}, 'presentation': {'italic': False},
            'segments': [{'en': 'Old %d.%d' % (n, i), 'tid': 'T-%d-%d' % (n, i),
                          'source_binding': {'source': '%d.%d' % (n, i)}} for i in range(count)]}


def operation(path, pointer, kind, before, after, op='replace'):
    return {'path': path, 'pointer': pointer, 'field_kind': kind, 'operation': op,
            'before_present': op != 'add', 'after_present': True,
            'before_sha256': None if op == 'add' else sha(before.encode()), 'after_sha256': sha(after.encode())}


def contract(ns, name, before, after, operations):
    config = ns['SLICES'][name]
    count = len(operations)
    replacements = sum(x['field_kind'] == 'notes' and x['operation'] == 'replace' for x in operations)
    additions = sum(x['operation'] == 'add' for x in operations)
    titles = sum(x['field_kind'] == 'chapter_title_en' for x in operations)
    total = sum(len(x['segments']) for x in before.values())
    present = sum('notes' in seg for u in before.values() for seg in u['segments'])
    value = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': 'a' * 40, 'slice': name,
             'scope_units': list(before), 'scope_previously_counted': False, 'scope_paragraphs': total,
             'en_changes': count - replacements - additions - titles,
             'notes_additions': additions, 'changed_unit_files': sum(before[p] != after[p] for p in before),
             'preserved_present_segment_notes': present - replacements,
             'preserved_missing_segment_notes': total - present - additions,
             'final_a_lock': {'commit': 'a' * 40, 'path': 'a-lock.json', 'bytes': 1, 'sha256': 'b' * 64, 'git_blob': 'c' * 40},
             'role_ids': ['P', 'C', 'A']}
    for config_key, count_key, selection_key in [('title_replacements', 'title_changes', None),
            ('note_additions', None, 'accepted_note_additions'), ('note_replacements', 'note_replacements', 'accepted_note_replacements')]:
        if config_key in config:
            if count_key: value[count_key] = len(config[config_key])
            if selection_key: value[selection_key] = copy.deepcopy(config[config_key])
    return value


def fake_snapshot(c):
    return types.SimpleNamespace(commit='a' * 40, verify=lambda row: None,
                                 evidence=lambda path: c['final_a_lock'])


def forbidden(*args, **kwargs):
    raise AssertionError('unexpected runtime file I/O during pure tests')


with mock.patch.object(builtins, 'open', forbidden), mock.patch.object(io, 'open', forbidden):
    # The selected old title address stays legal; the former count-only address tightens.
    for name, selected in title_plans:
        before = {p: unit(int(pathlib.PurePosixPath(p).stem[3:]), 54 if p.endswith('000914.json') else 1)
                  for p in new['scope_for'](name)}
        after = copy.deepcopy(before); p = selected[0]['path']
        after[p]['chapter_title_en'] = 'Accepted title'
        ops = [operation(p, '/chapter_title_en', 'chapter_title_en', 'Old title', 'Accepted title')]
        for choice in new['SLICES'][name].get('note_additions', []):
            idx = int(choice['pointer'].split('/')[2]); target = choice['path']
            after[target]['segments'][idx]['notes'] = 'Complete selected note'
            ops.append(operation(target, choice['pointer'], 'notes', None, 'Complete selected note', 'add'))
        c = contract(new, name, before, after, ops)
        assert old['census'](before, after, ops, c) == new['census'](before, after, ops, c)
        cases.append('old legal exact title retained: ' + name)
        alternate = next(path for path in before if path != p)
        bad_after = copy.deepcopy(after); bad_after[p]['chapter_title_en'] = 'Old title'; bad_after[alternate]['chapter_title_en'] = 'Accepted title'
        bad_ops = copy.deepcopy(ops); bad_ops[0]['path'] = alternate
        bad_c = contract(new, name, before, bad_after, bad_ops)
        old['census'](before, bad_after, bad_ops, bad_c)
        rejected('formerly count-only wrong title rejected: ' + name, lambda: new['census'](before, bad_after, bad_ops, bad_c))

    # Independent representative only. No real scope added and no en prediction fixed.
    name = 'v06-602-617'
    row = {'volume': 'v06', 'first': 602, 'last': 617, 'previous': 601,
           'note_additions': [{'path': 'translation/en/units/SU-000602.json', 'pointer': '/segments/32/notes'},
                              {'path': 'translation/en/units/SU-000602.json', 'pointer': '/segments/52/notes'}]}
    new['SLICES'][name] = row
    before = {p: unit(int(pathlib.PurePosixPath(p).stem[3:]), 54 if p.endswith('000602.json') else 1) for p in new['scope_for'](name)}
    path = 'translation/en/units/SU-000602.json'
    before[path]['segments'][1]['notes'] = None
    before[path]['segments'][2]['notes'] = ''
    after = copy.deepcopy(before); ops = []
    for index in (32, 52):
        value = 'Full note ' + str(index); after[path]['segments'][index]['notes'] = value
        ops.append(operation(path, '/segments/%d/notes' % index, 'notes', None, value, 'add'))
    en_path = 'translation/en/units/SU-000603.json'; old_en = before[en_path]['segments'][0]['en']
    after[en_path]['segments'][0]['en'] = 'One actual en change'
    ops.append(operation(en_path, '/segments/0/en', 'en', old_en, 'One actual en change'))
    c = contract(new, name, before, after, ops)
    new['check_scope_input'](fake_snapshot(c), name, c, 'a-lock.json')
    proof = new['census'](before, after, ops, c)
    assert proof['en_changes'] == 1 and proof['notes_additions'] == 2 and 'note_replacements' not in proof
    cases.append('in-memory two full-note additions plus 1 actual en; unselected null/empty retained')

    for label, mutate in [('unknown config key', lambda r: r.update(schema='new')),
            ('bool boundary', lambda r: r.update(previous=True)), ('out-of-book range', lambda r: r.update(last=2080)),
            ('noncanonical note pointer', lambda r: r['note_additions'][0].update(pointer='/segments/032/notes')),
            ('out-of-scope address', lambda r: r['note_additions'][0].update(path='translation/en/units/SU-000601.json')),
            ('duplicate exact note', lambda r: r['note_additions'].append(copy.deepcopy(r['note_additions'][0]))),
            ('cross addition/replacement duplicate', lambda r: r.update(note_replacements=[copy.deepcopy(r['note_additions'][0])])),
            ('bool en count', lambda r: r.update(en_changes=True))]:
        new['SLICES'][name] = copy.deepcopy(row); mutate(new['SLICES'][name])
        rejected(label, lambda: new['slice_config'](name))
    new['SLICES'][name] = row
    rejected('unregistered scope', lambda: new['slice_config']('v06-618-633'))
    for label, mutate in [('wrong full-note count', lambda x: x.update(notes_additions=1)),
            ('extra operation contract key', lambda x: x.update(remove_notes=0)),
            ('wrong selected note address', lambda x: x['accepted_note_additions'][0].update(pointer='/segments/31/notes')),
            ('bool actual en count', lambda x: x.update(en_changes=True))]:
        bad = copy.deepcopy(c); mutate(bad)
        rejected(label, lambda: new['check_scope_input'](fake_snapshot(bad), name, bad, 'a-lock.json'))
    for label, mutate in [('unselected unit note changed', lambda x: x[path]['notes'].update(unit='bad')),
            ('unselected null note removed', lambda x: x[path]['segments'][1].pop('notes')),
            ('source binding changed', lambda x: x[path]['segments'][0]['source_binding'].update(source='bad')),
            ('presentation changed', lambda x: x[path]['presentation'].update(italic=True)),
            ('draft promoted', lambda x: x[path].update(status='accepted')),
            ('new note whitespace only', lambda x: x[path]['segments'][32].update(notes='  '))]:
        bad = copy.deepcopy(after); mutate(bad)
        rejected(label, lambda: new['census'](before, bad, ops, c))
    for label, index, key, value in [('addition nonbool presence', 0, 'before_present', 0),
            ('addition remove operation', 0, 'operation', 'remove'), ('addition wrong full hash', 0, 'after_sha256', '0' * 64),
            ('en wrong old full hash', 2, 'before_sha256', '0' * 64)]:
        bad_ops = copy.deepcopy(ops); bad_ops[index][key] = value
        rejected(label, lambda: new['census'](before, after, bad_ops, c))
    del new['SLICES'][name]
    assert name not in new['SLICES'] and name not in old['SLICES']

    # Existing replacement guard now comes from configuration, not a slice branch.
    name = 'v06-586-601'; p = 'translation/en/units/SU-000589.json'
    before = {path: unit(int(pathlib.PurePosixPath(path).stem[3:]), 43 if path == p else 1)
              for path in new['scope_for'](name)}
    before[p]['segments'][42]['notes'] = 'Entire old note'
    after = copy.deepcopy(before); after[p]['segments'][42]['notes'] = 'Entire accepted note'
    after[p]['segments'][0]['en'] = 'One revised en'
    ops = [operation(p, '/segments/42/notes', 'notes', 'Entire old note', 'Entire accepted note'),
           operation(p, '/segments/0/en', 'en', before[p]['segments'][0]['en'], 'One revised en')]
    c = contract(new, name, before, after, ops)
    proof = new['census'](before, after, ops, c)
    assert old['census'](before, after, ops, c) == proof
    assert (proof['en_changes'], proof['notes_additions'], proof['note_replacements'], proof['original_present_segment_notes']) == (1, 0, 1, 1)
    cases.append('old configured full-note replacement plus en retains exact baseline proof and separate ledgers')
    for label, key, value in [('replacement full old hash', 'before_sha256', '0' * 64),
                             ('replacement genuine bool presence', 'before_present', 1),
                             ('replacement cannot become addition', 'operation', 'add')]:
        bad = copy.deepcopy(ops); bad[0][key] = value
        rejected(label, lambda: new['census'](before, after, bad, c))

result = {'status': 'PASS_INDEPENDENT_BOUNDED_SYNTHETIC_AND_STATIC', 'inputs': INPUTS,
          'explicit_input_bytes': sum(x['bytes'] for x in INPUTS),
          'elapsed_seconds': round(time.perf_counter() - START, 6),
          'checks': cases, 'check_count': len(cases), 'unchanged_function_AST': unchanged,
          'changed_existing_functions_only': sorted(changed), 'new_functions_only': sorted(added),
          'patch_exact_reconstruction': True, 'line_delta': {'added': added_lines, 'removed': removed_lines},
          'old_registered_scopes': 34, 'temporary_future_registration_survives': False,
          'real_reader_prepare_QA_install_native_cold_Git_calls': 0,
          'project_imports': 0, 'literary_source_or_unit_reads': 0,
          'author_suites_or_old_50_12_rerun': False,
          'runtime_file_IO_during_pure_tests': 0,
          'title_plan_addresses': dict(title_plans)}
destination = HERE / 'RESULTS.json'
destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'check_count': len(cases), 'explicit_input_bytes': result['explicit_input_bytes'],
                  'elapsed_seconds': result['elapsed_seconds'], 'result_bytes': destination.stat().st_size}))
