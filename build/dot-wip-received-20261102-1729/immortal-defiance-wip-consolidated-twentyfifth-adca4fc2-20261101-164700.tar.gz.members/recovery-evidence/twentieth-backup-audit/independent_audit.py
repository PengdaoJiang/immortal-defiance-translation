"""Independent bounded preparation audit for the twentieth recovery candidate.

Writes only this new audit directory. Does not build/restore production backups,
change the project, index, actual /tmp snapshot, defaults, or remote objects.
The production restore and separate old-byte audit remain root-only future work.
"""
from pathlib import Path
import ast, datetime, difflib, hashlib, importlib.util, json, os, re, subprocess, sys, tarfile
sys.dont_write_bytecode = True
AUDIT = Path(__file__).resolve().parent
W = AUDIT.parent; P = W/'twentieth-backup-prep'; OLD = W/'nineteenth-backup-prep'; B = W/'backups'
IDENTITY = '/root/audit_twentieth_backup_candidate'
TARGET = '0fdbb0c82a7f622552332a055c4671284b98a456'
TREE = '203b306135738770f559d55e5d174da7ec508cbb'
SNAPSHOT_REF = 'fc4143c3519e5600ae9a4d9af136cba963f9563a7ecb193a8340fbad29b8bcbe'
CONFIG_SHA = 'e23ce18b715778e7cbaf31b0540777148a00cff170ad81dd7b7c158e53f034b4'
ENV = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
ENV.update(GIT_OPTIONAL_LOCKS='0', GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', PYTHONDONTWRITEBYTECODE='1')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
def sha(b): return hashlib.sha256(b).hexdigest()
def readj(p): return json.loads(p.read_bytes())
def writej(name, data):
    with (AUDIT/name).open('x') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(*a):
    return subprocess.check_output(['git','-C',str(W/'immortal-defiance-translation'),*a],env=ENV)
def functions(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def label_successor(raw): return raw.replace('nineteenth','twentieth').replace('Nineteenth','Twentieth')
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
assert git('rev-parse','HEAD').decode().strip() == TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip() == TREE

# Recompute every source/config/evidence lock and the whole-file runtime delta.
locks = readj(P/'SHA256SUMS.json'); checked = []
for row in locks['files']:
    data = (P/row['path']).read_bytes()
    assert len(data) == row['bytes'] and sha(data) == row['sha256'], row
    checked.append(row)
assert len(checked) == 19 and len({r['path'] for r in checked}) == 19
pairs = [(name,name.replace('nineteenth','twentieth')) for name in (
    'build_m5_cumulative_nineteenth_20261031.py',
    'consolidate_m5_wip_nineteenth_20261031.py',
    'verify-cumulative-nineteenth-20261031.py',
    'verify_consolidated_wip_nineteenth_20261031.py')]
comparisons = []
for oldname,newname in pairs:
    a = (OLD/oldname).read_text(); b = (P/newname).read_text()
    assert label_successor(a) == b, newname
    comparisons.append({'source':oldname,'candidate':newname,'whole_source_round_labels_only':True,
                        'source_sha256':sha(a.encode()),'candidate_sha256':sha(b.encode())})
for name in ('archive_transport.py','audit_wip_input_preservation.py'):
    assert (OLD/name).read_bytes() == (P/name).read_bytes()
oldtest = (OLD/'test_candidates.py').read_text()
# Temporary token preserves the prior-version comparison bindings without an
# overlapping replacement accidentally turning both sides into current sources.
expectedtest = oldtest.replace('nineteenth','__CURRENT__').replace('eighteenth','nineteenth').replace('__CURRENT__','twentieth')
assert expectedtest == (P/'test_candidates.py').read_text()
for path in P.glob('*.py'): compile(path.read_bytes(),str(path),'exec')
provenance = readj(P/'SOURCE-PROVENANCE.json')
for row in provenance:
    a = Path(row['source']).read_bytes(); b = Path(row['candidate']).read_bytes()
    # Actual snapshot may gain exact additive evidence entries during root work;
    # the source claim here is its pinned original reference, not later state.
    if row['source'] == '[historical staging path omitted]': a = (P/'snapshot_m5_wip_workspace_twentieth_candidate.py').read_bytes()
    assert len(a)==row['source_bytes'] and sha(a)==row['source_sha256']
    assert len(b)==row['candidate_bytes'] and sha(b)==row['candidate_sha256']

# Exact compact evidence + exactly seven runtime sources, never whole trees.
expected_prep = {'README.md','SHA256SUMS.json','SOURCE-PROVENANCE.json','SOURCE-DELTA-CHECK.json',
    'DIFF-vs-nineteenth.patch','inputs-nineteenth-plus-eight.json','ROOT-EXECUTION-BOUNDARY.json',
    'CHECK-bindings-and-scope-20261031-1651.json','check_bindings_and_scope.py','test_candidates.py',
    'synthetic-tests-20261031-1648/REPORT.json','ROOT-ALLOWLIST.json','AUDIT-ALLOWLIST-PROPOSAL.json'}
allow = readj(P/'ROOT-ALLOWLIST.json')['exact_RECOVERY_FILES_additions']
assert len(allow)==13 and set(allow.values())=={str(P/name) for name in expected_prep}
for key,value in allow.items():
    path = Path(value)
    assert key == 'recovery-evidence/twentieth-backup-prep/'+path.relative_to(P).as_posix()
    assert path.is_file() and not path.is_symlink()
    assert path.parent == P or path == P/'synthetic-tests-20261031-1648/REPORT.json'
tree = ast.parse((P/'consolidate_m5_wip_twentieth_20261031.py').read_bytes())
backupnames = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BACKUP_SOURCE_NAMES' for t in n.targets))
assert len(backupnames)==7 and set(backupnames)=={b for a,b in pairs}|{'archive_transport.py','audit_wip_input_preservation.py','snapshot_m5_wip_workspace_twentieth_candidate.py'}
assert set(r['path'] for r in checked)==(expected_prep-{'SHA256SUMS.json'})|set(backupnames)
audit_names = ('AUDIT.md','INDEPENDENT-RESULTS.json','INDEPENDENT-SYNTHETIC-REPORT.json','independent_audit.py','ROOT-ALLOWLIST.json','AUDIT-SHA256SUMS.json')
audit_allow = {'recovery-evidence/twentieth-backup-audit/'+name:str(AUDIT/name) for name in audit_names}
proposal = readj(P/'AUDIT-ALLOWLIST-PROPOSAL.json')
assert proposal['apply_only_after_actual_independent_audit_completion'] is True
assert proposal['exact_future_RECOVERY_FILES_additions'] == audit_allow

# Read-only scope observation: require reference subset and identical algorithms,
# not byte equality after root appends reviewed exact files to its current tool.
snapshot = Path('[historical staging path omitted]'); raw_snapshot = snapshot.read_bytes()
refraw = (P/'snapshot_m5_wip_workspace_twentieth_candidate.py').read_bytes()
assert len(refraw)==36324 and sha(refraw)==SNAPSHOT_REF
actual = load('twentieth_audit_actual_scope',snapshot)
reference = load('twentieth_audit_reference_scope',P/'snapshot_m5_wip_workspace_twentieth_candidate.py')
assert functions(raw_snapshot)==functions(refraw)
assert all(actual.RECOVERY_DIRS.get(k)==v for k,v in reference.RECOVERY_DIRS.items())
for key,value in reference.RECOVERY_FILES.items():
    expected = snapshot.resolve().with_name('archive_transport.py') if key=='tools/backup/archive_transport.py' else value
    assert actual.RECOVERY_FILES.get(key)==expected,(key,value)
observed_roots = {}
for prefix,directory in actual.RECOVERY_DIRS.items():
    assert not directory.is_symlink() and directory.resolve()==directory.absolute()
    observed_roots[prefix] = {prefix+'/'+f.relative_to(directory).as_posix():f for f in directory.rglob('*') if f.is_file()} if directory.is_dir() else {}
selection = actual.selected_files(); roots = {}
for prefix,mapping in observed_roots.items():
    assert all(selection.get(k)==v for k,v in mapping.items())
    roots[prefix] = {'path':str(actual.RECOVERY_DIRS[prefix]),'all_observed_regular_files_selected':len(mapping)}
for name in ('v10-1540-1547-resumed','v10-1548-1555-resumed','v10-1556-1563-resumed','v10-1564-1571-resumed'):
    assert roots['recovery-candidates/workspace/'+name]['all_observed_regular_files_selected']>0
assert not any('synthetic-fixtures' in f.parts for f in selection.values())
inherited_cache_selection = {k:str(f) for k,f in selection.items() if '__pycache__' in f.parts or f.suffix=='.pyc'}
# Preserve-all inherited scope is not silently narrowed by this new audit. The
# exact new compact prep/audit allowlists above cannot select any cache. Report
# inherited selection separately so root can apply its existing scope authority.
assert not any(Path(f).is_relative_to(P) or Path(f).is_relative_to(AUDIT) for f in inherited_cache_selection.values())
assert not any(f.is_relative_to(P/'synthetic-tests-20261031-1648') for f in selection.values())
assert not any(d.is_relative_to(P) or d.is_relative_to(AUDIT) for d in actual.RECOVERY_DIRS.values())
for key,value in actual.RECOVERY_FILES.items():
    if value.is_relative_to(P): assert (key,str(value)) in allow.items()
    if value.is_relative_to(AUDIT): assert (key,str(value)) in audit_allow.items()

# Exactly nineteen + eight authoritative inputs. Whole local archive locks are
# independently rehashed; only metadata, not every prior payload, is reread here.
config = P/'inputs-nineteenth-plus-eight.json'; cfg = readj(config); rows = cfg['archives']
assert cfg['schema']=='immortal-defiance-consolidation-inputs-v1' and len(rows)==9
assert sha(config.read_bytes())==CONFIG_SHA
assert [Path(r['path']).name for r in rows]==['immortal-defiance-wip-consolidated-nineteenth-2ed2fe9c-20261031-140100.tar.gz',*[f'immortal-defiance-wip-delta-20261031-{s}.tar.gz' for s in ('1419','1438','1456','1510','1531','1611','1630','1648')]]
assert len({r['path'] for r in rows})==len({r['drive_id'] for r in rows})==9
assert rows[0]['drive_id']=='private-drive-1c26d483ac784b1b94'
transport = load('twentieth_audit_transport_metadata',P/'archive_transport.py')
completed = Path(rows[0]['path']+'.complete.transport.json'); cr = completed.read_bytes()
assert len(cr)==1907 and sha(cr)=='1a60afed1490a53ff3424324fbd65929fc9a0d843bf560bf0962f2cde0ffa4d2'
trans = transport.validate_manifest(json.loads(cr)); logical = trans['logical_archive']
assert logical=={'name':Path(rows[0]['path']).name,'bytes':rows[0]['bytes'],'sha256':rows[0]['sha256']}
assert all(r['drive_id'] for r in trans['transport_files']) and rows[0]['drive_id'] not in [r['drive_id'] for r in trans['transport_files']]
history = {}; latest = {}; refs = {}; instances = 0; bindings = []; formal_lineage = []
for ix,row in enumerate(rows):
    path=Path(row['path']); raw=path.read_bytes()
    assert len(raw)==row['bytes'] and sha(raw)==row['sha256'],path
    if ix==0:
        summary=readj(B/'WIP-consolidation-nineteenth-summary-20261031-140100.json'); mr=Path(summary['manifest']).read_bytes()
        assert len(mr)==summary['manifest_bytes'] and sha(mr)==summary['manifest_sha256']
        assert all(summary[k]==row[k] for k in ('path','bytes','sha256')); meta=json.loads(mr)
        receipt=(B/'RESTORE-nineteenth-2ed2fe9c-20261031.md').read_text()
    else:
        with tarfile.open(path,'r:gz') as t: meta=json.load(t.extractfile('RESTORE-WIP.json'))
        receipts=list(B.glob('RESTORE-increment-*-20261031-'+path.name[-11:-7]+'.md')); assert len(receipts)==1
        receipt=receipts[0].read_text()
    assert all(str(x) in receipt for x in (path.name,row['bytes'],row['sha256'],row['drive_id']))
    assert meta.get('required_wip_base')==(None if ix==0 else rows[0]['drive_id'])
    assert meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:ix]]
    assert row['drive_locator_kind']==('archive-transport-manifest-v1' if ix==0 else 'tar-gz')
    if ix:
        assert meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
        mt=meta['base_transport_manifest']
        assert mt['drive_id']==rows[0]['drive_id'] and mt['manifest_sha256']==sha(cr) and mt['manifest_bytes']==len(cr) and mt['logical_archive']==logical
        assert len(meta['parent_archives'])==ix
        for parent,expected in zip(meta['parent_archives'],rows[:ix]):
            assert all(parent[k]==expected[k] for k in ('path','drive_id','drive_locator_kind','bytes','sha256'))
    current=meta['formal_base']; assert git('merge-base','--is-ancestor',current,TARGET)==b''
    if formal_lineage: assert git('merge-base','--is-ancestor',formal_lineage[-1],current)==b''
    formal_lineage.append(current)
    names=set()
    for entry in meta['files']:
        name=entry['path']; assert name not in names; names.add(name)
        history.setdefault(name,{})[entry['sha256'].lower()]=path.name; latest[name]=entry['sha256'].lower(); instances+=1
    for ref in meta.get('necessary_git_inputs',[]):
        key=(ref['commit_oid'],ref['path']); assert key not in refs or refs[key]==ref; refs[key]=ref
    bindings.append({**row,'whole_local_archive_lock_rehashed':True,'receipt_local_bindings_match':True,'actual_manifest_lineage_checked':True,'manifest_members':len(meta['files']),'formal_base':current})
assert formal_lineage[-1]==TARGET and bindings[-1]['manifest_members']==58
prior={}
for name,versions in history.items():
    for h,archive_name in versions.items():
        if h==latest[name]: continue
        stamp=re.search(r'(2026\d{4}-\d{4})',archive_name)[1]; dest='prior-wip/'+stamp+'/'+name
        assert dest not in latest and dest not in prior; prior[dest]=h
plan={'old_member_instances':instances,'old_paths':len(latest),'distinct_path_hash_versions':sum(len(v) for v in history.values()),'prior_destinations':len(prior),'collisions':0,'inherited_git_refs':len(refs),'not_a_post_build_byte_audit':True}
assert (instances,len(latest),sum(len(v) for v in history.values()),len(prior),len(refs))==(9776,9689,9776,87,72)
lr=(B/'RESTORE-increment-0fdbb0c8-20261031-1648.md').read_bytes()
assert len(lr)==1448 and sha(lr)=='c367343a584da2a49234f310b3e0f852aa41c60fa3f980391e9b55d1db49f12c'
boundary=readj(P/'ROOT-EXECUTION-BOUNDARY.json')
assert all(boundary[k]==v for k,v in {'target':TARGET,'tree':TREE,'drafts':1555,'paragraphs':91020,'produced':10,'actual_snapshot_reference_sha256':SNAPSHOT_REF}.items())
assert boundary['eighth_receipt']['drive_id']=='private-drive-4ccfc8d2b80b5d39c6'

# Pinned path/control/source-index totals, not a repeated body/literary audit.
paths=[x for x in git('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines() if x.endswith('.json')]
units={x['source_unit_id']:x for x in map(json.loads,git('show',TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())}
paras=sum(units[Path(p).stem]['paragraph_count'] for p in paths)
assert len(paths)==1555 and paras==91020
packages=json.loads(git('show',TARGET+':data/editorial/translation-work-packages.json'))['packages']
assert len(packages)==14 and sum(x['m5']['status']=='produced' for x in packages)==10 and all(x['m6']['status']=='not-started' for x in packages)

# Independently invoke the unchanged bounded cases using new audit-only fixtures.
observed=readj(P/'synthetic-tests-20261031-1648/REPORT.json')
assert len(observed['transport'])==15 and len(observed['git_and_byte_preservation'])==21
assert readj(P/'synthetic-tests-20261031-1648.stdout.log')['passed'] is True
assert (P/'synthetic-tests-20261031-1648.stderr.log').stat().st_size==0
module=load('twentieth_audit_existing_cases',P/'test_candidates.py')
fixture=AUDIT/'synthetic-fixtures'; fixture.mkdir(); (fixture/'transport').mkdir(); (fixture/'git-and-wip').mkdir()
synthetic={'synthetic_only':True,'audit_identity':IDENTITY,'fixture_root':str(fixture),'static':module.static_checks(),'transport':module.transport_tests(fixture/'transport'),'git_and_byte_preservation':module.git_and_preservation_tests(fixture/'git-and-wip')}
assert len(synthetic['transport'])==15 and len(synthetic['git_and_byte_preservation'])==21
writej('INDEPENDENT-SYNTHETIC-REPORT.json',synthetic)
assert git('rev-parse','HEAD').decode().strip()==TARGET
after_snapshot=snapshot.read_bytes()
assert functions(after_snapshot)==functions(refraw)
# This audit never writes the actual tool. A root change during the observation
# cannot be misreported as our own unchanged-byte evidence.
assert after_snapshot==raw_snapshot,'Actual snapshot changed during audit; rerun subset observation against newest actual scope'
for row in checked:
    data=(P/row['path']).read_bytes(); assert len(data)==row['bytes'] and sha(data)==row['sha256']
result={'verdict':'PASS: bounded technical preparation only; actual execution remains root-only','audit_identity':IDENTITY,'started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'fixed_target':TARGET,'fixed_tree':TREE,'draft_paths':len(paths),'source_paragraphs_from_pinned_index_not_body_reaudit':paras,'m5_produced':10,'m5_not_completed':True,'m6_all_not_started':True,
    'prep_locks_checked':checked,'runtime_comparisons':comparisons,'helpers_byte_identical_to_nineteenth':True,'test_source_only_labels_and_prior_comparison_bindings_changed':True,
    'exact_prep_allowlist_entries':allow,'exact_runtime_source_names':backupnames,'exact_six_audit_allowlist_matches_prep_proposal':audit_allow,
    'snapshot_reference_sha256':sha(refraw),'actual_snapshot_sha256_at_observation':sha(raw_snapshot),'snapshot_reference_byte_identical_at_observation':raw_snapshot==refraw,'actual_snapshot_bytes':len(raw_snapshot),
    'actual_snapshot_algorithm_AST_unchanged':True,'all_reference_RECOVERY_DIRS_and_RECOVERY_FILES_preserved':True,'current_RECOVERY_DIRS':roots,'current_RECOVERY_FILES_count':len(actual.RECOVERY_FILES),
    'current_selection_observed_count':len(selection),'current_selection_not_atomic_capture_boundary':True,'no_fixture_directories_or_new_prep_audit_cached_bytecode_selected':True,
    'inherited_candidate_cached_bytecode_selected_not_removed_or_filtered':inherited_cache_selection,
    'inputs_config_sha256':sha(config.read_bytes()),'nine_exact_input_bindings':bindings,'ordered_formal_lineage':formal_lineage,'completed_manifest_bytes':len(cr),'completed_manifest_sha256':sha(cr),'completed_manifest_logical_id_not_part_id':True,
    'input_metadata_plan':plan,'latest_receipt_bytes':len(lr),'latest_receipt_sha256':sha(lr),'latest_receipt_drive_id_from_root_statement':boundary['eighth_receipt']['drive_id'],
    'original_synthetic_report_observed_36_passed':True,'independent_synthetic_reexecution_passed':36,'original_full_plus_single_new_cumulative_empty_bare_algorithm_retained':True,
    'pure_standalone_WIP_verifier_no_old_inputs_algorithm_retained':True,'separate_authoritative_old_byte_auditor_retained':True,'transport_ge_32MiB_ordered_16MiB_parts_and_complete_manifest_retained':True,
    'limits':['No actual twentieth cumulative or WIP built/restored','Local authoritative archive whole locks rehashed, not every old payload or original full/LFS reaudited',
    'No remote raw operation or upload; root-provided prior remote verification trusted, not independently repeated','No deployment, project/index/ref or /tmp write, deletion, commit, permission change, desktop wake, M6/M7 start or literary acceptance',
    'Synthetic fixtures remain exclusively inside this new audit directory; only six exact compact audit files may be retained']}
writej('INDEPENDENT-RESULTS.json',result)
writej('ROOT-ALLOWLIST.json',{'note':'Suggestion for root only: after this audit actually completes, add only these six exact compact files to then-current actual snapshot, preserve every existing root/file, and pin new actual SHA. Never scan audit or synthetic-fixtures directories. Does not authorize deployment or default change.','exact_RECOVERY_FILES_additions':audit_allow})
print(json.dumps({'verdict':result['verdict'],'audit_identity':IDENTITY,'report':str(AUDIT/'INDEPENDENT-RESULTS.json'),'synthetic_cases_passed':36,'current_selection_observed':len(selection),'input_metadata_plan':plan},indent=2))
