"""Actual current P-signed NAME byte reader and guard, no literary acceptance."""
import sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
root=H/'new-m1-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root);op=p.Path.open
with p._m2_exact_current_receipt_originals():
 r=p.validate_task_receipts();assert r['valid'],r['errors'][:2]
 rows=p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=r)
 print('real actual P-signed NAME rows',len(rows),'no global Path.open hook',p.Path.open is op,flush=True)
 bad=dict(r);bad['by_id']=dict(r['by_id']);rid='RCP-20261025-7731';bad['by_id'][rid]=dict(r['by_id'][rid],output_sha256='0'*64)
 try:p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=bad)
 except p.PipelineError:print('changed P receipt report rejected',flush=True)
 else:raise AssertionError('changed P report accepted')
print('no M2 acceptance',flush=True)
