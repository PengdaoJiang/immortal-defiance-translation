"""Invocation-local artifact QA. Does not install ledgers or simulate receipts."""
from pathlib import Path
import sys, json, hashlib, csv, collections, re
sys.dont_write_bytecode = True
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013-counter'
PP=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json'
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline
def read(p): return Path(p).read_text(encoding='utf-8-sig')
def obj(p): return json.loads(read(p))
def jl(p): return [json.loads(s) for s in read(p).splitlines() if s]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def canonical(x): return pipeline.canonical_payload_sha256(x)
def put(n,x): (JOB/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def ptr(v,p):
    for k in p.strip('/').split('/'):
        v=v[int(k)] if isinstance(v,list) else v[k]
    return v
def walk(v,p=''):
    if isinstance(v,dict):
        for k,x in v.items(): yield from walk(x,p+'/'+str(k))
    elif isinstance(v,list):
        for k,x in enumerate(v): yield from walk(x,p+'/'+str(k))
    else: yield p,v
P=obj(PP); REVIEW=obj(C/'counter-review.json')
assets={Path(a['formal_target_path']).name:a for a in P['attachments']}
def asset(n): return ROOT/assets[n]['candidate_local_path']
def rows(n): return jl(asset(n))
checks=[]
def ck(n,ok,detail=None): checks.append({'check':n,'passed':bool(ok),'detail':detail})

# Fixed declared subject and runtime identity; not owner_task_id or environment ID.
thread=json.loads((JOB/'stdout.jsonl').open(encoding='utf8').readline())
TASK=thread['thread_id']; req=obj(JOB/'request.json')
ck('A thread.started',thread['type']=='thread.started' and TASK=='01a13e97-cada-7131-a21d-d9f18f695268')
ck('three actual distinct task IDs',len({TASK,P['producer_task_id'],REVIEW['counter_reviewer_task_id']})==3)
ck('explicit Astra xhigh invocation',req['requested_model']=='gpt-6-astra' and req['requested_effort']=='xhigh' and 'gpt-6-astra' in req['args'] and 'model_reasoning_effort="xhigh"' in req['args'])
ck('P exact SHA',sha(PP)=='61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58')
ck('C exact SHA',sha(C/'counter-review.json')=='70E3E2CC288F8BAD9E191741D84CEE3AD0DF42BDCD479EE1E4DF4144C5402193')
ck('C output lock exact SHA',sha(C/'output-locks.json')=='99D7D790C541136183FE1DD87FE8AC29A4616A8CC6EE94E83A393F87C85EB52D')
cl=obj(C/'output-locks.json')
for x in cl['files']: ck('C locked output/'+x['path'],sha(C/x['path'])==x['sha256'])
ck('31-file C archive',len([p for p in C.iterdir() if p.is_file()])==31 and len(cl['files'])==30)
for x in obj(JOB/'input-locks.json')['files']: ck('input lock/'+x['path'],sha(ROOT/x['path'])==x['sha256'])
for a in P['attachments']: ck('P attachment/'+Path(a['formal_target_path']).name,sha(ROOT/a['candidate_local_path'])==a['sha256'])
manifest=obj(asset('input-manifest.json'))
ck('manifest canonical hash',canonical(manifest)==P['input_manifest_sha256']=='B521F294E30BBE999C4DA709F43F15A1362A99AAB76A7ED6E9D987B866DD210E')
ck('manifest M2 per-item binding',manifest['item_inputs']==[{'item_id':x['item_id'],'m2_item_subject_sha256':x['m2_item_subject_sha256']} for x in P['item_records']])
subjects=[{'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256']} for x in P['item_records']]
ck('batch subject recombined from exact P item subjects',canonical(sorted(subjects,key=lambda x:x['item_id']))==P['subject_sha256']=='B8840F5A4F1B1EB8AFAA9BA4990DD736FCBF5480979E778E503E233DEFC04CC0')
cp=list(csv.DictReader((C/'authored-item-reasons.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
ck('C authored reasons equal reviewed JSON',len(cp)==248 and all(cp[i]['reason']==x['reason'] for i,x in enumerate(REVIEW['item_reviews'])))

# Independently reverse all template/variable reading displays to exact source strings.
norm=jl(C/'normalized-items.jsonl'); templates={}; reverse_bad=[]; refcount=0
for n in norm:
    for path,k,text in n['novel']: templates[k]=text
    for path,k in n['references']:
        z=templates[k]
        for old,new in reversed(n['substitutions']): z=z.replace(new,old)
        if z!=ptr(P['item_records'][n['index']],path): reverse_bad.append({'index':n['index'],'path':path,'exact':ptr(P['item_records'][n['index']],path),'reconstructed':z})
        refcount+=1
ck('normalized reading exact reverse reconstruction',not reverse_bad,{'references':refcount,'mismatches':len(reverse_bad)})
put('normalization-roundtrip.json',{'references':refcount,'errors':reverse_bad,'method':'Reverse each recorded substitution against its displayed template and compare the exact original P string at every pointer. This is a navigation check, not a reading claim.'})

# Direct source-anchor checks on the generated critical paragraphs.
use=rows('additional-current-use-projections.jsonl'); windows=jl(C/'five-elements-source-window.jsonl')
anchors={x['current_projection']['anchor'] for x in use[:99]}|{x['paragraph_id'] for x in windows}
for unit,lo,hi in [(618,18,34),(620,61,66),(621,1,3)]: anchors.update(f'SU-{unit:06d}-P{i:04d}' for i in range(lo,hi+1))
paragraphs={}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf8'):
    x=json.loads(line)
    if x['paragraph_id'] in anchors: paragraphs[x['paragraph_id']]=x
ck('Five Elements 17 full source records equal current critical',len(windows)==17 and all(paragraphs[x['paragraph_id']]==x for x in windows))
for name in ['local-618-source-window.jsonl','local-620-621-source-window.jsonl']:
    local=jl(JOB/name)
    ck('actually read local window/'+name,all(paragraphs[x['paragraph_id']]==x for x in local))
cg=obj(ROOT/'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02/use-review.json')['uses']
ck('effective seven named full and 97 named short',sum(x['producer_new']=='Grand Diviner Yunluo of the Changzun Council' for x in cg)==7 and sum(x['producer_new']=='Grand Diviner Yunluo' for x in cg)==97)
ck('critical exact SHA',sha(ROOT/'build/zh-critical.txt')=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
ck('paragraph table exact SHA',sha(ROOT/'build/manifests/paragraphs.jsonl')=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
for i,x in enumerate(use[:99]):
    q=x['current_projection'];s,e=q['span_0_based'];par=paragraphs[q['anchor']]
    ck('CE/Elements exact source span/'+str(i+1),par['zh_critical'][s:e]==q['surface'] and par['critical_sha256']==q['source_sha256'])
for n,x in [(11,'SU-001353-P0050'),(39,'SU-001389-P0037')]:
    q=use[n]['current_projection'];ck('Yunluo extended full span/'+x,q['anchor']==x and q['surface']=='长尊会的云落大司' and q['new']=='Grand Diviner Yunluo of the Changzun Council')
ck('interrupted Changzun',use[42]['current_projection']['new']=='Changzun—' and 'our Changzun—' in use[42]['current_projection']['limit'])
ck('elderly man effective successor',use[112]['current_projection']['actual_english_name_or_construction']=='an elderly man of the Devouring Moon Clan')
ck('carrier scope',len(use)==136 and len(rows('actual-use-current.jsonl'))==1247 and len(rows('exact-P-scope-handoffs.jsonl'))==248 and len(rows('shared-root-use-components.jsonl'))==37)

# Current exact field successors. No global replacement, no literary decisions in code.
byid={x['item_id']:x for x in P['item_records']}
delta=jl(ROOT/'build/native-construction/m3-p-names-titles-20261013/organizations-local-successor-20261013/exact-field-deltas.jsonl')
ck('27 declared field operations',len(delta)==27)
for i,d in enumerate(delta):
    q=byid[d['item_id']]['exact_current_projection'];table=Path(d['table']).name
    rr={'rendering-candidates.tsv':q['rendering_candidates'],'english-precedents.tsv':q['english_precedents'],'english-main-selections.tsv':[q['selection']],'entities.tsv':q['promotion']['owner_rows']}[table]
    found=[x for x in rr if all(x.get(k)==v for k,v in d['row_key'].items())]
    ck('exact original-P field/'+str(i+1),len(found)==1 and found[0].get(d['field'])==d['after'],{'item_id':d['item_id'],'field':d['field'],'row_key':d['row_key']})
ck('three Moon IDs remain distinct',len({byid[x]['exact_current_projection']['promotion']['owner_id'] for x in ['NOM-000873','NOM-001011','NOM-003029']})==3)
q=byid['NOM-001011']['exact_current_projection']
ck('Yueshizu rejected and ENPR excluded',any(x['english_form']=='Yueshizu' and x['status']=='rejected' for x in q['rendering_candidates']) and q['english_precedents'][0]['status']=='excluded')

if (JOB/'adjudication.json').exists():
    A=obj(JOB/'adjudication.json')
    errs=pipeline._required_object_keys(A,pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS,label='standalone A')
    ck('pipeline A required keys',not errs,errs)
    es=[]; indexed=pipeline._records_by_declared_item_set(A['item_adjudications'],list(byid),label='A.item_adjudications',errors=es)
    ck('pipeline exact item set',not es and len(indexed)==248,es)
    ck('A exact P-C linkage',A['producer_receipt_id']=='RCP-20261013-6031' and A['review_receipt_id']=='RCP-20261013-6032' and A['review_output_sha256']==sha(C/'counter-review.json') and A['subject_sha256']==P['subject_sha256'])
    for i,x in enumerate(A['item_adjudications']):
        old=byid[x['item_id']];q=old['exact_current_projection'];sel=q['selection']
        errors=pipeline._required_object_keys(x,pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,label='A row')
        ck('A row/'+x['item_id'],not errors and x['item_subject_sha256']==old['item_subject_sha256']==REVIEW['item_reviews'][i]['item_subject_sha256'] and x['selected_rendering_id']==sel['rendering_id']==old['selected_rendering_id'] and x['canonical_owner_id']==q['promotion']['owner_id'] and x['reason'] and x['disposition']=='accepted',errors)
    ck('248 substantive authored reasons',len({x['reason'] for x in A['item_adjudications']})==248 and len(A['item_adjudications'])==248)
    old=ROOT/'build/cli-construction/m3-final-organizations-adjudication-astra-20261013/job-01'
    quoted=list(csv.DictReader((old/'authored-item-reasons.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
    ck('248 accurately attributed adopted draft reasons',all(x['reason_provenance']['quoted_reason']==s['reason'] and x['reason_provenance']['quoted_author_task_id']=='01a13496-d544-72b1-8cba-409634501d8f' and x['reason_provenance']['quoted_source_sha256']==sha(old/'authored-item-reasons.tsv') for x,s in zip(A['item_adjudications'],quoted)))
    ck('A type and identity',A['schema_version']==1 and A['dossier_type']=='m3-n2-n4-naming-adjudication' and A['stage']=='M3' and A['batch_id']==P['batch_id'] and A['adjudicator_task_id']==TASK and A['context_policy']=='full-context')
    for link in re.findall(r'\]\(([^)]+)\)',read(JOB/'adjudication.md')):
        if link=='output-locks.json':continue
        ck('report link/'+link,(JOB/link).is_file())

summary={'task_id':TASK,'scope':'Invocation-local exact P/C/A artifact, input integrity, source spans and explicit successor QA. No formal receipts invented; full validate_m3_n2n4_batch_artifacts with registry and actual M2 acceptance guard belongs to authorized formal integration, and was not simulated here.',
         'pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'checks':checks,'errors':[x for x in checks if not x['passed']],
         'counts':{'P_items':248,'C_items':len(REVIEW['item_reviews']),'inputs_locked':len(obj(JOB/'input-locks.json')['files']),'C_outputs_verified':30,'new_Elements_paragraphs':17,'source_span_checks':99,'explicit_field_successors':27},
         'formal_registry_modified':False,'full_M3_acceptance_guard_run':False,'no_external_visits':True}
put('qa.json',summary)
print(json.dumps({'checks':len(checks),'errors':summary['errors']},ensure_ascii=False,indent=2))
