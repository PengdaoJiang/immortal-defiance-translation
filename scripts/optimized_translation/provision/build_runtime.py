#!/usr/bin/env python3
"""One fresh native build from explicitly selected, authenticated capture inputs.

The supervisor issues a host checkpoint only after the bounded worker has exited
successfully. It never reuses another instance's checkpoint or literary status.
"""
import argparse,collections,hashlib,json,os,pathlib,subprocess,sys,tempfile,time,types
HERE=pathlib.Path(__file__).resolve().parent
N0='ec54f7cf495154a5232b75f70d33959ac1b07b3a';M='1296168aa686fe1a65fd09019e5cb0274aaf7db9'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
canonical=lambda obj:json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def load(name,path,raw=None):
 raw=pathlib.Path(path).read_bytes() if raw is None else raw
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),'exec'),m.__dict__);return m
_platform=None
def write_new(path,raw):
 need(_platform is not None,'verified runtime platform service required')
 _platform.write_exclusive(path,raw)
 _platform.sync_directory(pathlib.Path(path).parent)

def mkdir_new(path):
 need(_platform is not None,'verified runtime platform service required')
 path=pathlib.Path(path);path.mkdir(mode=0o700,exist_ok=False);_platform.sync_directory(path.parent)
def put(path,value):write_new(path,canonical(value))
def host(runtime,expected_sha):
 global _platform
 path=pathlib.Path(runtime).resolve()/'host_checkpoint.py';raw=path.read_bytes();need(sha(raw)==expected_sha,'external host runtime identity');h=load('build_host',path,raw);h.verify_bundle();need(hasattr(h,'platform'),'authenticated platform service required');_platform=h.platform;return h

def captures(p,capture,inventory,progress):
 import rebuild_capture
 pins=rebuild_capture.metadata();capture=pathlib.Path(capture).resolve()
 for name in ('receipt.json','owners.jsonl','inventory.json'):need((capture/name).read_bytes()==pins[name],'exact capture metadata '+name)
 rows=[json.loads(x) for x in pins['owners.jsonl'].splitlines()];need(len(rows)==2079,'capture owner count')
 for n,row in enumerate(rows,1):
  owner=row['owner'];need(owner==f'SU-{n:06d}','ordered capture scope');stage=row['provenance']['stage_owner_receipt'];raws={}
  for kind in ('source','current','previous'):
   if stage[kind] is None:continue
   path=capture/owner/(kind+'.raw.json');need(not path.is_symlink() and path.resolve().is_relative_to(capture),'capture path safety');raw=path.read_bytes();need(len(raw)==stage[kind]['stored_bytes'] and sha(raw)==stage[kind]['sha256'],'capture payload exact');raws[kind]=raw
  prior={'raw':raws['previous'],'metadata':row['retained']} if row['retained'] else None
  cap=p.source_adapter.derive_capture(owner,raws['source'],raws['current'],row['provenance'],prior);key=f'SU{n:02d}';need(cap['owner']==key and sha(canonical(p.native.capture_receipt(cap)))==inventory[key],'external capture inventory')
  actual=collections.Counter(x['kind'] for x in cap['models']);need(all(actual.get(k,0)==row['counts'][k] for k in ('source','target','coverage','note')),'capture record census');progress['owners']+=1;progress['records']+=len(cap['models'])
  yield cap
  cap=None;raws.clear()

def worker(a):
 out=pathlib.Path(a.output).resolve();h=host(a.runtime,a.runtime_sha256)
 limits=h.platform.set_worker_limits(memory_bytes=512*1024**2,cpu_seconds=2400,file_bytes=512*1024**2)
 start=time.monotonic();events=[];progress={'owners':0,'records':0}
 with h.local_environment():
  p=h.load_core();repo=out/'native.git';subprocess.run(['git','init','--bare','--quiet','--initial-branch=main',str(repo)],check=True);r=p.Repo(repo)
  trace=open(out/'progress.jsonl','xb',buffering=0)
  def emit(kind,**values):trace.write(canonical({'event':kind,'elapsed':time.monotonic()-start,**values})+b'\n')
  for obj,key,label in ((p.native,'cold_streaming','cold'),(p.native,'admit_durable_closure','N0_closure'),(r,'cas_admitted_root','N0_CAS'),(p,'_closure','M_closure'),(p,'_published_cas','M_CAS')):
   old=getattr(obj,key)
   def call(*args,_old=old,_label=label,**kwargs):
    t=time.monotonic();event={'phase':_label,'completed':False};events.append(event);emit('phase_enter',phase=_label)
    try:result=_old(*args,**kwargs);event['completed']=True;return result
    finally:event['seconds']=time.monotonic()-t;emit('phase_exit',**event)
   setattr(obj,key,call)
  if a.synthetic:
   inventory={}
   for n in (1,2):
    cap=p.synthetic_fixtures.capture(n,8);inventory[cap['owner']]=sha(canonical(p.native.capture_receipt(cap)))
   def synthetic():
    for n in (1,2):
     cap=p.synthetic_fixtures.capture(n,8);progress['owners']+=1;progress['records']+=len(cap['models']);yield cap
   iterator=synthetic();mode='synthetic_scale_only';expected={'owners':2,'records':48,'retained_objects':0}
  else:
   import rebuild_capture
   metadata=rebuild_capture.metadata();inventory=json.loads(metadata['inventory.json'])['inventory'];iterator=captures(p,a.capture,inventory,progress);mode='real_r0_body';expected={'owners':2079,'records':365767,'retained_objects':111}
  def observed():
   for cap in iterator:
    if progress['owners']%64==0 or progress['owners']==1:emit('capture',**progress)
    yield cap
  try:
   p.k.COUNTERS.clear();built,s=p.build_initial_pending_session(r,observed(),expected_inventory=inventory,mode=mode)
   need(collections.Counter(x['phase'] for x in events)=={'cold':1,'N0_closure':1,'N0_CAS':1,'M_closure':1,'M_CAS':1} and all(x['completed']for x in events),'single complete initial phase sequence')
   need(all(built['admission'][k]==v for k,v in expected.items()),'full native admission census');need(progress['owners']==expected['owners'] and progress['records']==(0 if a.synthetic else expected['records']),'complete generator census')
   need(r.ref()==s.root and all(s.state[k]==0 for k in ('seen_count','active_count','target_count','transitions')),'exact clean root')
   if not a.synthetic:need(built['commit']==N0 and s.root==M,'exact independently expected N0 and M')
   need(s.grant['scope_count']==len(inventory) and s.grant['scope_sha256']==sha(p.k.scope_bytes(p.native._scope_from_inventory(inventory))),'complete external grant scope')
   raw=p.export(r,s);write_new(out/'checkpoint.json',raw);put(out/'external-grant.json',s.grant)
   query=p.query_native(r,s,{'commit':s.root,'id':'SU-000001-T0001'});need(query['responsibility']['status']=='UNKNOWN','technical authority remains unknown')
   result={'status':'PASS_FRESH_BUILD_AND_OWN_CHECKPOINT','mode':mode,'N0':built['commit'],'M':s.root,'grant':s.grant,'state':s.state,'admission':built['admission'],'repository':h.repository_identity(repo),'checkpoint_sha256':sha(raw),'core_pin':p.PIN,'native_pin':p.k.code_pin(),'runtime_sha256':a.runtime_sha256,'events':events,'loaded':progress,'build_seconds':time.monotonic()-start,'worker_limits':limits,'core_counters':dict(p.k.COUNTERS),'highwater':built['highwater'],'query':{'id':query['id'] if 'id'in query else 'SU-000001-T0001','digest':query['digest'],'responsibility':query['responsibility']},'literary_approval_added':False}
  finally:r.close();trace.close()
  put(out/'BUILD.json',result)
  t=time.monotonic();r=p.Repo(repo)
  try:packed=p.pack_io.pack(r,result['M'],out/'full.pack',256*1024**2,600)
  finally:r.close()
  put(out/'PACK.json',{'status':'PASS_FULL_PACK','seconds':time.monotonic()-t,'result':packed})
  put(out/'WORKER_SUCCESS.json',{'status':'PASS','build_sha256':sha((out/'BUILD.json').read_bytes()),'pack_sha256':sha((out/'PACK.json').read_bytes()),'checkpoint_sha256':sha((out/'checkpoint.json').read_bytes()),'seconds':time.monotonic()-start})

def sampled_disk(directory):
 directory.stat();total=0
 for root,dirs,files in os.walk(directory):
  for name in files:
   try:total+=(pathlib.Path(root)/name).stat().st_size
   except FileNotFoundError:pass  # Git temp object/pack renames can race the sampler.
 return total
def supervise(a):
 out=pathlib.Path(a.output).resolve();h=host(a.runtime,a.runtime_sha256)
 with tempfile.TemporaryDirectory(prefix='native-build-capabilities-',dir=out.parent) as probe_directory:
  capabilities=h.platform.probe(pathlib.Path(probe_directory),required=('exclusive_create','nofollow_read','file_sync','directory_sync','publish_noreplace','atomic_replace','repository_lock','worker_limits','resource_snapshot','process_group_supervision'))
 mkdir_new(out);start=time.monotonic();command=[sys.executable,'-B',str(pathlib.Path(__file__).resolve()),'worker','--runtime',str(pathlib.Path(a.runtime).resolve()),'--runtime-sha256',a.runtime_sha256,'--capture',str(pathlib.Path(a.capture).resolve()),'--output',str(out),'--timeout',str(a.timeout)]
 if a.synthetic:command.append('--synthetic')
 put(out/'STARTED.json',{'command':'fresh authenticated capture build','runtime_sha256':a.runtime_sha256,'synthetic':a.synthetic,'timeout':a.timeout,'address_space_bytes':512*1024**2,'per_file_bytes':512*1024**2,'scratch_sampled_cap_bytes':2*1024**3,'host_admission_issued':False,'capabilities':capabilities})
 with open(out/'worker.stdout','xb') as stdout,open(out/'worker.stderr','xb') as stderr:
  process=h.platform.spawn_supervised(command,stdout=stdout,stderr=stderr,env=h.git_environment())
  try:
   while True:
    try:code=process.wait(timeout=min(30,max(1,a.timeout-(time.monotonic()-start))));break
    except subprocess.TimeoutExpired:
     need(time.monotonic()-start<a.timeout,'build supervisor timeout')
     need(sampled_disk(out)<=2*1024**3,'build sampled scratch cap')
  except BaseException as error:
   h.platform.terminate_and_reap(process)
   put(out/'FAILURE.json',{'status':'FAILED_NO_RETRY','reason':str(error),'exit_code':process.returncode,'seconds':time.monotonic()-start});raise
 if code!=0:
  h.platform.terminate_and_reap(process)
  put(out/'FAILURE.json',{'status':'FAILED_NO_RETRY','reason':'worker failed; see retained stderr','exit_code':code,'seconds':time.monotonic()-start})
  raise ValueError('worker failed; retained stdout and stderr; no host admission')
 success=json.loads((out/'WORKER_SUCCESS.json').read_bytes());built=json.loads((out/'BUILD.json').read_bytes());need(sha((out/'BUILD.json').read_bytes())==success['build_sha256'] and sha((out/'checkpoint.json').read_bytes())==success['checkpoint_sha256'],'worker exact completed artifacts')
 need(h.current_ref(out/'native.git')==built['M'] and h.repository_identity(out/'native.git')==built['repository'],'same completed native instance')
 need(sha((out/'PACK.json').read_bytes())==success['pack_sha256'],'exact completed pack report')
 manifest=h.verify_bundle()
 need(sha((pathlib.Path(a.runtime).resolve()/'host_checkpoint.py').read_bytes())==a.runtime_sha256,'host runtime unchanged during build')
 need(built['runtime_sha256']==a.runtime_sha256 and built['core_pin']==manifest['compound_pin'] and built['native_pin']==manifest['native_pin'],'completed pinned runtime and core')
 if not a.synthetic:need(built['N0']==N0 and built['M']==M,'parent exact expected native roots')
 checkpoint=json.loads((out/'checkpoint.json').read_bytes());grant=json.loads((out/'external-grant.json').read_bytes())
 need(checkpoint['repository']==built['repository'] and checkpoint['native_baseline']==built['N0'] and checkpoint['baseline']==checkpoint['root']==built['M'],'checkpoint root and instance binding')
 need(checkpoint['grant']==grant==built['grant'] and checkpoint['state']==built['state'] and checkpoint['code']==built['core_pin'],'checkpoint complete grant state code')
 packed=json.loads((out/'PACK.json').read_bytes())['result'];packhash=hashlib.sha256();packbytes=0
 with (out/'full.pack').open('rb') as f:
  while True:
   chunk=f.read(1024*1024)
   if not chunk:break
   packhash.update(chunk);packbytes+=len(chunk)
 need(packbytes==packed['bytes'] and packhash.hexdigest()==packed['sha256'] and packed['root']==built['M'],'completed full pack exact bytes')
 receipt={'format':'fresh-Git-provisioned-native-host/v1','worker_exit_code':code,'worker_reaped':True,'repository':built['repository'],'N0':built['N0'],'M':built['M'],'expected_latest':built['M'],'checkpoint_sha256':built['checkpoint_sha256'],'grant_sha256':sha((out/'external-grant.json').read_bytes()),'core_pin':built['core_pin'],'runtime_sha256':a.runtime_sha256,'build_sha256':success['build_sha256'],'pack_sha256':success['pack_sha256'],'synthetic':a.synthetic,'literary_approval_added':False}
 raw=canonical(receipt);write_new(out/'BUILD_HOST.json',raw);put(out/'SUPERVISOR_SUCCESS.json',{'status':'PASS','host_sha256':sha(raw),'seconds':time.monotonic()-start,'worker_exit_code':code,'worker_reaped':True});print(json.dumps({'status':'PASS','host_sha256':sha(raw),'N0':built['N0'],'M':built['M'],'seconds':time.monotonic()-start}))
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('mode',choices=['build','worker']);parser.add_argument('--runtime',required=True);parser.add_argument('--runtime-sha256',required=True);parser.add_argument('--capture',required=True);parser.add_argument('--output',required=True);parser.add_argument('--timeout',type=int,default=2700);parser.add_argument('--synthetic',action='store_true');a=parser.parse_args()
 if a.mode=='worker':worker(a)
 else:supervise(a)
