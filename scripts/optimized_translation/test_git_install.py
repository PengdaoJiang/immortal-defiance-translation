import pathlib,subprocess,tempfile,unittest
import git_install as g
class AtomicTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.repo=pathlib.Path(self.tmp.name)/'r.git';self.git('init','--bare',str(self.repo));self.old=self.commit(None,'old');self.git('--git-dir='+str(self.repo),'update-ref','refs/heads/main',self.old);self.new=self.commit(self.old,'new');self.tree=self.git('--git-dir='+str(self.repo),'rev-parse',self.new+'^{tree}')
 def git(self,*a,data=None):return subprocess.check_output(['git',*a],input=data,stderr=subprocess.DEVNULL).strip().decode()
 def commit(self,parent,content):
  oid=self.git('--git-dir='+str(self.repo),'hash-object','-w','--stdin',data=content.encode());tree=self.git('--git-dir='+str(self.repo),'mktree',data=('100644 blob '+oid+'\ta.txt\n').encode());args=['--git-dir='+str(self.repo),'-c','user.name=synthetic validation','-c','user.email=validation@example.invalid','commit-tree',tree]
  if parent:args+=['-p',parent]
  return self.git(*args,data=b'synthetic test\n')
 def test_atomic_commit_and_backup(self):
  r=g.publish_local_bare(self.repo,'refs/heads/main',self.old,self.new,'refs/heads/backup',self.tree);self.assertTrue(r['files_atomic']);self.assertEqual(g.reconcile_local_bare(self.repo,'refs/heads/main',self.old,self.new)['status'],'committed')
 def test_stale_lease_no_change(self):
  with self.assertRaises(g.need.__globals__['Rejected']):g.publish_local_bare(self.repo,'refs/heads/main',self.new,self.old,'refs/heads/backup',self.tree)
  self.assertEqual(self.git('--git-dir='+str(self.repo),'rev-parse','refs/heads/main'),self.old)
 def test_backup_collision_transaction_changes_nothing(self):
  self.git('--git-dir='+str(self.repo),'update-ref','refs/heads/backup',self.old)
  with self.assertRaises(ValueError):g.publish_local_bare(self.repo,'refs/heads/main',self.old,self.new,'refs/heads/backup',self.tree)
  self.assertEqual(self.git('--git-dir='+str(self.repo),'rev-parse','refs/heads/main'),self.old)
 def test_uncommitted_recovery(self):self.assertEqual(g.reconcile_local_bare(self.repo,'refs/heads/main',self.old,self.new)['status'],'not_committed')
 def test_third_state_recovery_rejected(self):
  other=self.commit(self.new,'later');self.git('--git-dir='+str(self.repo),'update-ref','refs/heads/main',other)
  with self.assertRaises(ValueError):g.reconcile_local_bare(self.repo,'refs/heads/main',self.old,self.new)
 def test_wrong_prepared_tree_refused(self):
  oldtree=self.git('--git-dir='+str(self.repo),'rev-parse',self.old+'^{tree}')
  with self.assertRaises(ValueError):g.publish_local_bare(self.repo,'refs/heads/main',self.old,self.new,'refs/heads/backup',oldtree)
  self.assertEqual(self.git('--git-dir='+str(self.repo),'rev-parse','refs/heads/main'),self.old)
 def test_linked_worktree_refused(self):
  self.git('--git-dir='+str(self.repo),'worktree','add',str(pathlib.Path(self.tmp.name)/'worktree'),'main')
  with self.assertRaises(ValueError):g.publish_local_bare(self.repo,'refs/heads/main',self.old,self.new,'refs/heads/backup',self.tree)
  self.assertEqual(self.git('--git-dir='+str(self.repo),'rev-parse','refs/heads/main'),self.old)
if __name__=='__main__':unittest.main(verbosity=2)

