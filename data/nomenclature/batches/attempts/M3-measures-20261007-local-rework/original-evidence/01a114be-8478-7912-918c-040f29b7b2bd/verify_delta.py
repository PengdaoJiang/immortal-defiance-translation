"""Verify local editorial selectors and locks; never writes corpus/maps/receipts."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
D = json.loads((JOB/'precise-delta.json').read_text(encoding='utf-8'))
V = json.loads((JOB/'input-verification.json').read_text(encoding='utf-8'))
files = {}

def file(path):
    if path not in files:
        files[path] = (ROOT/path).read_bytes()
    return files[path]

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def locked(s):
    assert digest(file(s['path'])) == s['sha256'], s['path']

def ptr(obj, pointer):
    for bit in pointer.strip('/').split('/'):
        bit = bit.replace('~1','/').replace('~0','~')
        obj = obj[int(bit)] if isinstance(obj,list) else obj[bit]
    return obj

def source(s):
    locked(s)
    p = json.loads(file(s['path']).decode('utf-8').splitlines()[s['line_1']-1])
    assert p['paragraph_id'] == s['paragraph_id']
    assert p['critical_sha256'] == s['critical_sha256'] == digest(p['zh_critical'].encode())
    assert p['zh_critical'].count(s['span']) >= s['span_occurrence_1']

for x in V['checks']:
    assert digest(file(x['path'])) == x['expected'] == x['actual'], x['path']
locked(D['adjudication'])
C = ROOT/'build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01'
c_lock = json.loads((C/'handoff-locks.json').read_text(encoding='utf-8'))
c_context_lock = next(x['sha256'] for x in c_lock['outputs'] if x['path']=='reviewed-context.jsonl')
assert digest((C/'reviewed-context.jsonl').read_bytes()) == c_context_lock == V['counter_context_sha256']
m2 = json.loads(file('data/editorial/m2-chinese-nomenclature-snapshot.json'))
assert m2['chinese_projection_sha256'] == D['source_binding']['chinese_projection_sha256']
identity = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
assert identity['type']=='thread.started' and identity['thread_id']==D['producer_task_id']
assert len({D['producer_task_id'],D['base']['producer_task_id'],c_lock['reviewer_task_id']})==3

selected = set()
for x in D['row_overrides']:
    s=x['selector']; locked(s); source(x['source'])
    line=file(s['path']).decode('utf-8').splitlines()[s['line_1']-1]
    assert digest(line.encode())==s['row_sha256_utf8_without_newline']
    row=json.loads(line)
    assert row[s['anchor_field']]==s['paragraph_id']
    target=ptr(row,s['target_pointer']) if s['target_pointer'] else row
    assert target[s['item_field']]==s['item_id']
    key=(s['path'],s['line_1'],s['target_pointer'])
    assert key not in selected
    selected.add(key)
    for change in x['field_changes']:
        assert ptr(row,change['pointer'])==change['old'], (x['id'],change['pointer'])
    assert any(c['new']==x['actual_english'] for c in x['field_changes'])

base=json.loads(file(D['base']['path']))
for x in D['base_map_overrides']:
    locked(x['selector'])
    for change in x['field_changes']:
        assert ptr(base,change['pointer'])==change['old'], (x['id'],change['pointer'])
    if 'source' in x:
        source(x['source'])
        obj=ptr(base,x['selector']['pointer'])
        assert obj['anchor']==x['selector']['paragraph_id']
        assert obj['item_id']==x['selector']['item_id']
for x in D['prose_span_overrides']:
    s=x['selector']; locked(s)
    line=file(s['path']).decode('utf-8').splitlines()[s['line_1']-1]
    assert line==s['text'] and line.count(x['old_span'])==1

for x in D['preserved_unresolved']:
    s=x['selector']; locked(s); source(x['source']); locked(x['base_override'])
    line=file(s['path']).decode('utf-8').splitlines()[s['line_1']-1]
    assert digest(line.encode())==s['row_sha256_utf8_without_newline']
    assert x['status']=='local-source-component-unresolved'
    assert x['full_phrase_english'] is None and x['clean_sentence_use'] is False
    old=ptr(base,x['base_override']['pointer'])
    assert old['english']==x['existing_english_fragment'] and old['status']==x['status']
    assert old['anchors']==[s['paragraph_id']] and old['item_id']==s['item_id']

hits={'一落千丈':set(),'亿万':set()}
for m in base['inherited_maps']:
    locked(m)
    for n,line in enumerate(file(m['path']).decode('utf-8').splitlines(),1):
        for word in hits:
            if word in line: hits[word].add((m['path'],n))
assert hits['一落千丈']=={(x['selector']['path'],x['selector']['line_1']) for x in D['row_overrides'] if x['id'].startswith('R6-')}
assert hits['亿万']=={(x['path'],x['line_1']) for x in D['bounded_scan']['yiwan_rows']}
assert len(D['row_overrides'])==18 and len(D['preserved_unresolved'])==5
assert {x['id'].split('-')[0] for x in D['row_overrides']}=={'R1','R2','R3','R4','R5','R6','R7','R8','S1'}
assert D['base_map_overrides'][0]['id']=='S2'
assert D['preserved_unresolved'][2]['known_components']['width_quantity'] is None
assert D['preserved_unresolved'][4]['known_components']['modifier'] is None
assert D['base_map_overrides'][2]['id']=='R5-revoke-conflicting-not_replaced'
assert base['overrides'][9]['not_replaced']=='same-anchor line368 七道狰狞的百丈利刺'

context=[json.loads(line) for line in (JOB/'local-context.jsonl').read_text(encoding='utf-8').splitlines()]
assert len({p['paragraph_id'] for p in context})==49
for p in context:
    actual=json.loads(file('build/manifests/paragraphs.jsonl').decode('utf-8').splitlines()[p['manifest_line_1']-1])
    assert all(actual[k]==v for k,v in p.items() if k!='manifest_line_1')
report={'status':'local-selector-and-lock-checks-passed; not-literary-acceptance', 'producer_task_id':D['producer_task_id'],
        'declared_input_locks_verified':len(V['checks']), 'counter_context_lock_verified':c_context_lock,
        'row_overrides_verified':18,'additional_actual_english_override_S2':1,'shared_amendment':1,'conflicting_not_replaced_revoked':1,
        'prose_span_overrides_verified':3,'preserved_unresolved':5,'current_source_paragraphs_verified':49,
        'C_context_intersection_equal':45,'R6_additional_current_source_reads':V['current_bound_paragraphs_outside_C_context'],
        'bounded_literal_class_counts':{k:len(v) for k,v in hits.items()}, 'm2_projection_binding_verified':True,
        'delta_sha256':digest((JOB/'precise-delta.json').read_bytes()),
        'scope_limit':'Mechanical check of this local delta only. No full M2/M3 validator run, semantic certification, future Chinese changes or acceptance receipt.'}
(JOB/'mechanical-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
