"""Read-only bounded checks; --save writes only this job's report before freeze."""
import copy, csv, hashlib, importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
R = Path('.')
J = Path(__file__).resolve().parent
sys.path.insert(0, str(R))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rowsha(x): return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()
def read(p): return json.loads(p.read_text('utf-8'))
def rows(p): return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'))
def lines(p): return [json.loads(s) for s in p.read_text('utf-8').splitlines()]
if '--save' in sys.argv and (J/'handoff-locks.json').exists(): raise SystemExit('Frozen: --save forbidden.')
locks=read(J/'input-locks.json')
for x in locks['files']: assert sha(R/x['path'])==x['sha256'], x['path']
p=read(J/'owner-promotion.json'); es=lines(J/'owner-evidence.jsonl'); ix=lines(J/'source-index.jsonl')
updates={x['key']['item_id']:x for x in p['item_field_updates']}
ops={x['item_id']:x for x in p['entity_operations']}
ev={x['item']['item_id']:x for x in es}; src={x['item_id']:x for x in ix}
source_records={x['item_id']:x for b in p['base_representations'].values() for x in read(R/b['path'])['item_records']}
source_names={x['item_id']:x for x in rows(R/'data/nomenclature/name-analysis.tsv')}
source_forms=rows(R/'data/nomenclature/forms.tsv')
with (R/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    wanted={x['context_anchor'] for x in ix}
    source_paragraphs={x['paragraph_id']:x for s in f if (x:=json.loads(s))['paragraph_id'] in wanted}
inv={x['item_id']:x for x in lines(R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/owner-projection-inventory.jsonl') if x['package'] in ['0078','0080']}
assert set(updates)==set(ops)==set(ev)==set(src)==set(inv) and len(updates)==171
assert sum(x['package']=='0078' for x in updates.values())==10
assert sum(x['package']=='0080' for x in updates.values())==161
decisions={x.split('|')[0]:x.split('|') for x in (J/'identity-decisions.txt').read_text('utf-8').splitlines() if x}
official={x['item_id']:x for x in rows(R/'data/nomenclature/items.tsv')}
after=copy.deepcopy(official)
entity_before={x['entity_id']:x for x in rows(R/'data/termbase/entities.tsv')}
entity_v={x['entity_id']:x for x in rows(R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/candidate/termbase/entities.tsv')}
assert len({x['new'] for x in updates.values()})==171
spec=importlib.util.spec_from_file_location('owner_check_pipeline',R/'scripts/novel_pipeline.py')
m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m)
tables={k:rows(R/f'data/nomenclature/{k}.tsv') for k in ['forms','chinese-origins','name-analysis']}
checks=[]
for iid,u in updates.items():
    e=ev[iid]; op=ops[iid]; row=op['new']; item=official[iid]
    assert e['candidate_record']==source_records[iid] and e['name_analysis']==source_names[iid]
    assert e['forms']==[x for x in source_forms if x['item_id']==iid]
    assert item==e['item'] and rowsha(item)==u['before_row_sha256']
    assert u['old']==item['canonical_owner_id']=='' and u['new']==row['entity_id']
    assert u['field']=='canonical_owner_id' and u['identity_reason']==decisions[iid][3]
    assert row['zh_canonical']==item['zh_form'] and row['category']=='person'
    assert row['en_preferred']==e['candidate_record']['selected_english']
    assert set(row)==set(m.TERMBASE_TABLE_SCHEMAS['entities'])
    assert all('\t' not in v and '\n' not in v for v in row.values())
    assert row['first_source_unit']==item['first_source_unit']==src[iid]['first_source_unit']
    assert item['context_anchor']==src[iid]['context_anchor']
    original=source_paragraphs[item['context_anchor']]
    assert src[iid]['paragraph_zh_critical']==original['zh_critical'] and src[iid]['paragraph_sha256']==original['critical_sha256']
    assert item['zh_form'] in src[iid]['paragraph_zh_critical']
    assert hashlib.sha256(src[iid]['paragraph_zh_critical'].encode()).hexdigest().upper()==src[iid]['paragraph_sha256']
    if op['operation']=='append':
        assert row['entity_id'] not in entity_before and row['entity_id'] not in entity_v
        assert 851<=int(row['entity_id'][4:])<=1011 and row['status']=='freeze-candidate'
        assert row['description']==decisions[iid][3] and u['candidate_owner_precondition'] is None
    else:
        assert row==entity_v[row['entity_id']] and rowsha(row)==op['row_sha256']
        assert u['candidate_owner_precondition']==u['new']
    after[iid]['canonical_owner_id']=u['new']
    before_hash=m.nomenclature_item_subject_sha256(iid,'M2',item_owners=official,tables=tables)
    after_hash=m.nomenclature_item_subject_sha256(iid,'M2',item_owners=after,tables=tables)
    assert before_hash==after_hash==e['candidate_record']['m2_item_subject_sha256'], iid
    checks.append({'item_id':iid,'old':'','new':u['new'],'m2_subject_unchanged':before_hash})
changed={i:[k for k in official[i] if official[i][k]!=after[i][k]] for i in official if official[i]!=after[i]}
assert set(changed)==set(updates) and all(v==['canonical_owner_id'] for v in changed.values())
for g in p['unchanged_owner_guards']: assert after[g['item_id']]['canonical_owner_id']==g['canonical_owner_id']
for a,b in [('NOM-001534','NOM-001554'),('NOM-001553','NOM-001622'),('NOM-002159','NOM-002608'),('NOM-002415','NOM-001091'),('NOM-002063','NOM-003280'),('NOM-002417','NOM-003061'),('NOM-003317','NOM-000972'),('NOM-002187','NOM-002188')]:
    assert after[a]['canonical_owner_id']!=after[b]['canonical_owner_id']
assert ops['NOM-002807']['new']['pinyin']=='Qiming' and ops['NOM-002807']['new']['en_preferred']=='Gao Qiming'
assert any(x['surface']=='启明' and x['english']=='Qiming' for x in source_records['NOM-002807']['locked_literary_record']['local_use_overrides'])
assert not any(p[k] for k in ['alias_operations','term_operations','variant_operations','relation_operations','unresolved_items','new_english_selections'])
report={'status':'pass','scope':'Finite 171-item owner proposal QA; no full M2/M3 assembly, no gate or formal acceptance. Code checks traceability, not identity meaning.',
 'producer_task_id':p['producer_task_id'],'input_locks_checked':len(locks['files']),'payload_sha256':sha(J/'owner-promotion.json'),
 'items':171,'reuse_0078':10,'append_0080':161,'new_id_range':['ENT-0851','ENT-1011'],'only_field_changed':'items.canonical_owner_id',
 'm2_subjects_equal_to_locked_candidates_and_unchanged':171,'source_anchors_verified':171,'unique_source_paragraphs':len({x['context_anchor'] for x in ix}),
 'new_source_paragraph_literary_reading':0,'english_selection_changes':0,'alias_or_term_or_relation_insertions':0,'unresolved_items':0,'item_checks':checks}
if '--save' in sys.argv: (J/'local-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='item_checks'},ensure_ascii=False))
