"""Retained synthetic-only tests; NEVER execute builders against the formal repo.

All fixtures live under this candidate directory; no cleanup, chmod, checkout,
actual formal HEAD capture, remote operation, or backup default mutation.
"""
from pathlib import Path
import argparse, ast, contextlib, copy, hashlib, importlib.util, io, json, os, shutil, subprocess, sys, tarfile

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
B = WORKSPACE / 'backups'
sys.path.insert(0, str(HERE))
import archive_transport as transport
import audit_wip_input_preservation as preservation


def sha(data): return hashlib.sha256(data).hexdigest()
def load_ast(path): return ast.parse(path.read_text())
def function_nodes(tree): return {n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def normalized(node): return ast.dump(node, include_attributes=False)
def expect_failure(name, call, results):
    try: call()
    except (AssertionError, ValueError, FileNotFoundError, RuntimeError, subprocess.CalledProcessError) as error:
        results.append({'case':name, 'expected_failure':True, 'error':str(error)[:240]})
    else: raise AssertionError('Unexpectedly accepted: '+name)
def write_json(path, value):
    with path.open('x') as out: json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
def exec_node(node, values):
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<exact-candidate-AST>','exec'),values)


def static_checks():
    comparisons = [
        (HERE.parent/'twentysecond-backup-prep'/'consolidate_m5_wip_twentysecond_20261101.py',HERE/'consolidate_m5_wip_twentythird_20261101.py',('now','sha','git','safe','snapstat','readstable','capture','selection')),
        (HERE.parent/'twentysecond-backup-prep'/'build_m5_cumulative_twentysecond_20261101.py',HERE/'build_m5_cumulative_twentythird_20261101.py',('git','now')),
        (HERE.parent/'twentysecond-backup-prep'/'verify-cumulative-twentysecond-20261101.py',HERE/'verify-cumulative-twentythird-20261101.py',('git','g','sha','header','blob')),
        (HERE.parent/'twentysecond-backup-prep'/'verify_consolidated_wip_twentysecond_20261101.py',HERE/'verify_consolidated_wip_twentythird_20261101.py',('sha',)),
        (Path('[historical staging path omitted]'),HERE/'snapshot_m5_wip_workspace_twentythird_candidate.py',('allowed_source','sha','now','signature','stable_read','git','selected_files')),
    ]
    result=[]
    for old,new,names in comparisons:
        a,b=function_nodes(load_ast(old)),function_nodes(load_ast(new))
        for name in names: assert normalized(a[name])==normalized(b[name]),(new.name,name)
        result.append({'old':str(old),'old_sha256':sha(old.read_bytes()),'candidate':str(new),'candidate_sha256':sha(new.read_bytes()),'unchanged_function_AST':names})
    # Existing byte-version preservation loop and thin-pack construction remain exact.
    old=load_ast(comparisons[0][0]);new=load_ast(comparisons[0][1])
    get_history=lambda tree: next(n for n in tree.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='history.items()')
    assert normalized(get_history(old))==normalized(get_history(new))
    old=load_ast(comparisons[1][0]);new=load_ast(comparisons[1][1])
    get_pack=lambda tree: next(n for n in tree.body if isinstance(n,ast.With) and 'LOG.open' in ast.unparse(n.items[0].context_expr))
    assert normalized(get_pack(old))==normalized(get_pack(new))
    # Candidate base defaults are deliberately unchanged; only root may replace later.
    get_defaults=lambda tree:{n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('NEW_BASE_ID','NEW_BASE_SHA')}
    assert get_defaults(load_ast(comparisons[4][0]))==get_defaults(load_ast(comparisons[4][1]))
    base_value=lambda tree:next(n.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='NEW_BASE')
    assert normalized(base_value(load_ast(comparisons[4][0])))==normalized(base_value(load_ast(comparisons[4][1])))
    return {'comparisons':result,'history_preservation_loop_AST_unchanged':True,'thin_pack_construction_AST_unchanged':True,'current_capture_three_base_defaults_not_changed':True,'no_builder_executed_against_formal_repo':True}


def production_policy_metadata_tests():
    """No large payloads: production constants and threshold manifests only."""
    assert (transport.LIMIT,transport.PART_BYTES)==(33554432,16777216)
    results=[]
    for size in (33554431,33554432,33554433):
        split=size>=transport.LIMIT
        lengths=[min(transport.PART_BYTES,size-i*transport.PART_BYTES) for i in range((size+transport.PART_BYTES-1)//transport.PART_BYTES)] if split else [size]
        meta={'schema':transport.SCHEMA,'mode':'binary-parts' if split else 'single-file','logical_archive':{'name':'metadata-only.bin','bytes':size,'sha256':'0'*64},'materialization_limit_bytes':transport.LIMIT,'part_bytes':transport.PART_BYTES,'transport_files':[{'index':i,'name':'metadata-only.bin'+(f'.part{i:03d}' if split else ''),'bytes':length,'sha256':'0'*64} for i,length in enumerate(lengths,1)]}
        transport.validate_manifest(meta)
        results.append({'case':'production-policy-metadata-'+str(size),'parts':len(lengths),'metadata_only_no_large_payload':True})
        if size==33554432:
            bad=copy.deepcopy(meta);bad['mode']='single-file'
            expect_failure('production-exact32-unsplit-metadata-rejected',lambda:transport.validate_manifest(bad),results)
    return results


def generate_binary(path,size):
    with path.open('xb') as out:
        i=0
        while size:
            block=hashlib.shake_256(('synthetic-transport-'+str(i)).encode()).digest(min(1024*1024,size))
            out.write(block);size-=len(block);i+=1


def transport_tests(dest):
    results=[]
    for label,size,expected_mode,count in [('small',8193,'single-file',1),('exact32',transport.LIMIT,'binary-parts',2),('large33',transport.LIMIT+transport.PART_BYTES//16+17,'binary-parts',3)]:
        d=dest/label;d.mkdir();archive=d/'synthetic.bin';manifest=d/'transport.json'
        generate_binary(archive,size)
        info=transport.prepare(archive,manifest)
        assert info['mode']==expected_mode and info['transport_file_count']==count
        meta=json.loads(manifest.read_bytes())
        # Simulate download into a new directory. For split mode there is NO full
        # original archive here: exact recovery must use only declared parts.
        remote=d/'downloaded';remote.mkdir();shutil.copyfile(manifest,remote/manifest.name)
        for row in meta['transport_files']:shutil.copyfile(d/row['name'],remote/row['name'])
        locked=sha((remote/manifest.name).read_bytes());output=remote/'reconstructed.bin'
        recovery=transport.assemble(remote/manifest.name,output,locked)
        assert output.read_bytes()==archive.read_bytes()
        assert info['whole_archive']['sha256']==sha(output.read_bytes())
        results.append({'case':label,'bytes':size,'mode':expected_mode,'parts':count,'whole_sha256':info['whole_archive']['sha256'],'exact_round_trip':True,'split_download_dir_had_no_original_archive':expected_mode=='binary-parts'})
        if label!='large33':continue
        expect_failure('wrong-manifest-lock',lambda:transport.verify(manifest,'0'*64),results)
        expect_failure('refuse-overwrite-manifest',lambda:transport.prepare(archive,manifest),results)
        expect_failure('refuse-overwrite-reconstruction',lambda:transport.assemble(manifest,output,sha(manifest.read_bytes())),results)
        for label2, mutate in [
            ('out-of-order',lambda m:m['transport_files'].reverse()),
            ('duplicate-entry',lambda m:m['transport_files'].append(copy.deepcopy(m['transport_files'][0]))),
            ('duplicate-index',lambda m:m['transport_files'][1].update(index=1)),
            ('missing-manifest-entry',lambda m:m['transport_files'].pop()),
            ('whole-sha-tampered',lambda m:m['logical_archive'].update(sha256='0'*64)),
            ('unsafe-filename',lambda m:m['transport_files'][0].update(name='../escape')),
            ('duplicate-remote-id',lambda m:[r.update(drive_id='same-id') for r in m['transport_files']]),
        ]:
            changed=copy.deepcopy(meta);mutate(changed);bad=d/(label2+'.json');write_json(bad,changed)
            expect_failure(label2,lambda:transport.verify(bad),results)
        missing=d/'missing-part';missing.mkdir();write_json(missing/'transport.json',meta)
        for row in meta['transport_files'][:-1]:shutil.copyfile(d/row['name'],missing/row['name'])
        expect_failure('missing-actual-part',lambda:transport.assemble(missing/'transport.json',missing/'not-created.bin',sha((missing/'transport.json').read_bytes())),results)
        assert not (missing/'not-created.bin').exists()
        damaged=d/'tampered-part';damaged.mkdir();write_json(damaged/'transport.json',meta)
        for index,row in enumerate(meta['transport_files']):
            if index==0:
                data=bytearray((d/row['name']).read_bytes());data[27]^=1;(damaged/row['name']).write_bytes(data)
            else:shutil.copyfile(d/row['name'],damaged/row['name'])
        expect_failure('tampered-actual-part',lambda:transport.assemble(damaged/'transport.json',damaged/'not-created.bin',sha((damaged/'transport.json').read_bytes())),results)
        assert not (damaged/'not-created.bin').exists()
    return results


def synthetic_git(dest):
    repo=dest/'synthetic.git'
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_OPTIONAL_LOCKS='0',GIT_AUTHOR_NAME='Synthetic Fixture',GIT_AUTHOR_EMAIL='fixture@example.invalid',GIT_COMMITTER_NAME='Synthetic Fixture',GIT_COMMITTER_EMAIL='fixture@example.invalid',GIT_AUTHOR_DATE='2026-10-01T00:00:00Z',GIT_COMMITTER_DATE='2026-10-01T00:00:00Z')
    subprocess.run(['git','init','--bare',str(repo)],env=env,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    def git(*args,data=None):return subprocess.check_output(['git','-C',str(repo),*map(str,args)],input=data,env=env,stderr=subprocess.PIPE)
    old_body=b'historical exact frozen bytes\n';new_body=b'new target different bytes\n';deleted=b'historical-only dependency\n'
    a=git('hash-object','-w','--stdin',data=old_body).decode().strip();b=git('hash-object','-w','--stdin',data=new_body).decode().strip();c=git('hash-object','-w','--stdin',data=deleted).decode().strip()
    old_tree=git('mktree',data=f'100644 blob {a}\tsame.txt\n100644 blob {c}\tdeleted.txt\n'.encode()).decode().strip()
    old=git('commit-tree',old_tree,data=b'synthetic old\n').decode().strip()
    tree=git('mktree',data=f'100644 blob {b}\tsame.txt\n'.encode()).decode().strip()
    target=git('commit-tree',tree,'-p',old,data=b'synthetic target\n').decode().strip()
    git('update-ref','refs/heads/main',target);git('symbolic-ref','HEAD','refs/heads/main')
    refs=[{'path':'same.txt','commit_oid':old,'git_blob_oid':a,'bytes':len(old_body),'sha256':sha(old_body),'not_duplicated_in_wip':True},{'path':'deleted.txt','commit_oid':old,'git_blob_oid':c,'bytes':len(deleted),'sha256':sha(deleted),'not_duplicated_in_wip':True}]
    return repo,git,env,old,target,tree,refs


def add_tar(path,payloads,meta):
    with tarfile.open(path,'x:gz') as t:
        for name,data in sorted(payloads.items()):
            item=tarfile.TarInfo(name);item.size=len(data);item.mode=0o600;t.addfile(item,io.BytesIO(data))
        raw=json.dumps(meta).encode();item=tarfile.TarInfo('RESTORE-WIP.json');item.size=len(raw);item.mode=0o600;t.addfile(item,io.BytesIO(raw))


def git_and_preservation_tests(dest):
    results=[];repo,git,env,old,target,tree,refs=synthetic_git(dest)
    builder=load_ast(HERE/'consolidate_m5_wip_twentythird_20261101.py')
    safe=function_nodes(builder)['safe'];values={'Path':Path,'PurePosixPath':__import__('pathlib').PurePosixPath,'tarfile':tarfile,'json':json,'hashlib':hashlib,'io':io,'re':__import__('re'),'sha':sha,'git':git}
    exec_node(safe,values)
    # Authoritative synthetic old inputs have nine successive versions at one
    # path and two other unique paths. Each exact old member must survive.
    inputs=[];base_id='synthetic-base-id'
    for index,body in enumerate((b'version-ONE',b'version-TWO',b'version-THREE',b'version-FOUR',b'version-FIVE',b'version-SIX',b'version-SEVEN',b'version-EIGHT',b'version-NINE')):
        payloads={'candidate/frozen.txt':body}
        if index==0:payloads['candidate/base-only.txt']=b'unique base member'
        if index==1:payloads['candidate/delta-only.txt']=b'unique delta member'
        rows=[{'path':name,'bytes':len(data),'sha256':sha(data)} for name,data in payloads.items()]
        meta={'formal_base':old,'required_wip_base':None if index==0 else base_id,'required_wip_deltas':['synthetic-delta-'+str(j) for j in range(1,index)],'files':rows,'necessary_git_inputs':refs if index==0 else []}
        archive=dest/f'fixture-{index}-20261030-{index:04d}.tar.gz';add_tar(archive,payloads,meta)
        inputs.append({'path':str(archive),'drive_id':base_id if index==0 else 'synthetic-delta-'+str(index),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size})
    config=dest/'authoritative-inputs.json';write_json(config,{'schema':'immortal-defiance-consolidation-inputs-v1','archives':inputs})
    count_gate=next(n for n in builder.body if isinstance(n,ast.Assert) and ast.unparse(n.test)=='len(input_rows) == 9')
    exec_node(count_gate,{'input_rows':inputs})
    results.append({'case':'exact-nine-input-count-gate','base_plus_eight_accepted':True})
    for count in (8,10):
        expect_failure('reject-input-count-'+str(count),lambda count=count:exec_node(count_gate,{'input_rows':[None]*count}),results)
    values.update(archives=[Path(r['path']) for r in inputs],input_specs=[(r['path'],r['drive_id'],r['sha256']) for r in inputs],input_rows=inputs,latest={},prior={},history={},inputs=[],inherited_gitrefs={})
    input_loop=next(n for n in builder.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='archive')
    exec_node(input_loop,values)
    assert len(values['inherited_gitrefs'])==2 and {r['commit_oid'] for r in values['inherited_gitrefs'].values()}=={old}
    history_loop=next(n for n in builder.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='history.items()');exec_node(history_loop,values);values['latest'].update(values['prior'])
    assert len(values['prior'])==8
    values.update(TARGET=target,gitrefs=[])
    refs_loop=next(n for n in builder.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='inherited_gitrefs.values()');exec_node(refs_loop,values)
    assert values['gitrefs']==refs
    # The old TARGET-only reader demonstrably rejects both valid historical rows.
    assert git('show',target+':same.txt')!=git('show',old+':same.txt')
    expect_failure('old-TARGET-only-same-path-different-bytes',lambda:(_ for _ in ()).throw(AssertionError()) if sha(git('show',target+':same.txt'))!=refs[0]['sha256'] else None,results)
    expect_failure('old-TARGET-only-deleted-at-target',lambda:git('show',target+':deleted.txt'),results)
    verifier=load_ast(HERE/'verify_consolidated_wip_twentythird_20261101.py')
    loop=next(n for n in verifier.body if isinstance(n,ast.For) and ast.unparse(n.iter)=="meta['necessary_git_inputs']")
    exec_node(loop,{'meta':{'necessary_git_inputs':refs},'GIT':repo,'TARGET':target,'subprocess':subprocess,'ENV':env,'sha':sha})
    results.append({'case':'new-reader-exact-historical-commit','historical_same_path_differs_at_target':True,'historical_path_missing_at_target':True,'inherited_refs':len(values['gitrefs']),'both_refs_passed':True})
    data=values['latest'];files=[{'path':name,'bytes':len(e['bytes']),'sha256':e['sha256'],'provenance':e['origin']} for name,e in sorted(data.items())]
    meta={'formal_base':target,'formal_tree':tree,'required_wip_base':None,'required_wip_deltas':[],'files':files,'necessary_git_inputs':refs,'input_archives':values['inputs'],'preserved_prior_same_path_versions':len(values['prior']),'scanned_project_directories':[],'file_capture_started_utc':'synthetic-only','file_capture_finished_utc':'synthetic-only','unstable_not_included':[],'changed_after_capture_newer_bytes_not_included':[],'vanished_or_deleted':[],'excluded_unrelated_paths':[]}
    new_tar=dest/'new-synthetic.tar.gz';add_tar(new_tar,{name:e['bytes'] for name,e in data.items()},meta)
    summary={'path':str(new_tar),'sha256':sha(new_tar.read_bytes()),'bytes':new_tar.stat().st_size,'formal_base':target,'manifest_sha256':sha(json.dumps(meta).encode())}
    summary_path=dest/'summary.json';write_json(summary_path,summary)
    audit=preservation.audit(summary_path,config);assert audit['old_member_instances_all_byte_versions_preserved']==11
    results.append({'case':'exact-input-loop-and-history-loop','old_member_instances':11,'prior_versions':8,'independent_old-authority-audit_passed':True})
    # Deliberately omit one old byte version; independent old authority must catch
    # this even if the new tar and all its own rows/hashes are self-consistent.
    lost=next(iter(values['prior']));bad_meta=copy.deepcopy(meta);bad_meta['files']=[r for r in files if r['path']!=lost]
    bad_tar=dest/'deliberate-old-version-omission.tar.gz';add_tar(bad_tar,{name:e['bytes'] for name,e in data.items() if name!=lost},bad_meta)
    bad_summary=dest/'bad-summary.json';write_json(bad_summary,{**summary,'path':str(bad_tar),'sha256':sha(bad_tar.read_bytes()),'bytes':bad_tar.stat().st_size})
    expect_failure('independent-audit-catches-self-consistent-omission',lambda:preservation.audit(bad_summary,config),results)
    # Pure recovery gets a standalone tar whose old input paths are unavailable;
    # it must still expand and check every member and historical Git row.
    pure_meta=copy.deepcopy(meta)
    for r in pure_meta['input_archives']:r['path']=str(dest/'retired-packages-unavailable'/Path(r['path']).name)
    pure_tar=dest/'pure-standalone.tar.gz';add_tar(pure_tar,{name:e['bytes'] for name,e in data.items()},pure_meta)
    pure_summary=dest/'pure-summary.json';write_json(pure_summary,{**summary,'path':str(pure_tar),'sha256':sha(pure_tar.read_bytes()),'bytes':pure_tar.stat().st_size,'manifest_sha256':sha(json.dumps(pure_meta).encode())})
    report=dest/'pure-restore-report.json'
    subprocess.run([sys.executable,str(HERE/'verify_consolidated_wip_twentythird_20261101.py'),'--summary',str(pure_summary),'--dest',str(dest/'pure-expanded'),'--git-dir',str(repo),'--report',str(report)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    parsed=json.loads(report.read_bytes());assert parsed['old_archives_externally_read']==0 and parsed['necessary_git_references_read_from_new_independent_bare']==2
    results.append({'case':'full-pure-WIP-verifier-with-old-paths-unavailable','all_members':parsed['all_data_members_read_written_rehashed'],'historical_refs':2,'retired_archives_read':0,'passed':True})
    # Execute only the candidate snapshot main with synthetic Git and an EMPTY
    # synthetic selection. No current formal repo or production file is read.
    logical_manifest=dest/'base-transport-draft.json';transport.prepare(new_tar,logical_manifest)
    completed=json.loads(logical_manifest.read_bytes())
    for r in completed['transport_files']:r['drive_id']='synthetic-whole-tar-drive-id'
    completed_path=dest/'base-transport-complete.json';write_json(completed_path,completed)
    completed_sha=sha(completed_path.read_bytes())
    module_spec=importlib.util.spec_from_file_location('synthetic_snapshot_candidate',HERE/'snapshot_m5_wip_workspace_twentythird_candidate.py')
    module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
    module.OUT=dest/'synthetic-deltas';module.OUT.mkdir()
    calls={'git':0,'selection':0}
    def fake_git(*args):
        calls['git']+=1
        assert args==('rev-parse','HEAD'),'No actual selection or formal-repo operation allowed in synthetic capture'
        return (target+'\n').encode()
    def empty_selection():calls['selection']+=1;return {}
    module.git=fake_git;module.selected_files=empty_selection
    def invoke_snapshot(base_id,manifest_path,manifest_hash,stamp='20261030-221130'):
        previous=sys.argv
        sys.argv=['synthetic-only',stamp,'--formal-base',target,'--base',str(new_tar),'--base-drive-id',base_id,'--base-sha256',sha(new_tar.read_bytes()),'--base-transport-manifest',str(manifest_path),manifest_hash]
        try:
            with contextlib.redirect_stdout(io.StringIO()) as captured:module.main()
            return json.loads(captured.getvalue())
        finally:sys.argv=previous
    snapshot=invoke_snapshot('synthetic-logical-manifest-drive-id',completed_path,completed_sha)
    with tarfile.open(snapshot['path']) as t:delta_meta=json.load(t.extractfile('RESTORE-WIP.json'))
    assert delta_meta['required_wip_base']=='synthetic-logical-manifest-drive-id'
    assert delta_meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
    assert delta_meta['base_transport_manifest']['logical_archive']['sha256']==sha(new_tar.read_bytes())
    assert delta_meta['parent_archives'][0]['drive_locator_kind']=='archive-transport-manifest-v1'
    results.append({'case':'logical-manifest-opaque-base-ID','mocked_synthetic_empty_selection_only':True,'manifest_ID_not_part_ID':True,'whole_tar_sha_retained':True,'passed':True})
    expect_failure('reject-part-ID-as-logical-base',lambda:invoke_snapshot('synthetic-whole-tar-drive-id',completed_path,completed_sha),results)
    expect_failure('reject-old-sixteenth-tar-ID-as-new-manifest-ID',lambda:invoke_snapshot('private-drive-d04869628d218070c2',completed_path,completed_sha),results)
    expect_failure('reject-incomplete-remote-locator-manifest',lambda:invoke_snapshot('synthetic-logical-manifest-drive-id',logical_manifest,sha(logical_manifest.read_bytes())),results)
    expect_failure('reject-tampered-logical-manifest-lock',lambda:invoke_snapshot('synthetic-logical-manifest-drive-id',completed_path,'0'*64),results)
    for label,invalid_id in [('empty',''),('space',' '),('whitespace',' \t\n'),('leading-space',' synthetic-id'),('trailing-space','synthetic-id ')]:
        before_calls=copy.deepcopy(calls);before_outputs=sorted(module.OUT.iterdir())
        try:invoke_snapshot(invalid_id,completed_path,completed_sha)
        except RuntimeError as error:assert str(error)=='Logical manifest Drive ID must be nonempty and have no surrounding whitespace'
        else:raise AssertionError('Accepted invalid logical ID: '+label)
        assert calls==before_calls and sorted(module.OUT.iterdir())==before_outputs
        results.append({'case':'reject-logical-ID-'+label,'before_git_or_selection':True,'before_archive_output':True,'expected_failure':True})
    # Root will eventually update the three defaults after receiving the actual
    # manifest ID. That must NOT turn the old-sixteenth guard into a rejection
    # of the newly installed manifest ID.
    module.NEW_BASE_ID='synthetic-logical-manifest-drive-id'
    default_update=invoke_snapshot(module.NEW_BASE_ID,completed_path,completed_sha,stamp='20261030-221131')
    assert default_update['required_wip_base']==module.NEW_BASE_ID
    results.append({'case':'new-manifest-default-ID-after-root-update','synthetic_only':True,'passed':True})
    results.extend(deployment_tests(dest,new_tar,completed_path,completed_sha,target))
    return results


def deployment_tests(dest,base,manifest,manifest_sha,target):
    """Fresh subprocess: current cwd, no PYTHONPATH or prep import dependency."""
    root=dest/'deployed-script-dir';root.mkdir();results=[]
    runner=r'''
from pathlib import Path
import contextlib,hashlib,importlib.util,io,json,os,sys,tarfile
script=Path(__file__).with_name('snapshot_m5_wip_workspace_candidate.py')
base=Path(sys.argv[1]);manifest=Path(sys.argv[2]);manifest_sha=sys.argv[3];target=sys.argv[4];mode=sys.argv[5]
assert 'PYTHONPATH' not in os.environ
assert str(Path(sys.argv[6])) not in sys.path, 'Preparation directory must not be on subprocess import path'
spec=importlib.util.spec_from_file_location('deployed_snapshot_only',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
out=script.parent/'deltas';out.mkdir();module.OUT=out
key='tools/backup/archive_transport.py';helper=script.with_name('archive_transport.py')
assert module.RECOVERY_FILES[key]==helper.resolve(), 'Finite recovery allowlist must retain the deployed adjacent helper'
calls={'git':0,'selection':0}
def git(*args):
 calls['git']+=1;assert args==('rev-parse','HEAD');return (target+'\n').encode()
def selected():
 calls['selection']+=1
 return {} if mode=='legacy-default' else {key:module.RECOVERY_FILES[key]}
module.git=git;module.selected_files=selected
module.NEW_BASE=base;module.NEW_BASE_SHA=hashlib.sha256(base.read_bytes()).hexdigest();module.NEW_BASE_ID='synthetic-direct-whole-tar-ID'
sys.argv=['synthetic-deployed','20261030-223210','--formal-base',target]
if mode!='legacy-default':sys.argv+=['--base-drive-id','synthetic-logical-manifest-ID','--base-transport-manifest',str(manifest),manifest_sha]
try:
 with contextlib.redirect_stdout(io.StringIO()) as captured:module.main()
 result=json.loads(captured.getvalue())
 with tarfile.open(result['path']) as tar:
  meta=json.load(tar.extractfile('RESTORE-WIP.json'))
  if mode=='legacy-default':
   assert meta['required_wip_base']=='synthetic-direct-whole-tar-ID' and meta['required_wip_base_locator_kind']=='tar-gz' and meta['base_transport_manifest'] is None
  else:
   assert meta['required_wip_base']=='synthetic-logical-manifest-ID'
   helper_bytes=tar.extractfile(key).read();assert helper_bytes==helper.read_bytes()
   assert hashlib.sha256(helper_bytes).hexdigest()=='8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332'
 report={'case':'deployed-'+mode,'passed':True,'cwd':str(Path.cwd()),'PYTHONPATH_unset':True,'sys_path':sys.path,'prep_not_on_sys_path':True,'deployed_script':str(script),'helper_retained_under_exact_key':mode!='legacy-default','archive':result['path']}
except (FileNotFoundError,RuntimeError) as error:
 assert mode in ('missing-helper','tampered-helper'), (mode,str(error))
 assert calls['selection']==0 and not list(out.iterdir())
 if mode=='missing-helper':assert isinstance(error,FileNotFoundError) and str(helper) in str(error)
 else:assert 'differs from the locked reviewed helper' in str(error)
 report={'case':'deployed-'+mode,'expected_failure':True,'error':str(error),'before_selection_and_output':True,'cwd':str(Path.cwd()),'PYTHONPATH_unset':True,'prep_not_on_sys_path':True}
else:assert mode in ('complete','legacy-default')
print(json.dumps(report))
'''
    for mode in ('complete','missing-helper','tampered-helper','legacy-default'):
        d=root/mode;d.mkdir()
        shutil.copyfile(HERE/'snapshot_m5_wip_workspace_twentythird_candidate.py',d/'snapshot_m5_wip_workspace_candidate.py')
        if mode in ('complete','tampered-helper'):
            helper=(HERE/'archive_transport.py').read_bytes()
            (d/'archive_transport.py').write_bytes(helper+(b'\n# synthetic tamper\n' if mode=='tampered-helper' else b''))
        wrapper=d/'deployment_smoke.py';wrapper.write_text(runner)
        env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
        run=subprocess.run([sys.executable,str(wrapper),str(base),str(manifest),manifest_sha,target,mode,str(HERE)],cwd=WORKSPACE,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        result=json.loads(run.stdout);results.append(result)
        (d/'RESULT.json').write_bytes(run.stdout)
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,required=True);p.add_argument('--small-fixtures',action='store_true',help='Use 32KiB/16KiB test-only transport limits; production limits stay unchanged; avoid large actual fixtures');args=p.parse_args()
    dest=args.dest
    assert dest.is_absolute() and dest.parent==HERE and not dest.exists()
    dest.mkdir();(dest/'transport').mkdir();(dest/'git-and-wip').mkdir()
    static=static_checks()
    policy_metadata=production_policy_metadata_tests()
    original_policy=(transport.LIMIT,transport.PART_BYTES,transport.BLOCK)
    assert original_policy[:2]==(33554432,16777216)
    if args.small_fixtures:transport.LIMIT,transport.PART_BYTES,transport.BLOCK=32768,16384,1024
    try:transport_results=transport_tests(dest/'transport')
    finally:transport.LIMIT,transport.PART_BYTES,transport.BLOCK=original_policy
    report={'synthetic_only':True,'retained_test_directory':str(dest),'small_fixture_policy_only':args.small_fixtures,'production_transport_policy':{'limit':33554432,'part_bytes':16777216,'unchanged':True,'actual_32MiB_payloads_exercised_in_this_run':not args.small_fixtures},'static':static,'production_policy_metadata_cases':policy_metadata,'transport':transport_results,'git_and_byte_preservation':git_and_preservation_tests(dest/'git-and-wip'),'limits':'No actual twentythird capture, actual cumulative generation, real baseline/LFS recovery, current formal HEAD capture, upload, remote audit, or default change was performed.'}
    write_json(dest/'REPORT.json',report)
    print(json.dumps({'report':str(dest/'REPORT.json'),'transport_cases':len(report['transport']),'git_and_preservation_cases':len(report['git_and_byte_preservation']),'passed':True},indent=2))


if __name__=='__main__':main()
