"""Prepare exact literary Git trees and publish one atomic ref, never a worktree.

The caller owns the single formal writer role, actual independent A disposition,
scoped QA and remote authorization. A tree/commit is not approval. Git's current
ref is the installation boundary; immutable parents provide rollback evidence.
"""
import json,os,pathlib,re,subprocess,tempfile
from mainline_bridge import need,sha,canonical,recheck_plan,OID,safe_git_env

def prepare_tree(snapshot,plans,patches,expected_plan_hashes):
 need(len(plans)==len(expected_plan_hashes) and plans,'explicit authenticated plans')
 outputs={}
 for plan,expected in zip(plans,expected_plan_hashes):
  recheck_plan(snapshot,plan,expected)
  for path,entry in plan['target_outputs'].items():
   need(path not in outputs,'overlapping batches require a new independently selected exact candidate');outputs[path]=entry
 need(set(outputs)==set(patches),'exact combined write set')
 with tempfile.TemporaryDirectory(prefix='literary-candidate-index-') as td:
  env=safe_git_env(pathlib.Path(td)/'index')
  def git(*args,data=None):
   p=subprocess.run(['git','-C',str(snapshot.repo),*args],input=data,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);need(p.returncode==0,'Git candidate construction failed');return p.stdout.strip().decode()
  git('read-tree',snapshot.commit)
  for path,raw in patches.items():
   need(re.fullmatch(r'translation/en/units/SU-[0-9]{6}\.json',path),'target-only installation')
   row=outputs[path];need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'exact candidate payload')
   oid=git('hash-object','-w','--stdin',data=raw);need(oid==row['git_blob'],'candidate Git identity');git('update-index','--add','--cacheinfo','100644',oid,path)
  tree=git('write-tree');changed=set(git('diff-tree','--no-commit-id','--name-only','-r',snapshot.commit,tree).splitlines());need(changed==set(patches),'candidate tree change set')
 snapshot.unchanged_head()
 return {'base_commit':snapshot.commit,'tree':tree,'plan_sha256':expected_plan_hashes,'changed_paths':sorted(changed),'published':False,'literary_approval_added':False}

def publish_local_bare(repository,ref,expected,new_commit,backup_ref,expected_tree):
 """One Git reference transaction, all files visible together or none.

 For a remote use its atomic update_ref(expected_sha=expected,force=False).
 A mismatched lease is a stop/reprepare, never an overwrite or forced retry.
 """
 repository=pathlib.Path(repository).resolve()
 def run(*args,data=None):
  p=subprocess.run(['git','--git-dir='+str(repository),*args],input=data,env=safe_git_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);need(p.returncode==0,'Git ref transaction failed: '+p.stderr.decode(errors='replace')[:200]);return p.stdout.strip().decode()
 need(run('rev-parse','--is-bare-repository')=='true','never advance a checked-out worktree')
 for value in (expected,new_commit,expected_tree):need(type(value)is str and OID.fullmatch(value),'exact commit')
 for value in (ref,backup_ref):need(type(value)is str and value.startswith('refs/heads/'),'explicit branch ref');run('check-ref-format',value)
 need('branch '+ref not in run('worktree','list','--porcelain').splitlines(),'ref is checked out in a linked worktree')
 need(run('rev-parse',new_commit+'^{tree}')==expected_tree,'commit does not match independently retained prepared tree')
 need(ref!=backup_ref,'distinct backup ref');need(run('rev-parse',ref)==expected,'stale expected latest')
 need(run('rev-parse',new_commit+'^')==expected,'only one direct fast-forward installation');need(len(run('rev-list','--parents','-n','1',new_commit).split())==2,'one parent only')
 commands=f'start\ncreate {backup_ref} {expected}\nupdate {ref} {new_commit} {expected}\nprepare\ncommit\n'
 run('update-ref','--stdin',data=commands.encode());need(run('rev-parse',ref)==new_commit and run('rev-parse',backup_ref)==expected,'published exact tree')
 return {'commit':new_commit,'previous':expected,'backup_ref':backup_ref,'files_atomic':True,'force':False}

def reconcile_local_bare(repository,ref,expected,new_commit):
 p=subprocess.run(['git','--git-dir='+str(repository),'rev-parse',ref],env=safe_git_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);need(p.returncode==0,'read ref recovery');current=p.stdout.strip().decode()
 need(current in (expected,new_commit),'unexpected later state; inspect before any action')
 return {'status':'committed' if current==new_commit else 'not_committed','current':current,'safe_to_retry':current==expected}
