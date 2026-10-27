"""Read-only upstream verification; outputs only beside this script. No literary decisions."""
from pathlib import Path
import csv, hashlib, json, re

ROOT = Path(r'.')
OUT = Path(__file__).resolve().parent
ME = '01a12964-d510-7a60-a127-19d25342cba5'
PATHS = {
    'AH': 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02',
    'AY': 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07',
    'BS': 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02',
    'BX': 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02',
    'CB': 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02',
}
IDS = {'AH': '01a1148f-9ada-7e61-858b-cb220212e74a',
       'AY': '01a1154b-065c-7313-91c7-d8c2073b81ee',
       'BS': '01a115c3-0f74-7f70-af99-79e0ecbfbb49',
       'BX': '01a115ea-4430-7811-9d81-0e1e74a8775f',
       'CB': '01a11607-50b7-7f92-8895-d5b36e00b858'}

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return (ROOT/p).read_text(encoding='utf-8-sig')
def obj(p): return json.loads(read(p))
def save(name, x): (OUT/name).write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def ptr(x, p):
    for k in p.split('/')[1:]:
        k=k.replace('~1','/').replace('~0','~')
        x=x[int(k)] if isinstance(x,list) else x[k]
    return x
def canon(x): return sha(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode())

checks=[]
def check(name, okay, detail=None):
    checks.append({'check':name,'pass':bool(okay),'detail':detail})

for key, path in {**PATHS, 'A':OUT.relative_to(ROOT).as_posix()}.items():
    first=read(path+'/stdout.jsonl').splitlines()[0]
    event=json.loads(first)
    expected=ME if key=='A' else IDS[key]
    check('identity:'+key, event.get('type')=='thread.started' and event.get('thread_id')==expected,
          {'task_id':expected,'source':path+'/stdout.jsonl:first-line','first_line_sha256':sha(first.encode())})
check('distinct-chain-identities',len(set([ME,*IDS.values()]))==6)

audit=obj(OUT.relative_to(ROOT).as_posix()+'/upstream-lock-audit.json')
for row in audit['checks']:
    actual=sha((ROOT/row['path']).read_bytes())
    check('upstream-still-same:'+row['path'],actual==row['actual'])
policy_mismatch=[x for x in audit['checks'] if not x['match']]
check('historical-policy-only-mismatch', all(x['path'] in ['AGENTS.md','docs/workflow/nomenclature-research.md'] for x in policy_mismatch),policy_mismatch)

bs=PATHS['BS'];bx=PATHS['BX'];cb=PATHS['CB']
items=list(csv.DictReader(read(bs+'/item-review.tsv').splitlines(),delimiter='\t'))
forms=list(csv.DictReader(read(bs+'/form-review.tsv').splitlines(),delimiter='\t'))
check('343-unique-items',len(items)==len({x['item_id'] for x in items})==343)
check('49-unique-forms',len(forms)==len({x['form_id'] for x in forms})==49)
scope=obj(PATHS['AH']+'/scope-inputs.json')
check('scope-item-set-exact',set(x['item_id'] for x in items)==set(x['item_id'] for x in scope['items']))
check('83-institutions-260-titles',sum(x['kind']=='institution' for x in scope['items'])==83 and sum(x['kind']=='title' for x in scope['items'])==260)
groups={g:sum(x['shared_review']==g for x in items) for g in sorted({x['shared_review'] for x in items})}
check('172-plus-171',sum(x['producer']=='AH' for x in items)==172 and sum(x['producer']=='AY' for x in items)==171,groups)
for row in items:
    line=read(PATHS[row['producer']]+'/producer.md').splitlines()[int(row['producer_line'])-1]
    check('item-P-locator:'+row['item_id'],row['item_id'] in line)

delta=obj(bx+'/precise-delta.json');ri=obj(cb+'/review-index.json')
check('54-operations',len(delta['operations'])==54)
for i,o in enumerate(delta['operations']):
    s=o['selector'];txt=read(o['path'])
    if 'line_1_based' in s:
        v=txt.splitlines()[s['line_1_based']-1]
        check('delta-line-hash:'+str(i),sha(v.encode())==s['line_sha256'])
    else:
        v=json.loads(txt.splitlines()[s['jsonl_line_1_based']-1]) if 'jsonl_line_1_based' in s else json.loads(txt)
        v=ptr(v,s['json_pointer'])
    check('delta-old-selector:'+str(i),v==o['old'])

record_counts={}
for key in ['operations','form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes','title_inventory','heading_heads','dasi_uses','nie_uses']:
    record_counts[key]=len(ri[key])
    for i,row in enumerate(ri[key]):
        actual=ptr(obj(bx+'/'+row['producer_file']),row['producer_json_pointer'])
        check('C-canonical-record:'+key+':'+str(i),canon(actual)==row['record_sha256_canonical_json'])
check('425-C-bound-records',sum(record_counts.values())==425,record_counts)
check('seven-execution-values',all(x['reviewed_value']==delta['execution'][i] for i,x in enumerate(ri['execution'])))

paras={x['paragraph_id']:x for x in map(json.loads,read('build/manifests/paragraphs.jsonl').splitlines())}
units={x['source_unit_id']:x for x in map(json.loads,read('build/manifests/source-units.jsonl').splitlines())}
for key,rows in [('priorities',delta['exact_use_priorities']),('dasi',obj(bx+'/dasi-use-bindings.json')),('nie',obj(bx+'/nie-use-bindings.json')),('headings',obj(bx+'/heading-heads.json'))]:
    for i,row in enumerate(rows):
        anchor=row.get('anchor',row.get('source_anchor'))
        text=units[anchor.split('#')[0]]['heading_critical'] if '#heading' in anchor else paras[anchor]['zh_critical']
        span=row.get('span_0_based',row.get('span'))
        check('span:'+key+':'+str(i),text[span[0]:span[1]]==row['surface'])
        if 'source_sha256' in row:check('source-text-hash:'+key+':'+str(i),sha(text.encode())==row['source_sha256'])

ep='data/nomenclature/batches/attempts/M3-titles-20261007-explanation-final'
e=obj(ep+'/payload.locked.json')
for o in e['operations']:check('inherited-five-old:'+o['id'],ptr(delta,o['json_pointer'])==o['old'])
actual_a=sha((ROOT/ep/'adjudication.md').read_bytes())
check('explanation-A-exact-actual',actual_a=='D6E5EFE85A0ED2CE08705B48C3C0D057CE14CBD27D6BD462CE034DD9ACA439F1')

# These ranges were displayed in full and read by A before this register was generated.
ranges={371:(1,15),477:(1,15),1900:(1,15),1912:(13,26),509:(45,66),887:(21,26),892:(53,57),1563:(53,60),1564:(18,28),260:(10,22),1110:(20,46),1517:(18,21),1918:(1,17),1945:(32,39),1351:(22,31),1354:(17,33),1389:(35,38),1652:(39,43),1763:(47,50),1999:(19,22),2075:(10,14)}
seen=[]
for p in paras.values():
    lo,hi=ranges.get(int(p['source_unit_id'][3:]),(0,0))
    if lo<=p['ordinal']<=hi:seen.append({'paragraph_id':p['paragraph_id'],'critical_sha256':p['critical_sha256']})
save('source-reading-register.json',{'reader_task_id':ME,'ranges':{str(k):list(v) for k,v in ranges.items()},'count':len(seen),'records':seen,'claim':'A新读以上完整段落；P/C全量阅读保持原署名，不冒作A逐段重读全书。'})

formal=read('data/governance/task-receipts.tsv')
hits=[line for line in formal.splitlines()[1:] if any(t in line for t in IDS.values())]
check('no-existing-formal-parent-chain-row-observed',not hits,{'matching_rows':hits,'scope':'only these five P/C IDs; not a registry-wide literary certification'})

extra=['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','docs/workflow/nomenclature-research.md',
       'build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','data/governance/task-receipts.tsv']
for key in ['BS','BX','CB']:extra.extend(PATHS[key]+'/'+f for f in ['handoff-locks.json','input-locks.json'])
for name in ['M3-titles-20261007-explanation-final','M3-upper-immortal-20261007-final','M3-changzun-20261007-local-final','M3-organizations-20261007-complete','M3-N2N4-0079-20261007-three-route-final','M3-organizations-additions-20261011-seven-final']:
    extra.append('data/nomenclature/batches/attempts/'+name+'/adjudication.md')
extra.extend([ep+'/payload.locked.json','data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md',
              'data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-final/adjudication.md',
              'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md'])
allpaths=sorted(set(extra+[x['path'] for x in audit['checks']]))
locks=[{'path':p,'sha256':sha((ROOT/p).read_bytes()),'bytes':(ROOT/p).stat().st_size} for p in allpaths]
save('input-locks.json',{'adjudicator_task_id':ME,'locks':locks,'scope_note':'Hashes bind inputs; read scope is separately declared. Historical policy digests remain in upstream-lock-audit.json. This manifest does not lock changing stdout bodies or any future candidate.','dispatch_digest_typo':{'literal':'AD6E5EFE85A0ED2CE08705B48C3C0D057CE14CBD27D6BD462CE034DD9ACA439F1','actual':actual_a,'explanation':'dispatch literal has 65 hex characters; exact supplied path and locked five-field chain resolve the intended inherited A'}})
save('qa-report.json',{'adjudicator_task_id':ME,'literary_judgments_are_in':'adjudication.md; interface-dispositions.md','checks':checks,'passed':sum(x['pass'] for x in checks),'failed':[x for x in checks if not x['pass']],'counts':{'items':len(items),'forms':len(forms),'delta_operations':len(delta['operations']),'C_records':sum(record_counts.values()),'new_source_paragraphs_read':len(seen),'input_files_locked':len(locks)},'limits':'No formal merge, no M3 acceptance, no N2 re-visit, no re-run of frozen upstream scripts. Interface dispositions are not machine-inferred.'})
print(json.dumps({'passed':sum(x['pass'] for x in checks),'failed':[x for x in checks if not x['pass']],'source_read_count':len(seen),'locked_inputs':len(locks)},ensure_ascii=False))
