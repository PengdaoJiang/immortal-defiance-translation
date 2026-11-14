"""Two exact signed external input originals, no literary acceptance."""
import csv,hashlib,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
root=H/'new-m1-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root);v=p._m2_exact_external_input_view()
for ref,size in zip(p.M2_EXTERNAL_INPUT_LOCKS[1:3],(2261200,978358),strict=True):
 assert not (root/ref['path']).exists();raw=p._m2_external_input_original(ref,v);assert type(raw) is bytes and len(raw)==size and p.sha256_bytes(raw)==ref['sha256'];print('exact input',ref['path'],len(raw),ref['sha256'],flush=True)
rows=list(csv.DictReader((root/'data/nomenclature/items.tsv').open(),delimiter='\t')); owners={row['item_id']:row for row in rows}
inputs=p.m2_external_input_census(owners,_input_view=v);print('actual census:',len(inputs),'inputs, TP',sum(bool(x.get('tp')) for x in inputs.values()),'no acceptance',flush=True)
ref=dict(p.M2_EXTERNAL_INPUT_LOCKS[1],sha256='0'*64)
try:p._m2_external_input_original(ref,v)
except p.PipelineError:print('wrong SHA rejected',flush=True)
else:raise AssertionError('mutated SHA accepted')
