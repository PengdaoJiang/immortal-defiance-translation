"""Actual current P/C/A plus exact Git screening, without accepting M2."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'))
from scripts import novel_pipeline as p
root=H/'new-m1-fixture';old=p.ROOT
for name,val in list(vars(p).items()):
 if isinstance(val,Path):
  try:rel=val.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root)
ref=json.loads((root/'data/nomenclature/manifest.json').read_bytes())['screening_evidence'];critical='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0'
path,doc,watched=p._m2_load_signed_current_screening(ref,critical)
assert not path.exists() and len(doc['dispositions'])==2181
p._m2_verify_source_watched(watched)
print('actual signed screening: SHA',ref['sha256'],'2181 groups, 9 watched, missing physical path; no M2 acceptance',flush=True)
for mutation in ({**ref,'sha256':'0'*64},{**ref,'path':ref['path']+'.other'}):
 try:p._m2_load_signed_current_screening(mutation,critical)
 except p.PipelineError:pass
 else:raise AssertionError('mutated reference accepted')
print('mutated SHA and path rejected',flush=True)
