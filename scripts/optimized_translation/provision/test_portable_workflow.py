"""Relocatable synthetic build, hot revision and restart recovery contract test.

This does not read the novel, grant literary approval or certify other hosts.
Run directly from any checkout location. Its one cold build has two tiny owners.
"""
import hashlib,json,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def run():
 runtime=HERE.parent/'runtime';pin=sha((runtime/'host_checkpoint.py').read_bytes())
 def process(script,*pos,**values):
  argv=[sys.executable,'-B',str(HERE/script),*pos]
  for key,value in values.items():
   argv+=['--'+key.replace('_','-')]
   if value is not True:argv.append(str(value))
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
  if p.returncode:raise AssertionError(p.stderr[-3000:])
  return json.loads(p.stdout)
 with tempfile.TemporaryDirectory(prefix='portable-native-contract-') as tmp:
  root=pathlib.Path(tmp);build=root/'build'
  cold=process('build_runtime.py','build',runtime=runtime,runtime_sha256=pin,capture=root,output=build,synthetic=True,timeout=90)
  common={'runtime':runtime,'runtime_sha256':pin,'repository':build/'native.git'}
  def call(command,**values):return process('native_use.py',command,**common,**values)
  current={'host':build/'BUILD_HOST.json','host_sha256':cold['host_sha256'],'checkpoint':build/'checkpoint.json','expected_latest':cold['M']}
  initial=call('query',**current,target='SU-000001-T0001');assert initial['responsibility']['status']=='UNKNOWN'
  history=[]
  for n,(target,text,failpoint) in enumerate([
   ('SU-000001-T0001','Synthetic target update.','before_cas'),
   ('SU-000001-P0001','Synthetic source update.','after_cas')],1):
   q=call('query',**current,target=target) if '-T' in target else {'version':0}
   request={'op':'revise_text','id':target,'expected_version':q['version'],'text':text,'reason':'local_technical_revision'}
   raw=json.dumps(request,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode();path=root/f'request-{n}.json';path.write_bytes(raw)
   operation=root/f'operation-{n}';prepared=call('prepare',**current,request=path,request_sha256=sha(raw),output=operation)
   interrupted=call('apply',operation=operation,operation_sha256=prepared['operation_sha256'],expected_latest=current['expected_latest'],failpoint=failpoint)
   assert interrupted['host_issued'] is False
   assert interrupted['current']==prepared['parent' if failpoint=='before_cas' else 'candidate']
   resultdir=root/f'recovered-{n}';result=call('recover',operation=operation,operation_sha256=prepared['operation_sha256'],expected_latest=current['expected_latest'],output=resultdir)
   assert result['root']==prepared['candidate']
   duplicate=call('recover',operation=operation,operation_sha256=prepared['operation_sha256'],expected_latest=result['root'],output=root/f'idempotent-{n}')
   assert duplicate['root']==result['root'] and duplicate['state']==result['state']
   current={'host':resultdir/'HOST.json','host_sha256':result['host_sha256'],'checkpoint':resultdir/'checkpoint.json','expected_latest':result['root']}
   after=call('query',**current,target='SU-000001-T0001');assert after['responsibility']['status']=='UNKNOWN' and after['cold_calls']==0
   history.append(after)
  assert history[0]['digest']==sha(b'Synthetic target update.')==history[1]['digest']
  assert len(history[1]['pending']['events'])>len(history[0]['pending']['events'])
  rejected=0
  for key,bad in [('host_sha256','0'*64),('expected_latest',cold['M'])]:
   args=dict(current);args[key]=bad
   try:call('query',**args,target='SU-000001-T0001')
   except AssertionError:rejected+=1
  assert rejected==2
  result={'status':'PASS_PORTABLE_SYNTHETIC_WORKFLOW','cold_builds':1,'synthetic_owners':2,'hot_cold_calls':0,'before_and_after_CAS_recovery':True,'idempotent_recovery':True,'source_dependency_propagation':True,'negative_cases':rejected,'literary_approval_added':False,'other_hosts_certified':False}
  print(json.dumps(result));return result
if __name__=='__main__':run()
