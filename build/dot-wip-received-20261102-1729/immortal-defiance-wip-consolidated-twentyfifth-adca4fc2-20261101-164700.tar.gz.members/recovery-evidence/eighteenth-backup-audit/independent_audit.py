"""Read-only narrow audit. Writes only compact evidence beside this script.

No production builder, consolidation, restore, refs, index, upload or deployment.
Canonical Git reads below establish pins only, NOT independent restore evidence.
"""
from pathlib import Path, PurePosixPath
import ast, datetime, hashlib, importlib.util, io, json, os, re, subprocess, tarfile

A = Path(__file__).resolve().parent
W = A.parent
P = W / 'eighteenth-backup-prep'
R = W / 'immortal-defiance-translation'
TARGET = 'da95f545867045a95d8943232bf1be692e039ea6'
TREE = 'c2d846b2b20efa826e7d81c7a54c7334981c1e35'
LOCK = '4b2429936636cdeec537d2b86a3be658adba27cb4f67025cb0778f34644a17c1'
SNAPSHOT = '95aac7ffb368bcf7ef70e04f4c1ceb86b8dff962ee64f6aae4d26a628cd672ab'
EXPECTED = [
 ('immortal-defiance-wip-consolidated-seventeenth-320106df-20261031-053600.tar.gz', 'private-drive-a8741903ea787faf0f', 34427504, '2bf584822f09bacc354f796d5352595164191eaa7508ae9d3c8e9643ec8ca0c3', 'archive-transport-manifest-v1'),
 ('immortal-defiance-wip-delta-20261031-0647.tar.gz', 'private-drive-478b7d7d325277d6f0', 529605, 'b04f7db9c544e597c81b8df7949ae55446da43bd5dbdc011c66faa4851373b69', 'tar-gz'),
 ('immortal-defiance-wip-delta-20261031-0700.tar.gz', 'private-drive-99041807fe127cbb9d', 363660, 'caa5e8a5b931d4c6eca3e5dd60b9eecfa070c7caf6b2b24d1c65220c1285cf14', 'tar-gz'),
 ('immortal-defiance-wip-delta-20261031-0834.tar.gz', 'private-drive-322197e65b2f128d4f', 2991501, 'd08b1a489d87708adb81e5ad9a13912284ff2d6cd1c88d51a59d1985ed31d3d6', 'tar-gz'),
]
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*args):
 env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
 env.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
 return subprocess.check_output(['git','-C',str(R),*args], env=env, stderr=subprocess.PIPE)
def safe(name):
 assert not PurePosixPath(name).is_absolute() and all(p not in ('','.','..') for p in name.split('/')) and '\\' not in name
def load(path, name):
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

started=datetime.datetime.now(datetime.timezone.utc).isoformat()
assert sha((P/'SHA256SUMS.json').read_bytes())==LOCK
locked=json.loads((P/'SHA256SUMS.json').read_bytes())['files']
for row in locked:
 raw=(P/row['relative_path']).read_bytes()
 assert len(raw)==row['bytes'] and sha(raw)==row['sha256']

runtime_pairs=[
 ('build_m5_cumulative_seventeenth_20261030.py','build_m5_cumulative_eighteenth_20261031.py'),
 ('consolidate_m5_wip_seventeenth_20261030.py','consolidate_m5_wip_eighteenth_20261031.py'),
 ('verify-cumulative-seventeenth-20261030.py','verify-cumulative-eighteenth-20261031.py'),
 ('verify_consolidated_wip_seventeenth_20261030.py','verify_consolidated_wip_eighteenth_20261031.py'),
]
diff=[]
for old,new in runtime_pairs:
 original=(W/'seventeenth-backup-prep'/old).read_text()
 expected=original.replace('seventeenth','eighteenth').replace('Seventeenth','Eighteenth').replace('20261030','20261031').replace('its four new deltas','its three new deltas')
 actual=(P/new).read_text();assert actual==expected,new
 diff.append({'old':old,'new':new,'whole_source_equal_after_only_declared_labels':True})
for name in ('archive_transport.py','audit_wip_input_preservation.py'):
 assert (P/name).read_bytes()==(W/'seventeenth-backup-prep'/name).read_bytes()

config=json.loads((P/'inputs-seventeenth-plus-three.json').read_bytes())
rows=config['archives'];assert config['schema']=='immortal-defiance-consolidation-inputs-v1'
assert [(Path(r['path']).name,r['drive_id'],r['bytes'],r['sha256'],r['drive_locator_kind']) for r in rows]==EXPECTED
assert all(Path(r['path']).parent==W/'backups' for r in rows)
inputs=[];versions={};latest={};refs={};instances=0;member_bytes=0
for i,row in enumerate(rows):
 archive=Path(row['path']);raw=archive.read_bytes()
 assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tar:
  members=tar.getmembers();assert len(members)==len({m.name for m in members})
  meta=json.load(tar.extractfile('RESTORE-WIP.json'))
  assert meta.get('required_wip_base')==(None if i==0 else rows[0]['drive_id'])
  assert meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:i]]
  manifest={r['path']:r for r in meta['files']};assert len(manifest)==len(meta['files'])
  assert {m.name for m in members}==set(manifest)|{'RESTORE-WIP.json'}
  for m in members:
   safe(m.name);assert m.isfile() and not m.issym() and not m.islnk()
   if m.name=='RESTORE-WIP.json':continue
   b=tar.extractfile(m).read();h=sha(b);entry=manifest[m.name]
   assert len(b)==entry['bytes'] and h==entry['sha256'].lower()
   value={'sha256':h,'bytes':len(b),'archive':archive.name}
   versions.setdefault(m.name,{})[h]=value;latest[m.name]=value
   instances+=1;member_bytes+=len(b)
  for ref in meta.get('necessary_git_inputs',[]):
   key=(ref['commit_oid'],ref['path']);assert key not in refs or refs[key]==ref
   refs[key]=ref
  if i:
   parents=meta['parent_archives'];assert len(parents)==i
   for parent,expected in zip(parents,rows[:i]):
    assert all(parent[k]==expected[k] for k in ('path','drive_id','bytes','sha256','drive_locator_kind'))
  inputs.append({'path':str(archive),'bytes':len(raw),'sha256':sha(raw),'all_payload_members_rehashed':len(manifest),'all_payload_member_bytes':sum(r['bytes'] for r in manifest.values()),'formal_base':meta['formal_base'],'required_wip_base':meta['required_wip_base'],'required_wip_deltas':meta['required_wip_deltas'],'created_utc':meta.get('created_utc'),'per_file_capture_not_atomic_global_instant':meta.get('per_file_capture_not_atomic_global_instant')})

prior={}
for name,choices in versions.items():
 for h,value in choices.items():
  if h==latest[name]['sha256']:continue
  stamp=re.search(r'(2026\d{4}-\d{4})',value['archive'])[1]
  dest='prior-wip/'+stamp+'/'+name;safe(dest)
  assert dest not in latest and dest not in prior
  prior[dest]=value

transport=load(P/'archive_transport.py','independent_transport')
manifest_path=W/'backups'/(EXPECTED[0][0]+'.complete.transport.json')
assert len(manifest_path.read_bytes())==1909 and sha(manifest_path.read_bytes())=='738903ff25c6c89ebca30926e676b498ceab9673de00720ba0307115fe5feeb4'
transport_check=transport.verify(manifest_path,'738903ff25c6c89ebca30926e676b498ceab9673de00720ba0307115fe5feeb4')
assert transport_check['remote_ids_complete'] and transport_check['ordered_bytes_verified']
transport_meta=json.loads(manifest_path.read_bytes())
assert EXPECTED[0][1] not in [r['drive_id'] for r in transport_meta['transport_files']]
assert transport_meta['logical_archive']=={'name':EXPECTED[0][0],'bytes':EXPECTED[0][2],'sha256':EXPECTED[0][3]}

assert git('rev-parse','HEAD').decode().strip()==TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
for (commit,path),ref in refs.items():
 assert re.fullmatch('[0-9a-f]{40}',commit);safe(path)
 git('merge-base','--is-ancestor',commit,TARGET)
 b=git('show',commit+':'+path)
 assert len(b)==ref['bytes'] and sha(b)==ref['sha256'].lower()
 assert git('rev-parse',commit+':'+path).decode().strip()==ref['git_blob_oid']
for source in inputs:git('merge-base','--is-ancestor',source['formal_base'],TARGET)
drafts=git('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines()
drafts=[p for p in drafts if p.endswith('.json')];assert len(drafts)==1477
units={r['source_unit_id']:r for r in map(json.loads,git('show',TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())}
source_paragraphs=sum(units[Path(p).stem]['paragraph_count'] for p in drafts);assert source_paragraphs==86439
packages=json.loads(git('show',TARGET+':data/editorial/translation-work-packages.json'))['packages']
produced=[r['scope_id'] for r in packages if r['m5']['status']=='produced']
assert len(produced)==10 and len(packages)==14 and all(r['m6']['status']=='not-started' for r in packages)

actual_path=Path('[historical staging path omitted]')
assert sha(actual_path.read_bytes())==SNAPSHOT
assert actual_path.read_bytes()==(P/'snapshot_m5_wip_workspace_eighteenth_candidate.py').read_bytes()
snapshot=load(actual_path,'independent_current_snapshot')
selected=snapshot.selected_files();scope_roots={}
for prefix,root in snapshot.RECOVERY_DIRS.items():
 count=0
 for p in root.rglob('*'):
  if p.is_file():
   assert selected[prefix+'/'+p.relative_to(root).as_posix()]==p
   count+=1
 scope_roots[prefix]={'path':str(root),'regular_files_currently_selected':count}
for prefix in ['recovery-candidates/tmp/review-1470-1475-C','recovery-candidates/workspace/v10-1484-1491-resumed','recovery-candidates/workspace/v10-1476-1483-resumed','recovery-candidates/workspace/v10-1468-1475-resumed','recovery-candidates/tmp/v09-pending-A','recovery-candidates/tmp/v09-pending-C']:
 assert scope_roots[prefix]['regular_files_currently_selected']>0
assert all(not p.absolute().is_relative_to(A) and not p.absolute().is_relative_to(P) for p in selected.values())
assert all(not any(part in snapshot.FORBIDDEN_PARTS or part=='.env' or part.startswith('.env.') for part in p.absolute().parts) for p in selected.values())
assert sha(actual_path.read_bytes())==SNAPSHOT
assert sha((P/'SHA256SUMS.json').read_bytes())==LOCK

report={'verdict':'PASS narrow candidate delta and actual input binding; not a real eighteenth backup or restore','started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prep_lock_sha256':LOCK,'locked_entries_reverified':len(locked),'runtime_whole_source_comparisons':diff,'helper_and_auditor_exact_previously_reviewed_copies':True,'inputs_json_sha256':sha((P/'inputs-seventeenth-plus-three.json').read_bytes()),'inputs':inputs,'all_old_payload_instances_rehashed':instances,'all_old_payload_member_bytes_rehashed':member_bytes,'unique_old_paths':len(latest),'distinct_old_path_hash_versions':sum(map(len,versions.values())),'prior_destinations_before_live_capture':len(prior),'prior_collisions':0,'inherited_exact_git_refs_rehashed_read_only_from_canonical':len(refs),'canonical_reads_not_independent_restore_evidence':True,'inherited_git_ref_commits':sorted({k[0] for k in refs}),'seventeenth_local_transport_ordered_concatenation_hash_check_without_materializing_restore':transport_check,'formal_boundary':{'target':TARGET,'tree':TREE,'draft_path_count':len(drafts),'source_paragraphs_sum_from_pinned_units_not_body_reaudit':source_paragraphs,'m5_produced':produced,'m6_all_not_started':True},'current_snapshot_sha256':SNAPSHOT,'candidate_scope_copy_identical':True,'current_selected_files':len(selected),'all_current_exact_recovery_roots_fully_selected':scope_roots,'prep_and_audit_fixture_dirs_not_selected':True,'no_runtime_mutations_or_real_backup_restore':True,'future_execution_conditions':['root adds only exact reviewed source/evidence files to then-current actual snapshot and freezes new SHA','do not deploy this scope-baseline copy over the actual current snapshot','unique unused stamp, sole output writer, no python -O','require target HEAD at consolidation start and end; new live WIP captured over a per-file interval','real full+single-cumulative isolated Git restore, standalone WIP restore, and independent old-byte preservation audit remain mandatory','>=32MiB keep whole archive plus ordered 16MiB parts; verify local and remote whole-byte hash before treating logical manifest as archive locator']}
with (A/'INDEPENDENT-RESULTS.json').open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:report[k] for k in ['verdict','all_old_payload_instances_rehashed','unique_old_paths','prior_destinations_before_live_capture','inherited_exact_git_refs_rehashed_read_only_from_canonical','current_selected_files']},ensure_ascii=False,indent=2))
