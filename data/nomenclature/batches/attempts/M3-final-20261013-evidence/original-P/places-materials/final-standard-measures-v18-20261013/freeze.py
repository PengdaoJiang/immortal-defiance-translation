"""Check exact locked measures successors without choosing English mechanically."""
import json, hashlib, sys, copy
from pathlib import Path
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
O=R/'build/native-construction/m3-p-places-materials-20261013';B=R/'build/native-construction/m3-final-combination-astra-20261013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):return json.loads(p.read_text('utf-8'))
def lines(p):return [json.loads(x) for x in p.read_text('utf-8').splitlines()]
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def at(o,p):
 for k in p.strip('/').split('/'):o=o[int(k)] if isinstance(o,list) else o[k]
 return o
def setat(o,p,v):
 ks=p.strip('/').split('/');a=o
 for k in ks[:-1]:a=a[int(k)] if isinstance(a,list) else a[k]
 k=ks[-1];a[int(k) if isinstance(a,list) else k]=v
if not (D/'output-locks.json').exists():
 suffix='installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-20261013'
 old=B/'standard-packages-places-local-v14'/suffix;new=B/'standard-package-measures-v18'/suffix
 pp=Path(str(new)+'.producer.json');p=read(Path(str(old)+'.producer.json'));q=read(pp)
 assert sha(pp)=='35E11CE0360A3377911D3A1BEC54C54A56659C12714DD5C649E48607E47C0DDC'
 assert q['input_manifest_sha256']=='E1BF35A23E862D0223DAF8D91982A6671BE19F8DE0E18C8F2B371B2851C71663'
 source=O/'measures-1931-current-return-20261013';bindings=lines(source/'inherited-explicit-current-bindings.jsonl');delta=lines(source/'exact-current-delta.jsonl')
 assert len(bindings)==26 and len(delta)==4
 for f in ['exact-current-delta.jsonl','inherited-explicit-current-bindings.jsonl','input-locks.json','output-locks.json','producer.md','read-current-source-paragraphs.jsonl']:
  assert (new/('1931-current-return-'+f)).read_bytes()==(source/f).read_bytes()
 for f in old.iterdir():
  if f.name not in ['actual-use-current.jsonl','complete-package-condition-carriers.jsonl']:assert (new/f.name).read_bytes()==f.read_bytes(),f.name
 raw=lines(old/'actual-use-current.jsonl');cur=lines(new/'actual-use-current.jsonl');expect=copy.deepcopy(raw)
 priority='Apply current_inherited_AA_override.full_effective_override for its exact governed span and target before the preserved lower-priority projection. AQ/BB and exact later source bindings remain higher priority; this is not a global word replacement.'
 for x in bindings:
  r=expect[x['current_line_1_based']-1];assert r['current_projection']['payload']==x['current_lower_priority_payload']
  r['current_projection']['payload']['current_inherited_AA_override']=x
  r['current_projection']['payload']['current_consumption_priority']=priority
 for x in delta:
  if x['pointer']=='/current_projection/payload/projection':
   r=expect[x['record_1_based']-1];assert at(r,x['pointer'])==x['before'];setat(r,x['pointer'],x['after'])
 assert expect==cur and len(cur)==1094
 oldc=lines(old/'complete-package-condition-carriers.jsonl');newc=lines(new/'complete-package-condition-carriers.jsonl');expectedc=copy.deepcopy(oldc)
 embedded=[json.loads(x) for x in expectedc[6]['current_content_utf8'].splitlines()]
 for x in delta:
  if x['pointer']=='/current_content_utf8':assert at(embedded,x['embedded_json_pointer'])==x['before'];setat(embedded,x['embedded_json_pointer'],x['after'])
 actualembedded=[json.loads(x) for x in newc[6]['current_content_utf8'].splitlines()];assert embedded==actualembedded
 expectedc[6]['current_content_utf8']=newc[6]['current_content_utf8'];assert expectedc==newc
 for a,b in zip(p['item_records'],q['item_records']):
  for k in a:
   if k!='actual_uses':assert a[k]==b[k],(a['item_id'],k)
  for k in a['actual_uses']:assert a['actual_uses'][k]==b['actual_uses'][k],(a['item_id'],k)
  mine=[x for x in bindings if x['full_effective_override']['item_id']==a['item_id']]
  if mine:
   ent=b['actual_uses']['current_inherited_AA_exact_bindings'];assert ent['count']==len(mine)
   assert set(ent['source_key_sha256s'])=={x['current_source_key_sha256'] for x in mine}
   assert ent['asset'].endswith('/1931-current-return-inherited-explicit-current-bindings.jsonl')
  if a['item_id']=='NOM-000026':
   ent=b['actual_uses']['current_1931_numeral_return'];assert ent['new_P_not_old_A'] is True
   assert ent['original_producer_task_id']=='/root/m3_p_places_materials'
   assert set(ent['source_key_sha256s'])=={x['source_key_sha256'] for x in delta if 'source_key_sha256' in x}
 u=cur[947]['current_projection']['payload']
 assert u['projection'] is None and u['full_phrase_english'] is None and u['clean_sentence_use'] is False
 assert u['partial_english']=='a hundred-zhang form';assert u['known_components']['modifier'] is None and u['known_components']['numeral_precision_unresolved'] is True
 assert cur[16]['current_projection']['payload']['actual_english']=='without [魂幡], his fighting strength would plummet'
 meta={'source_critical_sha256','source_map_path','source_map_line','representation_lineage','source_record','candidate_status','predecessor_english_surface','source_unit_id','source_use_id','paragraph_id','source_kind','selected_rendering_id','source_record_key','source_sha256','path','sha256','line','task_id','start','end'}
 def semantic(x):
  if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if k not in meta}
  if isinstance(x,list):return [semantic(v) for v in x]
  return x
 groups={json.dumps(semantic(r['current_projection']['payload'].get('after',r['current_projection']['payload'])),ensure_ascii=False,sort_keys=True) for r in cur}
 prefixes=['build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/','build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01/','build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01/','build/cli-construction/m3-resume-review-rework-20261007-ax/job-02/','build/cli-construction/m3-two-local-closures-20261007-bb/job-01/','build/cli-construction/m3-ready-independent-counters-20261007-bf/job-01/','data/nomenclature/batches/attempts/M3-measures-20261007-complete/','data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/','data/nomenclature/batches/attempts/M3-measures-20261007-final-986/']
 exact=[x['path'] for x in read(source/'input-locks.json')['files']]
 for folder in ['measures-1931-current-return-20261013','local-effective-successor-repairs-20261013','strategy-supplement-20261013','final-v6-carrier-return-20261013']:
  for f in (O/folder).iterdir():
   if f.is_file():exact.append(f.relative_to(R).as_posix())
 exact += [(B/'standard-package-measures-v18'/f).relative_to(R).as_posix() for f in ['qa.json','output-locks.json','M3-N2N4-20261011-MEASURES.output-locks.json']]
 exact += [(O/'final-six-confirmation-20261013/freeze_confirmed.py').relative_to(R).as_posix(),Path(str(old)+'.producer.json').relative_to(R).as_posix()]
 plan={'package':'MEASURES','candidate_path':pp.relative_to(R).as_posix(),'candidate_sha256':sha(pp),'subject_sha256':'459308B62A531951778B39B14417EA6FA751D8518D4E7DB82ECD46971FD30580','items':18,'current_records':1094,'semantic_groups':len(groups),'archive_prefixes':prefixes,'exact_inputs':list(dict.fromkeys(exact)),'literary_priority':['Full AA shared rules and 48 exact overrides govern their exact spans; 26 current explicit bindings are an entry subset, not replacements for the full rule set.','AQ then BB/BF/final-986 conditional repair, followed by exact native P current-source bindings and 1931 numerals, override only their specified current fields; retain raw history.','1969P3 remains component-only, null full phrase and projection, no clean sentence use, no invented modifier or measurement axis.'],'new_P_judgments':['Previously frozen English bindings to four installed current Chinese source repairs with their actual voice/uncertainty and limits.','Previously frozen 1931P9/P10 ten-thousand-li numeral repairs; not retroactive old-A selections.']}
 save(D/'confirmation-plan.json',plan)
 save(D/'exact-materialization-checks.json',{'candidate_sha256':sha(pp),'items':18,'current_records':1094,'changed_record_numbers':[i for i,(a,b) in enumerate(zip(raw,cur),1) if a!=b],'AA_exact_current_bindings':26,'new_numeral_fields':delta,'condition_carriers':8,'only_changed_condition':7,'previous_effective_representations_and_source_bindings_byte_identical':True,'1969_partial_only':u,'unchanged_Chinese_and_prior_history':True,'not_a_literary_classifier':True})
template=O/'final-six-confirmation-20261013/freeze_confirmed.py'
source=template.read_text('utf-8').replace("pp=ROOT/b.get('latest_producer_path',b['producer_path']);o=json.loads(pp.read_text('utf-8'))","pp=ROOT/plan['candidate_path'];o=json.loads(pp.read_text('utf-8'))")
sys.argv=[str(__file__),D.relative_to(R).as_posix()]
exec(compile(source,str(__file__),'exec'))
