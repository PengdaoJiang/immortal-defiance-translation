import ast,sys,types,io,contextlib,json,tempfile,copy,unittest,hashlib,inspect
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;R=next(p for p in O.parents if (p/'scripts/novel_pipeline.py').exists());sys.path[:0]=[str(O),str(R)];import accept_project as w
from scripts import novel_pipeline as p,m5_bounded_freeze as b
class Independent(unittest.TestCase):
 def test_pins(self):
  raw=(O/'FROZEN.json').read_bytes();self.assertEqual((len(raw),w.sha(raw)),(864,'0CA27298B1E6DC2453E7A4E03E81D11FDCD75CE30640FB2AE853B22A63747221'))
  for row in json.loads(raw)['files']:
   raw=(O/row['path']).read_bytes();self.assertEqual((len(raw),w.sha(raw)),(row['bytes'],row['sha256']))
 def test_actual_interface_bind(self):
  inspect.signature(p._prepare_task_receipt_merge).bind(Path('candidate'),registry_path=Path('registry'))
  inspect.signature(p._temporary_receipt_registry).bind('text',prefix='test')
  inspect.signature(p._validate_document_receipts).bind([],Path('temporary'))
  inspect.signature(p._prepare_install_evidence_handoff).bind({},None)
  inspect.signature(p._install_with_evidence_handoff).bind({},verify=lambda:None,handoff=None)
 def callback(self,mode):
  tree=ast.parse((O/'accept_project.py').read_text());accept=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='accept');fn=next(x for x in accept.body if isinstance(x,ast.FunctionDef) and x.name=='verify')
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'translation/en/units').mkdir(parents=True);fake=types.SimpleNamespace(ROOT=root,PipelineError=RuntimeError);guard=b.ReadGuard(fake);guard.record_units()
   paths=[root/'registry',root/'approval',root/'gate'];before={x:b'original'+str(i).encode() for i,x in enumerate(paths)}
   for x,raw in before.items():x.write_bytes(raw)
   payloads={x:b'new'+str(i).encode() for i,x in enumerate(paths)};evidence=root/'status.json';calls=[];outcome={}
   if mode=='audit-fail':evidence.write_text('already exists')
   def status(_p,args):
    calls.append(args)
    if mode=='interrupt':raise KeyboardInterrupt('injected')
    if mode=='raise':raise RuntimeError('injected')
    if mode=='invalid-json':print('not JSON');return 0
    print(json.dumps({'scope':'M6-current-bounded-reuse','milestone':{'state':'accepted'},'snapshot_complete':True,'approval_complete':True}));return 2 if mode=='rc2' else 0
   def head():
    if mode=='head-drift':raise ValueError('HEAD drift')
   env=dict(w.__dict__,payloads=payloads,evidence=evidence,guard=guard,p=fake,reuse=types.SimpleNamespace(command_status=status),r={'reuse_input':{'path':'reuse.json','sha256':'A'*64},'expected_head':'a'*40},request_sha='B'*64,head_check=head,result=outcome)
   exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'actual-verify-body','exec'),env)
   try:
    with b.output_transaction(guard,tuple(payloads)):p._install_with_evidence_handoff(payloads,verify=env['verify'],handoff=None)
   except BaseException:
    self.assertNotEqual(mode,'ok')
   else:self.assertEqual(mode,'ok')
   self.assertEqual(len(calls),1)
   for x in paths:self.assertEqual(x.read_bytes(),payloads[x] if mode=='ok' else before[x])
   if mode!='audit-fail':self.assertTrue(evidence.exists())
   self.assertEqual(bool(outcome),mode=='ok')
 def test_real_writer_transaction_success(self):self.callback('ok')
 def test_rollback_status_exception(self):self.callback('raise')
 def test_rollback_interrupt(self):self.callback('interrupt')
 def test_rollback_bad_status(self):self.callback('rc2')
 def test_rollback_bad_json(self):self.callback('invalid-json')
 def test_rollback_audit_failure(self):self.callback('audit-fail')
 def test_rollback_post_status_drift(self):self.callback('head-drift')
 def test_duplicate_json_rejected(self):
  with self.assertRaises(ValueError):w.document(b'{"status":"not-started","status":"approved"}')
 def test_nonfinite_json_rejected(self):
  with self.assertRaises(ValueError):w.document(b'{"fake":NaN}')
 def test_nested_duplicate_and_overflow(self):
  for raw in [b'{"x":{"a":1,"a":2}}',b'{"x":[Infinity]}',b'{"x":-Infinity}',b'{"x":1e999}',b'{"x":-1e999}']:
   with self.assertRaises(ValueError):w.document(raw)
 def test_only_document_function_changed(self):
  def f(path):return {n.name:ast.dump(n) for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)}
  old=f(O.parent/'accept_project.py');new=f(O/'accept_project.py');self.assertEqual(set(old),set(new));self.assertEqual({n for n in old if old[n]!=new[n]},{'document'})
if __name__=='__main__':unittest.main(verbosity=2)
