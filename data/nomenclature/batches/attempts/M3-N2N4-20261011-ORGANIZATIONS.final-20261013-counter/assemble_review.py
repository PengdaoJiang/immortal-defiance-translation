"""Reproduce this C's formatting/locks from authored judgments; never edits project inputs."""
import sys
sys.dont_write_bytecode=True
import json,csv,hashlib,collections
from pathlib import Path
import review_tools as t
import inspect_current as c
import remaining_chain as rc
sys.path.insert(0,str(t.ROOT/'scripts'))
import novel_pipeline as pipeline

TASK='01a1344d-3570-7331-891b-3550333ecef8'
EXPECTED='61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58'
SUBJECT='B8840F5A4F1B1EB8AFAA9BA4990DD736FCBF5480979E778E503E233DEFC04CC0'
MANIFEST='B521F294E30BBE999C4DA709F43F15A1362A99AAB76A7ED6E9D987B866DD210E'
PR='build/native-construction/m3-p-names-titles-20261013/final-standard-organizations-v8-20261013/'
errors=[];locks={};checks=[]
def write(name,data):
 (t.JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def check(name,ok,detail=None):
 checks.append({'check':name,'passed':bool(ok),'detail':detail})
 if not ok:errors.append(name)
def lock(path,expected=None,purpose='review input'):
 try:
  p=t.resolve(path);actual=t.sha(p);rp=p.relative_to(t.ROOT).as_posix()
  k=(path,expected or actual)
  row={'path':path,'resolved_path':rp,'sha256':actual,'expected_sha256':expected or actual,'bytes':p.stat().st_size,'purpose':purpose,'matches':actual==(expected or actual).upper()}
  locks[k]=row
  if not row['matches']:errors.append('input drift: '+path)
  return row
 except Exception as ex:
  locks[(path,expected or '')]={'path':path,'expected_sha256':expected,'purpose':purpose,'matches':False,'error':str(ex)}
  errors.append('input unavailable: '+path)

def main():
 p=t.P
 first=json.loads((t.JOB/'stdout.jsonl').open(encoding='utf8').readline())
 check('identity_from_first_thread_started',first.get('type')=='thread.started' and first.get('thread_id')==TASK,first)
 check('different_from_frozen_P',p.get('producer_task_id')!=TASK,{'producer_task_id':p.get('producer_task_id'),'counter_reviewer_task_id':TASK})
 lock(t.PP,EXPECTED,'exact signed final P under review')
 for name,sha in [('output-locks.json','089A9DC0573195C15817E80B2F49D3DFF3F627110AE004DE345E7F3CFCE66AE2'),('producer-confirmation.md','9F1F9F914CAD7409E2D6AEDB21BE355C42972ADB0D7AD396390F868BDD162EE0'),('input-locks.json','69C5BAA3F7AB865BDA870DA629CD5656CC938C8E8EFA55D85AACDC290D37A2A4')]:
  lock(PR+name,sha,'original P confirmation lock')
 for name in ['input-locks.json','output-locks.json']:
  obj=json.loads(t.resolve(PR+name).read_text(encoding='utf8'))
  for entry in obj.get('files',[]):
   lock(entry['path'],entry['sha256'],'original P '+name+' member; read/byte verification distinguished in reading-boundary')
 for a in p['attachments']:
  lock(a['candidate_local_path'],a['sha256'],'final P attachment: '+a['formal_target_path'])
 a=p['complete_literary_evidence_archive'];lock(a['candidate_local_path'],a['sha256'],'effective evidence archive index')
 events=[json.loads(s) for s in (t.JOB/'reading-events.jsonl').read_text(encoding='utf8').splitlines()]
 for e in events:
  lock(e['resolved_path'],e['sha256'],'actually displayed reading event; mode/range retained')
 for path in rc.paths:lock(path,purpose='full effective C attachment read via exact leaves and verified reuse')
 for path in ['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py']:
  lock(path,purpose='governance or applicable local format QA implementation')
 lock('build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','immutable generated critical source; specific windows only')
 lock('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','specific 17 paragraphs for new P proposal')
 # All direct P-supplied source/selection/overlay locks in the exact package;
 # no obligation to read unrelated files merely because they share the 4850-file archive.
 for ptr,obj in iter_dicts(p['item_records']):
  for pk,hk in [('path','sha256'),('source_path','source_sha256'),('P_path','P_sha256'),('C_group_path','C_group_sha256'),('A_path','A_sha256'),('effective_package_A_path','effective_package_A_sha256')]:
   path=obj.get(pk);sh=obj.get(hk)
   if isinstance(path,str) and isinstance(sh,str) and len(sh)==64 and '/' in path:
    lock(path,sh,'direct frozen P dependency '+ptr)
 manifest=json.loads(t.resolve(c.assets['input-manifest.json']['candidate_local_path']).read_text(encoding='utf8'))
 check('input_manifest_canonical_hash',pipeline.canonical_payload_sha256(manifest)==MANIFEST)
 check('manifest_item_M2_fingerprints_match_frozen_P',manifest['item_inputs']==[{'item_id':x['item_id'],'m2_item_subject_sha256':x['m2_item_subject_sha256']} for x in p['item_records']])
 check('batch_subject_recombined_from_exact_P_item_subjects',pipeline.canonical_payload_sha256([{'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256']} for x in p['item_records']])==SUBJECT)
 authored=list(csv.DictReader((t.JOB/'authored-item-reasons.tsv').open(encoding='utf8'),delimiter='\t'))
 reasons={f"NOM-{int(x['item_number']):06}":x['reason'] for x in authored}
 ids=[x['item_id'] for x in p['item_records']]
 check('248_authored_distinct_item_opinions',len(authored)==248 and len(reasons)==248 and set(reasons)==set(ids))
 check('substantive_reasons_are_distinct',len(set(reasons.values()))==248)
 reviews=[]
 for i,x in enumerate(p['item_records']):
  q=x['exact_current_projection'];sel=q['selection']
  rend=[r for r in q['rendering_candidates'] if r['rendering_id']==sel['rendering_id']]
  check('selected_RENDERING/'+x['item_id'],len(rend)==1 and rend[0]['english_form']==sel['english_main'])
  chain=x['effective_inherited_literary_chain'];hp=chain.get('historical_predecessor',chain)
  review={
   'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],
   'recommendation':'accepted','reason':reasons[x['item_id']],
   'chinese_form':q['item']['zh_form'],'current_english_main':sel['english_main'],
   'selected_rendering_id':sel['rendering_id'],'strategy_reviewed':rend[0]['strategy'],
   'owner_reviewed':q['promotion']['owner_id'],
   'exact_current_projection_pointer':f'/item_records/{i}/exact_current_projection',
   'full_effective_chain_pointer':f'/item_records/{i}/effective_inherited_literary_chain',
   'current_actual_use_pointer':f'/item_records/{i}/actual_uses',
   'complete_handoff_attachment_line_1_based':i+1,
   'inherited_A':{k:hp.get(k) for k in ['effective_package_A_id','effective_package_A_path','effective_package_A_sha256','effective_local_overlay_id','effective_local_overlay_kind']},
   'inherited_conditions_disposition':'Retain the exact effective local conditions and source/voice bounds in the referenced P/C/A and signed P; superseded raw/before values remain history. This C recommendation does not grant A acceptance.',
   'new_choice_disposition':('Independently support this scoped new P proposal, with six source components and the 17-paragraph Chinese window; old Five Phases A is historical.' if x['item_id']=='NOM-001897' else 'Inherit unchanged valid literary choices through their effective successors; independently support the exact current P strategy and carrier representation within the item-specific reason.'),
  }
  reviews.append(review)
 review={
  'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-20261011-ORGANIZATIONS',
  'producer_receipt_id':'RCP-20261013-6031','producer_output_sha256':EXPECTED,'subject_sha256':SUBJECT,
  'input_manifest_sha256':MANIFEST,'counter_reviewer_task_id':TASK,'role':'counter-reviewer','context_policy':'isolated-context',
  'status':'completed','recommendation':'accepted','recommendation_counts':{'accepted':248,'rework-required':0,'unresolved':0},
  'acceptance_limit':'Independent C recommendation only, on exact P 61FFC167…; no adjudication, registry entry, future candidate signature or PROJECT/M3 acceptance.',
  'report':'review.md','reading_boundary':'reading-boundary.json','input_locks':'input-locks.json',
  'item_reviews':reviews,
 }
 # Apply the repository's existing key and membership validators to a standalone C;
 # do not synthesize missing registry rows to invoke an acceptance-chain guard.
 errors.extend(pipeline._required_object_keys(review,pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS,label='counter-review'))
 indexed=pipeline._records_by_declared_item_set(review['item_reviews'],ids,label='item_reviews',errors=errors)
 for item_id,(i,r) in indexed.items():
  errors.extend(pipeline._required_object_keys(r,pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=item_id))
  if r['item_subject_sha256']!=p['item_records'][i]['item_subject_sha256']:errors.append('review subject mismatch '+item_id)
  if r['recommendation'] not in {'accepted','rework-required','unresolved'}:errors.append('invalid recommendation '+item_id)
 write('counter-review.json',review)
 with (t.JOB/'item-opinions.tsv').open('w',encoding='utf8',newline='') as f:
  fields=['item_id','item_subject_sha256','chinese_form','current_english_main','selected_rendering_id','strategy_reviewed','recommendation','reason','exact_current_projection_pointer','complete_handoff_attachment_line_1_based']
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(reviews)
 write('identity.json',{'counter_reviewer_task_id':TASK,'identity_source':'stdout.jsonl first thread.started record','source_event':first,'producer_task_id_in_exact_P':p.get('producer_task_id'),'context_policy':'isolated-context','producer_receipt_id':'RCP-20261013-6031','C_receipt_reserved_only':'RCP-20261013-6032','A_receipt_reserved_only':'RCP-20261013-6033','registry_written':False,'adjudicator_role':False})
 write('input-locks.json',{'task_id':TASK,'batch_id':review['batch_id'],'producer_sha256':EXPECTED,'subject_sha256':SUBJECT,'input_manifest_sha256':MANIFEST,'files':list(locks.values()),'count':len(locks),'meaning':'Hash/open verification is distinct from literary reading; reading-boundary records the actual read and inherited scopes.'})
 write('format-qa.json',{'task_id':TASK,'scope':'Standalone exact-P counter-review format, linkage and locks; not a full M3 acceptance/registry/M2 guard','pipeline_sha256':t.sha(t.ROOT/'scripts/novel_pipeline.py'),'errors':errors,'checks':checks,'input_lock_count':len(locks),'failed_locks':[r for r in locks.values() if not r.get('matches')],'counts':review['recommendation_counts'],'formal_registry_modified':False,'original_P_modified':False})
 print(json.dumps({'items':len(reviews),'input_locks':len(locks),'errors':errors,'failed_locks':[r for r in locks.values() if not r.get('matches')]},ensure_ascii=False,indent=2))
def iter_dicts(v,p=''):
 if isinstance(v,dict):
  yield p,v
  for k,x in v.items():yield from iter_dicts(x,p+'/'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from iter_dicts(x,p+'/'+str(i))
if __name__=='__main__':main()
