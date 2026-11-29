import argparse
import tempfile,time,json,hashlib
from pathlib import Path
from core import Core,enc
from session import Session
parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();repo=args.repo.resolve()
if args.report.exists():parser.error('report already exists; choose a new path')
report={'scope':'real lexical evidence only, no semantic adjudication or accepted rename','queries':[]}
with tempfile.TemporaryDirectory(prefix='core-evidence-') as td:
 e=Core(Path(td)/'store',repo);e.import_project();before=e.payload();t=time.perf_counter();session=Session(e,True);report['session_seconds']=time.perf_counter()-t;t=time.perf_counter();bridge=session.evidence(repo);report['domain_load_seconds']=time.perf_counter()-t;report['domain_table_bytes_read']=bridge.locator.read_bytes
 for owner in ['ENT-0001','TERM-0001','TERM-0003']:
  t=time.perf_counter();result=bridge.query(owner);elapsed=time.perf_counter()-t;packet=result['candidates']
  assert result['coverage']=='unknown' and result['confirmed_uses']==[] and 'full_candidate_ids' not in packet
  report['queries'].append({'owner':owner,'seconds':elapsed,'candidate_rows':packet['candidate_rows'],'counts':packet['counts'],'example_rows':len(packet['examples']),'serialized_transient_packet_bytes':len(enc(result).encode()),'coverage':result['coverage'],'confirmed_uses':0})
 # Show actual phrase contexts as unresolved candidates; do not decide their senses.
 examples=[]
 for row in session._rows.values():
  text='\n'.join(row['zh_critical'])
  if '\u95ee\u9053' in text:
   examples.append({'id':row['target_segment_id'],'source_excerpt':text[:240],'target_excerpt':row['en'][:360],'classification':'unresolved lexical/phrase relation, not confirmed Dao use'})
   if len(examples)==2:break
 report['phrase_counterexamples']=examples;report['store_bytes_before']=before;report['store_bytes_after']=e.payload();report['persistent_candidate_bytes']=e.payload()-before
 assert report['persistent_candidate_bytes']==0
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=True,indent=2))
