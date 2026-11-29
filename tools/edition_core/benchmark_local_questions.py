import argparse
import tempfile,time,json
from pathlib import Path
from core import Core,rowsha,sha,view_identity
from session import Session
parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();repo=args.repo.resolve()
if args.report.exists():parser.error('report already exists; choose a new path')
report={'scope':'real corpus, explicit synthetic local-retention judgment; not literary adequacy or complete semantic coverage','actions':[]}
with tempfile.TemporaryDirectory(prefix='local-judgment-') as td:
 e=Core(Path(td)/'store',repo);e.import_project();initial=e.payload();h,st,b,rows,terms,v=e.snapshot();graph=json.loads(e.object_bytes(h['dependencies']));imported_unknowns=set(h['status']['unknowns']);i=next(i for i,r in rows.items() if r['kind']=='paragraph' and i not in graph);r=rows[i]
 plan={'expected_revision':h['revision'],'decision':'SYNTHETIC MECHANICAL DEMONSTRATION','experiment':True,'unknowns':['Full semantic coverage and literary quality remain unproved'],'reviewed':{i:rowsha(r)},'open_local_questions':[{'id':'retain-demo','kind':'local-judgment','question':'Synthetic demonstration: retain the current local target; not a literary-quality adjudication.','ids':[i]}]}
 for label in ('open','resolve','noop'):
  if label=='resolve':
   h,st,b,rows,terms,v=e.snapshot();r=rows[i];quote=r['zh_critical'][0];plan={'expected_revision':h['revision'],'decision':'SYNTHETIC LOCAL RETENTION','experiment':True,'reviewed':{i:rowsha(r)},'resolve_local_questions':[{'id':'retain-demo','view_identity':view_identity(h),'ids':[i],'decision_basis':'Caller explicitly retains this target for mechanical isolation trial only; no real literary acceptance.','disposition':'retain','evidence':[{'id':i,'field':'zh_critical','quote':quote,'row_sha256':rowsha(r),'quote_sha256':sha(quote.encode())}]}]}
  elif label=='noop':plan={'expected_revision':e.snapshot()[0]['revision'],'decision':'NOOP'}
  t=time.perf_counter();p=e.prepare(plan);prepare=time.perf_counter()-t;peak=e.payload();t=time.perf_counter();e.publish(p);publish=time.perf_counter()-t;s=Session(e,True)
  report['actions'].append({'action':label,'prepare_seconds':prepare,'publish_seconds':publish,'staged_bytes':peak,'current_bytes':e.payload(),'unknowns':s.descriptor['status']['unknowns'],'kind':s.descriptor['status']['kind'],'plain_object_reused':not e.metrics['english_rendered']})
 report['initial_bytes']=initial;report['final_extra_bytes']=e.payload()-initial;report['local_registry_serialized_bytes']=len(json.dumps(s.local_questions(),ensure_ascii=False).encode());report['target_id']=i
 assert set(s.descriptor['status']['unknowns'])==imported_unknowns|{'Full semantic coverage and literary quality remain unproved'} and s.descriptor['status']['kind']=='experiment'
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
