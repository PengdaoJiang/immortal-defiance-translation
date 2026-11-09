#!/usr/bin/env python3
"""Bounded Git-authority entry. Preparation is not literary approval/publication."""
import argparse,hashlib,json,pathlib,sys,tempfile
from mainline_bridge import Snapshot,canonical,sha,need,literature_read,prepare_existing_adjudication
from scoped_source import build,qa
from git_install import prepare_tree
from combined_adjudication import FORMAT as COMBINED_A_FORMAT, prepare_combined_adjudication
from v04_presentation import SUCCESSOR as V04_PRESENTATION_A_FORMAT, bind_successor

def verify_pipeline(snapshot):
 # Verify actual imported Python source, not merely a clean HEAD label. Do not
 # execute untracked code from the project's scripts package.
 rows=snapshot.git('ls-tree','-r','-z',snapshot.commit,'--','scripts').split(b'\0');known=set();size=0
 for row in rows:
  if not row:continue
  meta,path=row.split(b'\t',1);path=path.decode();mode,kind,oid=meta.decode().split()
  if not path.endswith('.py'):continue
  need(kind=='blob' and mode=='100644','plain pipeline source');file=snapshot.repo/path;need(not file.is_symlink(),'pipeline symlink');raw=file.read_bytes();need(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==oid,'pipeline source differs from expected snapshot');known.add(path);size+=len(raw)
 actual={p.relative_to(snapshot.repo).as_posix() for p in (snapshot.repo/'scripts').rglob('*.py')};need(actual==known,'untracked pipeline Python source')
 return {'scripts_tree':snapshot.git('rev-parse',snapshot.commit+':scripts').strip().decode(),'source_files':len(known),'source_bytes':size}
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repository',required=True);parser.add_argument('--expected-head',required=True)
 subs=parser.add_subparsers(dest='command',required=True)
 read=subs.add_parser('read');read.add_argument('--unit',required=True);read.add_argument('--role-lock',action='append',default=[])
 admit=subs.add_parser('admit-source');admit.add_argument('--output',required=True)
 prep=subs.add_parser('prepare');prep.add_argument('--source-index',required=True);prep.add_argument('--source-index-sha256',required=True);prep.add_argument('--final-a-lock',action='append',required=True);prep.add_argument('--output',required=True)
 a=parser.parse_args();repo=pathlib.Path(a.repository).resolve()
 if a.command=='read':
  snapshot=Snapshot(repo,a.expected_head);snapshot.unchanged_head();view=literature_read(snapshot,a.unit,a.role_lock);snapshot.unchanged_head();print(json.dumps(view,ensure_ascii=False));return
 output=pathlib.Path(a.output).resolve();need(not output.exists(),'new output only; inspect prior outcome before retry')
 if a.command=='admit-source':
  snapshot=Snapshot(repo,a.expected_head);snapshot.unchanged_head();result=build(snapshot,output);snapshot.unchanged_head();print(json.dumps(result));return
 snapshot=Snapshot(repo,a.expected_head,a.source_index,a.source_index_sha256);snapshot.unchanged_head();plans=[];patches={}
 for lock in a.final_a_lock:
  if snapshot.doc(lock).get('format')==V04_PRESENTATION_A_FORMAT:
   selected=snapshot.doc(lock)['candidate_plan'];candidate=snapshot.doc(selected['path'])
   plan,files=bind_successor(snapshot,candidate,selected['sha256'],lock,a.source_index,a.source_index_sha256)
  elif snapshot.doc(lock).get('format')==COMBINED_A_FORMAT:
   plan,files=prepare_combined_adjudication(snapshot,lock,a.source_index,a.source_index_sha256)
  else:
   plan,files=prepare_existing_adjudication(snapshot,lock)
  need(not (set(files)&set(patches)),'overlapping batches require independent exact combination');plans.append(plan);patches.update(files)
 # Use the project's existing validator, without invoking the whole build or
 # turning validation-only output into permission/approval.
 code=verify_pipeline(snapshot)
 sys.path.insert(0,str(repo));output.mkdir(mode=0o700)
 with tempfile.TemporaryDirectory(prefix='verified-pipeline-pycache-') as pycache:
  previous=sys.pycache_prefix;sys.pycache_prefix=pycache
  try:
   from scripts import novel_pipeline
   result=qa(snapshot,plans,patches,novel_pipeline,a.source_index,a.source_index_sha256,output/'QA.json')
  finally:sys.pycache_prefix=previous
 prepared=prepare_tree(snapshot,plans,patches,[sha(canonical(p)) for p in plans])
 for i,plan in enumerate(plans):(output/('plan-'+str(i+1)+'.json')).write_bytes(canonical(plan))
 for path,raw in patches.items():
  target=output/'payloads'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 prepared.update(pipeline_code=code,qa_sha256=sha((output/'QA.json').read_bytes()),source_index_sha256=a.source_index_sha256,formal_writer_required=True,approval_from_existing_domain_originals_only=True)
 raw=canonical(prepared);(output/'PREPARED.json').write_bytes(raw);print(json.dumps({'prepared_sha256':sha(raw),**prepared}))
if __name__=='__main__':main()
