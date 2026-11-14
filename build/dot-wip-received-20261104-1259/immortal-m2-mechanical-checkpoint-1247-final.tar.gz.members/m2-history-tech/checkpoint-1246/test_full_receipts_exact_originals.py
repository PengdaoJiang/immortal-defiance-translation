"""Full governance validation via 76 exact known Git originals, no selected-report shortcut."""
import csv,hashlib,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p, editorial_delta as ed
root=(H/'new-m1-fixture').resolve(); old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try: rel=value.relative_to(old)
  except ValueError: continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root)
hits=json.loads((H/'missing-dossier-fixed-commit-hits.json').read_bytes())['hits'];reg=root/'data/governance/task-receipts.tsv'; rawreg=reg.read_bytes(); rows={row['receipt_id']:row for row in csv.DictReader(rawreg.decode('utf-8-sig').splitlines(),delimiter='\t')}; assert len(hits)==76
by_commit={}; seen={}
for rid,x in hits.items():
 assert rows[rid]['output_path']==x['path'] and rows[rid]['output_sha256']==x['sha256']
 assert x['path'] not in seen or seen[x['path']]==x['sha256'];seen[x['path']]=x['sha256']
 by_commit.setdefault(x['commit'],[]).append({'path':x['path'],'storage_path':x['path'],'sha256':x['sha256']})
views=[ed.GitPinnedEditorialView(root,refs,commit_oid=commit) for commit,refs in by_commit.items()]; names={name:view for view in views for name in view.paths}; assert len(names)==76
watched={}; missing=set()
def reader(name):
 path=root/name
 if not path.resolve().is_relative_to(root):raise RuntimeError('path escapes fixture')
 if path.exists():
  data=path.read_bytes(); digest=hashlib.sha256(data).hexdigest(); prior=watched.setdefault(name,digest)
  if prior!=digest:raise RuntimeError('live evidence drift')
  return data
 if name not in names:raise RuntimeError('no exact signed original: '+name)
 missing.add(name);return names[name].read_bytes(name)
report=p._pipeline_governance.validate_task_receipts(workspace_root=root,byte_reader=reader)
assert reg.read_bytes()==rawreg
for name,digest in watched.items():
 path=root/name
 if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise RuntimeError('live evidence changed: '+name)
for name in missing:
 if (root/name).exists():raise RuntimeError('retired physical path reappeared: '+name)
for view in views:view.verify()
print('full actual registry validation:',{'valid':report['valid'],'receipt_count':report['receipt_count'],'accepted_chains':report['accepted_chains'],'errors':len(report['errors']),'git_originals_used':len(missing),'physical_paths_watched':len(watched)},flush=True)
for err in report['errors'][:20]:print('ERROR',err,flush=True)
print('mechanical full-registry report only; no M2 acceptance',flush=True)
