import copy,hashlib,json,pathlib,sys
OUT=pathlib.Path('[historical staging path omitted]')
REPO=OUT.parent/'latest-main'; MOD=OUT.parent/'a-read-confirmation-compat-20261110/v3'
p=sys._xoptions.get('pycache_prefix');assert sys.flags.dont_write_bytecode and p and not pathlib.Path(p).exists()
sys.path[:0]=[str(MOD),str(REPO/'scripts/optimized_translation')]
import combined_adjudication as c
import mainline_bridge as b
from test_combined_adjudication import Fixture,TARGET
assert pathlib.Path(c.__file__).resolve()==MOD/'combined_adjudication.py'
def make():
 f=Fixture();f.components[:]=f.components[:1];f.selected_edges[:]=f.selected_edges[:1]
 comp=f.components[0];old=f.doc(comp['counter_output_lock']['path'])
 f.croot={'schema_version':1,'role':'independent M6 counter-review','C_task_id':comp['counter_reviewer_task_id'],'P_task_id':comp['producer_task_id'],'P_root':copy.deepcopy(comp['producer_output_lock']),'outputs':old['files']}
 return f
results=[]
SELECTED=['exact_observed_C_protocol', 'P_root_git_blob_0000000000000000000000000000000000000000', 'P_root_git_blob_None', 'P_root_commit_None', 'matching_canonical_and_alias_identities']
def run(name,expected,mut=None):
 if name not in SELECTED and not name.startswith('v3_'):return
 f=make()
 if mut:mut(f)
 f.components[0]['counter_output_lock']=f.put('fixture/old/C/output-locks.json',f.croot);f.seal_a();before=copy.deepcopy(f.data)
 try:
  plan,payload=f.prepare();actual='ACCEPT';reason='';assert f.data==before
  assert b.strict_json(payload[TARGET])['segments'][0]['en']=='First accepted.'
 except b.Rejected as e:actual='REJECT';reason=str(e)
 results.append({'name':name,'expected':expected,'actual':actual,'matches_expectation':expected==actual,'reason':reason})
 print(name,expected,actual,reason)
run('exact_observed_C_protocol','ACCEPT')
for key in ['C_task_id','P_task_id','P_root']:
 run('missing_'+key,'REJECT',lambda f,key=key:f.croot.pop(key))
for key,val in [('schema_version',True),('schema_version','1'),('role','counter-reviewer'),('role','independent C'),('worker',None),('producer','/root/old_p'),('schema',None),('C_task_id',''),('P_task_id',False),('C_task_id','/root/other'),('P_task_id','/root/old_c'),('counter_reviewer_task_id','/root/other'),('producer_task_id',None),('canonical_task_id','/root/other')]:
 run('bad_'+key+'_'+str(val),'REJECT',lambda f,key=key,val=val:f.croot.update({key:val}))
for key,val in [('path','fixture/old/P/input-locks.json'),('bytes',True),('sha256','0'*64),('git_blob','0'*40),('git_blob',None),('commit',None)]:
 run('P_root_'+key+'_'+str(val),'REJECT',lambda f,key=key,val=val:f.croot['P_root'].update({key:val}))
run('matching_canonical_and_alias_identities','ACCEPT',lambda f:f.croot.update(counter_reviewer_task_id='/root/old_c',producer_task_id='/root/old_p',counter_task_id='/root/old_c',task_id='/root/old_c',canonical_task_id='/root/old_c'))

def strip_optional(f):
 f.croot['P_root'].pop('git_blob',None);f.croot['P_root'].pop('commit',None)
run('v3_P_root_exact_3_fields_only','ACCEPT',strip_optional)
run('v3_P_root_valid_git_current_and_old_commit_provenance','ACCEPT',lambda f:f.croot['P_root'].update(git_blob=f.ref('fixture/old/P/output-locks.json'),commit='e'*40))
run('v3_bad_optional_parallel_producer_root','REJECT',lambda f:f.croot.update(producer_output_lock={**copy.deepcopy(f.croot['P_root']),'sha256':'0'*64}))

raw=(MOD/'combined_adjudication.py').read_bytes()
summary={'candidate':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'case_count':len(results),'expected_outcomes_met':sum(x['matches_expectation'] for x in results),'unexpected_acceptances':[x['name'] for x in results if not x['matches_expectation']],'results':results,'actual_full_reader_reruns':0,'formal_QA_calls':0,'install_calls':0,'project_mutations':False,'inherits_v1_review_findings':True}
(OUT/'INDEPENDENT_RESULTS_v3_C.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='results'},indent=2))
