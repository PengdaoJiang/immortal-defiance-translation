"""Real synthetic Git bundles and scope-change failures; never touch the project repo."""
from pathlib import Path
import argparse, copy, hashlib, importlib.util, json, os, subprocess, tempfile
D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('candidate_backup',D/'m5_backup.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
ENV = {key: value for key, value in os.environ.items() if not key.upper().startswith('GIT_')}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
checks=[]
skipped=[]
def check(name, condition):
    assert condition,name
    checks.append(name)
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*map(str,args)],stderr=subprocess.PIPE,env=ENV).decode('utf-8').strip()
def rejected(name,call,output=None,fragment=None):
    try:call()
    except (ValueError,subprocess.CalledProcessError) as e:
        if fragment:assert fragment in str(e),(name,str(e))
        check(name,output is None or not output.exists())
    else:raise AssertionError('Accepted forbidden case: '+name)
with tempfile.TemporaryDirectory(prefix='guard-fixture-') as temp:
    root=Path(temp);w=root/'workspace';w.mkdir();shared=root/'shared';shared.mkdir();repo=w/'repo';repo.mkdir()
    git(repo,'init','-q');git(repo,'config','user.name','Synthetic guard fixture');git(repo,'config','user.email','guard@example.invalid')
    (repo/'.gitattributes').write_bytes(b'* -text\n')
    (repo/'retired').mkdir();(repo/'retired/tracked.txt').write_bytes(b'fixed tracked bytes\n')
    def commit(n):
        (repo/'value').write_bytes((str(n)+'\n').encode('utf-8'));git(repo,'add','.');git(repo,'commit','-qm','fixture '+str(n));return git(repo,'rev-parse','HEAD')
    baseline=commit(0)
    cfg={'schema':m.BASE_SCHEMA,'canonical_repo':'{workspace}/repo','git_original_baseline':baseline,'shared_discovery':{'prefixes':[],'volume_candidate_pattern':'^never$','volume_role_pattern':'^never$','extra_names':[]},'recovery_dirs':{'repo-wip/retired':'{workspace}/repo/retired'},'recovery_files':{},'retired_roots':[{'prefix':'repo-wip/retired','evidence':'Synthetic exact closed candidate prefix; tracked work must fail closed.','locked_files':{'tracked.txt':m.sha(b'fixed tracked bytes\n')}}]}
    config=root/'scope.json';config.write_bytes(json.dumps(cfg).encode('utf-8'));scope=m.Scope(config,w,shared,D)
    manifest=root/'inputs.json';counter=0
    def build(base,target,parents=None):
        global counter
        counter+=1;output=root/f'output-{counter}.bundle'
        if parents is not None:manifest.write_bytes(json.dumps({'schema':'immortal-defiance-consolidation-inputs-v1','archives':parents}).encode('utf-8'))
        args=argparse.Namespace(base=base,target=target,output=output,inputs_json=manifest if parents is not None else None)
        return m.build_git_bundle(args,scope)
    def row(result,i):return {'path':result['path'],'drive_id':'SYNTHETIC-'+str(i),'bytes':result['bytes'],'sha256':result['sha256']}
    target=commit(1);base_result=build(baseline,target);check('baseline cumulative resets count to zero',base_result['git_chain']['increments_after_cumulative']==0)
    parents=[row(base_result,0)];targets=[target]
    for n in range(1,9):
        previous=target;target=commit(n+1);result=build(previous,target,parents)
        check('increment '+str(n)+' is permitted and counted from real parents',result['git_chain']['increments_after_cumulative']==n)
        parents.append(row(result,n));targets.append(target)
    previous=target;target=commit(10)
    rejected('ninth increment is refused before output',lambda:build(previous,target,parents),root/f'output-{counter+1}.bundle','Eight Git increments reached')
    rejected('nonbaseline shortcut without input chain is refused',lambda:build(previous,target),root/f'output-{counter+1}.bundle','actual cumulative')
    check('source HEAD did not change while enforcing guard',git(repo,'rev-parse','HEAD')==target)
    # Use only first three parents with the matching earlier prerequisite; target remains actual HEAD.
    valid=parents[:3];endpoint=targets[2]
    def bad_case(name,rows,base=endpoint,fragment=None):
        rejected(name,lambda:build(base,target,rows),root/f'output-{counter+1}.bundle',fragment)
    bad=copy.deepcopy(valid);bad[1]['sha256']='0'*64;bad_case('wrong parent SHA is refused',bad,fragment='identity differs')
    bad=copy.deepcopy(valid);bad[1]['bytes']+=1;bad_case('wrong parent length is refused',bad,fragment='identity differs')
    bad=copy.deepcopy(valid);bad[1]['drive_id']=bad[0]['drive_id'];bad_case('duplicate parent locator is refused',bad,fragment='unique exact Drive locator')
    bad_case('reordered real parents are refused',[valid[0],valid[2],valid[1]],fragment='chain is missing')
    bad_case('missing middle real parent is refused',[valid[0],valid[2]],fragment='chain is missing')
    bad_case('an increment cannot masquerade as cumulative',[valid[1],valid[2]],fragment='start at original baseline')
    bad_case('actual endpoint must equal requested prerequisite',valid,base=previous,fragment='endpoint differs')
    bad=copy.deepcopy(valid);bad[0].pop('sha256');bad_case('missing exact SHA is refused',bad,fragment='requires exact bytes')
    corrupt=root/'bad-header.bundle';raw=Path(valid[0]['path']).read_bytes();corrupt.write_bytes(raw.replace(b' HEAD\n',b' refs/heads/not-main\n',1));bad=copy.deepcopy(valid);bad[0].update(path=str(corrupt),bytes=corrupt.stat().st_size,sha256=m.sha(corrupt.read_bytes()));bad_case('wrong advertised bundle ref is refused despite matching hash',bad,fragment='Unexpected Git bundle reference')
    rejected('requested target must still be actual HEAD',lambda:build(baseline,targets[0]),root/f'output-{counter+1}.bundle','Actual HEAD differs')
    rejected('unchanged target is refused',lambda:build(target,target,parents),root/f'output-{counter+1}.bundle','must advance')
    reset=build(baseline,target);check('new cumulative permitted after eight and resets count',reset['git_chain']['increments_after_cumulative']==0)
    previous=target;target=commit(11);one=build(previous,target,[row(reset,100)]);check('first increment after new cumulative is one',one['git_chain']['increments_after_cumulative']==1)
    # Reconstruct actual baseline + latest cumulative + new increment in a new isolated bare.
    original=root/'baseline.bundle'
    # Fetch only baseline commit from a dedicated full bundle made with an explicit ref in the fixture.
    git(repo,'update-ref','refs/heads/synthetic-baseline',baseline);git(repo,'bundle','create',original.with_name('baseline-only.bundle'),'refs/heads/synthetic-baseline')
    isolated=root/'isolated.git';subprocess.run(['git','init','--bare','-q',str(isolated)],check=True,env=ENV)
    git(isolated,'fetch',original.with_name('baseline-only.bundle'),'refs/heads/synthetic-baseline:refs/heads/main')
    git(isolated,'fetch',reset['path'],'HEAD:refs/heads/main');git(isolated,'fetch',one['path'],'HEAD:refs/heads/main');git(isolated,'fsck','--full','--strict','--no-reflogs')
    check('actual isolated baseline cumulative increment restore reaches target',git(isolated,'rev-parse','refs/heads/main')==target)
    check('isolated restore does not borrow objects',not (isolated/'objects/info/alternates').exists())
    # Scope exclusion must not swallow any staged/unstaged/deleted tracked bytes.
    (repo/'retired/old-candidate').write_bytes(b'closed untracked\n');(repo/'new-unrelated').write_bytes(b'keep me\n')
    rejected('unknown retired candidate fails closed',lambda:scope.selected(),fragment='Unknown file in retired root')
    scope.exit_locks['repo-wip/retired']['old-candidate']=m.sha(b'closed untracked\n')
    selected=scope.selected();check('byte-locked closed candidate stays excluded','repo-wip/retired/old-candidate' not in selected);check('unrelated untracked WIP is retained','repo-wip/new-unrelated' in selected)
    (repo/'retired/old-candidate').write_bytes(b'changed unique bytes\n')
    rejected('changed locked candidate fails closed',lambda:scope.selected(),fragment='Retired file bytes changed')
    (repo/'retired/old-candidate').write_bytes(b'closed untracked\n')
    try:
        (repo/'retired/symlink').symlink_to(repo/'new-unrelated')
    except (OSError,NotImplementedError) as exc:
        skipped.append({'check':'symlink inside retired prefix fails closed','reason':str(exc)})
    else:
        rejected('symlink inside retired prefix fails closed',lambda:scope.selected(),fragment='Symlink in retired root')
        (repo/'retired/symlink').unlink()
    tracked=repo/'retired/tracked.txt';tracked.write_bytes(b'new live work\n')
    rejected('unstaged tracked change under retired prefix fails closed',lambda:scope.selected(),fragment='tracked change')
    git(repo,'add','retired/tracked.txt');rejected('staged tracked change under retired prefix fails closed',lambda:scope.selected(),fragment='tracked change')
    tracked.write_bytes(b'fixed tracked bytes\n')
    check('staged and unstaged edits cancel in HEAD-to-worktree diff',git(repo,'diff','--no-renames','--name-only','HEAD','--')=='')
    rejected('net-zero MM tracked change under retired prefix fails closed',lambda:scope.selected(),fragment='tracked change')
    git(repo,'restore','--staged','retired/tracked.txt');git(repo,'restore','retired/tracked.txt');tracked.unlink()
    rejected('tracked deletion under retired prefix fails closed',lambda:scope.selected(),fragment='tracked change')
    git(repo,'restore','retired/tracked.txt');git(repo,'mv','retired/tracked.txt','renamed.txt')
    rejected('tracked rename out of retired prefix fails closed',lambda:scope.selected(),fragment='tracked change')
    git(repo,'reset','--hard','HEAD')
    # There is no implicit permissive fallback if durable policy configuration is missing.
    del scope.config['git_original_baseline'];rejected('missing baseline policy fails closed',lambda:build(baseline,target),root/f'output-{counter+1}.bundle','Scope needs')
report={'passed':len(checks),'checks':checks,'skipped':skipped,'scope':'Only new synthetic repositories/bundles under a disposable temporary directory. Formal repository untouched; no upload; no current recovery artifacts changed.'}
print(json.dumps(report,indent=2))
