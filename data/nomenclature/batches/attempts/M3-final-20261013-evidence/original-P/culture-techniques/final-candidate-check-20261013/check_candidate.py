"""Read-only exact checks for a partial candidate; never makes a candidate or receipt."""
import copy
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

OUT=Path(__file__).resolve().parent
P=OUT.parent
ROOT=OUT.parents[3]
SUP=P/'strategy-supplement-20261013'
BASE=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
C=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final'
CR=C/'candidate-root'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def tsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def rel(p):return p.relative_to(ROOT).as_posix()
def jsonbytes(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
def save(name,data):
    p=OUT/name
    if p.exists():assert p.read_bytes()==data,str(p)
    else:p.write_bytes(data)

assert sha(C/'output-locks.json')=='E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125'
scope={x['item_id']:x for x in jl(P/'scope-inheritance.jsonl')}
paths={'selection':('nomenclature/english-main-selections.tsv','item_id'),'rendering':('nomenclature/rendering-candidates.tsv','rendering_id'),'owner':('termbase/terms.tsv','term_id'),'item':('nomenclature/items.tsv','item_id')}
cur={k:{r[key]:r for r in tsv(CR/path)} for k,(path,key) in paths.items()}
base={k:{r[key]:r for r in tsv(BASE/path)} for k,(path,key) in paths.items()}
expected=copy.deepcopy(base)
issue=[]; observations=[]; exact=[]
def compare(kind,iid,field,want,got,ref):
    r={'kind':kind,'item_id':iid,'field':field,'expected':want,'actual':got,'reference':ref}
    (exact if want==got else issue).append(r)

# Apply only the P's exact original representation choices to the expected view.
reps=jl(P/'representation-confirmations.jsonl')
for rep in reps:
    owner=rep['existing_term_id']
    expected['owner'][owner].update(rep['after_producer_choice'])
orig=jl(P/'local-before-after.jsonl')
path_kind={p:k for k,(p,_) in paths.items()}
for d in orig:
    path=d['carrier']['path']; kind=path_kind[path]; key=paths[kind][1]
    row=d['carrier']['key'][key]
    for field,value in d['after'].items():
        if field=='conditional_forms':
            # Table's compact forms field is distinct from the complete attached conditions.
            expected[kind][row]['conditional_constructions']=' / '.join(v['form'] for v in value)
            continue
        expected[kind][row][field]=value

sd=jl(SUP/'strategy-deltas.jsonl')
for d in sd:
    expected['rendering'][d['rendering_id']]['strategy']=d['after']
    compare('strategy-delta',d['item_id'],'strategy',d['after'],cur['rendering'][d['rendering_id']]['strategy'],'strategy-deltas.jsonl')
fds=jl(SUP/'carrier-and-root-deltas.jsonl')
for d in fds:
    kind=path_kind[d['table']]; key=paths[kind][1]; row=d['row_key'][key]
    expected[kind][row][d['field']]=d['after']
    compare('carrier-or-root-delta',d['item_id'],d['field'],d['after'],cur[kind][row][d['field']],'carrier-and-root-deltas.jsonl')
for d in jl(SUP/'existing-strategy-preservation.jsonl'):
    compare('existing-strategy-preserved',d['item_id'],'strategy',d['strategy'],cur['rendering'][d['rendering_id']]['strategy'],'existing-strategy-preservation.jsonl')

# Full selected row and owner comparison flags changes beyond our exact proposals.
for iid,s in scope.items():
    es=expected['selection'][iid]; got=cur['selection'][iid]
    for field,val in es.items():compare('full-selection-row',iid,field,val,got.get(field),'FS base + P exact fields')
    rid=es['rendering_id']; oid=es['standard_owner_id']
    for field,val in expected['rendering'][rid].items():compare('full-selected-REND-row',iid,field,val,cur['rendering'][rid].get(field),'FS base + P exact fields')
    for field,val in expected['owner'][oid].items():compare('full-owner-row',iid,field,val,cur['owner'][oid].get(field),'FS base + original representation + P English deltas')
    compare('owner-pointer',iid,'canonical_owner_id',oid,cur['item'][iid]['canonical_owner_id'],'locked scope/selected owner')
    if cur['owner'][oid]['en_preferred']!=got['english_main']:
        observations.append({'kind':'owner-head-vs-selected-head','item_id':iid,'owner_id':oid,'owner_english':cur['owner'][oid]['en_preferred'],'selected_english':got['english_main'],'changed_by_this_partial':cur['owner'][oid]['en_preferred']!=base['owner'][oid]['en_preferred']})

formal={r['item_id']:r for r in tsv(ROOT/'data/nomenclature/items.tsv')}
chfields=['zh_form','kind','first_source_unit','context_anchor','depth','cultural_density','recurrence_scope','mistranslation_risk','source_status','alignment_issue_ids','notes']
for iid in scope:
    for field in chfields:compare('M2-Chinese',iid,field,formal[iid][field],cur['item'][iid][field],'current formal items.tsv')

packstats=[]; packids=[]; attached=[]
for group in ['ALLUSIONS','CULTURE','OTHER','TECHNIQUES']:
    pack=C/'producer-confirmation-inputs'/('M3-N2N4-20261011-'+group)
    info=json.loads((pack/'producer-confirmation-input.json').read_text(encoding='utf-8'))
    recs=jl(pack/'items.jsonl'); packids.extend(x['item']['item_id'] for x in recs)
    want={i for i,v in scope.items() if v['group']==group.lower()}
    compare('package-scope',group,'item_ids',sorted(want),sorted(x['item']['item_id'] for x in recs),'scope-inheritance.jsonl')
    for rec in recs:
        iid=rec['item']['item_id']; s=cur['selection'][iid]
        for field,kind,key in [('item','item',iid),('selection','selection',iid),('selected_rendering','rendering',s['rendering_id']),('owner','owner',s['standard_owner_id'])]:
            compare('package-table-projection',iid,field,cur[kind][key],rec[field],group+'/items.jsonl')
    for a in info['source_attachment_manifest']:
        ap=C.parent/a['attached_path']
        compare('attached-evidence',group,a['source_path'],a['sha256'],sha(ap),'source_attachment_manifest')
        attached.append({'path':rel(ap),'sha256':sha(ap)})
    packstats.append({'package':group,'items':len(recs),'input_manifest_sha256':info['input_manifest_sha256'],'actual_use_records_current_incomplete':len(jl(pack/'actual-use-records.jsonl')),'conditional_form_carriers':len(jl(pack/'conditional-form-carriers.jsonl')),'field_deltas':len(jl(pack/'field-deltas-and-P-proposals.jsonl'))})
assert set(packids)==set(scope) and len(packids)==954

# NAME / ENPR are not new literary work in this supplement; detect projection drift.
for file,key,packfield in [('name-analysis.tsv','name_id','name_analysis_english_and_chinese_rows'),('english-precedents.tsv','precedent_id','english_precedents')]:
    br=[r for r in tsv(BASE/'nomenclature'/file) if r['item_id'] in scope]
    cr=[r for r in tsv(CR/'nomenclature'/file) if r['item_id'] in scope]
    compare('unchanged-evidence-table','SCOPE',file,br,cr,'FS base')
    for group in ['ALLUSIONS','CULTURE','OTHER','TECHNIQUES']:
        for rec in jl(C/'producer-confirmation-inputs'/('M3-N2N4-20261011-'+group)/'items.jsonl'):
            iid=rec['item']['item_id']; want=[r for r in cr if r['item_id']==iid]
            compare('evidence-row-projection',iid,packfield,want,rec[packfield],file)

target_deltas=jl(SUP/'current-use-head-projection-deltas.jsonl')
byline={}
for d in target_deltas:byline.setdefault(d['line_1_based'],[]).append(d)
with (CR/'materialization/actual-use-payloads.jsonl').open(encoding='utf-8') as f:
    for n,line in enumerate(f,1):
        if n not in byline:continue
        row=json.loads(line)
        for d in byline[n]:
            value=row
            for part in d['json_pointer'].strip('/').split('/'):value=value[int(part)] if isinstance(value,list) else value[part]
            compare('current-use-head-projection',d['item_id'],str(n)+d['json_pointer'],d['after'],value,'current-use-head-projection-deltas.jsonl')

summary={'producer_task_id':'/root/m3_p_culture_techniques','candidate_output_lock_sha256':sha(C/'output-locks.json'),'scope':len(scope),'strategy_deltas':len(sd),'carrier_root_field_deltas':len(fds),'matched_comparisons':len(exact),'mismatches':len(issue),'mismatches_by_kind':dict(Counter(x['kind'] for x in issue)),'owner_head_observations':len(observations),'packages':packstats,'actual_use_pack_known_incomplete':True,'final_candidate_confirmed':False,'receipt_or_acceptance':False}
save('exact-field-check-results.json',jsonbytes(summary))
save('field-mismatches.jsonl',''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in issue).encode('utf-8'))
save('owner-head-observations.jsonl',''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in observations).encode('utf-8'))
save('checked-item-summary.jsonl',''.join(json.dumps({'item_id':i,'package':scope[i]['group'],'english_main':cur['selection'][i]['english_main'],'rendering_id':cur['selection'][i]['rendering_id'],'strategy':cur['rendering'][cur['selection'][i]['rendering_id']]['strategy'],'owner_id':cur['selection'][i]['standard_owner_id']},ensure_ascii=False,sort_keys=True)+'\n' for i in sorted(scope)).encode('utf-8'))
inputs=[C/'output-locks.json',P/'output-locks.json',SUP/'supplement-bundle-lock.json',P/'scope-inheritance.jsonl',P/'representation-confirmations.jsonl',P/'local-before-after.jsonl',SUP/'strategy-deltas.jsonl',SUP/'carrier-and-root-deltas.jsonl',SUP/'existing-strategy-preservation.jsonl',SUP/'current-use-head-projection-deltas.jsonl',ROOT/'data/nomenclature/items.tsv']
save('input-locks.json',jsonbytes({'files':[{'path':rel(p),'sha256':sha(p)} for p in inputs],'attached_evidence_checked':list({r['path']:r for r in attached}.values())}))
print(json.dumps(summary,ensure_ascii=False))
print('MISMATCH PREVIEW',json.dumps(issue[:8],ensure_ascii=False))
print('OWNER PREVIEW',json.dumps(observations[:8],ensure_ascii=False))
