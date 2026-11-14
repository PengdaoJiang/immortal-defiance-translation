"""Pinned screening evidence read test, without literary adjudication."""
import copy,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
root=H/'new-m1-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root);manifest=json.loads((root/'data/nomenclature/manifest.json').read_bytes());critical='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0';_,doc,watch=p._m2_load_signed_current_screening(manifest['screening_evidence'],critical);v=p._m2_exact_screening_evidence_view(doc);assert sum(len(x.paths) for x in v)==191
refs={r['path']:r for g in doc['dispositions'] for r in g['evidence'] if isinstance(r,dict) and set(r)=={'path','sha256'}};target=next(x for x in v[1].paths if x in refs);assert not (root/target).exists();absent=set();read,verify=p._m2_screening_evidence_reader(None,critical,manifest,doc,None,input_count=0,item_count=0,evidence_view=v,evidence_absent=absent);assert read(refs[target])==root/target;verify();print('real signed Git 191-slot evidence views; selected missing original verified and watched',flush=True)
wrong=dict(refs[target],sha256='0'*64)
try:read(wrong)
except p.PipelineError:print('changed evidence SHA rejected',flush=True)
else:raise AssertionError('altered SHA accepted')
try:p._m2_exact_screening_evidence_view({'tp_source_migration':{'evidence':[]},'dispositions':[]})
except p.PipelineError:print('unbound screening rejected',flush=True)
else:raise AssertionError('unsigned evidence set accepted')
print('mechanical evidence-only test, no acceptance',flush=True)
