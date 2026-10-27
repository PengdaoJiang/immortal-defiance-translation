"""Add only the original P's named direct C components and exact original relative-path aliases."""
import shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v5'
def main():
 assert not OUT.exists()
 old=WORK/'evidence-archive-v4/installation-root'/TARGET/'archive-index-v3.json';index=js(old);known={(r['original_path'],r['sha256']) for r in index['files']};additions=[]
 def add(p,h,reason):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=OUT/'installation-root'/TARGET/'original-files'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':reason,'installed':False};index['files'].append(r);known.add((rel(p),h));additions.append(r)
 cp=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013'
 lock=cp/'safe-segment-output-locks.json';report=verify(lock,sha(lock))
 for r in report['files']:add(ROOT/r['path'],r['sha256'],'original culture P bounded direct-C attachment check')
 add(lock,sha(lock),'original culture P bounded attachment check lock')
 checks=jl(cp/'direct-C-dependency-check.jsonl')
 for r in checks:add(ROOT/r['required_original_path'],r['sha256'],'effective A directly required original C component; exact P-identified missing archive edge')
 for name,h in [('read-evidence.jsonl','7F05304E8CFDCB743806A6272BFF2D3CC5CD94F5BB8F17E0277FD412B79ADDF7'),('qa.json','05831B039C30CD1E960C9BB16E8E3F2B3AD49D7B213AFBA21D759B45017626AD')]:
  add(ROOT/'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-01'/name,h,'original C relative-path file, resolved by exact path recorded in effective A input lock, not adjacent differently authored file')
 core=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/nom138-representation-20261013/output-locks.json'
 report=verify(core,'59F0E2CE809B49C0B1C8B690912C25C73715C8B6CC00A38CB0818003D548088D');add(core,sha(core),'same P exact existing-form owner relationship lock')
 for r in report['files']:add(ROOT/r['path'],r['sha256'],'same P exact NOM138 existing form / owner representation')
 byhash={r['sha256']:r for r in index['files']};remaining=[]
 for r in index['unresolved_exact_bytes']:
  if r['expected_sha256'] in byhash:r['archived_exact_byte_alias']=byhash[r['expected_sha256']]['formal_target_path']
  else:
   assert Path(r['target']).name in ('stdout.jsonl','request.json'),r
   r['artifact_boundary']='host-managed request/stdout historical hash; substantive P/C/A source is separately archived. Not replaced, not claimed recovered.';remaining.append(r)
 index['unresolved_exact_bytes']=remaining;index['predecessor_index']={'path':rel(old),'sha256':sha(old)}
 idx=OUT/'installation-root'/TARGET/'archive-index-v4.json';save(idx,index)
 save(OUT/'qa.json',{'P_identified_direct_C_checks':len(checks),'all_named_direct_C_hashes_present':all(r['sha256'] in byhash for r in checks),'new_exact_files':len(additions),'unavailable_historical_host_hash_edges':len(remaining),'unique_historical_host_paths':sorted({r['target'] for r in remaining}),'substantive_missing_among_this_bounded_check':0,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print({'lock':sha(OUT/'output-locks.json'),'index':sha(idx),'added':len(additions),'historical_host_edges':len(remaining)})
if __name__=='__main__':main()
