"""Only v3 review findings and directly affected positive/negative assertions.

The two-unit synthetic OwnFlat transport fixture and root re-freeze helper are
retained from the independent review reproducer. No review scripts or old test
suites are executed, and no actual literature or QA is read.
"""
import argparse, copy, hashlib, json, pathlib, sys
from unittest import mock
parser=argparse.ArgumentParser()
parser.add_argument('--repository',required=True)
parser.add_argument('--candidate-modules',required=True)
parser.add_argument('--output',required=True)
args=parser.parse_args()
REPO=pathlib.Path(args.repository).resolve(); MOD=pathlib.Path(args.candidate_modules).resolve()
OUTPUT=pathlib.Path(args.output).resolve(); assert not OUTPUT.exists() and not OUTPUT.is_relative_to(REPO)
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix and not pathlib.Path(prefix).exists()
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

def make():
 f=Fixture();f.components[:]=f.components[:1];f.selected_edges[:]=f.selected_edges[:1]
 comp=f.components[0];old=f.doc(comp['counter_output_lock']['path'])
 f.croot={'schema_version':1,'role':'independent M6 counter-review','C_task_id':comp['counter_reviewer_task_id'],'P_task_id':comp['producer_task_id'],'P_root':copy.deepcopy(comp['producer_output_lock']),'outputs':old['files']}
 return f

results=[]
def case(name,expected,edit=None,*,counter=False,no_source=False):
 f=make() if counter else OwnFlat()
 if edit:edit(f)
 if counter:
  f.components[0]['counter_output_lock']=f.put('fixture/old/C/output-locks.json',f.croot);f.seal_a()
 before=copy.deepcopy(f.data)
 with mock.patch.object(c.source,'read',wraps=c.source.read) as read:
  try:
   plan,payload=f.prepare();actual='ACCEPT';reason=''
   assert b.strict_json(payload[TARGET])['segments'][0]['en']=='First accepted.'
   assert not plan['formal_installation'] and not plan['new_approval']
  except b.Rejected as e:actual='REJECT';reason=str(e)
 assert f.data==before
 assert not any(p.startswith('MUST-NOT-READ') for p in f.read_paths)
 if no_source:assert read.call_count==0
 row={'name':name,'expected':expected,'actual':actual,'matches':expected==actual,'reason':reason,'source_read_calls':read.call_count}
 results.append(row);print(name,expected,actual,reason)

def selection(f,names,keep):
 for name in names:
  for row in getattr(f,name)['source_inputs']:row['selected_ranges']=[r for r in row['selected_ranges'] if r['source_unit_id'] in keep]
 f.seal_own()
case('flat_exact_two_unit_selection_extra_read_scope_remains_legal','ACCEPT')
case('all_roles_select_target_only_no_extra_scope_required','ACCEPT',lambda f:selection(f,['ai','pi','ci'],{UNIT}))
case('A_selects_other_real_admitted_unit_only','REJECT',lambda f:selection(f,['ai'],{'SU-000002'}),no_source=True)
case('all_roles_select_other_real_admitted_unit_only','REJECT',lambda f:selection(f,['ai','pi','ci'],{'SU-000002'}),no_source=True)
case('A_target_covered_but_extra_selection_differs','REJECT',lambda f:selection(f,['ai'],{UNIT}),no_source=True)
for name in ('pi','ci'):
 case(name+'_extra_selection_differs','REJECT',lambda f,name=name:selection(f,[name],{UNIT}),no_source=True)
for name in ('ai','pi','ci'):
 for source_index in (0,1):
  def missing(f,name=name,i=source_index):getattr(f,name)['source_inputs'][i].pop('selected_ranges');f.seal_own()
  case(name+'_source_'+str(source_index)+'_selection_missing','REJECT',missing,no_source=True)
  def wrongkindcoverage(f,name=name,i=source_index):
   row=getattr(f,name)['source_inputs'][i];row['selected_ranges']=[r for r in row['selected_ranges']if r['source_unit_id']=='SU-000002'];f.seal_own()
  case(name+'_source_'+str(source_index)+'_target_missing','REJECT',wrongkindcoverage,no_source=True)
def reordered(f):
 for row in f.ai['source_inputs']:row['selected_ranges'].reverse()
 f.seal_own()
case('source_selection_order_does_not_change_same_explicit_set','ACCEPT',reordered)
for name in ('ai','pi','ci'):
 for value in (None,[],False,'bad'):
  def badcanonical(f,name=name,value=value):getattr(f,name)['target_bases']=copy.deepcopy(value);f.seal_own()
  case(name+'_canonical_target_'+repr(value),'REJECT',badcanonical,no_source=True)
 def matching(f,name=name):getattr(f,name)['target_bases']=copy.deepcopy(getattr(f,name)['target_inputs']);f.seal_own()
 case(name+'_matching_canonical_targets','ACCEPT',matching)
for field in ('producer_task_id','counter_reviewer_task_id'):
 for value in (None,'/root/wrong'):
  case('A_root_'+field+'_'+str(value),'REJECT',lambda f,field=field,value=value:(f.a.update({field:value}),f.seal_a()),no_source=True)
case('A_root_matching_P_C_ids','ACCEPT',lambda f:(f.a.update(producer_task_id='/root/old_p',counter_reviewer_task_id='/root/old_c'),f.seal_a()))
for name in ('a','ai'):
 case(name+'_canonical_task_conflict','REJECT',lambda f,name=name:(getattr(f,name).update(canonical_task_id='/root/wrong'),f.seal_a()),no_source=True)
 case(name+'_canonical_task_matches','ACCEPT',lambda f,name=name:(getattr(f,name).update(canonical_task_id='/root/a'),f.seal_a()))
for role in ('A','P','C'):
 case(role+'_input_lock_wrong_SHA','REJECT',lambda f,role=role:wrong_root_input(f,role),no_source=True)
# Exact input descriptors and their optional Git assertions for all three roots.
def descriptor(f,role,key,value):
 if role=='A':
  f.a['input_lock']=f.evidence('fixture/A/input-locks.json');f.a['input_lock'][key]=value;f.seal_a()
 elif role=='C':
  lock=copy.deepcopy(f.clock);lock['input_lock']=copy.deepcopy(lock['input_lock']);lock['input_lock'][key]=value;f.reroot_c(lock)
 else:
  lock=copy.deepcopy(f.plock);lock['input_lock']=copy.deepcopy(lock['input_lock']);lock['input_lock'][key]=value
  proot=f.put('fixture/old/P/output-locks.json',lock);f.components[0]['producer_output_lock']=proot
  f.ci['producer_artifacts'][0]=copy.deepcopy(proot);ci=f.put('fixture/old/C/input-locks.json',f.ci)
  clock=copy.deepcopy(f.clock);clock['producer_output_lock']=copy.deepcopy(proot);clock['input_lock']=ci;clock['outputs'][0]=ci
  f.ai['complete_locked_P_C_chain'][0]=proot;f.ai['complete_locked_P_C_chain'][5]=ci;f.reroot_c(clock)
for role in ('A','P','C'):
 for key,value in (('git_blob',None),('git_blob','0'*40),('commit',None),('bytes',True)):
  case(role+'_input_lock_'+key+'_'+str(value),'REJECT',lambda f,role=role,key=key,value=value:descriptor(f,role,key,value),no_source=True)
 case(role+'_input_lock_valid_old_commit_provenance','ACCEPT',lambda f,role=role:descriptor(f,role,'commit','e'*40))
for field in ('producer_output_lock','P_root'):
 for key,value in (('git_blob','0'*40),('git_blob',None),('commit',None),('sha256','0'*64)):
  if field=='P_root':
   case(field+'_'+key+'_'+str(value),'REJECT',lambda f,key=key,value=value:f.croot['P_root'].update({key:value}),counter=True,no_source=True)
  else:
   def c_assertion(f,key=key,value=value):lock=copy.deepcopy(f.clock);lock['producer_output_lock'][key]=value;f.reroot_c(lock)
   case(field+'_'+key+'_'+str(value),'REJECT',c_assertion,no_source=True)
case('observed_C_alias_without_optional_Git_fields','ACCEPT',counter=True)
case('P_root_valid_current_blob_and_old_commit','ACCEPT',lambda f:f.croot['P_root'].update(git_blob=f.ref('fixture/old/P/output-locks.json'),commit='e'*40),counter=True)
case('source_ids_still_disagree','REJECT',lambda f:(f.put('fixture/old/P/changes.json',{**f.doc('fixture/old/P/changes.json'),'changes':[{**f.doc('fixture/old/P/changes.json')['changes'][0],'source_ids':['SU-000002-P0001']}]}),f.seal_own()))
case('source_guard_still_disagrees','REJECT',lambda f:(f.pi.update(source_guard_git_blobs={}),f.seal_own()),no_source=True)
case('canonical_read_false_still_cannot_fallback','REJECT',lambda f:(f.a['author_confirmation'].update({CAN:False}),f.seal_a()),no_source=True)
raw=(MOD/'combined_adjudication.py').read_bytes()
summary={'candidate':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'cases':len(results),'matching_expected':sum(r['matches']for r in results),'unexpected':[r['name']for r in results if not r['matches']],'results':results,'actual_reader_reruns':0,'formal_QA_calls':0,'old_author_suite_reruns':0,'repository_mutations':False}
OUTPUT.write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items()if k!='results'},indent=2))
assert not summary['unexpected']
