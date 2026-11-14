"""Actual full receipt registry through the new explicit scope, not selected-report acceptance."""
import sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
root=H/'new-m1-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root); op=p.Path.open
with p._m2_exact_current_receipt_originals():
 report=p.validate_task_receipts()
 assert report['valid'],report['errors'][:5]
 assert report['receipt_count']==3714 and report['accepted_chains']==465
 assert p.Path.open is op
 print('real full registry valid:',report['receipt_count'],'receipts',report['accepted_chains'],'accepted chains; no Path.open hook',flush=True)
assert p._M2_EXACT_RECEIPT_SCOPE.get() is None
print('scope closed; no M2 acceptance claimed',flush=True)
