"""One-time freeze in this job. Run only after literary self-review and bounded QA."""
from pathlib import Path
import json, hashlib, subprocess, sys
from datetime import datetime, timezone

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
TASK='01a11652-5c23-7d73-b7ff-16949dd04e99'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def local_record(p):
    b=p.read_bytes()
    return {'path':p.relative_to(JOB).as_posix(),'sha256':sha(b),'bytes':len(b)}
assert not (JOB/'handoff-locks.json').exists(), 'already frozen'
run=subprocess.run([sys.executable,str(JOB/'verify_rework.py')],cwd=JOB,capture_output=True,text=True,encoding='utf-8',check=True)
qa=json.loads(run.stdout);assert qa['status']=='passed'
(JOB/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
first=(JOB/'stdout.jsonl').open('rb').readline()
event=json.loads(first);assert event['type']=='thread.started' and event['thread_id']==TASK
payload=json.loads((JOB/'replacement-payload.json').read_text('utf-8'))
audit=json.loads((JOB/'input-audit.json').read_text('utf-8'))
tc=next(x for x in audit['files'] if x['path'].endswith('m3-techniques-changzun-counters-20261007-cg/job-01/handoff-locks.json'))
excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
outputs=[]
for p in sorted(JOB.rglob('*')):
    if not p.is_file() or p.name in excluded or p.name.startswith('request.json.') or '__pycache__' in p.parts:continue
    outputs.append(local_record(p))
data={
 'artifact_type':'bounded M3 allusions R1-R8 literary rework producer handoff',
 'producer_task_id':TASK,'role':'producer','stage':'M3','context_policy':'full-context',
 'identity_source':{'path':'stdout.jsonl','selector':'first thread.started only','event':event,'first_line_bytes_sha256':sha(first),'includes_line_terminator':True,'host_log_not_frozen':True},
 'status':'completed','frozen':True,'accepted':False,'formal_acceptance':False,
 'frozen_at':datetime.now(timezone.utc).isoformat(),'repository_root':ROOT.as_posix(),'job_directory':JOB.as_posix(),
 'path_base':'outputs relative to this job; source paths in audit/payload relative to repository_root',
 'input_manifest':local_record(JOB/'input-audit.json'),
 'direct_chain':{
  'original_producer':{'task_id':'01a115a4-fd1f-7822-9ec7-bed4fe7859a0','directory':'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01','handoff_sha256':'B3CA4069DAE8939323421FA475A0D9CA5C947042B008BA750FEF2942BDBF8F5F'},
  'original_counter':{'task_id':'01a115fc-be35-7ab1-b0e9-11b6d1fc6264','directory':'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-02','handoff_sha256':'E04A3DE78B17E953EBD6C6FF38639368376BB2BF0BFACDBACBEC642C3FEC5119','producer_relative_paths_resolved_against':'reviewed_producer.directory'},
  'local_issue_adjudication':{'task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','path':'data/nomenclature/batches/attempts/M3-allusions-20261007-local-issues/adjudication.md','sha256':'728C19DF0E5434696D97FA266F8F9A29E22EBAEA0654A0B0C49A499685066FE1','limit':'R1-R8 only; no whole-package A or acceptance of these new bytes'}},
 'adjacent_frozen_interface':{'producer_task_id':'01a11600-c1a8-7021-beb5-2532c12b1479','producer_handoff_sha256':'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3','counter_task_id':'01a11632-d628-74a0-9637-ec56e528431c','counter_handoff':tc,'scope':'875/FORM-000011 and exact 1230 surface interface only; no other technique C rework; CN-037/038 are new proposals not retroactively reviewed'},
 'source_locks':audit['source_locks'],
 'scope':{'issues':['R1','R2','R3','R4','R5','R6','R7','R8'],'package_row_replacements':36,'adjacent_interface_row_proposals':2,'changed_payload_total':len(payload['changes']),'original_package_items_inherited':174,'original_forms_inherited':6,'new_form_registration':0,'sea_sun_interface':{'875_FORM000011_生':9,'3283_升':1},'whole_packages_reworked':False},
 'effective_literary_output':{'reasoning':'rework.md','exact_payload':local_record(JOB/'replacement-payload.json'),'readable_old_new':'payload-diff.md','composite_views_manifest':'effective-views.json','scope_of_original_first_person':'Original P only; new replacements belong to this task. Unchanged reading/history not re-signed.','formal_subject_sha256_not_created':True},
 'reading_limits':{'complete_new_reading':['AGENTS.md','host-supplied current execution entry','local A','old C counter-review/external-review/usage-introduction'],'targeted_new_reading':['old C item/usage R1-R8','direct P related N3/N4/N2','frozen neighboring P/C 875 interface','297 paragraph/heading records in source-evidence.json','E01 PDF44-48 text, visual44/46'],'inherited_unmodified_full_package_reading':'Original P 1319 unique source documents and original C own actual scope remain attributed to those tasks; this task does not claim whole-package rereading.','mechanical_hash_checks_not_reading':True,'new_online_accesses':0},
 'necessary_downstream_limits':['New independent real bilingual C must read this exact P and payload, then qualified real A; no P/C/A role folding','1344 魂飞破散 local English remains bound to current source; formal Chinese attachment and any changed projection require their independent chain and actual rebind','670 仙逆 source doubt remains with separate Chinese work; no speculative source repair or future Chinese accepted','CN-037/038 must be considered against frozen adjacent P/C; old locks unchanged; no automatic adjacent merge','Root alone handles formal tables, actual subject projection, receipts and standard M3 QA; this is not M3 acceptance'],
 'checks':local_record(JOB/'qa.json'),
 'outputs':outputs,
 'excluded_from_freeze':['host-owned prompt.txt, request.json and its tmp variants, stdout.jsonl, stderr.log, result.md','runtime __pycache__','handoff-locks.json self hash is returned to host, not embedded recursively'],
 'constraints':{'writes_only_this_job':True,'root_tables_changed':False,'inputs_or_old_locks_edited':False,'host_owned_files_edited':False,'helpers_spawned':0,'formal_ids_assigned':False,'C_or_A_signed':False,'existing_English_novel_or_platform_catalogue_used':False,'pilot_or_full_translation':False,'publish_push_or_remote_creation':False},
 'stop_after_freeze':True
}
p=JOB/'handoff-locks.json'
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'handoff_sha256':sha(p.read_bytes()),'outputs':len(outputs),'producer_task_id':TASK,'status':'frozen-for-independent-counter-review','qa':qa['status']},ensure_ascii=False))
