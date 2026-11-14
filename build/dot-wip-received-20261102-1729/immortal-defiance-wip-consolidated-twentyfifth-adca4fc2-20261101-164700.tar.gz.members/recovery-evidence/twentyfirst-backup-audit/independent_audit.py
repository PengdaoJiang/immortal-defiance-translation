"""Independent bounded audit; production execution remains root-only.

Run once with --fixtures NEW_ABSOLUTE_WORKSPACE_PATH. No production build,
restore, project/snapshot/default mutation, upload, deletion or permission change.
Only six compact audit files are deliverables; fixtures remain separate scratch.
"""
from pathlib import Path
import argparse, ast, contextlib, datetime, difflib, hashlib, importlib.util, io, json, os, re, subprocess, sys, tarfile
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
A = Path(__file__).resolve().parent
W = A.parent; P = W/'twentyfirst-backup-prep'; O = W/'twentieth-backup-prep'; B = W/'backups'
IDENTITY = '/root/audit_twentyfirst_backup_candidate'
TARGET = '9535519f4662a8b0ed9fc13d52676fdba4ee27c0'
TREE = 'c07c9db12976d9fb1e5527257589effef9e70cff'
REFSHA = 'fd5418b1eb5fa6ffdd9daf538fe0cbbb9946cd3c2add7c711f43b0a7a78ff8bf'
CONFIGSHA = '3ef3ebc60a685d4ce9e0b6ef37dc661cbdca8473a7a6e29c606626f8f3275fec'
ENV = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
ENV.update(GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_OPTIONAL_LOCKS='0',PYTHONDONTWRITEBYTECODE='1')
NAMES = ('AUDIT.md','INDEPENDENT-RESULTS.json','INDEPENDENT-SYNTHETIC-REPORT.json','independent_audit.py','ROOT-ALLOWLIST.json','AUDIT-SHA256SUMS.json')
NOTE_NAMES = ('AUDIT.md','audit.py','audit-results.json','input-manifest.json','legacy-checker-268D801F.py')
def sha(b): return hashlib.sha256(b).hexdigest()
def readj(p): return json.loads(p.read_bytes())
def writej(name, obj):
    with (A/name).open('x') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def load(name, p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def git(*args): return subprocess.check_output(['git','-C',str(W/'immortal-defiance-translation'),*args],env=ENV,stderr=subprocess.PIPE)
def fns(raw): return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def lock(p):
    assert p.is_file() and not p.is_symlink(),p
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def note_locks():
    n=W/'note-assembly-audit-1588-1595'; report=readj(n/'audit-results.json'); raw=(n/'input-manifest.json').read_bytes()
    assert sha(raw).upper()==report['settled_inputs']['input_manifest_sha256']
    rows=json.loads(raw); assert len(rows)==report['settled_inputs']['count']==49
    roots={'owner':W/'v10-1588-1595-resumed','repo':W/'immortal-defiance-translation'}
    for row in rows:
        p=roots[row['root']]/row['path']; b=p.read_bytes();s=p.stat()
        assert (len(b),sha(b).upper(),s.st_mtime_ns)==(row['bytes'],row['sha256'],row['mtime_ns']),p
    assert sha((n/'legacy-checker-268D801F.py').read_bytes()).upper()=='268D801F26DEE5947F8C50E8A9DC612BADBB66FF70C80A98411489691901BA87'
    assert report['test_summary']['events']==218 and report['test_summary']['all_met_expectation'] is True
    return {'retained_files':[lock(n/name) for name in NOTE_NAMES],'current_49_input_size_hash_mtime_locks_match':True,'existing_218_tests_not_repeated':True,'technical_evidence_not_literary_acceptance':True}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fixtures',type=Path,required=True);args=parser.parse_args()
    fixture=args.fixtures
    assert fixture.is_absolute() and fixture.parent==W and not fixture.exists() and fixture!=A and fixture!=P
    assert not any((A/n).exists() for n in NAMES if n not in ('independent_audit.py','AUDIT.md'))
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert git('rev-parse','HEAD').decode().strip()==TARGET and git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
    note=note_locks()

    # Every retained source/config/evidence lock, and complete source deltas.
    checked=readj(P/'SHA256SUMS.json')['files'];assert len(checked)==19 and len({r['path'] for r in checked})==19
    for r in checked:
        b=(P/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'],r
    four=('build_m5_cumulative_twentieth_20261031.py','consolidate_m5_wip_twentieth_20261031.py','verify-cumulative-twentieth-20261031.py','verify_consolidated_wip_twentieth_20261031.py')
    comparisons=[]
    for name in four:
        old=O/name;new=P/name.replace('twentieth','twentyfirst');a=old.read_text();b=new.read_text()
        assert a.replace('twentieth','twentyfirst').replace('Twentieth','Twentyfirst')==b
        comparisons.append({'old':lock(old),'new':lock(new),'whole_source_round_labels_only':True})
    for name in ('archive_transport.py','audit_wip_input_preservation.py'): assert (O/name).read_bytes()==(P/name).read_bytes()
    expected=(O/'test_candidates.py').read_text().replace('twentieth','__CURRENT__').replace('nineteenth','twentieth').replace('__CURRENT__','twentyfirst')
    assert expected==(P/'test_candidates.py').read_text()
    diffs=''.join(''.join(difflib.unified_diff((O/name).read_text().splitlines(True),(P/name.replace('twentieth','twentyfirst')).read_text().splitlines(True),fromfile=str(O/name),tofile=str(P/name.replace('twentieth','twentyfirst')))) for name in (*four,'test_candidates.py','check_bindings_and_scope.py'))
    assert diffs==(P/'DIFF-vs-twentieth.patch').read_text()
    for p in P.glob('*.py'): compile(p.read_bytes(),str(p),'exec')
    for r in readj(P/'SOURCE-PROVENANCE.json'):
        p=Path(r['source']);source=(P/'snapshot_m5_wip_workspace_twentyfirst_candidate.py').read_bytes() if str(p)=='[historical staging path omitted]' else p.read_bytes()
        candidate=Path(r['candidate']).read_bytes()
        assert (len(source),sha(source))==(r['source_bytes'],r['source_sha256'])
        assert (len(candidate),sha(candidate))==(r['candidate_bytes'],r['candidate_sha256'])

    prep_names={'README.md','SHA256SUMS.json','SOURCE-PROVENANCE.json','SOURCE-DELTA-CHECK.json','DIFF-vs-twentieth.patch','inputs-twentieth-plus-eight.json','ROOT-EXECUTION-BOUNDARY.json','CHECK-bindings-and-scope-20261031-1942.json','check_bindings_and_scope.py','test_candidates.py','synthetic-tests-20261031-1942/REPORT.json','ROOT-ALLOWLIST.json','AUDIT-ALLOWLIST-PROPOSAL.json'}
    allow=readj(P/'ROOT-ALLOWLIST.json')['exact_RECOVERY_FILES_additions']
    assert allow=={'recovery-evidence/twentyfirst-backup-prep/'+n:str(P/n) for n in prep_names}
    for p in allow.values(): lock(Path(p))
    audit_allow={'recovery-evidence/twentyfirst-backup-audit/'+n:str(A/n) for n in NAMES}
    assert readj(P/'AUDIT-ALLOWLIST-PROPOSAL.json')['exact_future_RECOVERY_FILES_additions']==audit_allow
    note_allow={'recovery-evidence/note-assembly-audit-1588-1595/'+n:str(W/'note-assembly-audit-1588-1595'/n) for n in NOTE_NAMES}
    tree=ast.parse((P/'consolidate_m5_wip_twentyfirst_20261031.py').read_bytes())
    backupnames=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BACKUP_SOURCE_NAMES' for t in n.targets))
    assert len(backupnames)==7 and set(backupnames)=={n.replace('twentieth','twentyfirst') for n in four}|{'archive_transport.py','audit_wip_input_preservation.py','snapshot_m5_wip_workspace_twentyfirst_candidate.py'}
    assert {r['path'] for r in checked}==(prep_names-{'SHA256SUMS.json'})|set(backupnames)

    # Current actual scope is never replaced by the immutable reference. Exact
    # future additions are allowed; all old roots/files and functions survive.
    snapshot=Path('[historical staging path omitted]');raw_snapshot=snapshot.read_bytes();refpath=P/'snapshot_m5_wip_workspace_twentyfirst_candidate.py';refraw=refpath.read_bytes()
    assert len(refraw)==41510 and sha(refraw)==REFSHA and fns(raw_snapshot)==fns(refraw)
    actual=load('independent_twentyfirst_actual',snapshot);reference=load('independent_twentyfirst_reference',refpath)
    previous_ref=O/'snapshot_m5_wip_workspace_twentieth_candidate.py';previous_raw=previous_ref.read_bytes()
    previous=load('independent_twentieth_reference',previous_ref)
    allowed_assignments={'NEW_BASE','NEW_BASE_ID','NEW_BASE_SHA','RECOVERY_DIRS','RECOVERY_FILES'}
    def non_scope(raw):
        return [ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if not isinstance(n,ast.Assign) or not any(isinstance(t,ast.Name) and t.id in allowed_assignments for t in n.targets)]
    assert fns(previous_raw)==fns(refraw) and non_scope(previous_raw)==non_scope(refraw)
    assert all(reference.RECOVERY_DIRS.get(k)==v for k,v in previous.RECOVERY_DIRS.items())
    for key,value in previous.RECOVERY_FILES.items():
        expected=refpath.resolve().with_name('archive_transport.py') if key=='tools/backup/archive_transport.py' else value
        assert reference.RECOVERY_FILES.get(key)==expected
    snapshot_evolution={'previous_reference':lock(previous_ref),'new_reference':lock(refpath),'all_functions_and_all_non_scope_default_top_level_AST_unchanged':True,'allowed_assignment_names_only':sorted(allowed_assignments),'all_old_roots_and_files_preserved':True,'new_exact_roots':{k:str(v) for k,v in reference.RECOVERY_DIRS.items() if k not in previous.RECOVERY_DIRS},'new_exact_files':{k:str(v) for k,v in reference.RECOVERY_FILES.items() if k not in previous.RECOVERY_FILES},'new_defaults_match_twentieth_authority':True}
    assert len(snapshot_evolution['new_exact_roots'])==7 and len(snapshot_evolution['new_exact_files'])==26
    assert str(reference.NEW_BASE)==str(B/'immortal-defiance-wip-consolidated-twentieth-0fdbb0c8-20261031-165900.tar.gz') and reference.NEW_BASE_ID=='private-drive-e27490dce71e50e801' and reference.NEW_BASE_SHA=='cc7a3b29f0a982ff1cf8f360ecfa1e807c201187ac8ffa55df5b3e3f9acd6970'
    reviewed_new_roots={'recovery-candidates/workspace/'+n:W/n for n in ('review-1589-guixu','review-1597-1598-surfaces','review-1594-mother')}
    assert all(actual.RECOVERY_DIRS.get(k)==v for k,v in reference.RECOVERY_DIRS.items())
    root_additions={k:v for k,v in actual.RECOVERY_DIRS.items() if k not in reference.RECOVERY_DIRS}
    assert root_additions==reviewed_new_roots
    for key,value in reference.RECOVERY_FILES.items():
        expected=snapshot.resolve().with_name('archive_transport.py') if key=='tools/backup/archive_transport.py' else value
        assert actual.RECOVERY_FILES.get(key)==expected,(key,value)
    expected_additions={**allow,**audit_allow,**note_allow}
    additions={k:str(v) for k,v in actual.RECOVERY_FILES.items() if k not in reference.RECOVERY_FILES}
    assert all(expected_additions.get(k)==v for k,v in additions.items()),additions
    observed={}
    for prefix,d in actual.RECOVERY_DIRS.items():
        assert not d.is_symlink() and d.resolve()==d.absolute()
        observed[prefix]={prefix+'/'+f.relative_to(d).as_posix():f for f in d.rglob('*') if f.is_file()} if d.is_dir() else {}
    selection=actual.selected_files();roots={}
    for prefix,mapping in observed.items():
        assert all(selection.get(k)==v for k,v in mapping.items()),prefix
        roots[prefix]={'path':str(actual.RECOVERY_DIRS[prefix]),'observed_regular_files_selected':len(mapping)}
    assert len(roots)==50
    for name in ('v10-1588-1595-resumed','v10-1596-1603-resumed','review-1580-source-surfaces','review-1583-1584-earth-god'):
        assert roots['recovery-candidates/workspace/'+name]['observed_regular_files_selected']>0
    assert not any(d.is_relative_to(P) or d.is_relative_to(A) or d.is_relative_to(fixture) or d.is_relative_to(W/'note-assembly-audit-1588-1595') for d in actual.RECOVERY_DIRS.values())
    for key,value in selection.items():
        if value.is_relative_to(P) or value.is_relative_to(A) or value.is_relative_to(W/'note-assembly-audit-1588-1595'):
            assert expected_additions.get(key)==str(value)
        assert not value.is_relative_to(fixture)
    inherited_cache={k:str(v) for k,v in selection.items() if '__pycache__' in v.parts or v.suffix=='.pyc'}

    # Rehash all nine actual local whole archives. Metadata/receipt lineage is
    # checked independently; the later post-build payload audit is not replaced.
    config=P/'inputs-twentieth-plus-eight.json';cfg=readj(config);rows=cfg['archives']
    assert sha(config.read_bytes())==CONFIGSHA and cfg['schema']=='immortal-defiance-consolidation-inputs-v1' and len(rows)==9
    assert [Path(r['path']).name for r in rows]==['immortal-defiance-wip-consolidated-twentieth-0fdbb0c8-20261031-165900.tar.gz',*[f'immortal-defiance-wip-delta-20261031-{s}.tar.gz' for s in ('1716','1726','1745','1803','1823','1840','1901','1937')]]
    assert len({r['path'] for r in rows})==len({r['drive_id'] for r in rows})==9 and rows[0]['drive_id']=='private-drive-e27490dce71e50e801'
    transport=load('independent_twentyfirst_transport',P/'archive_transport.py')
    completed=Path(rows[0]['path']+'.complete.transport.json');cr=completed.read_bytes()
    assert len(cr)==1903 and sha(cr)=='335666f472f781590f4d8ad9f696cb6a1297d9be3b76002d672ca3f44f1bb563'
    trans=transport.validate_manifest(json.loads(cr));logical=trans['logical_archive']
    assert logical=={'name':Path(rows[0]['path']).name,'bytes':rows[0]['bytes'],'sha256':rows[0]['sha256']}
    assert all(r['drive_id'] for r in trans['transport_files']) and rows[0]['drive_id'] not in [r['drive_id'] for r in trans['transport_files']]
    history={};latest={};refs={};instances=0;bindings=[];lineage=[]
    for ix,row in enumerate(rows):
        path=Path(row['path']);raw=path.read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
        if ix==0:
            summary=readj(B/'WIP-consolidation-twentieth-summary-20261031-165900.json');mr=Path(summary['manifest']).read_bytes()
            assert len(mr)==summary['manifest_bytes'] and sha(mr)==summary['manifest_sha256'] and all(summary[k]==row[k] for k in ('path','bytes','sha256'))
            meta=json.loads(mr);receipt=B/'RESTORE-twentieth-0fdbb0c8-20261031.md'
        else:
            with tarfile.open(path,'r:gz') as t: meta=json.load(t.extractfile('RESTORE-WIP.json'))
            matches=list(B.glob('RESTORE-increment-*-20261031-'+path.name[-11:-7]+'.md'));assert len(matches)==1;receipt=matches[0]
        assert all(str(x) in receipt.read_text() for x in (path.name,row['bytes'],row['sha256'],row['drive_id']))
        assert meta.get('required_wip_base')==(None if ix==0 else rows[0]['drive_id']) and meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:ix]]
        assert row['drive_locator_kind']==('archive-transport-manifest-v1' if ix==0 else 'tar-gz')
        if ix:
            mt=meta['base_transport_manifest'];assert meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
            assert mt['drive_id']==rows[0]['drive_id'] and mt['manifest_sha256']==sha(cr) and mt['manifest_bytes']==len(cr) and mt['logical_archive']==logical
            assert len(meta['parent_archives'])==ix
            for parent,expected in zip(meta['parent_archives'],rows[:ix]): assert all(parent[k]==expected[k] for k in ('path','drive_id','drive_locator_kind','bytes','sha256'))
        current=meta['formal_base'];assert git('merge-base','--is-ancestor',current,TARGET)==b''
        if lineage: assert git('merge-base','--is-ancestor',lineage[-1],current)==b''
        lineage.append(current);seen=set()
        for r in meta['files']:
            name=r['path'];assert name not in seen;seen.add(name);history.setdefault(name,{})[r['sha256'].lower()]=path.name;latest[name]=r['sha256'].lower();instances+=1
        for ref in meta.get('necessary_git_inputs',[]):
            key=(ref['commit_oid'],ref['path']);assert key not in refs or refs[key]==ref;refs[key]=ref
        bindings.append({**row,'whole_local_archive_size_and_sha_rehashed':True,'manifest_data_members':len(meta['files']),'formal_base':current,'ordered_parent_and_receipt_bindings_match':True})
    prior={}
    for name,versions in history.items():
        for h,origin in versions.items():
            if h==latest[name]: continue
            dest='prior-wip/'+re.search(r'(2026\d{4}-\d{4})',origin)[1]+'/'+name
            assert dest not in latest and dest not in prior;prior[dest]=h
    plan={'old_member_instances':instances,'old_paths':len(latest),'distinct_path_hash_versions':sum(len(v) for v in history.values()),'prior_destinations':len(prior),'collisions':0,'exact_historical_git_refs':len(refs),'not_a_post_build_byte_preservation_audit':True}
    assert (instances,len(latest),sum(len(v) for v in history.values()),len(prior),len(refs))==(10545,10474,10545,71,90)
    assert lineage[0]=='0fdbb0c82a7f622552332a055c4671284b98a456' and lineage[-1]==TARGET and bindings[-1]['manifest_data_members']==132
    boundary=readj(P/'ROOT-EXECUTION-BOUNDARY.json')
    assert all(boundary[k]==v for k,v in {'target':TARGET,'tree':TREE,'drafts':1587,'paragraphs':92846,'produced':10,'actual_snapshot_reference_sha256':REFSHA}.items())
    for r in boundary['known_six_actual_receipts']+boundary['seventh_and_eighth_actual_receipts']:
        b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
    assert boundary['seventh_and_eighth_actual_receipts'][-1]['drive_id']=='private-drive-c78a9aa2ff53011b87'
    paths=[p for p in git('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines() if p.endswith('.json')]
    units={u['source_unit_id']:u for u in map(json.loads,git('show',TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())}
    paragraphs=sum(units[Path(p).stem]['paragraph_count'] for p in paths);assert len(paths)==1587 and paragraphs==92846
    packages=json.loads(git('show',TARGET+':data/editorial/translation-work-packages.json'))['packages']
    assert len(packages)==14 and sum(p['m5']['status']=='produced' for p in packages)==10 and all(p['m6']['status']=='not-started' for p in packages)

    fixture.mkdir();(fixture/'transport').mkdir();(fixture/'git-and-wip').mkdir()
    cases=load('independent_twentyfirst_case_source',P/'test_candidates.py')
    with contextlib.redirect_stdout(io.StringIO()):
        synthetic={'synthetic_only':True,'audit_identity':IDENTITY,'fixture_root':str(fixture),'fresh_independent_execution':True,'static':cases.static_checks(),'transport':cases.transport_tests(fixture/'transport'),'git_and_byte_preservation':cases.git_and_preservation_tests(fixture/'git-and-wip')}
    assert len(synthetic['transport'])==15 and len(synthetic['git_and_byte_preservation'])==21
    assert git('rev-parse','HEAD').decode().strip()==TARGET and snapshot.read_bytes()==raw_snapshot
    assert note_locks()==note
    for r in checked:
        b=(P/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
    writej('INDEPENDENT-SYNTHETIC-REPORT.json',synthetic)
    result={'verdict':'PASS: bounded technical preparation only; real backup execution remains root-only','audit_identity':IDENTITY,'started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fixed_target':TARGET,'fixed_tree':TREE,'draft_paths':1587,'source_paragraphs_from_pinned_index_not_body_reaudit':92846,'m5_produced':10,'m5_not_completed':True,'m6_all_not_started':True,'prep_locks_recomputed':checked,'runtime_whole_source_comparisons':comparisons,'transport_and_old_byte_auditor_identical_to_twentieth':True,'tests_only_round_labels_and_prior_source_bindings_changed':True,'complete_diff_reproduced_byte_for_byte':True,'metadata_checker_reviewed_as_metadata_only_not_runtime':True,'exact_prep_allowlist':allow,'exact_runtime_source_names':backupnames,'exact_six_audit_allowlist':audit_allow,'exact_five_note_audit_later_additions':note_allow,'note_assembly_audit_current_locks':note,'snapshot_reference_sha256':sha(refraw),'actual_snapshot_sha256_at_observation':sha(raw_snapshot),'actual_snapshot_bytes':len(raw_snapshot),'snapshot_reference_scope_and_all_function_AST_preserved':True,'snapshot_evolution_since_twentieth':snapshot_evolution,'later_root_reviewed_exact_RECOVERY_DIRS_additions':{k:str(v) for k,v in root_additions.items()},'actual_current_RECOVERY_DIRS':roots,'actual_current_RECOVERY_FILES_count':len(actual.RECOVERY_FILES),'actual_existing_additions':additions,'selected_paths_at_bounded_non_atomic_observation':len(selection),'inherited_cache_scope_preserved_not_filtered':inherited_cache,'no_new_prep_audit_fixture_directory_scans':True,'inputs_config_sha256':CONFIGSHA,'nine_actual_local_whole_archive_bindings':bindings,'ordered_formal_lineage':lineage,'completed_transport_manifest':lock(completed),'logical_manifest_ID_not_any_part_ID':True,'input_preservation_metadata_plan':plan,'independent_synthetic_cases_passed':36,'contracts':{'original_full_plus_single_new_cumulative_in_empty_isolated_bare':True,'original_full_and_LFS_hashes_unchanged':True,'pure_standalone_WIP_no_old_archive_reads':True,'separate_all_old_byte_version_audit_required':True,'historical_Git_commit_path_blob_size_SHA_not_rewritten_to_TARGET':True,'ge_32MiB_ordered_16MiB_parts_and_whole_reconstruction':True,'stable_reads_terminal_additions_and_explicit_uncaptured_changes_not_global_atomicity':True},'limits':['No actual twentyfirst cumulative/WIP build, restore, deployment, upload, remote raw audit, or default switch performed','Whole local old archive locks and metadata rechecked; old payloads/original full/LFS not reaudited here; root must execute post-build independent old-byte audit and actual isolated recoveries','Remote statements are root-provided previously verified evidence, not independent remote proof','No project/index/ref/commit/actual snapshot/old audit edit, permission change, deletion, helper spawning, desktop awakening, M6/M7, or literary acceptance','Fixtures retained separately outside six-file audit deliverable; only exact reviewed additions may enter actual snapshot, preserving every inherited root/file']}
    writej('INDEPENDENT-RESULTS.json',result)
    writej('ROOT-ALLOWLIST.json',{'note':'Root-only exact additions after independent review. Preserve all current roots/files/functions; append only these six compact files, never this directory or fixtures; pin new actual snapshot SHA. No deployment or default change performed by audit.','exact_RECOVERY_FILES_additions':audit_allow})
    print(json.dumps({'verdict':result['verdict'],'synthetic_cases_passed':36,'observed_selected_paths':len(selection),'input_preservation_metadata_plan':plan,'actual_snapshot_sha256':sha(raw_snapshot)},indent=2))
if __name__=='__main__': main()
