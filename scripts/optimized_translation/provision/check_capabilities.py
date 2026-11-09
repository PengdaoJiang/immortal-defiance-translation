#!/usr/bin/env python3
"""Probe semantic runtime capabilities without reading project content.

This does not certify an operating system or run a full-book build. Each actual
filesystem/process configuration must provide the requested operation semantics.
"""
import argparse,json,pathlib,sys,tempfile
import build_runtime as b

REQUIRED=('exclusive_create','nofollow_read','file_sync','directory_sync','publish_noreplace','atomic_replace','repository_lock','worker_limits','resource_snapshot','process_group_supervision')
def check(runtime,runtime_sha256,scratch_root=None):
 h=b.host(runtime,runtime_sha256)
 with tempfile.TemporaryDirectory(prefix='native-capability-check-',dir=scratch_root) as directory:
  result=h.platform.probe(pathlib.Path(directory),required=REQUIRED)
 return {'format':'runtime-semantic-capability-probe/v1','status':'PASS_REQUESTED_CAPABILITIES','requested':list(REQUIRED),'capabilities':result,'source_reads':0,'full_build_run':False,'other_hosts_certified':False}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--runtime',required=True);p.add_argument('--runtime-sha256',required=True);p.add_argument('--scratch-root');a=p.parse_args()
 try:r=check(a.runtime,a.runtime_sha256,a.scratch_root)
 except Exception as error:
  print(json.dumps({'status':'CAPABILITY_CHECK_FAILED','error_type':type(error).__name__,'error':str(error),'source_reads':0,'full_build_run':False}));sys.exit(2)
 print(json.dumps(r))
