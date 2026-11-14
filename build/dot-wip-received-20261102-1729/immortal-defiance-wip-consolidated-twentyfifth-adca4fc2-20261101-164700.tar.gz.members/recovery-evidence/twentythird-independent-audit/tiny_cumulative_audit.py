"""Exact pack/import/isolation AST on tiny fixtures, not production baseline."""
from pathlib import Path
import ast, hashlib, importlib.util, json, os, shutil, struct, subprocess, sys
AUDIT=Path(__file__).resolve().parent;PREP=AUDIT.parent/'twenty-third-backup-prep'
sys.path.insert(0,str(PREP));import archive_transport as transport
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def nodes(name):return ast.parse((PREP/name).read_bytes()).body
def execute(node,values):exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<exact-candidate-AST-small-fixture>','exec'),values)
spec=importlib.util.spec_from_file_location('tiny_retained_tests',PREP/'test_candidates.py');tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
d=AUDIT/'tiny-cumulative-fixtures';d.mkdir();repo,git,env,old,target,tree,refs=tests.synthetic_git(d)
git('update-ref','refs/heads/main',old);git('update-ref','refs/tags/source-baseline-v1',old)
full=d/'original-full.bundle';git('bundle','create',full,'refs/heads/main','refs/tags/source-baseline-v1');git('update-ref','refs/heads/main',target)
increment=d/'one-cumulative.bundle';log=d/'pack.log'
header=(f'# v2 git bundle\n-{old} original complete baseline\n{target} refs/heads/main\n\n').encode()
pack_node=next(n for n in nodes('build_m5_cumulative_twentythird_20261101.py') if isinstance(n,ast.With) and 'LOG.open' in ast.unparse(n.items[0].context_expr))
execute(pack_node,{'LOG':log,'DEST':increment,'R':repo,'BASE':old,'TARGET':target,'header':header,'subprocess':subprocess,'ENV':env})
verifier=nodes('verify-cumulative-twentythird-20261101.py')
download=d/'simulated-download-only';download.mkdir();manifest=d/'cumulative.transport.json';transport.prepare(increment,manifest)
meta=json.loads(manifest.read_bytes());meta['transport_files'][0]['drive_id']='synthetic-only-not-an-actual-Drive-ID';complete=d/'cumulative.complete.json';complete.write_text(json.dumps(meta)+'\n')
shutil.copyfile(complete,download/complete.name)
for r in meta['transport_files']:
 shutil.copyfile(d/r['name'],download/r['name']);assert (download/r['name']).read_bytes()==(d/r['name']).read_bytes()
remote_increment=download/'reconstructed.bundle';transport.assemble(download/complete.name,remote_increment,sha_bytes((download/complete.name).read_bytes()))
assert remote_increment.read_bytes()==increment.read_bytes()
results=[]
for mode,inc in [('local',increment),('simulated-remote-only',remote_increment)]:
 dest=d/(mode+'.git');values={'Path':Path,'os':os,'subprocess':subprocess,'hashlib':hashlib,'struct':struct,'ENV':env,'DEST':dest,'FULL':full,'INC':inc,'INITIAL':old,'TARGET':target,'TREE':tree,'report':{'bundles':[]}}
 for n in verifier:
  if isinstance(n,ast.FunctionDef) and n.name in ('git','g','sha','header'):execute(n,values)
 # Import exactly two bundles into an empty bare. All candidate import/header,
 # target/tree and no-alternate/shallow/remote/hardlink checks execute unchanged.
 init_start=next(i for i,n in enumerate(verifier) if isinstance(n,ast.Assert) and ast.unparse(n.test)=='not DEST.exists()')
 import_loop=next(n for n in verifier if isinstance(n,ast.For) and ast.unparse(n.iter)=='[FULL, INC]')
 for n in verifier[init_start:]:
  if n is import_loop:break
  execute(n,values)
 execute(import_loop,values)
 head_check=next(n for n in verifier if isinstance(n,ast.Assert) and "HEAD^{tree}" in ast.unparse(n))
 execute(head_check,values)
 isolation=next(n for n in verifier if isinstance(n,ast.Assert) and 'objects/info/alternates' in ast.unparse(n))
 execute(isolation,values)
 hardlinks=next(n for n in verifier if isinstance(n,ast.For) and "DEST / 'objects'" in ast.unparse(n.iter))
 execute(hardlinks,values)
 assert values['g']('show-ref','--tags').decode().strip()==old+' refs/tags/source-baseline-v1'
 assert values['g']('show',old+':deleted.txt')==git('show',old+':deleted.txt')
 assert values['g']('show',target+':same.txt')==git('show',target+':same.txt')
 fsck=subprocess.run(['git','-C',str(dest),'fsck','--full','--strict','--no-reflogs'],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert fsck.returncode==0
 results.append({'mode':mode,'exact_candidate_pack_import_isolation_AST':True,'bundle_inputs':[str(full),str(inc)],'new_empty_bare':str(dest),'target':target,'tree':tree,'baseline_tag_and_historical_deleted_blob_verified':True,'fsck_exit':fsck.returncode,'no_active_repo_or_old_chain_objects_used':True})
result={'tiny_fixture_only':True,'results':results,'simulated_download_binary_raw_bytes_exact':True,'limitations':'Production baseline, content/history/LFS tests are hardcoded and therefore static-reviewed unchanged, not run against actual data. No actual remote operation, original full duplication, giant clone, or standalone23 backup.'}
with (AUDIT/'TINY-CUMULATIVE.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({'passed':True,'tiny_local_and_simulated_remote_only_restores':len(results)}))
