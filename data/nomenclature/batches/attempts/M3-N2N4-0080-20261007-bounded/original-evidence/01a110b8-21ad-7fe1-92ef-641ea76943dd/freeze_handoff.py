"""Final local verification then freeze; do not run after submission."""
import json, pathlib, hashlib, datetime
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent.parent
TASK='01a110b8-21ad-7fe1-92ef-641ea76943dd'
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return str(p.relative_to(ROOT)).replace('\\','/')
assert not (JOB/'handoff-locks.json').exists(),'Already frozen; no rewriting.'
verification=json.loads((JOB/'build/input-verification.json').read_text(encoding='utf-8'))
inputs={}
for r in verification:
    f=ROOT/r['path'];assert sha(f)==r['sha256'],f
    inputs[r['path']]={'path':r['path'],'sha256':r['sha256'],'use':'locked ancestor chain / version verification; literary reading scope separately declared'}
extra_paths=[
 'AGENTS.md',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261006/adjudication.md',
 'data/research/sources.tsv',
 'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl',
 'data/nomenclature/batches/M3-N2N4-0005.producer.json',
 'data/nomenclature/batches/M3-N2N4-0020.producer.json',
]
for s in extra_paths:
    f=ROOT/s;assert f.is_file();inputs[s]={'path':s,'sha256':sha(f),'use':'current instruction or specifically read bounded dependency; historical M3 is superseded, not accepted authority'}
scope=json.loads((JOB/'reading-scope.json').read_text(encoding='utf-8'))
texts={}
for f in scope['reading_packets'].values():
    p=ROOT/f['path'];assert p.is_file()
    if f['path'] not in inputs:inputs[f['path']]={'path':f['path'],'sha256':sha(p),'use':'actually read paragraph packet'}
    for r in jl(p):
        if 'text' not in r:continue
        assert hashlib.sha256(r['text'].encode()).hexdigest().upper()==r['critical_sha256']
        k=r['anchor'];assert k not in texts or texts[k]==r['text'];texts[k]=r['text']
manifest=ROOT/'build/manifests/paragraphs.jsonl'
body={r['paragraph_id']:r for r in jl(manifest) if r['paragraph_id'] in scope['read_body_anchors']}
assert len(body)==456
for k,r in body.items():
    assert hashlib.sha256(r['zh_critical'].encode()).hexdigest().upper()==r['critical_sha256']
    if k in texts:assert texts[k]==r['zh_critical']
items=jl(JOB/'item-decisions.jsonl');delta=jl(JOB/'use-delta.jsonl');coverage=jl(JOB/'coverage-map.jsonl')
assert len(items)==280 and len({x['item_id'] for x in items})==280
assert all(x['producer_task_id']==TASK for x in items)
assert len(delta)==487 and len(coverage)==553
lookup={d['delta_id']:d for d in delta};assert len(lookup)==len(delta)
for d in delta:
    b=body[d['anchor']];assert b['zh_critical'][slice(*d['span_0_based'])]==d['surface'];assert b['critical_sha256']==d['paragraph_sha256']
for r in coverage:
    d=lookup[r['selected_delta_id']];assert d['anchor']==r['anchor'];assert d['span_0_based'][0]<=r['span_0_based'][0]<r['span_0_based'][1]<=d['span_0_based'][1]
assert len([x for x in coverage if x['family']=='R06-LV' and x['inherited_candidate_id']])==52
assert {x['inherited_occurrence_id'] for x in delta if 'inherited_occurrence_id'in x}=={'WANER-111','WANER-112'}
assert len([x for x in delta if x['route'].startswith('unresolved')])==1
finalcheck={'task_id':TASK,'rechecked_ancestor_locks':len(verification),'drift':[],'read_paragraphs_compared_to_current_critical_manifest':456,'items':280,'delta_records':487,'coverage_records':553,'R06_original_mapping_ids':52,'WANER_111_112_both_explicit':True,'unresolved_Ping_er_records':1,'accepted':False,'scope':'local hashes, anchors and linkage only; P has read the actual selected English; no independent C/A or formal package QA implied'}
(JOB/'build/final-validation.json').write_text(json.dumps(finalcheck,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
outs=['producer.md','source-notes.md','item-decisions.jsonl','use-delta.jsonl','coverage-map.jsonl','reading-scope.json','build/prepare_rework.py','build/inspect_inputs.py','build/freeze_handoff.py','build/input-verification.json','build/validation.json','build/final-validation.json']
handoff={'lock_version':1,'package':'M3-N2N4-0080','artifact_role':'bounded-rework literary producer','status':'frozen P candidate; not accepted','created_on':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'producer':{'task_id':TASK,'task_id_source':'this job stdout.jsonl first thread.started event; host log is mutable and not a locked input','model':'GPT-6 Astra/xhigh'},'scope':{'item_count':280,'han_surname_given_count':275,'additional_active_appellations':['NOM-000224','NOM-000650','NOM-001032','NOM-001407','NOM-001452'],'base_choices_retained':280,'bounded_rework_items':27,'unaffected_substantive_rows':253,'actual_body_paragraphs_read_by_this_P':456,'new_independent_headings_read':0,'selected_delta_records':487,'coverage_records_including_nested_observations':553},'input_artifacts':list(inputs.values()),'outputs':[{'path':rel(JOB/s),'sha256':sha(JOB/s)} for s in outs],'input_limitations':['i helper supplied output locks only; no input lock invented. Root version bridge inherited.','Ancestor chain hashes do not certify this P reread every candidate or every listed artifact as literary evidence. See reading-scope.json.','External professional original text newly visited only as specified with URL and access date in source-notes.md; earlier P/C/M2 visits retain their original dates and responsibility.','Host request/stdout/stderr/result are not fixed input artifacts and were not rewritten.'],'remaining_limits':['1594P35 平儿: Ping\'er surface retained, referent unresolved, withdrawn from ordinary NOM-000676 positive binding.','Fifty Lv Zihao borrowed-name/claim mappings plus the mixed historical/current occurrence are interfaces to 956/Wang Lin, not acceptance of that package.','Huang Long titles, Ink-Wash Order and Heavenly Venerable roots have local proposed scope, not project-wide acceptance.'],'validation':finalcheck,'formal_subject_or_receipt':None,'next':'root reads this frozen P; another real task independently counter-reviews; no C/A signed here'}
(JOB/'handoff-locks.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':handoff['status'],'input_artifacts':len(inputs),'outputs':len(outs),'handoff_sha256':sha(JOB/'handoff-locks.json'),'producer_sha256':sha(JOB/'producer.md'),'choices_sha256':sha(JOB/'item-decisions.jsonl'),'validation':finalcheck},ensure_ascii=False))
