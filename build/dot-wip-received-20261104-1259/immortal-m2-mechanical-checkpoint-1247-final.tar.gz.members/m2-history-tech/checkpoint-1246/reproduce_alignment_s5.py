"""Reproduce the actual signed old alignment from 182 actual P records; no acceptance."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H/'s5-candidate'),str(H.parent/'source-successor-tech')]
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
from historical_source_inputs import load_exact_source_history
root=(H/'fixture-root').resolve();oldroot=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(oldroot)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root)
*_,current,critical=p._current_corpus_for_assembly();receipts=p._m1_current_scope_receipts(current)
assert receipts['valid'],receipts['errors']
view,refs=load_exact_source_history(root,editorial);witness=json.loads(view.read_bytes(refs[0]['path']))
old,oldsha=p._m2_source_predecessor_corpus(current,critical,receipts,refs,
 prior_critical_sha256=witness['before_critical_sha256'],evidence_view=view)
manifest=json.loads((root/'data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json').read_bytes());prior=manifest['accepted_successor']['source_predecessor']
rv=editorial.GitPinnedEditorialView(root,[{'path':prior['registry']['path'],'storage_path':'data/governance/task-receipts.tsv','sha256':prior['registry']['sha256']}],commit_oid='5b65c8b33dd3abee21ef546be266d420b0ac7553')
raw=rv.read_bytes(prior['registry']['path']);out,watched=p._m2_reproduce_signed_old_alignment(old,prior['registry'],raw,prior['alignment'])
assert out==(H.parent/'source-successor-tech/reproduced-zh-review-7A9D2398CF22.tsv').read_bytes()
assert len(watched)==546;rv.verify();view.verify()
try:p._m2_reproduce_signed_old_alignment(old,prior['registry'],raw+b'!',prior['alignment'])
except p.PipelineError:pass
else:raise AssertionError('wrong registry accepted')
print('real 182 P records / 546 actual output locks -> exact old alignment',p.sha256_bytes(out),'bytes',len(out),'old critical',oldsha,flush=True)
print('wrong registry rejected; no acceptance produced',flush=True)
