"""Validate the exact previously chosen local successors, then freeze actual P."""
import json, hashlib, sys, copy
from pathlib import Path
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
O=R/'build/native-construction/m3-p-places-materials-20261013'
B=R/'build/native-construction/m3-final-combination-astra-20261013'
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
def diff(a,b,p=''):
 if type(a)!=type(b):yield p,a,b
 elif isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:yield p+'/'+k,a.get(k),b.get(k)
   else:yield from diff(a[k],b[k],p+'/'+k)
 elif isinstance(a,list):
  if len(a)!=len(b):yield p+'/LENGTH',len(a),len(b)
  else:
   for i,(x,y) in enumerate(zip(a,b)):yield from diff(x,y,p+'/'+str(i))
 elif a!=b:yield p,a,b
if not (D/'output-locks.json').exists():
 suffix='installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.final-20261013'
 old=B/'standard-packages-names-places-v8'/suffix;new=B/'standard-packages-titles-formations-v17'/suffix
 pp=Path(str(new)+'.producer.json');p=read(Path(str(old)+'.producer.json'));q=read(pp)
 assert sha(pp)=='C5922D0A636E11507C8FF9E369D453E2DF54196FF0CF50F2BEB66CD59687BDFA'
 assert q['input_manifest_sha256']=='28EF9E5CB51071978FCFF2A0C6891B5181609D662FD942A1A895D5DAB691DB22'
 expect=copy.deepcopy(p)
 owner=lines(O/'formation-owner-return-20261013/exact-owner-delta.jsonl')
 for x in owner:
  assert at(expect,x['pointer'])==x['before'];setat(expect,x['pointer'],x['after'])
 bull=[x for x in lines(O/'local-bull-and-1518-rebinding-20261013/exact-current-field-delta.jsonl') if x['item_id']=='NOM-001515']
 for x in bull:
  if 'record_1_based' not in x:setat(expect,x['pointer'],x['after'])
 next(x for x in expect['item_records'] if x['item_id']=='NOM-001515')['n4_system_review']['canonical_rendering']="Great Formation of the Celestial Bull's Seven Acupoints"
 assert len(owner)==23
 for a,b in zip(expect['item_records'],q['item_records']):
  assert a['exact_current_projection']==b['exact_current_projection'],a['item_id']
  for k in ['item_id','m2_item_subject_sha256','selected_rendering_id','n2_correspondence','n3_rendering_design','n4_system_review','effective_inherited_literary_chain']:assert a[k]==b[k],(a['item_id'],k)
  for k,v in a['actual_uses'].items():
   if a['item_id']=='NOM-001515' and k=='conditional_carrier':
    c=b['actual_uses'][k];source=read(O/'local-bull-and-1518-rebinding-20261013/current-constructions.json')
    assert c['current_original_P_construction_map']==source['constructions']['NOM-001515'];assert c['current_priority']==source['priority'];assert c['local_limit']==source['constructions']['NOM-001515']['limit']
   else:assert b['actual_uses'][k]==v,(a['item_id'],k)
  assert b['actual_uses']['complete_current_BC_local_rules_asset'].endswith('/formation-local-current-rules.jsonl')
  assert b['actual_uses']['current_original_P_priority_asset'].endswith('/current-original-P-priority.json')
 bc=lines(O/'current-consumption-priority-return-20261013/formation-local-current-rules.jsonl')
 assert len(bc)==15 and (new/'formation-local-current-rules.jsonl').read_bytes()==(O/'current-consumption-priority-return-20261013/formation-local-current-rules.jsonl').read_bytes()
 for target,source in [('formations-five-element-priority.json','formation-owner-return-20261013/five-element-priority.json'),('formations-owner-field-deltas.jsonl','formation-owner-return-20261013/exact-owner-delta.jsonl'),('formations-retained-controls.json','formation-owner-return-20261013/retained-controls.json'),('bull-current-constructions.json','local-bull-and-1518-rebinding-20261013/current-constructions.json')]:assert (new/target).read_bytes()==(O/source).read_bytes()
 raw=lines(old/'actual-use-current.jsonl');cur=lines(new/'actual-use-current.jsonl');expected=copy.deepcopy(raw)
 for n in list(range(2965,2976))+[3157,3158,3159]:
  t=expected[n-1]['current_projection']['payload']['application'];assert 'a formation of the Five Phases' in t
  expected[n-1]['current_projection']['payload']['application']=t.replace('a formation of the Five Phases','a formation of the five elements')
 for x in bull:
  if 'record_1_based' in x:
   r=expected[x['record_1_based']-1];assert at(r,x['pointer'])==x['before'];setat(r,x['pointer'],x['after'])
 assert len(cur)==3175
 for i,(a,b) in enumerate(zip(expected,cur),1):
  for k in a:assert a[k]==b[k],(i,k,list(diff(a[k],b[k]))[:2])
 changes=[{'record_1_based':i,'pointer':k,'before':v,'after':w} for i,(a,b) in enumerate(zip(raw,cur),1) for k,v,w in diff(a['current_projection'],b['current_projection'])]
 assert len({x['record_1_based'] for x in changes})==17
 oldc=lines(old/'complete-package-condition-carriers.jsonl');newc=lines(new/'complete-package-condition-carriers.jsonl')
 for a,b in zip(oldc,newc):
  assert b['historical_content_utf8_exact']==a['content_utf8_exact'];assert b['current_complete_BC_local_rules']==bc
  for x in b['current_text_fragment_projections']:
   assert x['after_full_line'] in [x['before_full_line'].replace('a formation of the Five Phases','a formation of the five elements'),x['before_full_line'].replace('Five-Phase Wood Formation','Five-Element Wood Formation')]
  assert b['current_common_root_priority']['current_constructions']['NOM-001515']==read(new/'bull-current-constructions.json')['constructions']['NOM-001515']
 for f in ['additional-current-use-projections.jsonl','exact-current-form-constructions.jsonl']:assert (new/f).read_bytes()==(old/f).read_bytes()
 assert lines(new/'conditional-forms-and-local-limits.jsonl')==[next(x for x in q['item_records'] if x['item_id']=='NOM-001515')['actual_uses']['conditional_carrier']]
 meta={'source_critical_sha256','source_map_path','source_map_line','representation_lineage','source_record','candidate_status','predecessor_english_surface','source_unit_id','source_use_id','paragraph_id','source_kind','selected_rendering_id','source_record_key','source_sha256','path','sha256','line','task_id','start','end'}
 def semantic(x):
  if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if k not in meta}
  if isinstance(x,list):return [semantic(v) for v in x]
  return x
 groups={json.dumps(semantic(r['current_projection']['payload'].get('after',r['current_projection']['payload'])),ensure_ascii=False,sort_keys=True) for r in cur}
 prefixes=['build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/','build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/','build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/','build/cli-construction/m3-bounded-closeout-20261007-bg/job-03/','data/nomenclature/batches/attempts/M3-formations-20261007-complete/','data/nomenclature/batches/attempts/M3-formations-20261007-local-final/']
 exact=[x['path'] for x in read(O/'formation-owner-return-20261013/input-locks.json')['files']]
 for folder in ['formation-owner-return-20261013','current-consumption-priority-return-20261013','local-bull-and-1518-rebinding-20261013','strategy-supplement-20261013','final-v6-carrier-return-20261013']:
  for f in (O/folder).iterdir():
   if f.is_file() and f.name!='places-nie-current-bindings.jsonl':exact.append(f.relative_to(R).as_posix())
 exact += [(B/'standard-packages-titles-formations-v17'/f).relative_to(R).as_posix() for f in ['qa.json','guard-and-input-binding.json','output-locks.json','M3-N2N4-20261011-FORMATIONS.output-locks.json']]
 exact.append((O/'final-six-confirmation-20261013/freeze_confirmed.py').relative_to(R).as_posix())
 plan={'package':'FORMATIONS','candidate_path':pp.relative_to(R).as_posix(),'candidate_sha256':sha(pp),'subject_sha256':'2D45EBA5AC58A5C0A531F875D653AD9910C7380A6E915D1D938A14B56B4E6DD7','items':78,'current_records':3175,'semantic_groups':len(groups),'archive_prefixes':prefixes,'exact_inputs':list(dict.fromkeys(exact)),'literary_priority':['Full BC 15 local rules and 21 approved operations precede generic AF applications and bare heads, including no-surface constraints and one-time command consumption.','Exact original-P Five Elements and Celestial Bull current constructions precede old historical prose only at specified items and uses; preserve all voice, scope and uncertainty.','23 owner successors and seven retained controls; count erratum makes exact total 30, not 32.'],'new_P_judgments':['Previously frozen Five Elements local root/construction choices, not retroactive old-A conclusions.','Previously frozen Celestial Bull shared-referent choice for NOM-001515 and its conditional forms; no Caverns/Acupoints conflation.']}
 save(D/'confirmation-plan.json',plan);save(D/'exact-materialization-checks.json',{'candidate_sha256':sha(pp),'items':78,'owner_successors':23,'retained_controls':7,'current_records':len(cur),'current_changed_records':17,'current_projection_field_differences':changes,'BC_rules':15,'condition_carriers':5,'unchanged_Chinese_and_prior_history':True,'not_a_literary_classifier':True})
template=O/'final-six-confirmation-20261013/freeze_confirmed.py'
source=template.read_text('utf-8').replace("pp=ROOT/b.get('latest_producer_path',b['producer_path']);o=json.loads(pp.read_text('utf-8'))","pp=ROOT/plan['candidate_path'];o=json.loads(pp.read_text('utf-8'))")
sys.argv=[str(__file__),D.relative_to(R).as_posix()]
exec(compile(source,str(__file__),'exec'))
