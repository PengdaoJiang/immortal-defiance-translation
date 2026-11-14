"""Narrow independent preparation audit; synthetic fixtures stay in this audit only.
No actual backup/cumulative generation, real restore, upload, deletion, deployment,
project mutation or /tmp mutation. Historical literary/full-baseline checks not repeated.
"""
from pathlib import Path
import ast, datetime, hashlib, importlib.util, json, os, re, subprocess, sys, tarfile
sys.dont_write_bytecode = True
AUDIT=Path(__file__).resolve().parent
W=AUDIT.parent;P=W/'nineteenth-backup-prep';OLD=W/'eighteenth-backup-prep';B=W/'backups'
TARGET='2ed2fe9c4c0dcf152d56b14e70e365c4804e1db1';TREE='66ca594dbcf725b1192ddadad454cb4838b13276'
def sha(b):return hashlib.sha256(b).hexdigest()
def readj(p):return json.loads(p.read_bytes())
def writej(name,data):
 with (AUDIT/name).open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',PYTHONDONTWRITEBYTECODE='1')
def git(*a):return subprocess.check_output(['git','-C',str(W/'immortal-defiance-translation'),*a],env=ENV)
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
assert git('rev-parse','HEAD').decode().strip()==TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
locks=readj(P/'SHA256SUMS.json');checked=[]
for r in locks['files']:
 data=(P/r['path']).read_bytes();assert len(data)==r['bytes'] and sha(data)==r['sha256'],r
 checked.append(r)
comparisons=[]
for a,b in [('build_m5_cumulative_eighteenth_20261031.py','build_m5_cumulative_nineteenth_20261031.py'),('consolidate_m5_wip_eighteenth_20261031.py','consolidate_m5_wip_nineteenth_20261031.py'),('verify-cumulative-eighteenth-20261031.py','verify-cumulative-nineteenth-20261031.py'),('verify_consolidated_wip_eighteenth_20261031.py','verify_consolidated_wip_nineteenth_20261031.py')]:
 old=(OLD/a).read_text();new=(P/b).read_text()
 assert old.replace('eighteenth','nineteenth').replace('Eighteenth','Nineteenth').replace('its three new deltas','its eight new deltas')==new,b
 comparisons.append({'old':a,'new':b,'only_declared_label_replacements':True,'old_sha256':sha(old.encode()),'new_sha256':sha(new.encode())})
for name in ('archive_transport.py','audit_wip_input_preservation.py'):assert (OLD/name).read_bytes()==(P/name).read_bytes()
for path in P.glob('*.py'):compile(path.read_bytes(),str(path),'exec')
# Every compact allowlisted source/config/evidence is exact; no fixture directory.
allow=readj(P/'ROOT-ALLOWLIST.json')['exact_RECOVERY_FILES_additions'];assert len(allow)==11
for key,value in allow.items():
 path=Path(value);assert key=='recovery-evidence/nineteenth-backup-prep/'+path.relative_to(P).as_posix()
 assert path.is_file() and not path.is_symlink()
 assert path.parent==P or path==P/'synthetic-tests-20261031-1353/REPORT.json'
consolidator=ast.parse((P/'consolidate_m5_wip_nineteenth_20261031.py').read_text())
backupnames=next(ast.literal_eval(n.value) for n in consolidator.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BACKUP_SOURCE_NAMES' for t in n.targets));assert len(backupnames)==7
for name in backupnames:assert (P/name).is_file()
assert {'README.md','SHA256SUMS.json','ROOT-ALLOWLIST.json','SOURCE-PROVENANCE.json','SOURCE-DELTA-CHECK.json','DIFF-vs-eighteenth.patch','inputs-eighteenth-plus-eight.json','check_bindings_and_scope.py','test_candidates.py','CHECK-bindings-and-scope-20261031-1354.json','synthetic-tests-20261031-1353/REPORT.json'}=={Path(v).relative_to(P).as_posix() for v in allow.values()}
# Scope is then-current read-only observation, not an atomic capture promise.
snapshot=Path('[historical staging path omitted]');raw_snapshot=snapshot.read_bytes()
refraw=(P/'snapshot_m5_wip_workspace_nineteenth_candidate.py').read_bytes()
actual=load('audit_current_snapshot_read_only',snapshot);reference=load('audit_reference_snapshot_read_only',P/'snapshot_m5_wip_workspace_nineteenth_candidate.py')
functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
assert functions(raw_snapshot)==functions(refraw)
assert all(actual.RECOVERY_DIRS.get(k)==v for k,v in reference.RECOVERY_DIRS.items())
# RECOVERY_FILES has one intentionally __file__-relative helper key.
for k,v in reference.RECOVERY_FILES.items():
 expected=snapshot.resolve().with_name('archive_transport.py') if k=='tools/backup/archive_transport.py' else v
 assert actual.RECOVERY_FILES.get(k)==expected,(k,v)
selection=actual.selected_files();roots={}
for prefix,d in actual.RECOVERY_DIRS.items():
 assert not d.is_symlink() and d.resolve()==d.absolute()
 files=[f for f in d.rglob('*') if f.is_file()] if d.is_dir() else []
 assert all(selection.get(prefix+'/'+f.relative_to(d).as_posix())==f for f in files)
 roots[prefix]={'path':str(d),'all_observed_regular_files_selected':len(files)}
for name in ('v10-1516-1523-resumed','v10-1524-1531-resumed','v10-1532-1539-resumed'):
 assert roots['recovery-candidates/workspace/'+name]['all_observed_regular_files_selected']>0
assert not any(f.is_relative_to(P/'synthetic-tests-20261031-1353') for f in selection.values())
# Exactly the nine root-verified input bindings, checked against actual lineage,
# receipt text, file lengths and locked completed manifest. No full prior data hash rerun.
config=P/'inputs-eighteenth-plus-eight.json';cfg=readj(config);rows=cfg['archives'];assert len(rows)==9
assert [Path(r['path']).name for r in rows]==['immortal-defiance-wip-consolidated-eighteenth-da95f545-20261031-085800.tar.gz',*[f'immortal-defiance-wip-delta-20261031-{s}.tar.gz' for s in ('1052','1111','1123','1149','1238','1303','1331','1349')]]
assert sha(config.read_bytes())=='d6a2e25fe624e8a8571235c8bbb4d73d6bd5e5d5c5e3ee7639a6eaf7e47cc5d3'
transport=load('audit_transport_metadata',P/'archive_transport.py')
completed=Path(rows[0]['path']+'.complete.transport.json');cr=completed.read_bytes()
assert len(cr)==1906 and sha(cr)=='9eaf87edff27e554d184b215a2c7fddaf20c9db9c53759772d5c813df8bb1da7'
trans=transport.validate_manifest(json.loads(cr));logical=trans['logical_archive']
assert logical=={'name':Path(rows[0]['path']).name,'bytes':rows[0]['bytes'],'sha256':rows[0]['sha256']}
assert all(r['drive_id'] for r in trans['transport_files']) and rows[0]['drive_id'] not in [r['drive_id'] for r in trans['transport_files']]
history={};latest={};refs={};instances=0;bindings=[]
for ix,row in enumerate(rows):
 path=Path(row['path']);assert path.is_file() and path.stat().st_size==row['bytes']
 if ix==0:
  ss=readj(B/'WIP-consolidation-eighteenth-summary-20261031-085800.json');meta_raw=Path(ss['manifest']).read_bytes()
  assert len(meta_raw)==ss['manifest_bytes'] and sha(meta_raw)==ss['manifest_sha256'];meta=json.loads(meta_raw)
  assert all(ss[k]==row[k] for k in ('path','bytes','sha256'))
  receipt=(B/'RESTORE-eighteenth-da95f545-20261031.md').read_text()
 else:
  with tarfile.open(path,'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  receipt_paths=list(B.glob('RESTORE-increment-*-20261031-'+path.name[-11:-7]+'.md'));assert len(receipt_paths)==1,receipt_paths
  receipt=receipt_paths[0].read_text()
 assert all(str(x) in receipt for x in (path.name,row['bytes'],row['sha256'],row['drive_id']))
 assert meta.get('required_wip_base')==(None if ix==0 else rows[0]['drive_id']) and meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:ix]]
 if ix:
  assert meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
  mt=meta['base_transport_manifest'];assert mt['drive_id']==rows[0]['drive_id'] and mt['manifest_sha256']==sha(cr) and mt['manifest_bytes']==len(cr) and mt['logical_archive']==logical
  assert len(meta['parent_archives'])==ix
  for parent,expected in zip(meta['parent_archives'],rows[:ix]):assert all(parent[k]==expected[k] for k in ('path','drive_id','drive_locator_kind','bytes','sha256'))
 for f in meta['files']:
  name=f['path'];history.setdefault(name,{})[f['sha256'].lower()]=path.name;latest[name]=f['sha256'].lower();instances+=1
 for r in meta.get('necessary_git_inputs',[]):
  key=(r['commit_oid'],r['path']);assert key not in refs or refs[key]==r;refs[key]=r
 bindings.append({**row,'receipt_local_bindings_match':True,'actual_manifest_lineage_checked':True})
prior={}
for name,versions in history.items():
 for h,archive_name in versions.items():
  if h==latest[name]:continue
  stamp=re.search(r'(2026\d{4}-\d{4})',archive_name)[1];dest='prior-wip/'+stamp+'/'+name
  assert dest not in latest and dest not in prior;prior[dest]=h
lastreceipt=B/'RESTORE-increment-2ed2fe9c-20261031-1349.md';lr=lastreceipt.read_bytes()
assert len(lr)==1673 and sha(lr)=='8ec0f94f3308b53ad6c7c490ae719e823fed4838b6d86a5dc64b34636e030ad0'
# Only path count and pinned source-unit index totals; no repeated body/literary audit.
paths=[x for x in git('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines() if x.endswith('.json')]
units={x['source_unit_id']:x for x in map(json.loads,git('show',TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())}
paras=sum(units[Path(p).stem]['paragraph_count'] for p in paths);assert len(paths)==1520 and paras==89080
packages=json.loads(git('show',TARGET+':data/editorial/translation-work-packages.json'))['packages'];assert len(packages)==14 and sum(x['m5']['status']=='produced' for x in packages)==10 and all(x['m6']['status']=='not-started' for x in packages)
# Observe original report and run its 36 bounded synthetic cases under audit only.
observed=readj(P/'synthetic-tests-20261031-1353/REPORT.json');assert len(observed['transport'])==15 and len(observed['git_and_byte_preservation'])==21
observed_stdout=readj(P/'synthetic-tests-20261031-1353.stdout.log');assert observed_stdout['passed'] and (P/'synthetic-tests-20261031-1353.stderr.log').stat().st_size==0
module=load('audited_candidate_tests',P/'test_candidates.py')
fixture=AUDIT/'synthetic-fixtures';fixture.mkdir();(fixture/'transport').mkdir();(fixture/'git-and-wip').mkdir()
synthetic={'synthetic_only':True,'fixture_root':str(fixture),'static':module.static_checks(),'transport':module.transport_tests(fixture/'transport'),'git_and_byte_preservation':module.git_and_preservation_tests(fixture/'git-and-wip')}
assert len(synthetic['transport'])==15 and len(synthetic['git_and_byte_preservation'])==21
writej('INDEPENDENT-SYNTHETIC-REPORT.json',synthetic)
assert git('rev-parse','HEAD').decode().strip()==TARGET and snapshot.read_bytes()==raw_snapshot
result={'verdict':'PASS: bounded technical preparation only; actual execution remains root-only','started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fixed_target':TARGET,'fixed_tree':TREE,'draft_paths':len(paths),'source_paragraphs_from_pinned_index_not_body_reaudit':paras,'m5_produced':10,'m5_not_completed':True,'m6_all_not_started':True,'prep_locks_checked':checked,'runtime_comparisons':comparisons,'helpers_byte_identical_to_eighteenth':True,'exact_allowlist_entries':allow,'exact_runtime_source_names':backupnames,'snapshot_reference_sha256':sha(refraw),'actual_snapshot_sha256_at_observation':sha(raw_snapshot),'snapshot_reference_byte_identical_at_observation':raw_snapshot==refraw,'actual_snapshot_bytes':len(raw_snapshot),'actual_snapshot_algorithm_AST_unchanged':True,'all_reference_RECOVERY_DIRS_and_RECOVERY_FILES_preserved':True,'current_RECOVERY_DIRS':roots,'current_RECOVERY_FILES_count':len(actual.RECOVERY_FILES),'current_selection_observed_count':len(selection),'current_selection_not_atomic_capture_boundary':True,'no_prep_fixture_selected':True,'inputs_config_sha256':sha(config.read_bytes()),'nine_exact_input_bindings':bindings,'completed_manifest_bytes':len(cr),'completed_manifest_sha256':sha(cr),'completed_manifest_logical_id_not_part_id':True,'input_metadata_plan':{'old_member_instances':instances,'old_paths':len(latest),'distinct_path_hash_versions':sum(len(v) for v in history.values()),'prior_destinations':len(prior),'collisions':0,'inherited_git_refs':len(refs),'not_a_post_build_byte_audit':True},'latest_receipt_bytes':len(lr),'latest_receipt_sha256':sha(lr),'original_synthetic_report_observed_36_passed':True,'independent_synthetic_reexecution_passed':36,'original_full_plus_single_new_cumulative_empty_bare_algorithm_retained':True,'pure_standalone_WIP_verifier_no_old_inputs_algorithm_retained':True,'separate_authoritative_old_byte_auditor_retained':True,'transport_ge_32MiB_ordered_16MiB_parts_and_complete_manifest_retained':True,'limits':['No actual cumulative or WIP built/restored','No old payload or original full/LFS rehash repeated','No remote raw operation or upload; root-provided prior verification trusted','No deployment, project or /tmp write, deletion, commit, shared-permission change, desktop wake, M6/M7 start','Synthetic fixtures remain exclusively inside this new audit directory']}
writej('INDEPENDENT-RESULTS.json',result)
print(json.dumps({'verdict':result['verdict'],'report':str(AUDIT/'INDEPENDENT-RESULTS.json'),'synthetic_cases_passed':36,'current_selection_observed':len(selection),'input_metadata_plan':result['input_metadata_plan']},indent=2))
