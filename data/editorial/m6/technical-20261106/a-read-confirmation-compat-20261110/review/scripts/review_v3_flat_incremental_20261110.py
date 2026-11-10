import copy,hashlib,json,pathlib,sys
OUT=pathlib.Path('[historical staging path omitted]')
REPO=OUT.parent/'latest-main'; MOD=OUT.parent/'a-read-confirmation-compat-20261110/v3'
prefix=sys._xoptions.get('pycache_prefix');assert sys.flags.dont_write_bytecode and prefix and not pathlib.Path(prefix).exists()
sys.path[:0]=[str(MOD),str(REPO/'scripts/optimized_translation')]
import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture,ROOT,TARGET,UNIT
assert pathlib.Path(c.__file__).resolve()==MOD/'combined_adjudication.py'
CAN='complete_effective_assigned_P_C_chain_read'; ALIAS='complete_effective_P_C_two_roots_and_six_children_personally_read'
class OwnFlat(Fixture):
 def __init__(self):
  super().__init__();self.components[:]=self.components[:1];self.selected_edges[:]=self.selected_edges[:1]
  # Two properly formed admitted units let tests distinguish authenticated bytes
  # from explicit selection. Only unit1 is the candidate target.
  for kind,entry in self.index['files'].items():
   old=self.data[entry['path']]; more=[]
   for row in self.source[kind]:
    row=copy.deepcopy(row);row['source_unit_id']='SU-000002'
    if 'paragraph_id' in row:row['paragraph_id']=row['paragraph_id'].replace(UNIT,'SU-000002')
    more.append(row)
   extra=b'\n'.join(b.canonical(x) for x in more)+b'\n';self.data[entry['path']]=old+extra
   entry.update(git_blob=self.ref(entry['path']),bytes=len(old+extra),sha256=b.sha(old+extra))
   entry['ranges']['SU-000002']={'offset':len(old),'bytes':len(extra),'rows':len(more),'sha256':b.sha(extra)}
  self.admitted={row['path']:row for row in self.index['files'].values()}
  comp=self.components[0]
  support=self.put('own/support.txt','bounded support with no recursive file access')
  previous=self.put('own/prior-A.txt','bounded retained judgment only')
  source_rows=[]
  for kind,entry in self.index['files'].items():
   source_rows.append({**self.evidence(entry['path']),'kind':kind,'selected_ranges':[{'source_unit_id':unit,**rng} for unit,rng in entry['ranges'].items()]})
  self.ai={'schema_version':1,'role':'adjudicator','task_id':'/root/a','producer_task_id':comp['producer_task_id'],'counter_reviewer_task_id':comp['counter_reviewer_task_id'],'source_inputs':source_rows,'target_inputs':[self.evidence(TARGET)],'interfaces':[self.evidence('fixture/interface.json')],'selected_support_inputs':[support],'inherited_previous_A':[previous]}
  ext={'path':'../source-index.json','bytes':len(b.canonical(self.index)),'sha256':b.sha(b.canonical(self.index))}
  self.ai.update(external_source_index=copy.deepcopy(ext),source_guard_git_blobs=copy.deepcopy(self.admission_guards))
  self.pi={'schema_version':1,'role':'producer','task_id':comp['producer_task_id'],'producer_task_id':comp['producer_task_id'],'canonical_task_id':comp['producer_task_id'],'external_source_index':copy.deepcopy(ext),'source_guard_git_blobs':copy.deepcopy(self.admission_guards),'unselected_history':{'path':'MUST-NOT-READ/history.json','bytes':123,'sha256':'f'*64}}
  self.ci={'schema_version':1,'role':'counter-reviewer','task_id':comp['counter_reviewer_task_id'],'counter_reviewer_task_id':comp['counter_reviewer_task_id'],'producer_task_id':comp['producer_task_id'],'canonical_task_id':comp['counter_reviewer_task_id'],'source_access':{'external_index':copy.deepcopy(ext),'guard_git_blobs':copy.deepcopy(self.admission_guards)}}
  for af,rf in [('source_inputs','source_inputs'),('target_inputs','target_inputs'),('interfaces','interface_inputs'),('selected_support_inputs','selected_support_inputs'),('inherited_previous_A','inherited_previous_A')]:
   self.pi[rf]=copy.deepcopy(self.ai[af]);self.ci[rf]=copy.deepcopy(self.ai[af])
  self.a['author_confirmation'].pop(CAN);self.a['author_confirmation'][ALIAS]=True
  self.seal_own()
 def seal_own(self):
  comp=self.components[0];pi=self.put('fixture/old/P/input-locks.json',self.pi)
  self.plock={'schema_version':1,'role':'producer','task_id':comp['producer_task_id'],'producer_task_id':comp['producer_task_id'],'canonical_task_id':comp['producer_task_id'],'input_lock':pi,'outputs':[pi,self.evidence('fixture/old/P/report.md'),self.evidence('fixture/old/P/changes.json')]}
  proot=self.put('fixture/old/P/output-locks.json',self.plock)
  self.ci['producer_artifacts']=[proot,*self.plock['outputs']]
  ci=self.put('fixture/old/C/input-locks.json',self.ci)
  self.clock={'schema_version':1,'role':'counter-reviewer','task_id':comp['counter_reviewer_task_id'],'counter_reviewer_task_id':comp['counter_reviewer_task_id'],'producer_task_id':comp['producer_task_id'],'canonical_task_id':comp['counter_reviewer_task_id'],'producer_output_lock':proot,'input_lock':ci,'outputs':[ci,self.evidence('fixture/old/C/report.md'),self.evidence('fixture/old/C/reading.md')]}
  croot=self.put('fixture/old/C/output-locks.json',self.clock)
  comp.update(producer_output_lock=proot,counter_output_lock=croot,change_file=self.evidence('fixture/old/P/changes.json'))
  self.ai['complete_locked_P_C_chain']=[proot,*self.plock['outputs'],croot,*self.clock['outputs']]
  self.seal_a()
 def reroot_c(self,clock):
  row=self.put('fixture/old/C/output-locks.json',clock);self.components[0]['counter_output_lock']=row;self.ai['complete_locked_P_C_chain'][4]=row;self.seal_a()

results=[]
SELECTED=['observed_flat_alias_own_fixture', 'canonical_and_alias_both_true', 'A_source_selects_only_other_unit_reader_must_not_fill_target', 'all_roles_source_select_only_other_unit', 'pi_bad_canonical_target_bases_must_not_fallback', 'ci_bad_canonical_target_bases_must_not_fallback', 'A_input_canonical_task_id_conflicts', 'A_root_P_identity_conflicts', 'C_root_explicit_P_root_conflicts', 'A_root_C_identity_conflicts', 'A_root_input_lock_conflicts', 'P_root_input_lock_conflicts', 'C_root_input_lock_conflicts']
def case(name,expected,edit=None):
 if name not in SELECTED and not name.startswith('v3_'):return
 f=OwnFlat()
 if edit:edit(f)
 frozen=copy.deepcopy(f.data)
 try:
  plan,payload=f.prepare();actual='ACCEPT';reason='';assert b.strict_json(payload[TARGET])['segments'][0]['en']=='First accepted.'
  assert f.data==frozen;assert not any(p.startswith('MUST-NOT-READ') for p in f.read_paths)
  assert all(not plan[k] for k in ['new_approval','formal_installation','recursive_history_revalidation'])
 except b.Rejected as e:actual='REJECT';reason=str(e)
 results.append({'name':name,'expected':expected,'actual':actual,'matches_expectation':expected==actual,'reason':reason})
 print(name,expected,actual,reason)

def amut(key,value):
 def run(f):f.ai[key]=copy.deepcopy(value);f.seal_a()
 return run
case('observed_flat_alias_own_fixture','ACCEPT')
case('canonical_and_alias_both_true','ACCEPT',lambda f:(f.a['author_confirmation'].update({CAN:True}),f.seal_a()))
case('canonical_false_does_not_fallback','REJECT',lambda f:(f.a['author_confirmation'].update({CAN:False}),f.seal_a()))
case('unknown_reading_alias_alone','REJECT',lambda f:(f.a['author_confirmation'].pop(ALIAS),f.a['author_confirmation'].update({'all_read':True}),f.seal_a()))
case('canonical_target_bases_null_no_fallback','REJECT',amut('target_bases',None))
case('canonical_direct_inputs_null_no_fallback','REJECT',amut('direct_P_C_inputs',None))
case('wrong_ai_role','REJECT',amut('role','producer'))
case('wrong_ai_identity','REJECT',amut('adjudicator_task_id','/root/wrong'))
case('bad_selected_git_blob','REJECT',lambda f:(f.ai['selected_support_inputs'][0].update(git_blob='0'*40),f.seal_a()))
case('bad_selected_commit_type','REJECT',lambda f:(f.ai['selected_support_inputs'][0].update(commit=None),f.seal_a()))
case('duplicate_chain_root','REJECT',lambda f:(f.ai['complete_locked_P_C_chain'].__setitem__(1,copy.deepcopy(f.ai['complete_locked_P_C_chain'][0])),f.seal_a()))
case('missing_explicit_support_no_boolean_fill','REJECT',amut('selected_support_inputs',[]))
case('source_range_invalid_hash','REJECT',lambda f:(f.ai['source_inputs'][0]['selected_ranges'][0].update(sha256='0'*64),f.seal_a()))
case('explicit_source_ids_conflict','REJECT',lambda f:(f.put('fixture/old/P/changes.json',{**f.doc('fixture/old/P/changes.json'),'changes':[{**f.doc('fixture/old/P/changes.json')['changes'][0],'source_ids':['SU-000002-P0001']}]}),f.seal_own()))
# Independent negative probes not present in author's 24 methods.
def omit_range(f,names):
 for n in names:
  for row in getattr(f,n)['source_inputs']:row['selected_ranges']=[x for x in row['selected_ranges'] if x['source_unit_id']=='SU-000002']
 f.seal_own()
case('A_source_selects_only_other_unit_reader_must_not_fill_target','REJECT',lambda f:omit_range(f,['ai']))
case('all_roles_source_select_only_other_unit','REJECT',lambda f:omit_range(f,['ai','pi','ci']))
for n in ['pi','ci']:
 def target_conflict(f,n=n):
  getattr(f,n)['target_bases']=[];f.seal_own()
 case(n+'_bad_canonical_target_bases_must_not_fallback','REJECT',target_conflict)
case('A_input_canonical_task_id_conflicts','REJECT',amut('canonical_task_id','/root/wrong'))
case('A_root_P_identity_conflicts','REJECT',lambda f:(f.a.update(producer_task_id='/root/wrong'),f.seal_a()))
def wrong_c_p_root(f):
 clock=copy.deepcopy(f.clock);clock['producer_output_lock']['sha256']='0'*64;f.reroot_c(clock)
case('C_root_explicit_P_root_conflicts','REJECT',wrong_c_p_root)
for n in ['pi','ci']:
 def role_id_conflict(f,n=n):getattr(f,n)['canonical_task_id']='/root/wrong';f.seal_own()
 case(n+'_canonical_identity_conflict','REJECT',role_id_conflict)

case('A_root_C_identity_conflicts','REJECT',lambda f:(f.a.update(counter_reviewer_task_id='/root/wrong'),f.seal_a()))
def wrong_root_input(f,role):
 if role=='A':f.a['input_lock']={**f.evidence('fixture/A/input-locks.json'),'sha256':'0'*64};f.seal_a()
 elif role=='C':
  lock=copy.deepcopy(f.clock);lock['input_lock']={**lock['input_lock'],'sha256':'0'*64};f.reroot_c(lock)
 else:
  lock=copy.deepcopy(f.plock);lock['input_lock']={**lock['input_lock'],'sha256':'0'*64}
  proot=f.put('fixture/old/P/output-locks.json',lock);f.components[0]['producer_output_lock']=proot
  f.ci['producer_artifacts'][0]=copy.deepcopy(proot)
  ci=f.put('fixture/old/C/input-locks.json',f.ci)
  clock=copy.deepcopy(f.clock);clock['producer_output_lock']=copy.deepcopy(proot);clock['input_lock']=ci;clock['outputs'][0]=ci
  f.ai['complete_locked_P_C_chain'][0]=proot;f.ai['complete_locked_P_C_chain'][5]=ci
  f.reroot_c(clock)
for role in ('A','P','C'):case(role+'_root_input_lock_conflicts','REJECT',lambda f,role=role:wrong_root_input(f,role))


# Direct neighbors of exactly the changed guards.
def reselection(f,names,keep):
 for n in names:
  for row in getattr(f,n)['source_inputs']:
   row['selected_ranges']=[x for x in row['selected_ranges'] if x['source_unit_id'] in keep]
 f.seal_own()
case('v3_valid_only_target_source_selected','ACCEPT',lambda f:reselection(f,['ai','pi','ci'],{UNIT}))
case('v3_target_covered_but_extra_range_mismatch','REJECT',lambda f:reselection(f,['ai'],{UNIT}))
for n in ('ai','pi','ci'):
 def missing(f,n=n):getattr(f,n)['source_inputs'][0].pop('selected_ranges');f.seal_own()
 case('v3_'+n+'_missing_source_selection','REJECT',missing)
 def exact_target(f,n=n):getattr(f,n)['target_bases']=copy.deepcopy(getattr(f,n)['target_inputs']);f.seal_own()
 case('v3_'+n+'_matching_canonical_targets','ACCEPT',exact_target)
def reorder(f):
 for row in f.ai['source_inputs']:row['selected_ranges'].reverse()
 f.seal_own()
case('v3_same_explicit_range_set_different_order','ACCEPT',reorder)
case('v3_A_root_matching_P_C_IDs','ACCEPT',lambda f:(f.a.update(producer_task_id='/root/old_p',counter_reviewer_task_id='/root/old_c'),f.seal_a()))
case('v3_AI_matching_canonical_ID','ACCEPT',lambda f:(f.ai.update(canonical_task_id='/root/a'),f.seal_a()))
case('v3_A_root_matching_input_lock','ACCEPT',lambda f:(f.a.update(input_lock=copy.deepcopy(f.evidence('fixture/A/input-locks.json'))),f.seal_a()))
case('v3_A_root_canonical_conflict','REJECT',lambda f:(f.a.update(canonical_task_id='/root/other'),f.seal_a()))
case('v3_A_root_canonical_match','ACCEPT',lambda f:(f.a.update(canonical_task_id='/root/a'),f.seal_a()))
def canonical_two(f):pass
# Same direct canonical snapshot transport remains valid under changed _role.
f=Fixture();f.prepare();results.append({'name':'v3_canonical_two_components_direct_neighbor','expected':'ACCEPT','actual':'ACCEPT','matches_expectation':True,'reason':''})

def pin(p):
 raw=p.read_bytes();return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
summary={'candidate':pin(MOD/'combined_adjudication.py'),'formal':pin(REPO/'scripts/optimized_translation/combined_adjudication.py'),'case_count':len(results),'expected_outcomes_met':sum(r['matches_expectation'] for r in results),'unexpected_acceptances':[r['name'] for r in results if not r['matches_expectation']],'results':results,'actual_full_reader_reruns':0,'formal_QA_calls':0,'install_calls':0,'author_test_suite_reruns':0,'project_mutations':False}
(OUT/'INDEPENDENT_RESULTS_v3_flat.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='results'},indent=2))
