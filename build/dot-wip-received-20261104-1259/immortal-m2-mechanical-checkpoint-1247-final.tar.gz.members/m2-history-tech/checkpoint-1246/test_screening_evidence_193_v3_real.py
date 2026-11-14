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
p.ROOT=p.Path(root);manifest=json.loads((root/'data/nomenclature/manifest.json').read_bytes());critical='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0';_,doc,watch=p._m2_load_signed_current_screening(manifest['screening_evidence'],critical);v=p._m2_exact_screening_evidence_view(doc);assert sum(len(x.paths) for x in v[:2])==193 and len(v[2].paths)==2
refs={r['path']:r for g in doc['dispositions'] for r in g['evidence'] if isinstance(r,dict) and set(r)=={'path','sha256'}};target=next(x for x in v[1].paths if x in refs);assert not (root/target).exists();absent=set();read,verify=p._m2_screening_evidence_reader(None,critical,manifest,doc,None,input_count=0,item_count=0,evidence_view=v,evidence_absent=absent);assert read(refs[target])==root/target;verify();print('real signed Git 193-slot evidence views; selected missing original verified and watched',flush=True)
wrong=dict(refs[target],sha256='0'*64)
try:read(wrong)
except p.PipelineError:print('changed evidence SHA rejected',flush=True)
else:raise AssertionError('altered SHA accepted')
try:p._m2_exact_screening_evidence_view({'tp_source_migration':{'evidence':[]},'dispositions':[]})
except p.PipelineError:print('unbound screening rejected',flush=True)
else:raise AssertionError('unsigned evidence set accepted')
for target in (
 'build/cli-construction/m2-unmaterialized-chinese-adoptions-20261011-em/job-01/build/chinese-successor-candidate/candidate/chinese-successors/organizations-seven-bounded-dispositions.tsv',
 'build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01/build/candidate-root/chinese-successors/organizations-R040-use-addenda.tsv'):
 assert target in refs and read(refs[target])==root/target
 path,raw=p._m2_screening_locked_bytes(refs[target],v,set())
 assert p.sha256_bytes(raw)==refs[target]['sha256'] and len(raw)==(42910 if 'seven-bounded' in target else 1048)
 try:p._m2_screening_locked_bytes(refs[target],(v[0],v[1],v[0]),set())
 except p.PipelineError:pass
 else:raise AssertionError('forged organization source-lock view accepted')
verify();print('both organization originals bound to their exact retained source locks, fake lock view rejected',flush=True)
print('mechanical evidence-only test, no acceptance',flush=True)
