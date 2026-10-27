import sys
sys.dont_write_bytecode=True
import json, hashlib
from datetime import datetime, timezone
from inspect_inputs import ROOT, JOB, NEW, A_DIR, digest, read
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline

if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists; no rewrite authorized.')
p=read(NEW);c=read(JOB/'counter-review.json');a=read(A_DIR/'adjudication.json');errors=[]
def require(ok,label):
    if not ok:errors.append(label)
errors.extend(pipeline._required_object_keys(c,pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS,label='C standard review'))
ids=[r['item_id'] for r in p['item_records']]
indexed=pipeline._records_by_declared_item_set(c.get('item_reviews'),ids,label='C item_reviews',errors=errors)
expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':'RCP-20261013-6101','producer_output_sha256':digest(NEW),'subject_sha256':p['subject_sha256'],'input_manifest_sha256':p['input_manifest_sha256'],'reviewer_task_id':'01a1347b-1f41-71b2-a1dd-f93e16398796','context_policy':'isolated-context'}
for k,v in expected.items():require(c.get(k)==v,'C root '+k)
admap={r['item_id']:r for r in a['item_adjudications']};targets={'NOM-000036','NOM-000066','NOM-002695'}
table=(JOB/'item-assessment.md').read_text(encoding='utf-8').splitlines()
for x in p['item_records']:
    item=x['item_id'];i,row=indexed[item]
    errors.extend(pipeline._required_object_keys(row,pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=item))
    require(row['item_subject_sha256']==x['item_subject_sha256'],item+' subject')
    require(row['recommendation'] in {'accepted','rework-required','unresolved'},item+' recommendation enum')
    require(row['selected_rendering_id']==x['selected_rendering_id'],item+' rendering')
    if item not in targets:require(row['inherited_adjudication_record']==admap[item],item+' complete original A record')
    line=int(row['readable_review_ref'].split(':')[-1]);require(row['reason'].replace('|','&#124;') in table[line-1],item+' readable exact reason')
require(c['counts']['items']==len(indexed)==171,'171 exact reviews')
require(sum('inherited_adjudication_record' in r for r in c['item_reviews'])==168,'168 explicit inherited judgments')
require(sum('actual_consuming_current' in r for r in c['item_reviews'])==3,'3 real rework reviews with consumption pointers')
inherited=(JOB/'inheritance.md').read_text(encoding='utf-8').split('<!-- BEGIN EXACT OLD A TEXT -->\n',1)[1].rsplit('\n<!-- END EXACT OLD A TEXT -->',1)[0]
require(inherited==(A_DIR/'adjudication.md').read_text(encoding='utf-8'),'complete original A common/special text verbatim with attribution')
inputqa=read(JOB/'input-qa.json');require(not inputqa['errors'],'input QA no errors')
# Recheck locked inputs once at freeze, without rerunning completed literary checks or the M2 guard.
for f in read(JOB/'input-locks.json')['inputs']:
    path=ROOT/f['path'];require(path.is_file() and digest(path)==f['sha256'],'freeze input stability '+f['path'])
qa={'schema_version':1,'reviewer_task_id':c['reviewer_task_id'],'producer_sha256':digest(NEW),'subject_sha256':c['subject_sha256'],'errors':errors,'checks':{'existing_pipeline_required_keys':True,'existing_pipeline_exact_item_set':True,'171_exact_item_subjects':True,'171_readable_reasons_equal_JSON':True,'168_complete_inherited_A_records_equal':True,'full_common_and_special_old_A_text_equal':True,'input_locks_rechecked_at_freeze':len(read(JOB/'input-locks.json')['inputs']),'input_structural_checks':len(inputqa['checks']),'actual_current_table_and_carrier_checks':'input-qa.json','acceptance_validator_invoked':False,'new_M2_guard_executed':False,'receipt_registry_modified':False,'current_adjudication_created':False},'limit':'C-local QA only; formal acceptance needs actual independent A and applicable formal validation.'}
(JOB/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if errors:
    print(json.dumps(errors,ensure_ascii=False,indent=2));raise SystemExit(1)
names=['review.md','counter-review.json','item-assessment.md','reading-scope.md','inheritance.md','identity-witness.json','input-locks.json','input-qa.json','qa.json','dependency-continuity.json','producer-differences.json','reading-log.jsonl','inspect_inputs.py','verify_inputs.py','assemble_review.py','verify_and_freeze.py']
outputs=[{'path':name,'sha256':digest(JOB/name),'bytes':(JOB/name).stat().st_size} for name in names]
lock={'schema_version':1,'reviewer_task_id':c['reviewer_task_id'],'stage':'M3','batch_id':c['batch_id'],'status':'completed-independent-counter-review-frozen; recommendation only, actual A pending','candidate_receipt_id':'RCP-20261013-6102','producer_receipt_id':'RCP-20261013-6101','producer_output_sha256':digest(NEW),'subject_sha256':c['subject_sha256'],'counter_review_sha256':digest(JOB/'counter-review.json'),'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),'outputs':outputs,'host_files_excluded':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'],'limits':'No future bytes signed; no A/registry write or formal acceptance.'}
(JOB/'output-locks.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
require(all(digest(JOB/f['path'])==f['sha256'] for f in outputs),'freeze readback')
if errors:raise SystemExit(json.dumps(errors))
print(json.dumps({'errors':errors,'counter_review_sha256':digest(JOB/'counter-review.json'),'output_lock_sha256':digest(JOB/'output-locks.json'),'outputs':len(outputs)},indent=2))
