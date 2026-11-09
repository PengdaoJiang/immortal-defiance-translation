#!/usr/bin/env python3
"""Exact same-instance hot query and two-step durable native operation host.

These are technical operations only. Callers retain the actual literary facts,
independent approval, latest Git binding and write authorization separately.
"""
import argparse,json,pathlib,sys,time
import build_runtime as b

def ordinary_core(h):
 p=h.load_core()
 def forbidden(*args,**kwargs):
  raise ValueError('ordinary operation cannot invoke full cold/build/replay; explicit new-instance admission is required')
 # A hot command has no implicit whole-corpus repair or replay fallback.
 for module,names in ((p,('_cold','restore','build_initial_pending_session')),(p.native,('cold_streaming','build_initial_streaming_session','restore_checkpoint_streaming'))):
  for name in names:
   if hasattr(module,name):setattr(module,name,forbidden)
 return p

def opened(a):
 h=b.host(a.runtime,a.runtime_sha256);raw=pathlib.Path(a.host).read_bytes();b.need(b.sha(raw)==a.host_sha256,'independent host identity');host=json.loads(raw)
 b.need(host.get('format') in ('fresh-Git-provisioned-native-host/v1','native-operation-host/v1'),'supported host envelope')
 if host['format']=='fresh-Git-provisioned-native-host/v1':b.need(host.get('worker_exit_code')==0 and host.get('worker_reaped')is True,'completed initial build host')
 b.need(host['expected_latest']==a.expected_latest,'independently expected latest')
 repo=pathlib.Path(a.repository).resolve();b.need(hasattr(h,'repository_hot_gate'),'bounded hot host required; no full-scan fallback');h.repository_hot_gate(repo,host['repository'])
 b.need(h.repository_identity(repo)==host['repository'] and h.current_ref(repo)==a.expected_latest,'host instance and current latest')
 checkpoint=pathlib.Path(a.checkpoint).read_bytes();b.need(b.sha(checkpoint)==host['checkpoint_sha256'],'exact own checkpoint');p=ordinary_core(h);b.need(p.PIN==host['core_pin'],'native core unchanged across host code versions')
 r=p.Repo(repo)
 try:s=p.lazy_restore(r,checkpoint,host['checkpoint_sha256'],a.expected_latest)
 except BaseException:r.close();raise
 b.need(s.native_baseline==host['N0'] and s.baseline==host['M'],'host baseline identities')
 if host['format']=='fresh-Git-provisioned-native-host/v1':b.need(s.root==s.baseline and all(s.state[k]==0 for k in ('seen_count','active_count','target_count','transitions')),'clean build host cannot authorize a derived checkpoint')
 elif 'state'in host:b.need(s.state==host['state'],'derived host exact state')
 return h,p,r,s,host

def query(a):
 start=time.monotonic();h,p,r,s,host=opened(a)
 try:
  result=p.query_native(r,s,{'commit':s.root,'id':a.target});pending=p.query(r,s,a.target) if '-T' in a.target else None
  summary={'root':s.root,'target':a.target,'digest':result['digest'],'version':result['version'],'responsibility':result.get('responsibility'),'pending':pending,'seconds':time.monotonic()-start,'cold_calls':0,'technical_only':True,'literary_approval_added':False}
 finally:r.close()
 print(json.dumps(summary))

def prepare(a):
 h,p,r,s,host=opened(a);out=pathlib.Path(a.output).resolve();b.mkdir_new(out)
 try:
  request_raw=pathlib.Path(a.request).read_bytes();b.need(b.sha(request_raw)==a.request_sha256,'explicit exact requested operation');request=json.loads(request_raw)
  parent,journal=p.prepare_journal(r,s,request);envelope=json.loads(journal)
  b.write_new(out/'parent.checkpoint.json',parent);b.write_new(out/'journal.json',journal)
  operation={'format':'durable-native-operation/v1','repository':host['repository'],'parent':s.root,'candidate':envelope['candidate'],'parent_sha256':b.sha(parent),'journal_sha256':b.sha(journal),'request_sha256':a.request_sha256,'core_pin':p.PIN,'N0':host['N0'],'M':host['M'],'parent_host_sha256':a.host_sha256,'origin_build_runtime_sha256':host.get('origin_build_runtime_sha256',host.get('runtime_sha256')),'preparation_runtime_sha256':a.runtime_sha256,'literary_approval_added':False}
  raw=b.canonical(operation);b.write_new(out/'OPERATION.json',raw)
 finally:r.close()
 print(json.dumps({'operation_sha256':b.sha(raw),'parent':operation['parent'],'candidate':operation['candidate'],'prepared_durably':True,'ref_changed':False}))

def execute(a,recover=False):
 start=time.monotonic();h=b.host(a.runtime,a.runtime_sha256);folder=pathlib.Path(a.operation).resolve();raw=(folder/'OPERATION.json').read_bytes();b.need(b.sha(raw)==a.operation_sha256,'independent operation identity');operation=json.loads(raw);b.need(operation.get('format')=='durable-native-operation/v1','supported operation envelope')
 repo=pathlib.Path(a.repository).resolve();b.need(hasattr(h,'repository_hot_gate'),'bounded hot host required; no full-scan fallback');h.repository_hot_gate(repo,operation['repository'])
 b.need(operation['repository']==h.repository_identity(repo),'operation instance');b.need(a.expected_latest in (operation['parent'],operation['candidate']),'operation expected latest bounds')
 parent=(folder/'parent.checkpoint.json').read_bytes();journal=(folder/'journal.json').read_bytes();b.need(b.sha(parent)==operation['parent_sha256'] and b.sha(journal)==operation['journal_sha256'],'exact durable intent')
 b.need(not (recover and a.failpoint),'recovery does not accept an interruption failpoint')
 if not a.failpoint:
  b.need(type(a.output)is str and bool(a.output),'new output directory required before publication')
  out=pathlib.Path(a.output).resolve();b.mkdir_new(out)
 p=ordinary_core(h);b.need(p.PIN==operation['core_pin'],'operation core pin');r=p.Repo(repo)
 try:
  if recover:s=p.recover_journal(r,parent,operation['parent_sha256'],journal,operation['journal_sha256'],a.expected_latest)
  else:
   b.need(a.expected_latest==operation['parent'],'ordinary apply requires exact parent');s=p.lazy_restore(r,parent,operation['parent_sha256'],a.expected_latest);result=p.apply(r,s,json.loads(journal)['request'],failpoint=a.failpoint)
   if a.failpoint:
    print(json.dumps({'simulated_interruption':a.failpoint,'parent':operation['parent'],'candidate':operation['candidate'],'current':h.current_ref(repo),'operation_sha256':a.operation_sha256,'host_issued':False}));return
  b.need(s.root==operation['candidate'] and s.native_baseline==operation['N0'] and s.baseline==operation['M'],'exact reconciled candidate and baselines');checkpoint=p.export(r,s);b.write_new(out/'checkpoint.json',checkpoint)
  newhost={'format':'native-operation-host/v1','repository':operation['repository'],'N0':operation['N0'],'M':operation['M'],'expected_latest':s.root,'checkpoint_sha256':b.sha(checkpoint),'core_pin':p.PIN,'origin_build_runtime_sha256':operation['origin_build_runtime_sha256'],'runtime_sha256':a.runtime_sha256,'operation_sha256':a.operation_sha256,'state':s.state,'literary_approval_added':False,'technical_only':True};hostraw=b.canonical(newhost);b.write_new(out/'HOST.json',hostraw)
  response={'status':'RECOVERED' if recover else 'APPLIED','root':s.root,'host_sha256':b.sha(hostraw),'checkpoint_sha256':b.sha(checkpoint),'state':s.state,'seconds':time.monotonic()-start,'cold_calls':0,'technical_only':True,'literary_approval_added':False}
 finally:r.close()
 print(json.dumps(response))

def parser():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['query','prepare','apply','recover']);p.add_argument('--runtime',required=True);p.add_argument('--runtime-sha256',required=True);p.add_argument('--repository',required=True);p.add_argument('--expected-latest',required=True);p.add_argument('--host');p.add_argument('--host-sha256');p.add_argument('--checkpoint');p.add_argument('--target');p.add_argument('--request');p.add_argument('--request-sha256');p.add_argument('--operation');p.add_argument('--operation-sha256');p.add_argument('--output');p.add_argument('--failpoint',choices=['before_cas','after_cas']);return p
if __name__=='__main__':
 a=parser().parse_args()
 h=b.host(a.runtime,a.runtime_sha256)
 with h.local_environment():
  if a.command=='query':query(a)
  elif a.command=='prepare':prepare(a)
  else:execute(a,a.command=='recover')
