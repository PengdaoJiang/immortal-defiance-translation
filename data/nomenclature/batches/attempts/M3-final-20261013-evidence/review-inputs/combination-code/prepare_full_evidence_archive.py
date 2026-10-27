"""Preserve complete effective package folders and bounded explicit locked dependency edges."""
import json,re,shutil
from collections import deque
from pathlib import Path
from prepare_use_association import sha,js,tsv,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OUT=WORK/'evidence-archive-v4';SOL=ROOT/'build/cli-construction/m3-scope-assembly-sol-20261013'

def main():
 assert not OUT.exists()
 previous=WORK/'standard-packages-species-repair-v4/installation-root'/TARGET/'archive-index-v2.json'
 index=js(previous);catalogue=list(index['files']);known={(x['original_path'],x['sha256']) for x in catalogue};queue=deque();unresolved=[];edges=[];hashcache={}
 def digest(p):
  p=p.resolve()
  if p not in hashcache:hashcache[p]=sha(p)
  return hashcache[p]
 def relevant(raw):return ('/m3-' in raw.lower() or '/m3_' in raw.lower() or '/M3-' in raw) and not raw.startswith(rel(WORK))
 def add(src,expected=None,role='explicit source dependency'):
  if not src.is_file():return False
  h=digest(src)
  if expected and h.upper()!=expected.upper():return False
  raw=rel(src)
  if (raw,h) not in known:
   dst=OUT/'installation-root'/TARGET/'original-files'/raw;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
   catalogue.append({'original_path':raw,'sha256':h,'bytes':src.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':role,'installed':False});known.add((raw,h))
  if src.suffix=='.json' and any(w in src.name for w in ('input-lock','handoff-lock','output-lock','effective-representation')):queue.append(src)
  return True
 def visit_pairs(x,source):
  if isinstance(x,dict):
   for pk,hk in [('path','sha256'),('source_path','source_sha256'),('path','file_sha256'),('file','sha256')]:
    raw=x.get(pk);h=x.get(hk)
    if isinstance(raw,str) and isinstance(h,str) and re.fullmatch('[0-9A-Fa-f]{64}',h):
     candidates=[ROOT/raw,source.parent/raw]
     existing=next((p for p in candidates if p.is_file()),None)
     if existing and existing.is_relative_to(ROOT) and relevant(rel(existing)):
      ok=add(existing,h,'exact file-hash dependency explicitly named by effective P/C/A lock')
      edges.append({'from':rel(source),'target':rel(existing),'expected_sha256':h,'resolved':ok})
      if not ok:unresolved.append({'from':rel(source),'target':rel(existing),'expected_sha256':h,'actual_sha256':digest(existing),'disposition':'historical locked bytes not replaced; independent checker must distinguish source-file from record hash'})
     elif relevant(raw):unresolved.append({'from':rel(source),'target':raw,'expected_sha256':h,'disposition':'historical path absent; do not invent replacement'})
   for v in x.values():visit_pairs(v,source)
  elif isinstance(x,list):
   for v in x:visit_pairs(v,source)
 # Exact effective package A folders are finite and identified by the inherited membership map.
 membership=tsv(WORK/'all-scopes-v4/candidate-root/materialization/m3-package-membership-after-reservations.tsv')
 authorities={(r['effective_package_A_path'],r['effective_package_A_sha256']) for r in membership}
 for raw,h in sorted(authorities):
  a=ROOT/raw;assert add(a,h,'locked effective package adjudication')
  for p in sorted(a.parent.rglob('*')):
   if p.is_file() and p.suffix.lower() in ('.md','.json','.jsonl','.tsv','.txt'):add(p,role='complete effective A package container, original authorship unchanged; role comes from actual chain not folder proximity')
 for job,h in [('job-01','23F3D623D9C53E0B432028A9994613E2B06325E64F3339FDD8BB25E30C67AF1F'),('job-02','B1A9F6B71B08F3CECE7E559A447126F4065C286330599DA048AD8333A1F82418')]:
  result=verify(SOL/job/'output-locks.json',h)
  add(SOL/job/'output-locks.json',h,'locked mechanical handoff; not literary authorship')
  for r in result['files']:add(ROOT/r['path'],r['sha256'],'locked mechanical scope handoff preserving exact source records')
  visit_pairs(js(SOL/job/'input-locks.json'),SOL/job/'input-locks.json')
 # The current four P input manifests are finite effective-input entry points, not an all-history scan.
 for name in ('culture-techniques','species-artifacts','names-titles','places-materials'):
  folder=ROOT/('build/native-construction/m3-p-'+name+'-20261013')
  for p in sorted(folder.rglob('*input-locks.json')):
   if '/final-standard-' in rel(p):continue
   add(p,role='current original P explicitly declared dependency manifest');visit_pairs(js(p),p)
 culture=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013/promotion-representation-output-locks.json'
 report=verify(culture,'F3A6B3C031AA8C35BA6A38F290B8539FA80DC5202BA3ECF9E68EA30F1BAEC7C6');add(culture,role='same P exact N4 representation proposal')
 for r in report['files']:add(ROOT/r['path'],r['sha256'],'same P exact N4 representation proposal; not accepted')
 processed=set()
 while queue:
  p=queue.popleft();key=(rel(p),digest(p))
  if key in processed:continue
  processed.add(key);visit_pairs(js(p),p)
 # Identical bytes at a formally archived alias satisfy availability without falsifying original paths.
 byhash={x['sha256']:x for x in catalogue};remaining=[]
 for x in unresolved:
  if x['expected_sha256'] in byhash:x['archived_exact_byte_alias']=byhash[x['expected_sha256']]['formal_target_path']
  else:remaining.append(x)
 archive=OUT/'installation-root'/TARGET/'archive-index-v3.json'
 save(archive,{'status':'candidate final evidence archive; exact source bytes, not acceptance or proof of whole-history reading','mechanical_task_id':'/root/m3_final_combination_astra','predecessor_index':{'path':rel(previous),'sha256':sha(previous)},'files':catalogue,'bounded_explicit_dependency_edges':edges,'historical_path_notices':unresolved,'unresolved_exact_bytes':remaining,'original_frozen_references_are_not_rewritten':True})
 save(OUT/'qa.json',{'effective_A_entrypoints':len(authorities),'total_catalogue_files':len(catalogue),'new_files':len(catalogue)-len(index['files']),'locked_dependency_manifests_followed':len(processed),'explicit_edges':len(edges),'unresolved_exact_bytes':remaining,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'archive_index_sha256':sha(archive),'files':len(catalogue),'unresolved':len(remaining)},ensure_ascii=False))
if __name__=='__main__':main()
