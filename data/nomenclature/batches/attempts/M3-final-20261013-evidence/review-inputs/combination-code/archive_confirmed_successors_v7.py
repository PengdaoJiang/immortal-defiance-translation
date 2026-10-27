"""Bounded exact-byte archival of three current P packets and their named inputs."""
import shutil
from pathlib import Path
from prepare_use_association import sha,js,save,rel,verify
from compose_confirmed_successor_v6 import INPUTS,WORK,ROOT,TASK
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v7'
def main():
 assert not OUT.exists()
 old=WORK/'evidence-archive-v6/installation-root'/TARGET/'archive-index-v5.json';assert sha(old)=='F3D9178EE0C8FEA60940312C64E85DC09BD6FB7E237F433538A9F13C66DB45A4'
 index=js(old);known={(r['original_path'],r['sha256']) for r in index['files']};added=[];checks=[];mechanical=[]
 def add(p,h,role):
  assert sha(p)==h,(rel(p),h,sha(p))
  if str(p).startswith(str(WORK)):
   mechanical.append({'path':rel(p),'sha256':h,'boundary':'Frozen mechanical predecessor, not original literary evidence; exact input hash retained, not miscounted as P/C/A.'});return
  checks.append({'path':rel(p),'sha256':h,'role':role})
  if (rel(p),h) in known:return
  dst=OUT/'installation-root'/TARGET/'original-files-v6'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  row={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':role,'installed':False};index['files'].append(row);known.add((rel(p),h));added.append(row)
 for directory,h in INPUTS:
  for name in ('output-locks.json','input-locks.json'):
   p=directory/name;report=verify(p,h if name=='output-locks.json' else sha(p));add(p,sha(p),'exact original-P successor manifest')
   for row in report['files']:add(ROOT/row['path'],row['sha256'],'current P successor packet or explicitly named complete effective input')
 assert all(sha(ROOT/r['candidate_local_path'])==r['sha256'] for r in index['files'])
 index['predecessor_index']={'path':rel(old),'sha256':sha(old)};index['current_successor_bound_checks']=checks
 index['current_archive_boundary']='Added only the three original-P exact successor packets and their individually hash-locked inputs. This is byte reachability, not literary final confirmation or a claim that arbitrary unlisted dependency edges were examined.'
 idx=OUT/'installation-root'/TARGET/'archive-index-v6.json';save(idx,index)
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'added_files':len(added),'named_input_checks':len(checks),'catalogue_entries':len(index['files']),'all_catalogue_files_hash_checked':True,'frozen_mechanical_input_checks':mechanical,'script_sha256':sha(Path(__file__)),'status':'candidate-local only; preserve prior indices for signed P'})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print({'lock':sha(OUT/'output-locks.json'),'index':sha(idx),'added':len(added),'checks':len(checks)})
if __name__=='__main__':main()
