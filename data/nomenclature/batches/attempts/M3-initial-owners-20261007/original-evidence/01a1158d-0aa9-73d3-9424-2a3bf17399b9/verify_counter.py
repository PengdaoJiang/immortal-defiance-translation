"""Independent, read-only verification of the locked 171-owner proposal.

--save writes only this C job's finite report before handoff is frozen.
No assembly, receipt, source edit or acceptance is performed.
"""
import copy, csv, hashlib, importlib.util, json, re, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
R=Path('.')
sys.path.insert(0,str(R))
J=Path(__file__).resolve().parent
P=R/'build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01'
def read(p): return json.loads(p.read_text('utf-8'))
def lines(p): return [json.loads(s) for s in p.read_text('utf-8').splitlines()]
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rowsha(row): return hashlib.sha256(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
if '--save' in sys.argv and (J/'handoff-locks.json').exists(): raise SystemExit('Frozen C: no report writes.')
C_ID='01a1158d-0aa9-73d3-9424-2a3bf17399b9'
with (J/'stdout.jsonl').open(encoding='utf-8') as f: ce=json.loads(f.readline())
with (P/'stdout.jsonl').open(encoding='utf-8') as f: pe=json.loads(f.readline())
assert ce=={'type':'thread.started','thread_id':C_ID}
assert pe['type']=='thread.started' and pe['thread_id']=='01a11566-1167-7223-86aa-fe35d52bd8a2' and C_ID!=pe['thread_id']
assert sha(P/'handoff-locks.json')=='5869CAEC0DCDE942E5B85B4E60E668D47D2D1030D6387EFF38014288BBB0E74D'
h=read(P/'handoff-locks.json'); manifest=read(P/'input-locks.json'); payload=read(P/'owner-promotion.json')
locks=[{'path':(P/'handoff-locks.json').relative_to(R).as_posix(),'sha256':sha(P/'handoff-locks.json')}]+h['outputs']+manifest['files']
for ref in locks: assert sha(R/ref['path'])==ref['sha256'],ref['path']
assert h['payload_sha256']==sha(P/'owner-promotion.json')=='11B39B6D61D78A6A305AB2B54F13D6C46A73CC252C131CB9BD60AAADFF896AC1'
es=lines(P/'owner-evidence.jsonl'); ev={e['item']['item_id']:e for e in es}
us=payload['item_field_updates']; ops=payload['entity_operations']
assert len(us)==len(ops)==len(ev)==171
u={x['key']['item_id']:x for x in us}; o={x['item_id']:x for x in ops}
assert len(u)==len(o)==171 and set(u)==set(o)==set(ev)
inventory=lines(R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/owner-projection-inventory.jsonl')
assert set(u)=={x['item_id'] for x in inventory if x['package'] in ['0078','0080']}
reasons={s.split('|')[0]:s.split('|')[3] for s in (P/'identity-decisions.txt').read_text('utf-8').splitlines() if s}
assert set(reasons)==set(u)
official_rows=rows(R/'data/nomenclature/items.tsv'); original={x['item_id']:x for x in official_rows}; after=copy.deepcopy(original)
entities=rows(R/'data/termbase/entities.tsv'); v_path=R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/candidate/termbase/entities.tsv'; ve=rows(v_path)
official_ent={x['entity_id']:x for x in entities}; candidate_ent={x['entity_id']:x for x in ve}
base={k:{x['item_id']:x for x in read(R/v['path'])['item_records']} for k,v in payload['base_representations'].items()}
new_ids={x['new']['entity_id'] for x in ops if x['operation']=='append'}
assert new_ids=={f'ENT-{n:04d}' for n in range(851,1012)}
assert len({x['new'] for x in us})==171
spec=importlib.util.spec_from_file_location('counter_owner_pipeline',R/'scripts/novel_pipeline.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
tables={t:rows(R/f'data/nomenclature/{t}.tsv') for t in ['forms','name-analysis','chinese-origins']}
checks=[]
for iid,change in u.items():
    e=ev[iid]; op=o[iid]; er=op['new']; old=original[iid]; b=base[change['package']][iid]
    assert change['table']=='nomenclature/items.tsv' and change['field']=='canonical_owner_id'
    assert change['key']=={'item_id':iid} and change['old']==old['canonical_owner_id']==''
    assert rowsha(old)==change['before_row_sha256'] and e['item']==old
    assert change['identity_reason']==reasons[iid]
    assert change['first_source_unit']==old['first_source_unit'] and change['context_anchor']==old['context_anchor']
    assert change['evidence_selector']=={'file':'owner-evidence.jsonl','item_id':iid}
    assert op['table']=='termbase/entities.tsv' and op['key']=={'entity_id':change['new']}
    assert er['entity_id']==change['new'] and set(er)==set(m.TERMBASE_TABLE_SCHEMAS['entities'])
    assert er['zh_canonical']==old['zh_form'] and er['category']=='person' and er['first_source_unit']==old['first_source_unit']
    assert er['en_preferred']==b['selected_english'] and e['candidate_record']==b
    assert all(isinstance(v,str) and '\n' not in v and '\r' not in v and '\t' not in v for v in er.values())
    assert e['forms']==[f for f in tables['forms'] if f['item_id']==iid]
    names=[n for n in tables['name-analysis'] if n['name_analysis_id']==e['name_analysis']['name_analysis_id']]
    assert names==[e['name_analysis']]
    if change['package']=='0078':
        assert op['operation']=='ensure_locked_candidate_row' and op['old_in_official'] is None
        assert er['entity_id'] not in official_ent
        assert er==op['old_in_0078_candidate']==candidate_ent[er['entity_id']]
        assert rowsha(er)==op['row_sha256']
        assert b['owner_projection']['canonical_owner_id']==change['candidate_owner_precondition']==change['new']
    else:
        assert op['operation']=='append' and op['old'] is None and er['status']=='freeze-candidate'
        assert er['entity_id'] not in official_ent and er['entity_id'] not in candidate_ent
        assert er['description']==change['identity_reason']
        assert 'canonical_owner_id' in b['owner_projection'] and b['owner_projection']['canonical_owner_id'] is None and change['candidate_owner_precondition'] is None
        assert er['pinyin']==('Qiming' if iid=='NOM-002807' else b['selected_english'])
    after[iid]['canonical_owner_id']=change['new']
    checks.append({'item_id':iid,'old':'','candidate_old':change['candidate_owner_precondition'],'new':change['new'],'entity_row_sha256':rowsha(er)})
assert sum(x['package']=='0078' for x in us)==10
assert {o[i]['new']['entity_id'] for i in u if u[i]['package']=='0078'}=={f'ENT-{n:04d}' for n in range(744,754)}
changed=[]
for iid,old in original.items():
    fields=[k for k in old if old[k]!=after[iid][k]]
    if fields: changed.append({'item_id':iid,'fields':fields})
assert len(changed)==171 and all(x['fields']==['canonical_owner_id'] for x in changed)
for c in checks:
    iid=c['item_id']; a=m.nomenclature_item_subject_sha256(iid,'M2',item_owners=original,tables=tables)
    b=m.nomenclature_item_subject_sha256(iid,'M2',item_owners=after,tables=tables)
    assert a==b==ev[iid]['candidate_record']['m2_item_subject_sha256']
    c['m2_subject_before_and_after']=a
for g in payload['unchanged_owner_guards']:
    assert all(original[g['item_id']][k]==v for k,v in g.items())
    assert after[g['item_id']]==original[g['item_id']]
for group,owner in [(['NOM-001026','NOM-001032','NOM-001407'],'ENT-0474'),(['NOM-001451','NOM-001452'],'ENT-0700'),(['NOM-000224','NOM-000226'],'ENT-0002'),(['NOM-000085','NOM-000650'],'ENT-0009')]:
    assert {after[i]['canonical_owner_id'] for i in group}=={owner}
for a,b in [('NOM-001534','NOM-001554'),('NOM-001553','NOM-001622'),('NOM-002159','NOM-002608'),('NOM-002415','NOM-001091'),('NOM-002063','NOM-003280'),('NOM-002417','NOM-003061'),('NOM-003317','NOM-000972'),('NOM-002187','NOM-002188'),('NOM-000955','NOM-000956'),('NOM-000085','NOM-000915')]:
    assert after[a]['canonical_owner_id']!=after[b]['canonical_owner_id']
for k in ['alias_operations','term_operations','variant_operations','relation_operations','unresolved_items','new_english_selections']: assert payload[k]==[]
assert not ({x['item_id'] for x in inventory if x['package']=='0079'} & set(u))
# Scan only entity tables returned by rg; malformed historical fixtures are named.
found=subprocess.run(['rg','--files','--hidden','--no-ignore','-g','entities.tsv','data/termbase','build/cli-construction'],cwd=R,capture_output=True,text=True,encoding='utf-8',check=True).stdout.splitlines()
scanned=[]; malformed=[]; collisions=[]
for name in sorted(found):
    pp=R/name
    with pp.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,delimiter='\t')
        if not reader.fieldnames or 'entity_id' not in reader.fieldnames:
            malformed.append({'path':pp.relative_to(R).as_posix(),'reason':'fixture without entity_id header'});continue
        for row in reader:
            eid=row.get('entity_id','')
            if eid in new_ids: collisions.append({'path':pp.relative_to(R).as_posix(),'entity_id':eid})
            if not re.fullmatch(r'ENT-\d{4}',eid): malformed.append({'path':pp.relative_to(R).as_posix(),'noncanonical_id':eid})
    scanned.append({'path':pp.relative_to(R).as_posix(),'sha256':sha(pp)})
assert not collisions,collisions
report={'status':'pass','counter_task_id':C_ID,'producer_task_id':pe['thread_id'],'context_policy':'isolated-context',
 'scope':'Finite 171-owner proposal only; machine results do not adjudicate identity or approve future M3 subjects.',
 'producer_handoff_sha256':sha(P/'handoff-locks.json'),'payload_sha256':sha(P/'owner-promotion.json'),
 'producer_refs_checked':len(locks),'producer_refs':locks,'items':171,'reuse_entities':10,'new_entities':161,
 'new_range':['ENT-0851','ENT-1011'],'formal_old_empty_strings':171,'candidate_existing_same_value':10,'candidate_nulls':161,
 'only_item_field_changed':'canonical_owner_id','m2_subjects_unchanged':171,'unchanged_guards':len(payload['unchanged_owner_guards']),
 'aliases_terms_variants_relations_added':0,'english_choices_changed':0,'new_source_paragraphs_read':0,
 'reservation_tables_scanned':scanned,'malformed_fixture_rows':malformed,'collisions':collisions,'item_checks':checks}
if '--save' in sys.argv: (J/'finite-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['producer_refs','reservation_tables_scanned','item_checks']},ensure_ascii=False))
