"""Verify bounded effective literary dependencies, not repository history metadata."""
import hashlib,json
from collections import defaultdict,Counter
from pathlib import Path
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
ARCH=ROOT/'build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v6/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v5.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rel(p):return p.relative_to(ROOT).as_posix()
def save(n,x,lines=False):
 b=(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x) if lines else json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
assert sha(ARCH)=='F3D9178EE0C8FEA60940312C64E85DC09BD6FB7E237F433538A9F13C66DB45A4'
byhash=defaultdict(list)
for f in j(ARCH)['files']:byhash[f['sha256']].append(f)
required={}
def add(path,group,why):
 p=ROOT/path
 assert p.is_file(),path
 key=rel(p);required.setdefault(key,{'path':key,'packages':set(),'why':set()});required[key]['packages'].add(group);required[key]['why'].add(why)
def folder(path,group,why,predicate):
 for p in sorted((ROOT/path).rglob('*')):
  if p.is_file() and predicate(p):add(rel(p),group,why)
def literary(p):return p.suffix in {'.md','.tsv','.json','.txt'} and not any(x in p.name.lower() for x in ['handoff','input','output','audit','qa','preflight','reading','source-read','source-check','verification'])
# Complete main A dossiers and their declared item/use/group literary dispositions.
for group,foldername in [('allusions','M3-allusions-20261011-delegated-final'),('culture','M3-cultural-20261011-complete'),('other','M3-other-20261007-complete'),('techniques','M3-techniques-20261011-delegated-final')]:
 folder('data/nomenclature/batches/attempts/'+foldername,group,'effective main A and declared complete literary P/C or item/use disposition component',literary)
# Exact allusions P/C combination declared by the effective A input audit, excluding runtime/source readings.
a=j(ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/input-audit.json')
for r in a['checks']:
 path=r['path']
 if path.endswith('.md') and (path.startswith('build/cli-construction/') or path.startswith('data/nomenclature/batches/')) and not path.endswith(('reading-scope.md','README.md')):
  assert sha(ROOT/path)==r['sha256'];add(path,'allusions','direct P/C/effective view or A explicitly locked by allusions main A')
for name in ['replacement-payload.json']:
 add('build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01/'+name,'allusions','exact non-overlapping CN old/new composition')
# Technique main P/C exact tables, use rules and inherited literary manuscript.
t=j(ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/input-locks.json')
for r in t['files']:
 path=r['path'];p=ROOT/path
 if (path.startswith('build/cli-construction/') or path.startswith('data/nomenclature/batches/')) and (p.suffix in {'.md','.tsv'} or p.name in {'review-decisions.json','cy-exact-deltas.json','cy-usage-map.json'}) and not any(x in p.name for x in ['reading','source-coverage','source-check','local-chinese-needs']):
  assert sha(p)==r['sha256'];add(path,'techniques','direct literary main P/C or effective local A component named by techniques A')
# Already adjudicated local composition attachments; only these current literary chain directories.
local_groups={'M3-allusions-20261007-local-final':['allusions','techniques'],'M3-cultural-20261011-local-final':['culture'],'M3-other-20261011-local-final':['other','techniques','culture'],'M3-techniques-20261011-local-final':['techniques'],'M3-counterwalker-20261011-local-final':['techniques']}
for name,groups in local_groups.items():
 for group in groups:folder('data/nomenclature/batches/attempts/'+name,group,'applicable directly inherited A plus its complete exact P/C literary attachments',literary)
# Other main P/C and the CL/CT/CY/DA effective precise use-routing components.
direct=[('build/cli-construction/m3-final-natural-producers-20261007-bp/job-02',['literary.md','usage.md','n2-sources.md']),('build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01',['counter-review.md','item-review.md','usage-review.md','n2-review.md']),('build/cli-construction/m3-other-local-rework-20261007-cl/job-01',['producer.md','precise-delta.json','combined-preview.json','affected-use-routing.json','usage-routing.md']),('build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01',['counter-review.md','delta-review.json','delta-review.md','route-review.json','sources-and-limits.md']),('build/cli-construction/m3-three-local-downstream-20261007-cy/job-03',['producer.md','precise-old-new.json','affected-use-routing.successor.json','inherited-constraints.json']),('build/cli-construction/m3-four-ready-successor-counters-20261007-da/job-03',['counter-review.md','disposition.json'])]
for path,names in direct:
 for name in names:add(path+'/'+name,'other','effective other A explicitly inherits this main/local literary reasoning or precise route; not host request metadata')
# This real P's exact literary choices, no need to archive its utility code or unrelated timing metadata here.
own=['producer-preparation.md','representation-confirmations.jsonl','local-before-after.jsonl','scope-inheritance.jsonl','external-reading-note.md','strategy-supplement-20261013/producer-strategy-supplement.md','strategy-supplement-20261013/five-elements-proposal-addendum.md','strategy-supplement-20261013/carrier-and-root-choices.json','strategy-supplement-20261013/author-selections.json','strategy-supplement-20261013/strategy-deltas.jsonl','strategy-supplement-20261013/carrier-and-root-deltas.jsonl','strategy-supplement-20261013/current-use-head-projection-deltas.jsonl','final-candidate-check-20261013/producer-candidate-check.md','final-candidate-check-20261013/exact-required-carrier-repairs.jsonl','final-candidate-check-20261013/owner-carrier-decisions.json','final-candidate-check-20261013/669-current-producer-disposition.md','final-standard-check-20261013/promotion-representation-proposal.md','final-standard-check-20261013/promotion-representation-deltas.jsonl']
for name in own:add(rel(P/name),'all-four','exact current real P choice/conditions, inherited identity must remain visible')
results=[]
for path,r in sorted(required.items()):
 p=ROOT/path;h=sha(p);copies=byhash.get(h,[])
 for c in copies:assert sha(ROOT/c['candidate_local_path'])==h
 results.append({'required_original_path':path,'sha256':h,'bytes':p.stat().st_size,'packages':sorted(r['packages']),'actual_dependency':sorted(r['why']),'archive_exact_content_copies':[{'candidate_local_path':c['candidate_local_path'],'formal_target_path':c['formal_target_path']} for c in copies],'missing':not copies})
missing=[r for r in results if r['missing']]
save('required-literary-archive-check.jsonl',results,True);save('missing-effective-literary-attachments.json',{'archive_index_path':rel(ARCH),'archive_index_sha256':sha(ARCH),'scope':'bounded declared effective main/local P/C/A literary components only; not full history or runtime metadata','checked_components':len(results),'files':missing})
print(json.dumps({'checked':len(results),'missing':len(missing),'missing_paths':[r['required_original_path'] for r in missing]},ensure_ascii=False))
