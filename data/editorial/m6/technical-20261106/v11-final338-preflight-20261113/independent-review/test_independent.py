"""Independent metadata/negative tests. No target/source payload or real prepare/QA."""
import ast,copy,hashlib,json,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent; O=D.parent; sys.path.insert(0,str(O))
import test_combined338 as c
import test_wrapper338 as w
import test_p338 as g
R=c.R
class Independent(unittest.TestCase):
 def test_frozen_candidate_and_exact_before_after(self):
  raw=(O/'FROZEN.json').read_bytes();self.assertEqual(len(raw),4113);self.assertEqual(hashlib.sha256(raw).hexdigest(),'6e8238db3889923257eae3df07ac069fc5bc757ccff307d80772f4633c702c45')
  for row in json.loads(raw)['files']:
   b=(R/row['path']).read_bytes(); self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(row['bytes'],row['sha256']))
  for pair in json.loads((O/'CODE_BEFORE_AFTER.json').read_bytes()):
   for row in pair.values():
    b=(R/row['path']).read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(row['bytes'],row['sha256']))
 def test_real_old_new_partition_not_count_only(self):
  sel=json.loads((R/w.w['V11_FINAL338_RETENTION']['path']).read_bytes());new=json.loads((R/c.ns['V11_FINAL338_P'].replace('output-locks','changes')).read_bytes())['changes']
  addresses={};oldby={}
  for row in sel['selected_installed_en']:
   raw=json.loads((R/row['path']).read_bytes());ds=raw if isinstance(raw,list) else raw['changes']
   for i in row['selected_array_indices']:
    oldby[(row['path'],i)]=ds[i]
  self.assertEqual(len(oldby),253)
  for row in sel['overlap']:
   old=oldby[(row['delta_path'],row['change_index'])];n=new[row['new_index']]
   self.assertEqual(n['before'],old['after']);self.assertEqual(n['after'],row['new_after']);self.assertEqual(n['path'],row['path']);self.assertEqual(n.get('pointer',n.get('field')),row['pointer'])
   addresses[(row['path'],row['pointer'])]=1
  self.assertEqual(len(addresses),17);self.assertEqual(len(sel['notes']),1)
 def test_changed_p_revision_patch_or_field_rejected_by_exact_raw_pin(self):
  path=c.ns['V11_FINAL338_P'].replace('output-locks','changes');base=json.loads((R/path).read_bytes())
  for field in ('base_git_revision','base_file_sha256','after','source_record'):
   s=c.Snapshot();d=copy.deepcopy(base);d['changes'][0][field]='corrupt';s.mutations[path]=json.dumps(d).encode()
   with self.assertRaises(ValueError):c.ns['_v11_final338_observed'](s,c.ns['V11_FINAL338_A'],s.doc(c.ns['V11_FINAL338_A']))
 def test_current_identity_edge_drift_refused(self):
  s=c.Snapshot();ai=s.doc(c.ns['V11_FINAL338_A'].replace('output-locks','input-locks'));a=s.doc(c.ns['V11_FINAL338_A']);view,comp=c.ns['_v11_final338_selection'](s,a,ai)
  for row in view['target_bases']+view['source_inputs']+view['interfaces']:
   bad=dict(row);bad['sha256']='0'*64
   with self.assertRaises(ValueError):s.verify(bad)
 def test_source_record_check_executable_and_patch_drift(self):
  tree=ast.parse((O/'combined_adjudication.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='prepare_combined_adjudication')
  node=next(x for x in ast.walk(fn) if isinstance(x,ast.If) and "V11 complete original source record mismatch" in ast.unparse(x) and isinstance(x.test,ast.BoolOp))
  # Pick the minimal direct v11/source_record branch, not an enclosing unrelated block.
  self.assertEqual(ast.unparse(node.test),"v11_final338 and 'source_record' in change")
  code=compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'source-record-check','exec')
  changes=json.loads((R/c.ns['V11_FINAL338_P'].replace('output-locks','changes')).read_bytes())['changes'];rows=[x for x in changes if 'patch_ids' not in x]
  self.assertEqual(len(rows),99)
  for x in rows:
   record=copy.deepcopy(x['source_record']);env={'v11_final338':True,'change':x,'paragraph':record,'b':c.b};exec(code,env)
   record['patch_ids']=record.get('patch_ids',[])+['forged']
   with self.assertRaises(ValueError):exec(code,env)
 def fixture(self):
  t=w.Tests('test_true253_and17');t.setUp();return t
 def test_changed_unselected_old_after_refused(self):
  t=self.fixture();sel=t.sel;over={(x['delta_path'],x['change_index']) for x in sel['overlap']}
  for row in sel['selected_installed_en']:
   ds=t.s.doc(row['path']);ds=ds if isinstance(ds,list) else ds['changes']
   chosen=next((i for i in row['selected_array_indices'] if (row['path'],i) not in over),None)
   if chosen is not None:
    path,pointer,k=w.w['retained_address'](ds[chosen],t.bases);t.literary[w.w['UNIT_PATHS'].index(path)]['segments'][k]['en']+='changed';break
  with self.assertRaises(RuntimeError):t.run_check()
 def test_joint_1632_en_loss_refused(self):
  t=self.fixture();t.literary[1632-1604]['segments'][25]['en']='altered joint English'
  with self.assertRaises(RuntimeError):t.run_check()
 def test_pinned_selection_corruption_refused(self):
  t=self.fixture();path=w.w['V11_FINAL338_RETENTION']['path'];t.s.mutations[path]=t.s.read(path)+b' '
  with self.assertRaises(ValueError):t.run_check()
 def test_supersession_addresses_cannot_be_swapped(self):
  t=self.fixture();w.w['CONTRACT']['superseded_afters'][0]['change_index']+=10000
  with self.assertRaises(RuntimeError):t.run_check()
 def test_v12_actual_producer_still_recognized(self):
  p=R/'data/editorial/m6/v12/volume-producer-final2-20261113/output-locks.json';raw=p.read_text();doc=json.loads(raw)
  self.assertEqual(g.parse(raw,suffix='.json',expected_producer_task_id=doc['producer_task_id']),doc['candidate_subject_sha256'])
 def test_scope_failure_and_old_v12_branch_ast_preserved(self):
  t=self.fixture();a=copy.deepcopy(t.a);a['scope']['scope_id']='TR-V12'
  with self.assertRaises(RuntimeError):w.w['v11_final338_exact'](t.s,a)
  for before,after in [(R/'scripts/optimized_translation/combined_adjudication.py',O/'combined_adjudication.py'),(R.parent/'volume-scope-candidate-20261110/receive_volume.py',O/'receive_volume.py')]:
   get=lambda p:{n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
   old,new=get(before),get(after)
   for name in old:
    if 'v12' in name:self.assertEqual(old[name],new[name])
 def test_actual_fragment(self):
  raw=(O/'CONTRACT_FRAGMENT.json').read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(6209,'d8b48ed26be8ad190cacc2c18b43f2c0111466fedb15ce8c63108f0b7d568bdd'))
  t=self.fixture();f=json.loads(raw);self.assertEqual(f['counts_fragment']['retained_installed_afters'],253)
  self.assertEqual(f['retained_selection'],w.w['CONTRACT']['retained_selection']);self.assertEqual(f['superseded_afters'],w.w['CONTRACT']['superseded_afters'])
  w.w['CONTRACT']=f;self.assertTrue(t.run_check());f['superseded_afters'][0]['excerpt']='forged author decision'
  with self.assertRaises(RuntimeError):t.run_check()
 def test_backup_pinned_and_only_transition_delta(self):
  d=O/'backup-admission-v5';raw=(d/'FROZEN.json').read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(1265,'ce2d352b56f2284570b0271aa303ba3bebd03d5e43bc1b5a4ff9f91802095066'))
  for row in json.loads(raw)['files']:
   b=(R/row['path']).read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(row['bytes'],row['sha256']))
  old=ast.parse(Path('[historical staging path omitted]').read_text());new=ast.parse((d/'next.py').read_text())
  def retained(t):
   return [ast.dump(n) for n in t.body if not (isinstance(n,ast.FunctionDef) and n.name in ('reader_transition','reader_cut')) and not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='FINAL338_TRANSITIONS' for x in n.targets))]
  self.assertEqual(retained(old),retained(new))
 def test_backup_cross_pair_and_path_bypass_denied(self):
  ns={'__name__':'inactive_review'};exec(compile((O/'backup-admission-v5/next.py').read_text(),'backup-inactive','exec'),ns)
  pairs=json.loads((O/'CODE_BEFORE_AFTER.json').read_bytes())[:2]
  for pair in pairs:
   p=pair['before']['path'];b=(R/p).read_bytes();a=(R/pair['after']['path']).read_bytes();self.assertTrue(ns['reader_transition'](p,'M',b,a))
   for badp in ('./'+p,p+'/','../'+p,p.upper(),'scripts/other.py'):
    self.assertFalse(ns['reader_transition'](badp,'M',b,a));self.assertFalse(ns['reader_cut'](badp,a))
   for other in pairs:
    if other is not pair:self.assertFalse(ns['reader_transition'](p,'M',b,(R/other['after']['path']).read_bytes()))
   self.assertFalse(ns['reader_transition'](p,'M',a,a));self.assertFalse(ns['reader_cut'](p,a[:-1]))
if __name__=='__main__':unittest.main(verbosity=2)
