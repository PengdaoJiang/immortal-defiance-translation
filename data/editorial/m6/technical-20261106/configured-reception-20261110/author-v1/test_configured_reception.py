"""Focused synthetic/config checks only. No project imports or real pipeline calls."""
import argparse
import ast
import copy
import hashlib
import json
import pathlib
import re
import time
from unittest import mock

p = argparse.ArgumentParser()
p.add_argument('--baseline', required=True)
p.add_argument('--candidate', required=True)
p.add_argument('--output', required=True)
a = p.parse_args()
started = time.perf_counter()
inputs = []
def read(path):
    raw = pathlib.Path(path).read_bytes()
    inputs.append({'path': path, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    return raw
base_raw, new_raw = read(a.baseline), read(a.candidate)
base_ast, new_ast = ast.parse(base_raw), ast.parse(new_raw)
checks = []
def check(name, fn):
    fn()
    checks.append(name)
def need(value, reason):
    if not value: raise RuntimeError(reason)
def rejected(fn):
    try: fn()
    except RuntimeError: return
    raise AssertionError('negative input was accepted')
class Bridge:
    need = staticmethod(need)
    sha = staticmethod(lambda raw: hashlib.sha256(raw).hexdigest())
    canonical = staticmethod(lambda value: (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))+'\n').encode())
    safe_path = staticmethod(lambda path: path)
    OID = re.compile('[0-9a-f]{40}')
b = Bridge()
def load(tree):
    names = {'SLICES', 'strict_count', 'slice_config', 'scope_for', 'addresses', 'check_operation_scope', 'check_scope_input', 'census', 'validate_qa'}
    selected = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names) or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id=='SLICES' for t in n.targets))]
    env = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<synthetic-functions>', 'exec'), env)
    return env
old, new = load(base_ast), load(new_ast)
class Snapshot:
    commit = 'a'*40
    row = {'commit': commit, 'path': 'data/editorial/m6/synthetic/A.lock.json', 'bytes': 1, 'sha256': 'b'*64, 'git_blob': 'c'*40}
    def verify(self, row): assert row == self.row
    def evidence(self, path): assert path == self.row['path']; return self.row
snap = Snapshot()
def operation(path, pointer, kind, before, after, add=False):
    return {'path': path, 'pointer': pointer, 'field_kind': kind, 'operation': 'add' if add else 'replace', 'before_present': not add, 'after_present': True,
            'before_sha256': None if add else b.sha(before.encode()), 'after_sha256': b.sha(after.encode())}
def fixture(name, env, en=1):
    cfg = env['SLICES'][name]
    scope = env['scope_for'](name)
    sizes = {path: 2 for path in scope}
    for key in ('note_additions', 'note_replacements'):
        for choice in cfg.get(key, []): sizes[choice['path']] = max(sizes[choice['path']], int(choice['pointer'].split('/')[2])+2)
    before = {path: {'chapter_title_en': 'Whole old title', 'notes': {'unit': ['unchanged']}, 'status': 'draft', 'source_unit_id': pathlib.PurePosixPath(path).stem,
                     'presentation': {'display': 'retained'}, 'segments': [{'en': 'English '+str(i), 'source_ids': ['source-'+str(i)], 'target_id': 'T'+str(i)} for i in range(sizes[path])]} for path in scope}
    before[scope[0]]['segments'][0]['notes'] = 'Retained full note'
    before[scope[0]]['segments'][1]['notes'] = None
    for choice in cfg.get('note_additions', []): before[choice['path']]['segments'][int(choice['pointer'].split('/')[2])].pop('notes', None)
    for choice in cfg.get('note_replacements', []): before[choice['path']]['segments'][int(choice['pointer'].split('/')[2])]['notes'] = 'Whole before note with final suffix'
    after = copy.deepcopy(before)
    changes = []
    for key, kind in (('title_replacements', 'chapter_title_en'), ('note_additions', 'notes'), ('note_replacements', 'notes')):
        for choice in cfg.get(key, []):
            path, pointer = choice['path'], choice['pointer']
            left = before[path] if kind=='chapter_title_en' else before[path]['segments'][int(pointer.split('/')[2])]
            right = after[path] if kind=='chapter_title_en' else after[path]['segments'][int(pointer.split('/')[2])]
            value = 'Whole after '+key+' with final suffix'
            changes.append(operation(path, pointer, kind, left.get(kind), value, key=='note_additions'))
            right[kind] = value
    en = cfg.get('en_changes', en)
    for i in range(en):
        path = scope[i % len(scope)]
        value = 'Revised English '+str(i)
        changes.append(operation(path, '/segments/0/en', 'en', before[path]['segments'][0]['en'], value))
        after[path]['segments'][0]['en'] = value
    add = len(cfg.get('note_additions', [])); rep = len(cfg.get('note_replacements', []))
    paragraphs = sum(sizes.values())
    present = sum('notes' in seg for unit in before.values() for seg in unit['segments'])-rep
    contract = {'format': 'm6-next-slice-reception-scope/v1', 'base_commit': snap.commit, 'slice': name, 'scope_units': scope,
                'scope_paragraphs': paragraphs, 'en_changes': en, 'changed_unit_files': len({r['path'] for r in changes}),
                'preserved_missing_segment_notes': paragraphs-present-add-rep, 'preserved_present_segment_notes': present,
                'notes_additions': add, 'scope_previously_counted': False, 'final_a_lock': snap.row, 'role_ids': ['/synthetic/P', '/synthetic/C', '/synthetic/A']}
    if cfg.get('title_replacements'): contract['title_changes'] = len(cfg['title_replacements'])
    if add: contract['accepted_note_additions'] = copy.deepcopy(cfg['note_additions'])
    if rep: contract.update(note_replacements=rep, accepted_note_replacements=copy.deepcopy(cfg['note_replacements']))
    return before, after, changes, contract

def static_unchanged():
    def keyed(tree):
        return {n.name if isinstance(n, ast.FunctionDef) else ','.join(t.id for t in n.targets if isinstance(t, ast.Name)): ast.dump(n, include_attributes=False)
                for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Assign))}
    left, right = keyed(base_ast), keyed(new_ast)
    changed = {'SLICES', 'scope_for', 'addresses', 'check_scope_input', 'census'}
    added = {'slice_config', 'check_operation_scope'}
    assert set(right)-set(left)==added and not set(left)-set(right)
    assert {k for k in left if left[k]!=right[k]}==changed
    # Includes full preflight/install/QA/summary, not just the writer tail.
    for name in ('preflight', 'install', 'validate_qa', 'checked_totals', 'semantic_plan', 'pinned', 'require_fresh_external_pycache'):
        assert left[name]==right[name]
    assert set(old['SLICES']) == set(new['SLICES'])
    for name, row in old['SLICES'].items():
        assert all(new['SLICES'][name][k]==v for k,v in row.items())
    assert 'v06-602-617' not in new['SLICES']

def old_legal_equivalence():
    for name in old['SLICES']:
        before, after, ops, contract = fixture(name, new)
        old['check_scope_input'](snap, name, contract, snap.row['path'])
        new['check_scope_input'](snap, name, contract, snap.row['path'])
        assert old['census'](before, after, ops, contract)==new['census'](before, after, ops, contract)
        assert old['scope_for'](name)==new['scope_for'](name)
        assert old['addresses'](name)==new['addresses'](name)

def exact_title_hardening():
    for name in ('v06-522-537', 'v08-907-922'):
        before, after, ops, contract = fixture(name, new)
        title = next(r for r in ops if r['field_kind']=='chapter_title_en')
        source, target = title['path'], contract['scope_units'][0]
        after[source]['chapter_title_en'] = before[source]['chapter_title_en']
        after[target]['chapter_title_en'] = 'Whole after title_replacements with final suffix'
        title['path'] = target
        contract['changed_unit_files'] = len({r['path'] for r in ops})
        old['census'](before, after, ops, contract)
        rejected(lambda: new['census'](before, after, ops, contract))

def bad_configurations():
    name = 'v06-586-601'; original = copy.deepcopy(new['SLICES'][name])
    edits = [lambda r: r.update(remove=[]), lambda r: r.update(note_replacements=[]), lambda r: r.update(note_replacements={}),
             lambda r: r.update(first=True), lambda r: r.update(previous=0), lambda r: r.update(volume='v99'), lambda r: r.update(last=602),
             lambda r: r.update(en_changes=True), lambda r: r.update(en_changes=-1),
             lambda r: r['note_replacements'][0].update(path='translation/en/units/SU-000602.json'),
             lambda r: r['note_replacements'][0].update(pointer='/segments/042/notes'),
             lambda r: r['note_replacements'][0].update(pointer='/segments/42/en'),
             lambda r: r['note_replacements'][0].update(extra='no'),
             lambda r: r['note_replacements'].append(copy.deepcopy(r['note_replacements'][0])),
             lambda r: r.update(note_additions=copy.deepcopy(r['note_replacements']))]
    try:
        for edit in edits:
            row = copy.deepcopy(original); edit(row); new['SLICES'][name]=row
            rejected(lambda: new['scope_for'](name))
    finally: new['SLICES'][name]=original
    for value in ('v06-602-617', 'unknown', None): rejected(lambda: new['scope_for'](value))

def bad_contracts():
    for name in ('v06-586-601', 'v08-907-922', 'v09-1147-1162'):
        _, _, _, original = fixture(name, new)
        edits = [lambda r: r.update(unknown=0), lambda r: r.update(notes_additions=True), lambda r: r.update(notes_additions=r['notes_additions']+1),
                 lambda r: r.update(scope_previously_counted=0), lambda r: r.update(scope_units=list(reversed(r['scope_units'])))]
        key = 'accepted_note_replacements' if 'note_replacements' in original else 'accepted_note_additions'
        edits += [lambda r: r.pop(key), lambda r: r[key].append(copy.deepcopy(r[key][0])), lambda r: r[key][0].update(pointer='/segments/0/notes')]
        if 'title_changes' in original: edits += [lambda r: r.update(title_changes=True), lambda r: r.update(title_changes=2)]
        if 'note_replacements' in original: edits += [lambda r: r.update(note_replacements=True), lambda r: r.update(note_replacements=0)]
        if name=='v09-1147-1162': edits += [lambda r: r.update(en_changes=1)]
        for edit in edits:
            contract=copy.deepcopy(original); edit(contract)
            rejected(lambda: new['check_scope_input'](snap, name, contract, snap.row['path']))

def typed_plan_and_complete_preservation():
    name='v06-586-601'; original=fixture(name, new)
    note_index=next(i for i,r in enumerate(original[2]) if r['field_kind']=='notes')
    mutations=[lambda x: x[2][note_index].update(field_kind='remove'), lambda x: x[2][note_index].update(operation='remove'),
               lambda x: x[2][note_index].update(before_present=1), lambda x: x[2][note_index].update(after_present=1),
               lambda x: x[2][note_index].update(before_sha256='0'*64), lambda x: x[2][note_index].update(after_sha256='0'*64),
               lambda x: x[2].append(copy.deepcopy(x[2][note_index])), lambda x: x[2].pop(note_index),
               lambda x: x[1][x[2][note_index]['path']]['segments'][42].update(notes=''),
               lambda x: x[1][x[2][note_index]['path']]['segments'][42].update(notes=' \n'),
               lambda x: x[1][x[2][note_index]['path']]['segments'][42].update(notes=None),
               lambda x: x[1][x[2][note_index]['path']]['segments'][42].update(notes=x[0][x[2][note_index]['path']]['segments'][42]['notes'])]
    for field, value in (('notes', 'changed unit note'), ('chapter_title_en', 'unselected'), ('source_unit_id', 'wrong'), ('presentation', {}), ('status', 'approved')):
        mutations.append(lambda x, k=field, v=value: x[1][x[3]['scope_units'][0]].update({k:v}))
    mutations += [lambda x: x[1][x[3]['scope_units'][0]]['segments'][0].update(target_id='wrong'),
                  lambda x: x[1][x[3]['scope_units'][0]]['segments'][1].pop('notes'),
                  lambda x: x[1][x[3]['scope_units'][0]]['segments'][1].update(notes='extra')]
    for mutate in mutations:
        case=copy.deepcopy(original); mutate(case)
        rejected(lambda: new['census'](*case))

def future_configuration_only():
    name='v06-602-617'
    rejected(lambda: new['scope_for'](name))
    new['SLICES'][name]={'volume':'v06','first':602,'last':617,'previous':601,
        'note_additions':[{'path':'translation/en/units/SU-000602.json','pointer':'/segments/32/notes'}, {'path':'translation/en/units/SU-000602.json','pointer':'/segments/52/notes'}]}
    try:
        for count in (0,2,5):
            before,after,ops,contract=fixture(name,new,en=count)
            new['check_scope_input'](snap,name,contract,snap.row['path'])
            proof=new['census'](before,after,ops,contract)
            assert proof['notes_additions']==2 and proof['en_changes']==count and 'note_replacements' not in proof
        contract['notes_additions']=1
        rejected(lambda: new['census'](before,after,ops,contract))
        contract['notes_additions']=2; contract['accepted_note_additions'][1]['pointer']='/segments/51/notes'
        rejected(lambda: new['census'](before,after,ops,contract))
    finally: del new['SLICES'][name]

def qa_separate_counts():
    before,after,ops,contract=fixture('v06-586-601',new,en=2)
    ids=[pathlib.PurePosixPath(path).stem for path in before]
    qa={'valid':True,'new_approval':False,'validation_only':True,'production_authorized':False,'entry_authorized':False,'errors':[],'warnings':[],
        'calls':1,'translation_files':len(before),'candidate_source_anchors_checked':3,'source_selected_bytes':1,'source_index_bytes':1,
        'status_counts':{'draft':len(before)},'scope_units':ids,
        'files':[{'source_unit_id':id,'status':'draft','complete_source_coverage':True,'title_translated':True,
                  'segments':len(unit['segments']),'source_paragraphs_covered':len(unit['segments']),'source_paragraphs_total':len(unit['segments']),
                  'nonempty_english_segments':len(unit['segments']),'empty_english_segments':0} for id,unit in zip(ids,before.values())]}
    new['validate_qa'](qa,contract,before)
    for key,value in (('calls',2),('candidate_source_anchors_checked',2),('candidate_source_anchors_checked',4)):
        wrong=copy.deepcopy(qa);wrong[key]=value
        rejected(lambda: new['validate_qa'](wrong,contract,before))
    proof=new['census'](before,after,ops,contract)
    assert proof['en_changes']==2 and proof['note_replacements']==1 and proof['notes_additions']==0

# Functions under test may not perform filesystem/process I/O. Extracted AST only.
with mock.patch('builtins.open', side_effect=AssertionError('unexpected file I/O')), mock.patch.object(pathlib.Path, 'read_bytes', side_effect=AssertionError('unexpected file read')), mock.patch.object(pathlib.Path, 'write_bytes', side_effect=AssertionError('unexpected file write')):
    check('unchanged preflight/install/QA/totals AST; exact old range mappings', static_unchanged)
    check('all 34 old legal configured scope contracts/census/proofs equal baseline', old_legal_equivalence)
    check('two formerly count-only title scopes now reject nonselected title addresses', exact_title_hardening)
    check('15 malformed/unknown/duplicate configurations and 3 unknown scopes rejected', bad_configurations)
    check('malformed actual counts/selections/presence/extra contract keys rejected', bad_contracts)
    check('20 typed-plan/full-value/presence/inverse-preservation corruptions rejected', typed_plan_and_complete_preservation)
    check('unregistered two-note representative only in memory; en counts 0/2/5; wrong count/address rejected', future_configuration_only)
    check('replacement/en/addition separate; one scoped QA count required', qa_separate_counts)
result={'status':'PASS_FOCUSED_SYNTHETIC_ONLY','checks':checks,'input_files':inputs,'input_file_count':len(inputs),'input_bytes':sum(x['bytes'] for x in inputs),
        'elapsed_seconds':round(time.perf_counter()-started,6),'candidate_bytes':len(new_raw),'baseline_bytes':len(base_raw),'source_net_bytes':len(new_raw)-len(base_raw),
        'real_unit_source_P_C_A_reads':0,'project_module_imports':0,'real_reader_prepare_QA_install_native_cold_Git_calls':0,'old_author_50_and_independent_12_tests_rerun':False,
        'actual_future_scope_registered':False,'literary_acceptance_created':False}
pathlib.Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
