"""Local C evidence packaging only; never edits project inputs or host files.

prepare refreshes input-locks and finite delivery checks while this draft is open.
freeze verifies those bytes, then writes handoff-locks.json as its final mutation.
Both modes refuse to run after that lock exists.
"""
from pathlib import Path
from datetime import datetime, timezone
import json, sys, re
from review_tools import HERE, ROOT, LAYERS, read, record, sha

TASK = '01a11617-3144-7942-ac64-85f15ffa55a8'
PRODUCER = '01a115c3-0f75-7fb3-a57e-05db8cc4f29f'
EXPECTED = '8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD'
LOCK = HERE/'handoff-locks.json'
DELIVERABLES = [
 'counter-review.md', 'review-index.md', 'additional-uses.md', 'sources-review.md',
 'handoff.md', 'reading-progress.md', 'input-locks.json', 'input-verification.json',
 'reading-scope.json', 'chinese-context-read.jsonl', 'direct-read-log.jsonl',
 'qa-reproduction.json', 'review-qa.json', 'delivery-qa.json',
 'review_tools.py', 'assemble_review_index.py', 'finalize_review.py',
]

def dump(name, obj):
 p=HERE/name
 assert p.parent==HERE and not LOCK.exists()
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def load(name): return json.loads(read(HERE/name))

def verify_record(x):
 p=Path(x['path']); actual=record(p)
 assert actual['sha256']==x['sha256'], f'Input changed: {p}'
 if 'bytes' in x: assert actual['bytes']==x['bytes'],str(p)
 return actual

def main():
 assert not LOCK.exists(),'Frozen: stop; no rewriting.'
 mode=sys.argv[1]
 assert mode in ('prepare','freeze')
 iv=load('input-verification.json')
 direct=verify_record(iv['direct_handoff'])
 assert direct['sha256']==EXPECTED
 assert iv['identity_events']['C']=={'type':'thread.started','thread_id':TASK}
 assert iv['identity_events']['BS']['thread_id']==PRODUCER
 with (HERE/'stdout.jsonl').open(encoding='utf-8-sig') as f:
  assert json.loads(f.readline())==iv['identity_events']['C']

 if mode=='prepare':
  inputs={direct['path']:{**direct,'basis':['direct P handoff, exact commissioned lock']}}
  def add(x,basis):
   actual=verify_record(x)
   entry=inputs.setdefault(actual['path'],{**actual,'basis':[]})
   if basis not in entry['basis']:entry['basis'].append(basis)
  for x in iv['verified_inputs']: add(x,'direct P subordinate fixed input/output lock')
  direct_logs=[json.loads(s) for s in read(HERE/'direct-read-log.jsonl').splitlines()]
  for x in direct_logs:
   add(x,'direct limited dependency read; actual extent in direct-read-log and sources-review')
  for p,basis in [
   (ROOT/'AGENTS.md','current instruction, full read'),
   (ROOT/'data/governance/schema.md','receipt contract, full read; no formal receipt written'),
   (Path(r'[local-profile]\.codex\skills\pdf\SKILL.md'),'PDF skill, full read'),
  ]: add(record(p),basis)
  qa=load('qa-reproduction.json')
  # Current source files are only hash comparisons here, not a new full reading.
  for source_name in ['zh-critical.txt','paragraphs.jsonl','m2-chinese-nomenclature-snapshot.json']:
   fixed=LAYERS['W']/'inputs'/source_name
   current={'zh-critical.txt':ROOT/'build/zh-critical.txt',
    'paragraphs.jsonl':ROOT/'build/manifests/paragraphs.jsonl',
    'm2-chinese-nomenclature-snapshot.json':ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'}[source_name]
   assert sha(current)==sha(fixed)
   add(record(current),'current source hash matches reviewed fixed input; not a full reread')
  full={x['path'] for x in iv['literary_files']}
  for p,x in inputs.items():
   if p in full:x['reading_scope']='full literary text, all nine files; nine-file read statement in counter-review'
   elif p.endswith('place-forms.tsv'):x['reading_scope']='full 55-form table'
   elif any(p.endswith(n) for n in ['m2-other-kind-form-place-excerpts.json','m2-place-700-excerpts.json','place-m2-655-and-donglin-interface.json']):
    x['reading_scope']='full supplied bounded excerpt; not whole upstream original'
   elif p in {d['path'] for d in direct_logs}:
    x['reading_scope']='limited requested sections/pages; requests may include truncated broad displays; counter-review and sources-review state actual use'
   else:x['reading_scope']='locking/limited inspection or inherited only; no full reading inferred from hashing'
  body={
   'artifact':'independent C input locks','counter_task_id':TASK,'direct_producer_task_id':PRODUCER,
   'direct_handoff':direct,'inputs':list(inputs.values()),
   'identity':{'event':iv['identity_events']['C'],'source':str(HERE/'stdout.jsonl'),
    'host_stream_not_hashed_or_modified':True,'historical_producer_events':{k:v for k,v in iv['identity_events'].items() if k!='C'}},
   'semantic_versions':{
    'critical_sha256':sha(LAYERS['W']/'inputs/zh-critical.txt'),
    'paragraphs_sha256':sha(LAYERS['W']/'inputs/paragraphs.jsonl'),
    'm2_sha256':sha(LAYERS['W']/'inputs/m2-chinese-nomenclature-snapshot.json'),
    'captured_chinese_projection_sha256':qa['captured_chinese_projection_sha256'],
    'uninstalled_corrections_consumed':False},
   'external_access':{'date':'2026-10-07','record':'sources-review.md',
    'scope':'URLs and actual accessed sections/sample pages/search-return/failures explicitly separated. Live web response bytes were not downloaded or hashed as immutable full texts.'},
   'reading_evidence':'reading-scope.json, counter-review.md, direct-read-log.jsonl, chinese-context-read.jsonl; inherited counts are not personal read counts',
   'official_tables_changed':False,
  }
  dump('input-locks.json',body)
  scope=load('reading-scope.json');reviewqa=load('review-qa.json')
  assert reviewqa['items']==reviewqa['item_unique']==369
  assert reviewqa['forms']==reviewqa['form_policies']==55
  assert len(iv['literary_files'])==9
  assert reviewqa['independent_unique_paragraphs']==scope['independent_unique_paragraphs']==385
  index=read(HERE/'review-index.md')
  assert len(re.findall(r'^\| NOM-\d{6} \|',index,re.M))==369
  assert len(re.findall(r'^\| FORM-\d{6} \|',index,re.M))==55
  assert qa['checks_completed'] and sha(LAYERS['BS']/'qa.json')==next(x['sha256'] for x in iv['verified_inputs'] if x['path']==str(LAYERS['BS']/'qa.json'))
  for name in DELIVERABLES:
   if name!='delivery-qa.json': assert (HERE/name).is_file(),name
  dump('delivery-qa.json',{
   'mechanical_scope_only':True,'direct_P_lock_matches':True,'all_input_hashes_match':True,
   'locked_input_paths':len(inputs),'full_literary_files':9,'item_index_rows':369,'form_index_rows':55,
   'independent_Chinese_paragraphs':385,'source_context_exact_match':reviewqa['independent_contexts_exact_match'],
   'producer_qa_read_only_run_passed':True,'locked_producer_qa_unchanged':True,
   'C_conclusion':'local rework R1/R2; support remaining bounded effective P; bounded Chinese explanation dispositions retained',
   'automated_literary_acceptance':False,'formal_receipt_written':False,
  })
  print(json.dumps({'prepared':True,'locked_input_paths':len(inputs),'deliverables':len(DELIVERABLES),'frozen':False}))
 else:
  il=load('input-locks.json')
  for x in il['inputs']:verify_record(x)
  assert load('delivery-qa.json')['all_input_hashes_match']
  outputs=[record(HERE/n) for n in DELIVERABLES]
  manifest={
   'artifact':'369-active-places-composite-independent-counter-review',
   'counter_task_id':TASK,'direct_producer_task_id':PRODUCER,
   'identity_source':{'path':str(HERE/'stdout.jsonl'),'event':iv['identity_events']['C'],'host_file_not_locked_or_modified':True},
   'frozen_at_utc':datetime.now(timezone.utc).isoformat(),
   'status':'counter-review-complete-frozen-for-adjudication',
   'conclusion':'local-rework-with-explicit-bounded-support',
   'acceptance':{'counter_review_signed':True,'adjudication_signed':False,'accepted':False,'M3_passed':False},
   'direct_handoff':direct,'input_manifest':record(HERE/'input-locks.json'),'inputs':il['inputs'],
   'semantic_versions':il['semantic_versions'],'outputs':outputs,
   'literary_entry':str(HERE/'counter-review.md'),
   'scope':{'items':369,'forms':55,'all_nine_literary_files_full_read':True,'all_effective_use_judgments_reviewed':True,
    'additional_naming_uses':'additional-uses.md plus complete inherited P use judgments under C limits',
    'independent_chinese_unique_paragraphs':385,'inherited_navigation_counts_not_C_reads':True},
   'unresolved':load('reading-scope.json')['unresolved'],
   'write_boundary':str(HERE),'official_receipts_or_tables_written':False,'future_bytes_presigned':False,
   'manifest_self_hash':'not embedded; calculate externally from this final file',
   'stop_after_freeze':True,
  }
  # This is the last filesystem mutation. No follow-up output rewrites.
  dump('handoff-locks.json',manifest)
  print(json.dumps({'frozen':True,'handoff_sha256':sha(LOCK),'outputs':len(outputs),'inputs':len(il['inputs']),'stop':True}))

if __name__=='__main__':main()
