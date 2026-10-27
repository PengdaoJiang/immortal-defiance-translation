"""Applicable local format QA using the existing pipeline; no acceptance emulation."""
from prepare_adjudication import *
from collections import Counter
import re

def main():
    sys.path.insert(0,str(ROOT))
    spec=importlib.util.spec_from_file_location('novel_pipeline',ROOT/'scripts/novel_pipeline.py')
    pipeline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipeline;spec.loader.exec_module(pipeline)
    p=obj(P_PATH);c=obj(C_DIR/'counter-review.json');a=obj(JOB/'adjudication.json')
    errors=[];checks=[]
    def check(ok,label):
        checks.append({'check':label,'passed':bool(ok)})
        if not ok:errors.append(label)
    check(sha(P_PATH)==P_HASH and sha(C_DIR/'counter-review.json')==C_HASH,'exact P and C byte locks')
    check(sha(C_DIR/'output-locks.json')=='ADD3F05329C5A4C791183E1ABBEB027A8F791A00F2193566210360375B9F0D11','C complete output lock')
    confirmation=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/final-standard-species-v10-20261013/output-locks.json'
    check(sha(confirmation)=='6D7B4B86B1FA4E14A859E2F533EDFE75F2567E92BED725FBF2481940431B781F','same original P v10 output lock')
    for r in obj(C_DIR/'output-locks.json')['files']:
        f=C_DIR/r['path'];check(sha(f)==r['sha256'] and f.stat().st_size==r['bytes'],'C frozen output '+r['path'])
    for r in obj(confirmation)['files']:
        f=ROOT/r['path'];check(sha(f)==r['sha256'] and f.stat().st_size==r['bytes'],'P confirmation frozen output '+f.name)
    errors+=pipeline._required_object_keys(a,pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS,label='local adjudication')
    expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':'M3-N2N4-20261011-SPECIES','producer_receipt_id':'RCP-20261013-6043','review_receipt_id':'RCP-20261013-6044','review_output_sha256':C_HASH,'disposition':'rework-required'}
    check(all(a.get(k)==v for k,v in expected.items()),'exact standard adjudication root fields with truthful rework disposition')
    ids=[r['item_id'] for r in p['item_records']]
    idx=pipeline._records_by_declared_item_set(a['item_adjudications'],ids,label='local item_adjudications',errors=errors)
    check(len(idx)==106,'exact 106 declared item set')
    owners={};tables={'english-precedents':[],'rendering-candidates':[],'name-analysis':[]};sources={}
    tt={'entities':[],'terms':[],'aliases':[],'term-variants':[],'relations':[]}
    for r in p['item_records']:
        x=r['exact_current_projection'];owners[r['item_id']]=x['item']
        for dest,src in [('english-precedents','english_precedents'),('rendering-candidates','rendering_candidates'),('name-analysis','name_analysis')]:tables[dest].extend(x[src])
        for s in x['linked_sources']:
            if s['source_id'] in sources:check(sources[s['source_id']]==s,'consistent linked source '+s['source_id'])
            sources[s['source_id']]=s
        prom=x['promotion']
        if prom['owner_table']:tt[prom['owner_table']].extend(prom['owner_rows'])
        for dest,src in [('aliases','matching_alias_rows'),('term-variants','matching_variant_rows'),('relations','entity_relation_rows')]:tt[dest].extend(prom[src])
    # Avoid duplicate identical cross-item relation projections without changing fields.
    for k,rs in tt.items():
        tt[k]=list({json.dumps(r,ensure_ascii=False,sort_keys=True):r for r in rs}.values())
    byc={r['item_id']:r for r in c['item_reviews']}
    for r in p['item_records']:
        item=r['item_id'];ar=idx[item][1];cr=byc[item]
        errors+=pipeline._required_object_keys(ar,pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,label=item)
        h=pipeline.nomenclature_item_subject_sha256(item,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tt)
        check(h==r['item_subject_sha256']==cr['item_subject_sha256']==ar['item_subject_sha256'],item+' recomputed M3 subject / P-C-A binding')
        selected=next(z for z in r['exact_current_projection']['rendering_candidates'] if z['rendering_id']==r['selected_rendering_id'])
        check(ar['selected_rendering_id']==r['selected_rendering_id']==cr['selected_rendering_id'] and ar['english_form']==selected['english_form'] and ar['strategy']==selected['strategy'] and ar['canonical_owner_id']==owners[item]['canonical_owner_id'],item+' selected rendering, strategy and owner')
        check(ar['adjudicator_reason'] and ar['adjudicator_reason']!=cr['review_reason'],item+' authored A reason present, not copied C reason')
    h=pipeline.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tt)
    check(h==p['subject_sha256']==c['subject_sha256']==a['subject_sha256']=='332C52B8680678350AF76D2B5FF61CB12BB72163BDC3894E13E58D98C62FBF96','recomputed exact batch subject')
    for att in p['attachments']:
        f=ROOT/att['candidate_local_path'];check(sha(f)==att['sha256'] and f.stat().st_size==att['bytes'],'attachment '+f.name)
    manifest=obj(ROOT/next(t['candidate_local_path'] for t in p['attachments'] if t['candidate_local_path'].endswith('input-manifest.json')))
    check(pipeline.canonical_payload_sha256(manifest)==p['input_manifest_sha256']==a['input_manifest_sha256'],'canonical M2 input manifest')
    check(Counter(t['disposition'] for t in a['item_adjudications'])=={'accepted':105,'rework-required':1},'real item disposition counts')
    check(a['disposition']=='rework-required' and a['attempt_closed'] and not a['conditional_acceptance'] and not a['future_successor_signed'],'attempt closed, no conditional/future signature')
    check(a['context_policy']=='full-context' and len({a['adjudicator_task_id'],a['producer_task_id'],a['counter_reviewer_task_id']})==3,'full-context independent A identity')
    formtext=(JOB/'forms-and-use-adjudication.md').read_text('utf-8')
    forms=re.findall(r'^\| (FORM-\d+) \|',formtext,re.M)
    check(len(forms)==len(set(forms))==25,'25 existing forms, no duplicate allocation')
    rows=[json.loads(l) for l in (ROOT/p['attachments'][0]['candidate_local_path']).read_text('utf-8').splitlines()]
    text='\n'.join((C_DIR/'read-views/local-current'/f'{n:03}.txt').read_text('utf-8') for n in [1,2])
    parts=re.split(r'attachment line \d+ aggregate \d+\n',text)[1:]
    check(len(parts)==23 and all(json.loads(s)==rows[n]['current_projection']['payload'] for n,s in enumerate(parts)),'23 full-read local views exactly preserve P current payloads')
    shared=[json.loads(l) for l in (ROOT/p['attachments'][-1]['candidate_local_path']).read_text('utf-8').splitlines()]
    check(all(shared[j]['current_projection']==rows[k]['current_projection'] for j,k in [(0,20),(1,21),(7,22)]),'shared species projections equal scoped U4 local payloads; routing wrappers remain distinct')
    windows=[json.loads(l) for l in (JOB/'source-windows.jsonl').read_text('utf-8').splitlines()]
    check(len(windows)==49 and all(hashlib.sha256(r['zh_critical'].encode('utf-8')).hexdigest().upper()==r['critical_sha256'] for r in windows),'49 directly read Chinese paragraph text hashes')
    check(sha(ROOT/'build/zh-critical.txt')=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','current critical file lock (not a full-book read claim)')
    ledger=obj(JOB/'input-locks.json')
    for r in ledger['inputs']:check(sha(ROOT/r['path'])==r['sha256'],'input unchanged '+r['path'])
    report={'scope':'Local rework adjudication format, exact P/C/subjects/attachments and read-view fidelity only',
        'pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'pipeline_functions_used':['M3_N2N4_ADJUDICATION_REQUIRED_KEYS','M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS','_required_object_keys','_records_by_declared_item_set','nomenclature_item_subject_sha256','m3_n2n4_batch_subject_sha256','canonical_payload_sha256'],
        'full_validate_m3_n2n4_batch_artifacts_executed':False,'reason_full_acceptance_path_not_run':'Current pipeline acceptance path requires all accepted and registered formal chain. This artifact closes a rework attempt; no formal rows or receipt identities were fabricated to make that path pass.',
        'literary_judgment_by_code':False,'formal_acceptance':False,'M2_guard_or_31_technical_tests_claimed':False,'end_to_end_delivery_pass_claimed':False,
        'checks':checks,'errors':errors,'status':'passed-applicable-format-checks' if not errors else 'failed'}
    write('format-qa.json',report)
    print(json.dumps({'checks':len(checks),'errors':errors,'status':report['status']},ensure_ascii=False))
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
