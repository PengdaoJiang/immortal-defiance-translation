#!/usr/bin/env python3
"""Hotly align a new native instance with this exact installed Git candidate.

No literary decision is created. Unsupported/newer mainline content is rejected
for explicit alignment, never silently served from the old native baseline.
"""
import argparse,hashlib,json,pathlib,subprocess,sys,time
import build_runtime as b
HERE=pathlib.Path(__file__).resolve().parent
def main(a):
 manifest_raw=pathlib.Path(a.manifest).read_bytes();b.need(b.sha(manifest_raw)==a.manifest_sha256,'external current-mainline replay manifest');manifest=json.loads(manifest_raw);b.need(manifest['format']=='exact-installed-mainline-native-replay/v1','explicit replay protocol')
 gitroot=pathlib.Path(a.literary_repository).resolve();native=pathlib.Path(a.native_repository).resolve();h=b.host(a.runtime,a.runtime_sha256)
 def git(*args):return subprocess.check_output(['git','-C',str(gitroot),*args],env={**h.git_environment(),'GIT_NO_REPLACE_OBJECTS':'1'},stderr=subprocess.PIPE).strip().decode()
 b.need(git('rev-parse','HEAD')==a.expected_literary_head,'external exact literary latest')
 b.need(git('rev-parse',a.expected_literary_head+':translation/en/units')==manifest['expected_units_tree'],'current target tree is not this exact installed candidate')
 for path,oid in manifest['unchanged_direct_inputs'].items():b.need(git('rev-parse',a.expected_literary_head+':'+path)==oid,'current final-A/source/interface input changed')
 prefix=manifest['native_prefix_roots'];b.need(a.expected_native in prefix,'native is not an exact installed-prefix state');index=prefix.index(a.expected_native);host=pathlib.Path(a.host).resolve();hostsha=a.host_sha256;checkpoint=pathlib.Path(a.checkpoint).resolve();latest=a.expected_native;out=pathlib.Path(a.output).resolve();b.mkdir_new(out);events=[];start=time.monotonic()
 def call(command,**values):
  args=[sys.executable,'-B',str(HERE/'native_use.py'),command,'--runtime',str(pathlib.Path(a.runtime).resolve()),'--runtime-sha256',a.runtime_sha256,'--repository',str(native)]
  for key,value in values.items():args+=['--'+key.replace('_','-'),str(value)]
  process=subprocess.run(args,capture_output=True,text=True,timeout=120);b.need(process.returncode==0,'hot operation failed; inspect durable operation and native ref before resuming: '+process.stderr[-1000:]);return json.loads(process.stdout)
 b.need(len(prefix)==len(manifest['changes'])+1 and manifest['changes'],'complete replay prefix contract')
 first=manifest['changes'][0]
 authenticated=call('query',host=host,host_sha256=hostsha,checkpoint=checkpoint,expected_latest=latest,target=first['target'])
 b.need(authenticated['digest']==first['after_sha256' if index else 'before_sha256'],'current native prefix target binding')
 for offset,change in enumerate(manifest['changes'][index:],index+1):
  b.need(change['pointer'].endswith('/en'),'this replay supports the four exact existing en changes')
  document=json.loads(git('show',a.expected_literary_head+':'+change['path']));position=int(change['pointer'].split('/')[2]);segment=document['segments'][position];text=segment['en']
  b.need(segment['target_segment_id']==change['target'] and segment['source_paragraph_ids']==change['source_ids'] and b.sha(text.encode())==change['after_sha256'],'exact installed target bytes')
  before=authenticated if offset==1 and index==0 else call('query',host=host,host_sha256=hostsha,checkpoint=checkpoint,expected_latest=latest,target=change['target']);b.need(before['digest']==change['before_sha256'],'native exact predecessor text')
  request={'op':'revise_text','id':change['target'],'expected_version':before['version'],'text':text,'reason':'local_technical_revision'};request_raw=b.canonical(request);request_file=out/('request-'+str(offset)+'.json');b.write_new(request_file,request_raw)
  operation=out/('operation-'+str(offset));prepared=call('prepare',host=host,host_sha256=hostsha,checkpoint=checkpoint,expected_latest=latest,request=request_file,request_sha256=b.sha(request_raw),output=operation)
  b.need(prepared['parent']==latest and prepared['candidate']==prefix[offset],'exact expected deterministic native successor')
  # The outer host persists the returned hash before allowing the child CAS.
  b.put(out/('AUTHORIZED_OPERATION_'+str(offset)+'.json'),{'operation_sha256':prepared['operation_sha256'],'expected_latest':latest,'candidate':prepared['candidate'],'manifest_sha256':a.manifest_sha256,'literary_commit':a.expected_literary_head})
  resultdir=out/('result-'+str(offset));result=call('apply',operation=operation,operation_sha256=prepared['operation_sha256'],expected_latest=latest,output=resultdir);b.need(result['root']==prefix[offset],'exact applied installed successor');events.append(result);latest=result['root'];host=resultdir/'HOST.json';checkpoint=resultdir/'checkpoint.json';hostsha=result['host_sha256']
  # This is a current-version check, not another literary review or full replay.
  after=call('query',host=host,host_sha256=hostsha,checkpoint=checkpoint,expected_latest=latest,target=change['target']);b.need(after['digest']==change['after_sha256'] and after['responsibility']['status']=='UNKNOWN','current exact target and separated technical authority')
 b.need(git('rev-parse','HEAD')==a.expected_literary_head,'literary latest changed during native synchronization')
 summary={'status':'PASS_EXACT_INSTALLED_TARGET_SYNC','literary_commit':a.expected_literary_head,'native_root':latest,'host_sha256':hostsha,'host_path':str(host),'checkpoint_path':str(checkpoint),'applied_changes':len(events),'already_installed_prefix':index,'seconds':time.monotonic()-start,'new_literary_approval':False,'cold_calls':0,'manifest_sha256':a.manifest_sha256};b.put(out/'SYNC_RESULT.json',summary);print(json.dumps(summary))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['runtime','runtime-sha256','literary-repository','expected-literary-head','native-repository','expected-native','host','host-sha256','checkpoint','manifest','manifest-sha256','output']:p.add_argument('--'+name,required=True)
 main(p.parse_args())
