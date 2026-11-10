"""Bounded independent synthetic review; never imports project modules."""
import ast
import builtins
import copy
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import time
import types
from unittest import mock

HOME = pathlib.Path(__file__).resolve().parent.parent
CAND = HOME / 'full-note-replacement-reception-20261110'
BASE = HOME / 'advance-v09-1163-reception-20261110/receive_rolling_slices.py'
assert '-B' in sys.orig_argv and sys.flags.dont_write_bytecode
prefix = pathlib.Path(sys._xoptions['pycache_prefix'])
assert prefix.is_absolute() and not prefix.exists()
started = time.monotonic()
sha = lambda raw: hashlib.sha256(raw).hexdigest()
canonical = lambda obj: json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
reads = []
def read(path, size, digest):
    raw = path.read_bytes()
    assert len(raw) == size and sha(raw) == digest
    reads.append({'input': path.name if path != BASE else 'baseline/receive_rolling_slices.py', 'bytes': len(raw), 'sha256': sha(raw)})
    return raw
new_raw = read(CAND / 'receive_rolling_slices.py', 43550, '6db87b226033ed257d3fbacf42b0bd78452d587479ce9b6ec856362e222921a2')
old_raw = read(BASE, 39449, '0da548c900240a6e22683ff4e26bb1bc7cb3fd9ff2c6566eece7f31a051a1ff1')
patch = read(CAND / 'SCOPE.patch', 7090, '6d8384db1f48aed6ff7ebac0401b0b776521cae7a2d92cbc76933087e1687c94')
old, new = (ast.parse(raw) for raw in (old_raw, new_raw))
groups = []
def group(name, detail):
    groups.append({'name': name, 'result': 'PASS', 'detail': detail})
def need(ok, label):
    if not ok:
        raise ValueError(label)
b = types.SimpleNamespace(need=need, canonical=canonical, sha=sha, safe_path=lambda p: p, OID=re.compile('[0-9a-f]{40}'))
names = {'strict_count', 'scope_for', 'check_scope_input', 'census', 'validate_qa', 'checked_totals'}
constants = {'SLICES', 'SUMMARY', 'CONTINUATION', 'COUNT_KEYS'}
def load(tree):
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in constants for t in n.targets)]
    env = dict(b=b, copy=copy, re=re, pathlib=pathlib)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<selected-pure-functions>', 'exec'), env)
    return env
r, legacy = load(new), load(old)
SLICE = 'v06-586-601'
NOTE = 'translation/en/units/SU-000589.json'
SEL = [{'path': NOTE, 'pointer': '/segments/42/notes'}]
E = {'commit': 'a'*40, 'path': 'synthetic/final-A-lock.json', 'bytes': 1, 'sha256': 'b'*64, 'git_blob': 'c'*40}
class Snapshot:
    commit = E['commit']
    def verify(self, row): need(row == E, 'synthetic lock identity')
    def evidence(self, path): need(path == E['path'], 'synthetic lock path'); return E

def fixture(count=2, selected=SLICE):
    paths = r['scope_for'](selected)
    before = {p: {'status': 'draft', 'notes': 'unit note', 'chapter_title_en': 'Title', 'extra': {'keep': True},
                  'segments': [{'en': 'old', 'source_paragraph_ids': ['synthetic'], 'target_id': 'T', 'presentation': {'italic': False}} for _ in range(79 if selected == SLICE and i == 15 else 60)]} for i, p in enumerate(paths)}
    if selected == SLICE:
        for p in paths[:3]: before[p]['segments'][0]['notes'] = 'retained note'
        before[NOTE]['segments'][42]['notes'] = 'Old whole note\n尾部'
    after, changes = copy.deepcopy(before), []
    def change(p, index, field, value, operation='replace'):
        target = after[p] if index is None else after[p]['segments'][index]
        original = before[p] if index is None else before[p]['segments'][index]
        had = field in original
        target[field] = value
        changes.append({'path': p, 'pointer': '/' + field if index is None else '/segments/%d/%s' % (index, field),
                        'field_kind': field, 'operation': operation, 'before_present': had, 'after_present': True,
                        'before_sha256': sha(original[field].encode()) if had else None, 'after_sha256': sha(value.encode())})
    additions = []
    titles = 0
    if selected == SLICE:
        change(NOTE, 42, 'notes', 'New whole note\n新尾部')
        for i in range(count): change(NOTE if i != 1 else paths[0], 42+i if i != 1 else 0, 'en', 'accepted %d' % i)
    else:
        for i in range(count): change(paths[0], i, 'en', 'accepted %d' % i)
        if selected in ('v07-692-707', 'v08-907-922'):
            title_path = 'translation/en/units/SU-000704.json' if selected == 'v07-692-707' else paths[0]
            change(title_path, None, 'chapter_title_en', 'Accepted title'); titles = 1
        if selected == 'v08-907-922': additions = [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}]
        if selected == 'v09-1147-1162': additions = [{'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'}, {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'}, {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'}]
        for row in additions: change(row['path'], int(row['pointer'].split('/')[2]), 'notes', 'New whole note', 'add')
    paragraphs = sum(len(d['segments']) for d in before.values())
    contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': E['commit'], 'slice': selected,
                'scope_units': paths, 'scope_paragraphs': paragraphs, 'en_changes': count,
                'changed_unit_files': len({row['path'] for row in changes}),
                'preserved_missing_segment_notes': paragraphs - 4 if selected == SLICE else paragraphs - len(additions),
                'preserved_present_segment_notes': 3 if selected == SLICE else 0, 'notes_additions': len(additions),
                'scope_previously_counted': False, 'final_a_lock': copy.deepcopy(E), 'role_ids': ['synthetic-P', 'synthetic-C', 'synthetic-A']}
    if selected == SLICE: contract.update(note_replacements=1, accepted_note_replacements=copy.deepcopy(SEL))
    if titles: contract['title_changes'] = titles
    if additions: contract['accepted_note_additions'] = additions
    return before, after, changes, contract

def run(values, env=r):
    env['check_scope_input'](Snapshot(), values[3]['slice'], values[3], E['path'])
    return env['census'](*values)
def reject(values, mutate):
    v = copy.deepcopy(values); mutate(v)
    try: run(v)
    except (ValueError, KeyError, TypeError): return
    raise AssertionError('negative mutation accepted')
def qa_for(v):
    bef, _, _, c = v
    rows = [{'source_unit_id': pathlib.PurePosixPath(p).stem, 'status': 'draft', 'complete_source_coverage': True, 'title_translated': True,
             **{k: len(d['segments']) for k in ('segments', 'source_paragraphs_covered', 'source_paragraphs_total', 'nonempty_english_segments')}, 'empty_english_segments': 0} for p,d in bef.items()]
    return {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False, 'entry_authorized': False,
            'errors': [], 'warnings': [], 'calls': 1, 'translation_files': len(bef), 'candidate_source_anchors_checked': c['en_changes']+1,
            'source_selected_bytes': 1, 'source_index_bytes': 1, 'status_counts': {'draft': len(bef)}, 'scope_units': [row['source_unit_id'] for row in rows], 'files': rows}

# No selected mechanical function can reach real files/processes during execution.
with mock.patch.object(builtins, 'open', side_effect=AssertionError('file access forbidden')), mock.patch.object(pathlib.Path, 'read_bytes', side_effect=AssertionError('read forbidden')), mock.patch.object(pathlib.Path, 'write_bytes', side_effect=AssertionError('write forbidden')), mock.patch.object(subprocess, 'check_output', side_effect=AssertionError('process forbidden')), mock.patch.object(subprocess, 'Popen', side_effect=AssertionError('process forbidden')):
    # Apply zero-context patch wholly in memory, checking removals and offsets.
    source, output, position = old_raw.decode().splitlines(keepends=True), [], 0
    lines = patch.decode().splitlines(keepends=True); i = 2; hunks = 0
    while i < len(lines):
        match = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n', lines[i]); assert match
        start, nold = int(match[1]), int(match[2] or 1)
        index = start if nold == 0 else start-1
        output.extend(source[position:index]); position = index; i += 1; consumed = produced = 0
        while i < len(lines) and not lines[i].startswith('@@'):
            sign, content = lines[i][0], lines[i][1:]
            if sign in ('-', ' '): assert source[position] == content; position += 1; consumed += 1
            if sign in ('+', ' '): output.append(content); produced += 1
            i += 1
        assert consumed == nold and produced == int(match[4] or 1); hunks += 1
    output.extend(source[position:]); assert ''.join(output).encode() == new_raw
    group('patch_identity', '%d exact hunks reconstruct candidate in memory; zero source copies' % hunks)
    defs = lambda tree: {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    od, nd = defs(old), defs(new)
    assert od.keys() == nd.keys()
    assert {k for k in od if ast.dump(od[k]) != ast.dump(nd[k])} == {'check_scope_input', 'census', 'validate_qa', 'install'}
    assert {k:v for k,v in r['SLICES'].items() if k != SLICE} == legacy['SLICES']
    assert r['SLICES'][SLICE] == {'volume': 'v06', 'first': 586, 'last': 601, 'previous': 585}
    nondefs = lambda tree: ast.dump(ast.Module(body=[n for n in tree.body if not isinstance(n, ast.FunctionDef) and not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))], type_ignores=[]))
    assert nondefs(old) == nondefs(new)
    tail = lambda node: [ast.dump(n) for n in node.body[next(i for i,n in enumerate(node.body) if isinstance(n, ast.Expr) and 'clean prestate immediately before sole writer' in ast.unparse(n)):]]
    assert tail(od['install']) == tail(nd['install'])
    group('unchanged_trust_and_atomic_boundary', 'all other functions/globals/scopes and complete install verification/writer tail AST-identical')
    v = fixture(); proof = run(v)
    assert proof['en_changes'] == 2 and proof['note_replacements'] == 1 and proof['notes_additions'] == 0
    assert proof['scope_paragraphs'] == 979 and proof['preserved_missing_segment_notes'] == 975 and proof['preserved_present_segment_notes'] == 3 and proof['original_present_segment_notes'] == 4
    assert proof['changed_unit_files'] == 2 and proof['unchanged_en_paragraphs'] == 977
    assert v[1][NOTE]['segments'][42]['en'] != v[0][NOTE]['segments'][42]['en']
    for count in (0, 7): assert run(fixture(count))['en_changes'] == count
    group('simultaneous_en_note_and_variable_en_count', '0/2/7 en operations accepted by exact census; same paragraph en+notes remain separate; 4=3+1 present, 975 missing')
    for key,value in [('note_replacements',0), ('note_replacements',2), ('note_replacements',True), ('note_replacements',1.0), ('notes_additions',1), ('en_changes',3), ('preserved_present_segment_notes',4), ('preserved_missing_segment_notes',974)]:
        reject(v, lambda x,k=key,z=value: x[3].__setitem__(k,z))
    reject(v, lambda x: x[3].__setitem__('accepted_note_replacements', []))
    reject(v, lambda x: x[3].__setitem__('title_changes', 0))
    group('strict_contract_and_counts', '10 count/key/selection mutations rejected')
    for which,value in [('before_sha256','0'*64), ('after_sha256','0'*64), ('before_present',False), ('after_present',False), ('before_present',1), ('operation','add'), ('operation','remove')]:
        reject(v, lambda x,k=which,z=value: x[2][0].__setitem__(k,z))
    reject(v, lambda x: x[1][NOTE]['segments'][42].__setitem__('notes', 'New whole note\n新尾'))
    group('whole_value_hash_presence_and_operation', '8 exact before/after hash, suffix, presence and operation mutations rejected')
    for side in (0,1):
        for value in (None, '', ' \n', [], 2):
            reject(v, lambda x,s=side,z=value: x[s][NOTE]['segments'][42].__setitem__('notes',z))
        reject(v, lambda x,s=side: x[s][NOTE]['segments'][42].pop('notes'))
    reject(v, lambda x: x[1][NOTE]['segments'][42].__setitem__('notes', x[0][NOTE]['segments'][42]['notes']))
    group('missing_null_empty_delete_and_noop', '13 nonstring/empty/missing/no-op mutations rejected')
    for key,value in [('pointer','/segments/41/notes'), ('path',v[3]['scope_units'][0])]:
        reject(v, lambda x,k=key,z=value: x[2][0].__setitem__(k,z))
        reject(v, lambda x,k=key,z=value: x[3]['accepted_note_replacements'][0].__setitem__(k,z))
    reject(v, lambda x: x[2].append(copy.deepcopy(x[2][0])))
    reject(v, lambda x: x[2].pop(0))
    group('exact_address_duplicates_and_omissions', '6 wrong operation/selection address, duplicate and omitted operation mutations rejected')
    first = v[3]['scope_units'][0]
    for mutate in (lambda x: x[1][first].__setitem__('notes','changed unit note'),
                   lambda x: x[1][first].__setitem__('chapter_title_en','changed title'),
                   lambda x: x[1][first]['segments'][1].__setitem__('source_paragraph_ids',['changed']),
                   lambda x: x[1][first]['segments'][1].__setitem__('target_id','changed'),
                   lambda x: x[1][first]['segments'][1]['presentation'].__setitem__('italic',True),
                   lambda x: x[1][first]['extra'].__setitem__('keep',False),
                   lambda x: x[1][first].__setitem__('status','approved'),
                   lambda x: x[1][first]['segments'][0].__setitem__('notes','changed retained note'),
                   lambda x: x[1][first]['segments'][1].__setitem__('notes','unapproved new note')):
        reject(v, mutate)
    group('whole_unit_inverse_preservation', '9 unselected unit/segment/source/TID/presentation/status/note mutations rejected')
    q = qa_for(v); r['validate_qa'](q,v[3],v[0])
    for count in (2,4):
        bad = copy.deepcopy(q); bad['candidate_source_anchors_checked'] = count
        try: r['validate_qa'](bad,v[3],v[0])
        except ValueError: pass
        else: raise AssertionError('incorrect QA anchor count accepted')
    group('existing_QA_anchor_count', '2 en + 1 notes = 3 operations including same paragraph; 2/4 rejected; real QA calls zero')
    for selected,count in [('v06-570-585',2), ('v07-692-707',2), ('v08-907-922',2), ('v09-1147-1162',0)]:
        oldv = fixture(count,selected); assert run(oldv) == run(oldv,legacy)
        bad = copy.deepcopy(oldv); bad[3].update(note_replacements=1,accepted_note_replacements=SEL)
        try: run(bad)
        except ValueError: pass
        else: raise AssertionError('legacy replacement contract accepted')
    group('legacy_differential_support', 'four representative en/title/addition scopes equal exact baseline result; all reject replacement fields')
    totals = {'format':'m6-next-slice-reception-totals/v1','base_commit':E['commit'],'units':600,'paragraphs':30000,'en_changes':900,'notes_additions':7,'continuation_evidence':copy.deepcopy(E)}
    totals['continuation_evidence']['path'] = r['CONTINUATION']
    text = ('本轮本地累计600单元、30000源段，按全书120697源段计落稿覆盖%.2f%%；实际900处en改动、7处完整notes新增。\nV06已装至585；保留别卷及限制。\nV06已装至5850\n' % (100*30000/120697)).encode()
    snap = types.SimpleNamespace(commit=E['commit'],verify=lambda row:need(row==totals['continuation_evidence'],'synthetic totals evidence'),read=lambda p:text)
    after, rendered = r['checked_totals'](snap,totals,text,SLICE,proof)
    assert after == {'units':616,'paragraphs':30979,'en_changes':902,'notes_additions':7}
    assert 'V06已装至601；保留别卷及限制。' in rendered and 'V06已装至5850' in rendered
    group('summary_and_previous_boundary', '585 -> 601 only; cumulative additions stay 7, en increments 2 not 3; unrelated text retained')
    # Render only the two text assignments and their conditional suffixes.
    chunks = [n for n in nd['install'].body if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('record','extra') for t in n.targets) or isinstance(n,ast.If) and any(isinstance(x,ast.AugAssign) and isinstance(x.target,ast.Name) and x.target.id in ('record','extra') for x in ast.walk(n))]
    env = dict(state={'proof':proof,'technical':'synthetic/evidence','installation':'synthetic/install','totals_before':{k:totals[k] for k in r['COUNT_KEYS']},'totals_after':after},args=types.SimpleNamespace(slice=SLICE,plan_sha256='d'*64),when='synthetic UTC',OUTLET='/root/advance_translation_m6',plan={'adjudication':E,'role_ids':v[3]['role_ids']},s=Snapshot(),json=json,COUNT_KEYS=r['COUNT_KEYS'])
    exec(compile(ast.Module(body=chunks,type_ignores=[]),'<render-only-no-install>','exec'),env)
    receipt = env['record'].decode(); extra = env['extra']
    assert '2 accepted en replacements' in receipt and '0 complete missing-to-full-note additions' in receipt
    assert '4 originally present segment notes; 1 exact complete existing-note replacements' in receipt
    assert '3 retained complete notes and 975 retained missing keys' in receipt
    assert '902 en changes/7 complete-note additions' in extra and '/segments/42/notes' in extra
    assert 'separate from cumulative complete-note additions' in extra and 'Native note replacement unsupported' in extra
    assert "'QA_calls_added_at_install': 0" in ast.unparse(nd['install'])
    group('installation_record_only_rendering', 'notes replacement separately named/addressed, additions/en unchanged; install adds QA0 remains literal; no install execution')

assert not prefix.exists()
result = {'status':'PASS_BOUNDED_INDEPENDENT_TECHNICAL_REVIEW_NOT_LITERARY_ACCEPTANCE', 'groups':groups,
          'explicit_script_inputs':reads,'explicit_script_input_bytes':sum(x['bytes'] for x in reads),
          'elapsed_seconds':round(time.monotonic()-started,3),'candidate_growth_bytes':len(new_raw)-len(old_raw),
          'synthetic_new_scope_units':16,'synthetic_new_scope_paragraphs':979,'synthetic_new_scope_before_bytes_in_memory':sum(len(canonical(d)) for d in v[0].values()),
          'legacy_synthetic_examples':4,'real_data_reader_prepare_QA_install_native_cold_Git_calls':0,'source_or_real_unit_reads':0,
          'project_module_imports':0,'source_copies_written':0,'pycache_created':prefix.exists()}
print(json.dumps(result,ensure_ascii=False,indent=2))
