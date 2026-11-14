"""One EXTRA directory only; temporary inventory fixtures, no real snapshot."""
import ast
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).parent
BEFORE=HERE/'snapshot_m5_wip.before.py'
AFTER=HERE/'snapshot_m5_wip.py'
NEW='tianyun-root-preflight-candidate'

def load(path):
 # Snapshot module has inert definitions/imports; remove the sole main call.
 # selected_files is later bound to a disposable fixture and a non-running git stub.
 tree=ast.parse(path.read_text())
 tree.body=[node for node in tree.body if not (isinstance(node,ast.If)
            and isinstance(node.test,ast.Compare) and ast.unparse(node.test)=="__name__ == '__main__'")]
 ns={'__file__':str(path),'__name__':'snapshot_fixture'}
 exec(compile(tree,str(path),'exec'),ns)
 return ns

class SnapshotExtraTests(unittest.TestCase):
 def test_baseline_exact_identity(self):
  b=BEFORE.read_bytes();self.assertEqual(len(b),8059)
  self.assertEqual(hashlib.sha256(b).hexdigest(),'1566f3c0d97708c36e50691d0d583a9943bb7607e1a34704c9cbce3d2f89d256')
 def test_only_exact_extra_member_bytes_added(self):
  b=BEFORE.read_bytes();a=AFTER.read_bytes();needle=b"'thunder-immortal-hall-preflight-candidate')\n"
  self.assertEqual(b.count(needle),1)
  self.assertEqual(a,b.replace(needle,b"'thunder-immortal-hall-preflight-candidate','tianyun-root-preflight-candidate')\n"))
 def test_only_one_extra_tuple_element_ast_added(self):
  b=ast.parse(BEFORE.read_text());a=ast.parse(AFTER.read_text())
  bx=next(node for node in b.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EXTRA' for t in node.targets))
  ax=next(node for node in a.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EXTRA' for t in node.targets))
  self.assertEqual(ast.literal_eval(ax.value),ast.literal_eval(bx.value)+(NEW,))
  ax.value=copy.deepcopy(bx.value)
  self.assertEqual(ast.dump(a,include_attributes=False),ast.dump(b,include_attributes=False))
 def test_tenth_standalone_default_identity_and_other_filters_unchanged(self):
  b=load(BEFORE);a=load(AFTER)
  for key in ['NEW_BASE','NEW_BASE_ID','NEW_BASE_SHA','PREFIXES']:
   self.assertEqual(a[key],b[key])
  self.assertEqual(a['NEW_BASE'].name,'immortal-defiance-wip-consolidated-tenth-e598e1a2-20261030-013131.tar.gz')
  self.assertEqual(a['NEW_BASE_ID'],'18zYhYDyoJ70V3Upz72ZIFZyV7B6YLWlk')
  self.assertEqual(a['NEW_BASE_SHA'],'cb61354655c38168aef8e174f0f106d4aea5a09df5a4bbeaaa89373701d633ee')
  for key in ['VOLUME_CANDIDATE_DIR','VOLUME_ROLE_DIR']:self.assertEqual(a[key].pattern,b[key].pattern)
 def test_inventory_adds_only_exact_directory_and_descendants(self):
  with tempfile.TemporaryDirectory(prefix='inventory-fixture-',dir=HERE) as temp:
   base=Path(temp)
   contents=[NEW+'/install_frozen_m5_batch.py',NEW+'/test_tianyun_root_preflight.py',
             NEW+'/snapshot-extra-only/snapshot_m5_wip.py',NEW+'/nested/evidence/data.json',
             'tianyun-root-unrelated-candidate/not-selected.txt','unrelated-shared/not-selected.txt',
             'v08-979-986-dot-candidate/old-selected.json',
             'thunder-immortal-hall-preflight-candidate/realm-root-successor/old-selected.py',
             'install_frozen_m5_batch.py']
   for name in contents:
    path=base/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(name)
   outputs=[]
   for path in [BEFORE,AFTER]:
    ns=load(path);ns['BASE']=base;ns['REPO']=base/'repo';ns['git']=lambda *args:b''
    outputs.append(ns['selected_files']())
   old,new=outputs;added=set(new)-set(old)
   expected={name for name in contents if name.startswith(NEW+'/')}
   self.assertEqual(added,expected)
   self.assertEqual(set(old)-set(new),set())
   for key in set(old)&set(new)-{'tools/backup/snapshot_m5_wip.py'}:self.assertEqual(old[key],new[key])
   self.assertFalse(any('not-selected' in key for key in new))
 def test_prior_selection_unchanged_when_new_directory_absent(self):
  with tempfile.TemporaryDirectory(prefix='absent-fixture-',dir=HERE) as temp:
   base=Path(temp);out=[]
   for path in [BEFORE,AFTER]:
    ns=load(path);ns['BASE']=base;ns['REPO']=base/'repo';ns['git']=lambda *args:b''
    out.append(ns['selected_files']())
   self.assertEqual(set(out[0]),set(out[1]))
 def test_no_extra_path_widens_to_shared_or_parent(self):
  a=load(AFTER);b=load(BEFORE)
  additions=set(a['EXTRA'])-set(b['EXTRA']);self.assertEqual(additions,{NEW})
  self.assertTrue(all('/' not in value and value not in ['','.','..'] for value in additions))

if __name__=='__main__':unittest.main()
