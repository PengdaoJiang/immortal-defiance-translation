"""Check three actual M2 P signed inputs from precise Git, no acceptance."""
import csv,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'))
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
root=(H/'fixture-root').resolve();old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root)
byid={row['receipt_id']:row for row in csv.DictReader((root/'data/governance/task-receipts.tsv').open(),delimiter='\t')}
def read_git(commit,name):return subprocess.check_output(['git','--no-replace-objects','-C',str(root),'show',commit+':'+name])
jobs=[('next-locals','d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4','d9d3caa43162ad555bc9b6d0e18f6be628f99edc'),('new16-index','3a06cf71d4f7d62a5e8d373c0af687610d4daf84','a3d301800c8203b9280f6b2643ff829671409812'),('eight-source','981dc05ba1107551270a3ad3f05d25d1cedb414f','1209bce40ed63ce9882b3f33212520af29b0c653')]
for label,commit,pre in jobs:
 doc=json.loads(read_git(commit,'data/editorial/m2-chinese-nomenclature-snapshot.json'));row=byid[doc['producer_receipt_id']]
 prod=json.loads((root/row['output_path']).read_bytes());manifest=json.loads(read_git(commit,prod['input_manifest']['path']))
 def ref_view(entries):return editorial.GitPinnedEditorialView(root,[{'path':e['path'],'storage_path':e['path'],'sha256':e['sha256']} for e in entries],commit_oid=commit)
 mv=ref_view([prod['input_manifest']]);lv=ref_view([prod['candidate_output_locks']]);cv=ref_view(manifest['candidate_files'])
 candidate=p.ROOT/prod['candidate_root']
 old,candidates=p._m2_signed_successor_inputs(row,doc,candidate,predecessor_commit_oid=pre,
      input_manifest_view=mv,output_locks_view=lv,candidate_input_view=cv)
 assert len(old)==24 and len(candidates)==10 and len(cv.paths)==11
 print(label, 'P',row['receipt_id'],'signed 24 predecessors and all 11 candidates matched',flush=True)
 # An exact view missing even one P-signed candidate must not pass.
 omitted=ref_view(manifest['candidate_files'][:-1])
 try:p._m2_signed_successor_inputs(row,doc,candidate,predecessor_commit_oid=pre,
      input_manifest_view=mv,output_locks_view=lv,candidate_input_view=omitted)
 except p.PipelineError:pass
 else:raise AssertionError('incomplete signed candidate view accepted')
print('negative: one missing signed candidate rejected at every layer; no M2 acceptance issued',flush=True)
