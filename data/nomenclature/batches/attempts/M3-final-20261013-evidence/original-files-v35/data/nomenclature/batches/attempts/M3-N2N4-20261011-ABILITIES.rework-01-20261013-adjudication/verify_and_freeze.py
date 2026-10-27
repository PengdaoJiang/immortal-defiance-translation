"""Applicable local A QA and output locking; never runs a fictitious formal acceptance.

--check: write qa.json, leaving draft editable.
--freeze: run QA, then freeze explicit job outputs once.
--verify-frozen: read-only verification of output locks and input continuity.
"""
import sys
sys.dont_write_bytecode = True
import json, hashlib
from datetime import datetime, timezone
from pathlib import Path
from audit_read import ROOT, JOB, NEW, OLD, OA, NC, read, sha
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline

TASK='01a1349a-163e-7e12-b1e2-22fbeb21460c'
OUTPUTS=[
    'adjudication.md','adjudication.json','item-adjudications.md','reading-scope.md',
    'inheritance.md','identity-witness.json','input-locks.json','input-qa.json',
    'dependency-continuity.json','producer-differences.json','reading-log.jsonl',
    'audit_read.py','verify_inputs.py','assemble_adjudication.py','verify_and_freeze.py','qa.json',
]
HOST=['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md']

def verify_inputs(errors):
    inputs=read(JOB/'input-locks.json')['inputs']
    for r in inputs:
        p=ROOT/r['path']
        if not p.is_file() or p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:
            errors.append('input drift: '+r['path'])
    return len(inputs)

def check():
    errors=[];checks=[]
    def require(ok, label):
        checks.append({'check':label,'passed':bool(ok)})
        if not ok:errors.append(label)
    a=read(JOB/'adjudication.json');p=read(NEW);c=read(NC/'counter-review.json');prior=read(OA/'adjudication.json')
    iq=read(JOB/'input-qa.json');w=read(JOB/'identity-witness.json')
    require(not iq['errors'],'independent local input QA has zero errors')
    errors.extend(pipeline._required_object_keys(a,pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS,label='current A'))
    ids=[r['item_id'] for r in p['item_records']]
    indexed=pipeline._records_by_declared_item_set(a['item_adjudications'],ids,label='A171',errors=errors)
    require(a['schema_version']==1 and a['dossier_type']=='m3-n2-n4-naming-adjudication' and a['stage']=='M3','standard A schema/type/stage')
    require(a['batch_id']==p['batch_id']==c['batch_id'],'exact batch')
    require(a['producer_receipt_id']==c['producer_receipt_id']=='RCP-20261013-6101' and a['review_receipt_id']=='RCP-20261013-6102' and a['candidate_receipt_id']=='RCP-20261013-6103','three receipt reservations bound, not registered')
    require(a['producer_output_sha256']==c['producer_output_sha256']==sha(NEW)=='E8AD159149C849ECAB0800863865AEFAEE3589AF06061CEA672D34796A1995F1','exact E8AD producer')
    require(a['review_output_sha256']==sha(NC/'counter-review.json')=='52A070CB31A8667AFBE8AC1F32BCC6A9117C5FE901C10356EC38F70C77A7D100','exact 52A0 C')
    require(a['subject_sha256']==p['subject_sha256']==c['subject_sha256']=='43C923F0B0C70F4AC4ED584ADC46EEE73FFB4B035BA25E1E220AC3C309827977','exact current subject')
    require(a['input_manifest_sha256']==p['input_manifest_sha256']=='47340B7DBAD046878E307553BE7F60C01440D0C70C5210DC84A7EB6CB93EDC1A','exact inherited manifest')
    require(a['adjudicator_task_id']==w['adjudicator_task_id']==TASK and a['context_policy']==w['context_policy']=='full-context','actual A and full-context')
    require(a['producer_task_id']==p['producer_task_id'] and a['counter_reviewer_task_id']==c['counter_reviewer_task_id'] and len({TASK,a['producer_task_id'],a['counter_reviewer_task_id']})==3,'distinct actual P/C/A')
    firstline=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    require(json.loads(firstline)==w['thread_started_record'] and hashlib.sha256(firstline).hexdigest().upper()==w['thread_started_line_sha256'],'own first thread.started identity witness unchanged')
    require(prior['disposition']==a['prior_attempt']['disposition']=='rework-required' and sha(OA/'adjudication.json')==a['prior_attempt']['adjudication_sha256']=='206E33F43C09DE18CE66B43D6195C94DF006B3B51CAB538E12483F8819F2DF9D','old A and old attempt retained')
    require(a['disposition']=='accepted' and a['registry_receipt_written'] is False,'actual local accepted A, registry not written')
    prior_by_id={x['item_id']:x for x in prior['item_adjudications']}
    targets={'NOM-000036','NOM-000066','NOM-002695'};inherited=[];actual=[]
    table=(JOB/'item-adjudications.md').read_text('utf-8-sig')
    tablelines=[line for line in table.splitlines() if line.startswith('| NOM-')]
    require(len(tablelines)==171,'readable table has171 item entries')
    for pitem in p['item_records']:
        item=pitem['item_id'];i,entry=indexed[item]
        errors.extend(pipeline._required_object_keys(entry,pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,label=item))
        require(entry['item_subject_sha256']==pitem['item_subject_sha256'],item+' exact subject')
        require(entry['selected_rendering_id']==pitem['selected_rendering_id'] and entry['selected_english_main']==pitem['n4_system_review']['canonical_rendering'],item+' current REND and main')
        require(entry['disposition']=='accepted' and entry['reason'] and entry['counter_opinion_disposition'],item+' explicit disposition and readable reasoning')
        require(entry['reason'].replace('|','\\|').replace('\n','<br>') in table,item+' full reasoning appears in readable table')
        require(entry['prior_actual_adjudicator_task_id']==prior['adjudicator_task_id'] and entry['prior_adjudication_sha256']==sha(OA/'adjudication.json'),item+' real prior A attribution')
        if item in targets:
            actual.append(item)
            require(entry['prior_rework_record']==prior_by_id[item] and entry['prior_rework_record']['disposition']=='rework-required',item+' exact historical rework retained')
            require(entry['complete_current_condition']==pitem['actual_uses']['conditional_carrier'] and entry['complete_n3_scope']==pitem['n3_rendering_design']['current_use_scope'],item+' complete current fields carried')
            require(entry['actual_consuming_current']['source_key_sha256']==entry['source_binding_verified']['source_key_sha256']==pitem['actual_uses']['source_key_sha256s'][0],item+' exact direct current source key')
        else:
            inherited.append(item)
            require(entry['inherited_adjudication_record']==prior_by_id[item] and prior_by_id[item]['disposition']=='accepted',item+' entire prior A record verbatim')
            require(entry['inherited_adjudication_record']['reason'] in entry['reason'],item+' full original individual rationale retained')
    require(len(actual)==3 and len(inherited)==168,'three actual reworks and168 inherited')
    require(a['counts']=={'items':171,'accepted':171,'rework-required':0,'unresolved':0,'new_actual_rework_adjudications':3,'inherited_unchanged_prior_A':168},'accurate disposition counts')
    oldmd=(OA/'adjudication.md').read_text('utf-8-sig')
    inherit=(JOB/'inheritance.md').read_text('utf-8-sig')
    start='<!-- BEGIN COMPLETE VERBATIM PRIOR A READABLE RULING -->\n'
    end='\n<!-- END COMPLETE VERBATIM PRIOR A READABLE RULING -->\n'
    require(inherit.split(start,1)[1].rsplit(end,1)[0]==oldmd,'complete old readable ruling preserved exactly')
    input_count=verify_inputs(errors)
    for name in OUTPUTS:
        if name=='qa.json':continue
        f=JOB/name
        require(f.is_file() and f.resolve().parent==JOB.resolve(),'job-only output exists: '+name)
    return {'schema_version':1,'adjudicator_task_id':TASK,'scope':'local standard A / identities / exact chain / inheritance / complete carriers / byte continuity only','formal_acceptance_validator_run':False,'formal_guard_run':False,'registry_write_performed':False,'errors':errors,'status':'passed' if not errors else 'failed','checks':checks,'counts':{'standard_item_adjudications':len(indexed),'actual_reworks':len(actual),'inherited_unchanged':len(inherited),'input_files_rechecked':input_count,'input_checks':len(iq['checks']),'local_A_checks':len(checks)},'producer_sha256':sha(NEW),'review_sha256':sha(NC/'counter-review.json'),'adjudication_sha256':sha(JOB/'adjudication.json'),'limits':'No fabricated receipt or M2 guard was used. Project delivery verification and formal M3 acceptance remain separate.'}

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--check'
    if mode=='--verify-frozen':
        locks=read(JOB/'output-locks.json');errors=[]
        for row in locks['outputs']:
            f=JOB/row['path']
            if not f.is_file() or f.stat().st_size!=row['bytes'] or sha(f)!=row['sha256']:errors.append('output drift '+row['path'])
        n=verify_inputs(errors)
        print(json.dumps({'read_only':True,'errors':errors,'outputs':len(locks['outputs']),'inputs':n,'adjudication_sha256':sha(JOB/'adjudication.json'),'output_lock_sha256':sha(JOB/'output-locks.json')},ensure_ascii=False,indent=2))
        sys.exit(1 if errors else 0)
    if mode not in ['--check','--freeze']:raise ValueError('Unknown mode')
    if (JOB/'output-locks.json').exists():raise RuntimeError('Frozen; use --verify-frozen')
    qa=check()
    (JOB/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if qa['errors']:
        print(json.dumps({'errors':qa['errors']},ensure_ascii=False,indent=2));sys.exit(1)
    if mode=='--freeze':
        records=[{'path':name,'sha256':sha(JOB/name),'bytes':(JOB/name).stat().st_size} for name in OUTPUTS]
        lock={'schema_version':1,'adjudicator_task_id':TASK,'stage':'M3','batch_id':'M3-N2N4-20261011-ABILITIES','attempt':'rework-01-20261013','status':'frozen','disposition':'accepted','candidate_receipt_id':'RCP-20261013-6103','registry_receipt_written':False,'producer_receipt_id':'RCP-20261013-6101','review_receipt_id':'RCP-20261013-6102','producer_output_sha256':sha(NEW),'review_output_sha256':sha(NC/'counter-review.json'),'subject_sha256':read(NEW)['subject_sha256'],'adjudication_sha256':sha(JOB/'adjudication.json'),'frozen_at':datetime.now(timezone.utc).isoformat(),'outputs':records,'host_files_excluded':HOST,'limits':'Only this accurate E8AD/52A0 chain; old attempt remains rework-required. No formal registry, installation or project M3 acceptance. This lock excludes itself.'}
        (JOB/'output-locks.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'mode':mode,'status':qa['status'],'errors':qa['errors'],'counts':qa['counts'],'adjudication_sha256':qa['adjudication_sha256'],'output_lock_sha256':sha(JOB/'output-locks.json') if mode=='--freeze' else None},ensure_ascii=False,indent=2))
