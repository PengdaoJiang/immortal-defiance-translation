"""Isolated lifecycle tests for bounded receipt reader, not literary validation."""
import shutil,subprocess,sys,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
source=H/'new-m1-fixture'
with tempfile.TemporaryDirectory(prefix='m2-receipt-scope-',dir=H) as tmp:
 root=Path(tmp)/'root';subprocess.run(['git','clone','--shared','--no-checkout','--quiet',str(source),str(root)],check=True)
 reg=root/'data/governance/task-receipts.tsv';reg.parent.mkdir(parents=True);shutil.copyfile(source/'data/governance/task-receipts.tsv',reg)
 p.ROOT=p.Path(root);p.TASK_RECEIPTS_PATH=p.Path(reg);live=root/'data/test-only-live.txt';live.parent.mkdir(parents=True,exist_ok=True);live.write_bytes(b'unchanged');op=p.Path.open
 def read():return p._M2_EXACT_RECEIPT_SCOPE.get()[2]
 def expect(fn,label):
  try:fn()
  except p.PipelineError:print(label,'rejected',flush=True)
  else:raise AssertionError(label+' was not rejected')
 with p._m2_exact_current_receipt_originals():
  assert read()('data/test-only-live.txt')==b'unchanged'
  assert p.Path.open is op
 def drift():
  with p._m2_exact_current_receipt_originals():
   read()('data/test-only-live.txt');live.write_bytes(b'drifted')
 expect(drift,'physical drift on exit');live.write_bytes(b'unchanged')
 def exception_drift():
  with p._m2_exact_current_receipt_originals():
   read()('data/test-only-live.txt');live.write_bytes(b'drifted');raise RuntimeError('body error')
 expect(exception_drift,'physical drift on exceptional exit');live.write_bytes(b'unchanged')
 from scripts.m2_exact_receipt_originals import ORIGINALS
 logical=ORIGINALS[0][1];native=root/logical
 def reappearance():
  with p._m2_exact_current_receipt_originals():
   raw=read()(logical);native.parent.mkdir(parents=True,exist_ok=True);native.write_bytes(raw)
 expect(reappearance,'retired exact path reappearance');native.unlink()
 def broken_link():
  with p._m2_exact_current_receipt_originals():
   read()(logical);native.symlink_to('/tmp/no-such-target-for-m2-receipt')
 expect(broken_link,'broken-link receipt reappearance');native.unlink()
 def bad_missing():
  with p._m2_exact_current_receipt_originals():read()('data/undeclared-absent.json')
 expect(bad_missing,'undeclared absent path')
 def registry_drift():
  with p._m2_exact_current_receipt_originals():
   reg.write_bytes(reg.read_bytes()+b'\n');read()('data/governance/task-receipts.tsv')
 expect(registry_drift,'registry changed after scope opening')
 assert p._M2_EXACT_RECEIPT_SCOPE.get() is None and p.Path.open is op
 print('scope cleanup and no global Path.open hook confirmed; no acceptance',flush=True)
