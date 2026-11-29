import argparse
import sys,tempfile,time,copy,json,shutil,hashlib
from pathlib import Path
from core import Core,rowsha,tsv_rows,enc
OLD=Path(__file__).resolve().parent/'reference_previous'
sys.path.append(str(OLD))
from field_store import FieldStore
parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--reverse',action='store_true');parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();REPO=args.repo.resolve()
if args.report.exists():parser.error('report already exists; choose a new path')
def plan(e,label):
 h,s,b,rows,terms,v=e.snapshot();graph=json.loads((e.root/h['dependencies']).read_bytes());p=dict(expected_revision=h['revision'],experiment=True,unknowns=['synthetic mechanical trial; not literary acceptance'],decision='CONSOLIDATION-FIXTURE',patches=[],reviewed={})
 candidates=[i for i,r in rows.items() if r['kind']=='paragraph' and 'presentation' not in r]
 if label=='glossary_metadata':
  before=tsv_rows(terms['terms.tsv'])[0];after=dict(before,notes=before['notes']+' SYNTHETIC METADATA')
  p['glossary_changes']=[dict(file='terms.tsv',key=before['term_id'],before=before,after=after,coverage=dict(status='complete',basis='metadata only; no spelling/use change',ids=[]))]
  if isinstance(e,Core):
   i=next(i for i in candidates if before['zh'] in '\n'.join(rows[i]['zh_critical']));p['reviewed']={i:rowsha(rows[i])}
   p['glossary_changes'][0]['coverage']=dict(status='confirmed-subset',basis='synthetic metadata-only benchmark, no semantic acceptance',ids=[i],view_identity=h['status']['view_identity'],confirmed_uses=[dict(id=i,before_sha256=rowsha(rows[i]),sense='synthetic benchmark assertion',decision_basis='not literary judgment',relation='confirmed-use',view_identity=h['status']['view_identity'])])
 else:
  ids=candidates[:41684 if label=='dense' else 1];proposed=dict(rows)
  for i in ids:
   n=copy.deepcopy(rows[i])
   if label=='local_note':n['reader_notes']=n.get('reader_notes',[])+['Synthetic local reader note.']
   else:n['en']+=' [SYNTHETIC]'
   proposed[i]=n;p['patches'].append(dict(id=i,before_sha256=rowsha(rows[i]),after=n))
  closure=set(ids);q=list(ids)
  while q:
   for j in graph.get(q.pop(),[]):
    if j not in closure:closure.add(j);q.append(j)
  p['reviewed']={i:rowsha(proposed[i]) for i in closure}
 return p
def digest_view(e):
 revision,rows,terms,plain,status=(e._test_current_views(True) if isinstance(e,Core) else e.current_views(True))
 h=hashlib.sha256()
 for row in rows.values():h.update(enc(row).encode());h.update(b'\n')
 return dict(rows_sha=h.hexdigest(),english_sha=hashlib.sha256(plain).hexdigest(),terms={k:hashlib.sha256(v).hexdigest() for k,v in terms.items()},status_kind=status['kind'],unknowns=status['unknowns'],revision=revision)
report={'scope':'warmed local real corpus, synthetic mechanically reviewed plans; no literary acceptance; same input and correctness oracle','trials':[]}
with tempfile.TemporaryDirectory(prefix='consolidated-fair-') as td:
 root=Path(td);seed=Core(root/'seed',REPO);t=time.perf_counter();seed.import_project();report['initial_import_seconds']=time.perf_counter()-t;report['initial_payload']=seed.payload()
 for label in ('glossary_metadata','single','local_note','dense'):
  results=[]
  for title,cls in ([('consolidated',Core),('old',FieldStore)] if args.reverse else [('old',FieldStore),('consolidated',Core)]):
   path=root/(label+'-'+title);e=cls(path,REPO);e.import_project();e.set_budget(int(report['initial_payload']*1.5));before=e.payload()
   t=time.perf_counter();p=plan(e,label);planning=time.perf_counter()-t
   t=time.perf_counter();prepared=e.prepare(p);prepare=time.perf_counter()-t;peak=e.payload();t=time.perf_counter();e.publish(prepared);publish=time.perf_counter()-t
   t=time.perf_counter();observed=digest_view(e);oracle=time.perf_counter()-t
   results.append(dict(implementation=title,planning_seconds=planning,prepare_seconds=prepare,publish_seconds=publish,oracle_seconds=oracle,before_payload=before,prepared_payload=peak,peak_ratio=peak/before,after_payload=e.payload(),metrics=getattr(e,'metrics',None),observed=observed))
   # Delete only this TemporaryDirectory's isolated trial, never repository inputs.
   shutil.rmtree(path)
  compared=('rows_sha','english_sha','terms','revision')
  assert all(results[0]['observed'][k]==results[1]['observed'][k] for k in compared),label
  report['trials'].append(dict(workload=label,equal_rendered_outputs=True,status_comparison="source-first and frozen import provenance retained separately, not declared equivalent",results=results))
  print(label,[(r['implementation'],round(r['prepare_seconds'],3)) for r in results],flush=True)
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,indent=2)+'\n')
