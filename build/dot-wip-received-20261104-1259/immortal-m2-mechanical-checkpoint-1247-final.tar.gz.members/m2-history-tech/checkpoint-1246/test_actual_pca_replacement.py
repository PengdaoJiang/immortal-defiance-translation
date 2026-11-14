"""Actual signed P/C/A outputs: byte substitutions fail; no acceptance issued."""
import csv,io,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'))
from scripts import novel_pipeline as p
r=H/'new-m1-fixture'
def git(c,path):return subprocess.check_output(['git','--no-replace-objects','-C',str(r),'show',c+':'+path])
stages=['d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4','3a06cf71d4f7d62a5e8d373c0af687610d4daf84','981dc05ba1107551270a3ad3f05d25d1cedb414f']
for commit in stages:
 doc=json.loads(git(commit,'data/editorial/m2-chinese-nomenclature-snapshot.json'));registry=git(commit,'data/governance/task-receipts.tsv');rows=list(csv.DictReader(io.StringIO(registry.decode()),delimiter='\t'));byid={r['receipt_id']:r for r in rows}
 ids=[doc[k] for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')];outputs={byid[i]['output_path']:git(commit,byid[i]['output_path']) for i in ids}
 def check(target=None):
  def read(logical):
   if logical=='data/governance/task-receipts.tsv':return registry
   raw=outputs[logical]
   return raw+b' ' if logical==target else raw
  return p._pipeline_governance.validate_selected_task_receipts(ids,workspace_root=r,byte_reader=read)
 actual=check(); assert actual['valid'],actual['errors'][:3]
 for rid in ids:
  bad=check(byid[rid]['output_path']);assert not bad['valid'],rid
 print(doc['producer_receipt_id'],'actual selected P/C/A pass, each of three byte substitutions rejects',flush=True)
print('real receipt-validator negatives only; not a full endpoint/acceptance test',flush=True)
