"""Freeze this job once, after all authored decisions and checks are complete."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import re

JOB=Path(__file__).resolve().parent
ROOT=Path(r'.')
ME='01a12964-d54c-73f1-9418-96b9658e0e83'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert JOB==Path.cwd().resolve()
assert not (JOB/'handoff-locks.json').exists(),'Already frozen; stop.'
audit=readj(JOB/'input-audit.json');scope=readj(JOB/'scope-dispositions.json');reading=readj(JOB/'reading-scope.json')
assert readj(JOB/'preflight.json')['status']=='passed-bounded-preflight'
assert audit['all_checks_passed'] and scope['scope_count']==174 and len(scope['usage'])==151
assert len({d['item_id'] for d in scope['items']})==174
assert {d['unit_id'] for d in scope['usage']}=={f'U{i:03}' for i in range(1,152)}
assert len(re.findall(r'^\| NOM-\d{6} \|',(JOB/'item-adjudication.md').read_text(encoding='utf-8'),re.M))==174
assert len(re.findall(r'^## U\d{3} ·',(JOB/'usage-adjudication.md').read_text(encoding='utf-8'),re.M))==151
for d in audit['checks']:
 assert sha((ROOT/d['path']).read_bytes())==d['sha256'],('Input changed since audit',d['path'])
cn=ROOT/'build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01'
cq=ROOT/'build/cli-construction/m3-four-local-successor-counters-20261007-cq/job-03'
pd=readj(cn/'replacement-payload.json')['changes'];cd=readj(cq/'delta-review.json')['decisions']
cmd=(cq/'delta-review.md').read_text(encoding='utf-8-sig')
for a,b in zip(pd,cd):
 assert a['change_id']==b['change_id']
 assert sha(a['old'].encode('utf-8'))==b['old_sha256']
 assert sha(a['new'].encode('utf-8'))==b['new_sha256']
 assert b['rationale'] in cmd
 assert b['new_replacement_authored_by_counter'] is False
first=(JOB/'stdout.jsonl').read_bytes().splitlines(keepends=True)[0]
assert json.loads(first)=={'type':'thread.started','thread_id':ME}
assert all(v['thread_id']!=ME for k,v in audit['identity_first_events'].items() if k!='A')
names=['adjudication.md','group-adjudication.md','item-adjudication.md','usage-adjudication.md',
 'scope-dispositions.json','reading-scope.json','input-audit.json','preflight.json','decision-groups.tsv',
 'source-read-focused.jsonl','source-read-recitation.jsonl','source-read-soul1.jsonl','source-read-soul2.jsonl','source-read-soul3.jsonl',
 'source_read.py','assemble_adjudication.py','freeze_handoff.py']
outputs=[]
for name in names:
 p=JOB/name;raw=p.read_bytes();assert raw
 role='readable literary adjudication' if name.endswith('.md') else 'scope, source selection, audit or reproducibility support'
 outputs.append({'path':name,'sha256':sha(raw),'bytes':len(raw),'role':role})
handoff={
 'artifact_type':'M3 174-item allusions package independent final adjudication; exact unadjudicated remainder plus inherited prior dispositions',
 'adjudicator_task_id':ME,'role':'adjudicator','stage':'M3','context_policy':'full-context',
 'identity_source':{'path':'stdout.jsonl','selector':'first thread.started only','event':json.loads(first),
  'first_line_bytes_sha256':sha(first),'whole_host_log_not_frozen':True},
 'status':'frozen-literary-adjudication','literary_disposition':'adopt all not-previously-adjudicated effective conclusions and uses within explicit limits; inherit exact prior A portions without re-signing',
 'new_rework_items':[],'frozen':True,'formal_acceptance':False,'M3_project_accepted':False,
 'frozen_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
 'repository_root':ROOT.as_posix(),'job_directory':JOB.as_posix(),'path_base':'outputs relative to this job; input-audit paths relative to repository root',
 'scope':{'active_items':174,'kind_counts':audit['kind_counts'],'item_ids':[d['item_id'] for d in scope['items']],
  'registered_forms':6,'explicit_usage_units':151,'source_groups':24,'adjudication_groups':29,
  'actual_uses':'all actual-use claims, exclusions, short forms, variants and exceptions in the exact effective N4 and original complete C; CN changes inherited as stated',
  'whole_package_literary_adjudication_complete':True,'main_task_action':'check scope, versions and adjoining interfaces, archive with original identities and conduct controlled formal assembly/QA; do not repeat whole-package literary adjudication'},
 'direct_p_c_identities':{k:v['thread_id'] for k,v in audit['identity_first_events'].items() if k!='A'},
 'prior_adjudicator_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
 'prior_dispositions':[d for d in audit['checks'] if d['path'].startswith('data/nomenclature/batches/attempts/')],
 'inheritance_boundaries':{'CN_001_through_036':'exact adopted package differences only; unchanged portions are governed by this remaining-scope A when not previously judged',
  'CN_037_038':'exact already-adjudicated adjacent 875/3283 surface and use-rule interface; never whole adjacent row or package',
  '1344':'restricted Chinese surface/use attachment to NOM-002009, retain 破 and original responsibility; not installed',
  '670':'inherited single-character container correction and exact referent/C-correction limits; not book title or new infant owner; not installed',
  'receipt_contract':'No new formal receipt or scope ID allocated; never give an already-adjudicated formal C a second downstream A; preserve old receipt chain and exact scopes.'},
 'source_locks':{k:v for k,v in audit['source_locks'].items() if k in ['build/zh-critical.txt','data/editorial/m2-chinese-nomenclature-snapshot.json']},
 'chinese_projection_sha256':audit['chinese_projection_sha256'],'uninstalled_chinese_revisions_not_claimed_installed':True,
 'reading':{'manifest':'reading-scope.json','complete_effective_P_and_C_literary_text':True,
  'original_P_via_effective_plus_all_old_replacement_lines':True,'original_C_all_174_items_and_151_units':True,
  'own_unique_source_documents':reading['own_unique_source_documents'],'old_P_1319_and_M2_144_not_resigned':True,
  'new_external_accesses':0,'new_original_external_extractions':0},
 'checks':{'bounded_preflight':'preflight.json','full_input_audit':'input-audit.json','locked_outputs_checked':audit['locked_outputs_checked'],
  'all_three_effective_views_reconstructed':True,'CN_C_rationales_equal_completely_read_delta_table':True,
  'formal_pipeline_QA_performed':False,'future_subject_or_projection_presigned':False},
 'input_manifest':{'path':'input-audit.json','sha256':sha((JOB/'input-audit.json').read_bytes())},
 'outputs':outputs,
 'excluded_from_freeze':['host-owned prompt.txt, request.json and its .tmp variants, stdout.jsonl, stderr.log, result.md','handoff self hash returned separately'],
 'constraints':{'writes_only_current_job':True,'old_inputs_or_frozen_outputs_edited':False,'formal_tables_receipts_source_or_pipeline_edited':False,
  'helpers_spawned':0,'existing_english_novel_or_platform_catalogue_used':False,'M4_TP5_pilot_full_translation_or_publish':False},
 'stop_after_freeze':True,
}
raw=(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
(JOB/'handoff-locks.json').write_bytes(raw)
print(json.dumps({'frozen':True,'handoff_sha256':sha(raw),'outputs':len(outputs),'task_id':ME,'new_rework_count':0,'formal_acceptance':False}))
