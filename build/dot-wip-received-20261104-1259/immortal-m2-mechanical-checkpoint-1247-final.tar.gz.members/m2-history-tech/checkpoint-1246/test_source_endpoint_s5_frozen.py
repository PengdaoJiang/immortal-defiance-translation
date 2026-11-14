"""Read three actual M2 signed layers in a new-M1 fixture; never issue acceptance."""
import csv,io,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H/'endpoint-s5-frozen'),str(H.parent/'source-successor-tech')]
from scripts import novel_pipeline as p, editorial_delta as ed
from historical_source_inputs import load_exact_source_history
root=(H/'new-m1-fixture').resolve(); old=p.ROOT
for name,val in list(vars(p).items()):
 if isinstance(val,Path):
  try: rel=val.relative_to(old)
  except ValueError: continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root)
def git(commit,path):return subprocess.check_output(['git','--no-replace-objects','-C',str(root),'show',commit+':'+path])
def view(commit,refs):return ed.GitPinnedEditorialView(root,[{'path':e['path'],'storage_path':e['path'],'sha256':e['sha256']} for e in refs],commit_oid=commit)
reg=(root/'data/governance/task-receipts.tsv').read_bytes(); rows=list(csv.DictReader(io.StringIO(reg.decode()),delimiter='\t')); byid={x['receipt_id']:x for x in rows}
jobs=[('d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4','d9d3caa43162ad555bc9b6d0e18f6be628f99edc'),('3a06cf71d4f7d62a5e8d373c0af687610d4daf84','a3d301800c8203b9280f6b2643ff829671409812'),('981dc05ba1107551270a3ad3f05d25d1cedb414f','1209bce40ed63ce9882b3f33212520af29b0c653')]
source,_=load_exact_source_history(root,ed); configs={}
for i,(commit,pre) in enumerate(jobs):
 doc=json.loads(git(commit,'data/editorial/m2-chinese-nomenclature-snapshot.json')); pid=doc['producer_receipt_id']; prod=json.loads((root/byid[pid]['output_path']).read_bytes()); man=json.loads(git(commit,prod['input_manifest']['path']))
 project=[{'path':byid[doc[k]]['output_path'],'sha256':byid[doc[k]]['output_sha256']} for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')]
 configs[pid]={'predecessor_commit_oid':pre,'manifest':view(commit,[prod['input_manifest']]),'locks':view(commit,[prod['candidate_output_locks']]),'candidates':view(commit,man['candidate_files']),'project':view(commit,project),'source':source if i==2 else None}
current=json.loads((root/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes()); selected={r['receipt_id'] for r in rows if r['stage']=='M1' and r['role']=='adjudicator' and r['status']=='accepted'};selected.add(current['adjudication_receipt_id'])
report=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.ROOT,include_review_ancestors=True)
assert report['valid'],report['errors'][:4]
*_,corpus,critical=p._current_corpus_for_assembly()
try:p._m2_source_evidence_endpoint(current,report,critical,project_views={})
except p.PipelineError:print('missing signed PROJECT view rejected',flush=True)
else:raise AssertionError('empty views accepted')
print('starting real three-layer endpoint; awaiting preserved M1 full proof',flush=True)
open0=p.Path.open
endpoint,history,candidate,originals,watched=p._m2_source_evidence_endpoint(current,report,critical,project_views=configs)
assert endpoint['producer_receipt_id']=='RCP-20261023-7631' and len(originals)==24
p._m2_verify_source_watched(watched)
assert p.Path.open is open0
print('actual 3-layer endpoint reached signed eight-source P; 24 old bytes watched; no global hook or acceptance',flush=True)
