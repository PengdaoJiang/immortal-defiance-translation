"""Read-only input/scope preflight. No actual consolidation or restoration.

Default is metadata/whole-input byte locks and current scope only. --target,
--tree, --drafts, --paragraphs and --produced together also verify a root-chosen
fixed formal boundary. Canonical source bodies are not read by this preflight.
"""
from pathlib import Path
import argparse, ast, datetime, hashlib, importlib.util, json, os, re, subprocess, sys, tarfile
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;WORKSPACE=HERE.parent;REPO=WORKSPACE/'immortal-defiance-translation';B=WORKSPACE/'backups'
PENDING_CONFIG_SHA256='ddf39bcf19e850558dba15090303cb4c7f2b7ad45c632a1ba0054bd6d9e35f24'
COMPLETED_SHA256='8e511e2906f75afcb338f4b4d064213de218eebe72d540361c12e10037bc9840';COMPLETED_BYTES=2500
REFERENCE_SHA256='ea49fd910814293cb39841b32ae62282cb1da53339f02874a50ffbbf80d3767e';REFERENCE_BYTES=106212
SCOPE_CORRECTIONS=[]
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(REPO),*a],env=ENV)
def load_module(path,label):
 spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def functions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def verify_scope_subset(actual,reference):
 assert functions(actual.read_bytes())==functions(reference.read_bytes()),'Snapshot runtime function change needs separate review; never overwrite actual with reference'
 m=load_module(actual,'actual_snapshot_metadata');r=load_module(reference,'reference_snapshot_metadata')
 for k,v in r.RECOVERY_DIRS.items():
  actual_path=m.RECOVERY_DIRS.get(k)
  if actual_path==v:continue
  assert k=='recovery-candidates/workspace/review-1619-artifacts' and v==WORKSPACE/'review-1619-artifacts' and actual_path==REPO/'review-1619-artifacts',('Inherited recovery directory lost',k)
  # Root22 already proved this exact correction when the old address was
  # absent. It is now a NEW distinct selected C2 root; never reinterpret the
  # original key or require that formerly absent address to stay absent.
  proof=WORKSPACE/'twentysecond-backup-prep/CHECK-root-execution-20261101-064600.json';proof_raw=proof.read_bytes()
  assert len(proof_raw)==25043 and sha(proof_raw)=='d5c3779f3e9ef6a545de0cfa21de864c4c202d7a582e62d47f5389a14aa4f1e5'
  record={'key':k,'old_nonexistent_path':str(v),'corrected_existing_path':str(actual_path),'required_actual_file':'C.md','root_authorized_exact_address_correction_not_scope_drop':True}
  assert record in json.loads(proof_raw)['current_snapshot']['root_authorized_exact_nonexistent_address_corrections']
  assert actual_path.is_dir() and not actual_path.is_symlink() and (actual_path/'C.md').is_file() and not (actual_path/'C.md').is_symlink()
  assert v.is_dir() and not v.is_symlink() and m.RECOVERY_DIRS.get('recovery-candidates/workspace/review-1619-p2')==v and (v/'1619-pagoda-motion-C2.md').is_file(),'New workspace C2 must retain its separate live root'
  record={**record,'historical_proof_path':str(proof),'historical_proof_sha256':sha(proof_raw),'old_address_now_separate_selected_root':'recovery-candidates/workspace/review-1619-p2','no_new_address_correction_or_scope_drop':True}
  if record not in SCOPE_CORRECTIONS:SCOPE_CORRECTIONS.append(record)
 for k,v in r.RECOVERY_FILES.items():
  wanted=actual.resolve().with_name('archive_transport.py') if k=='tools/backup/archive_transport.py' else v
  assert m.RECOVERY_FILES.get(k)==wanted,('Inherited exact recovery file lost',k)
 return m,r

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True)
 for name,typ in (('target',str),('tree',str),('drafts',int),('paragraphs',int),('produced',int)):p.add_argument('--'+name,type=typ)
 args=p.parse_args();assert args.report.is_absolute() and args.report.parent==HERE and not args.report.exists()
 formal=[args.target,args.tree,args.drafts,args.paragraphs,args.produced];assert all(v is None for v in formal) or all(v is not None for v in formal),'Supply all five explicit fixed-boundary arguments or none'
 boundary_path=HERE/'ROOT-EXECUTION-BOUNDARY.json'
 if not boundary_path.exists():boundary_path=HERE/'ROOT-EXECUTION-BOUNDARY.pending.json'
 boundary=json.loads(boundary_path.read_bytes());receipts=[]
 if args.target:
  assert boundary['state']=='ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY' and all(boundary[k]==getattr(args,k) for k in ('target','tree','drafts','paragraphs','produced')),'Root must create exact fixed-boundary file before formal execution preflight'
 if args.target:
  assert re.fullmatch('[0-9a-f]{64}',boundary['input_config_sha256']) and re.fullmatch('[0-9a-f]{64}',boundary['runtime_snapshot_sha256'])
  assert re.fullmatch('[0-9a-f]{40}',boundary['last_backed_up_head'])
  assert re.fullmatch('[0-9a-f]{40}',args.target) and re.fullmatch('[0-9a-f]{40}',args.tree)
  assert git('rev-parse','HEAD').decode().strip()==args.target and git('rev-parse',args.target+'^{tree}').decode().strip()==args.tree
  assert args.target!=boundary['last_backed_up_head'],'Last backed-up HEAD is not new safe-delivery target'
  git('merge-base','--is-ancestor',boundary['last_backed_up_head'],args.target)
 config=HERE/'inputs-twentyfourth-plus-eight.json'
 if not config.exists():
  assert not args.target,'Final actual standalone24+eight inputs are required before formal execution'
  config=HERE/'inputs-twentyfourth-known-five.pending.json'
 raw=config.read_bytes();assert sha(raw)==(boundary['input_config_sha256'] if args.target else PENDING_CONFIG_SHA256)
 data=json.loads(raw);assert data['schema']=='immortal-defiance-consolidation-inputs-v1';rows=data['archives'];assert len(rows)==9
 completed=Path(rows[0]['path']+'.complete.transport.json');completed_raw=completed.read_bytes();assert len(completed_raw)==COMPLETED_BYTES and sha(completed_raw)==COMPLETED_SHA256
 import archive_transport
 transport=archive_transport.validate_manifest(json.loads(completed_raw));logical=transport['logical_archive'];assert logical=={'name':Path(rows[0]['path']).name,'bytes':rows[0]['bytes'],'sha256':rows[0]['sha256']}
 assert all(r.get('drive_id') for r in transport['transport_files']) and rows[0]['drive_id'] not in [r['drive_id'] for r in transport['transport_files']]
 latest={};history={};refs={};inputs=[];instances=0
 for ix,row in enumerate(rows):
  path=Path(row['path']);assert path.is_file() and not path.is_symlink() and path.stat().st_size==row['bytes'] and file_sha(path)==row['sha256']
  if ix==0:
   sidecar=B/(path.name.removesuffix('.tar.gz')+'-manifest.json');summary=json.loads((B/'WIP-consolidation-twentyfourth-summary-20261101-133000.json').read_bytes());meta_raw=sidecar.read_bytes();assert sha(meta_raw)==summary['manifest_sha256'] and len(meta_raw)==summary['manifest_bytes'];meta=json.loads(meta_raw)
  else:
   with tarfile.open(path,'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  assert meta.get('required_wip_base')==(None if ix==0 else rows[0]['drive_id']) and meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:ix]]
  if ix:
   assert meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
   bt=meta['base_transport_manifest'];assert bt['drive_id']==rows[0]['drive_id'] and bt['manifest_sha256']==sha(completed_raw) and bt['manifest_bytes']==len(completed_raw) and bt['logical_archive']==logical
   assert len(meta['parent_archives'])==ix
   for a,b in zip(meta['parent_archives'],rows[:ix]):
    assert all(a[k]==b[k] for k in ('drive_id','drive_locator_kind','bytes','sha256'))
    assert a['path'] in (b['path'],os.path.relpath(b['path'],REPO)),('Parent path must be exact absolute or exact canonical-repo-relative alias',a['path'],b['path'])
  seen=set()
  for f in meta['files']:
   name=f['path'];assert name not in seen;seen.add(name);instances+=1;history.setdefault(name,{})[f['sha256'].lower()]={'archive':path.name,'row':f};latest[name]=f['sha256'].lower()
  for ref in meta.get('necessary_git_inputs',[]):
   key=(ref['commit_oid'],ref['path']);assert key not in refs or refs[key]==ref;refs[key]=ref
  inputs.append({'path':str(path),'bytes':row['bytes'],'sha256':row['sha256'],'whole_input_rehashed':True,'drive_id':row['drive_id'],'drive_locator_kind':row['drive_locator_kind'],'manifest_data_members':len(meta['files']),'formal_base':meta['formal_base'],'lineage_verified_from_actual_manifest':True,'payload_members_not_rehashed_or_extracted':True})
 prior={}
 for name,versions in history.items():
  for h,origin in versions.items():
   if h==latest[name]:continue
   stamp=re.search(r'(2026\d{4}-\d{4})',origin['archive'])[1];dest='prior-wip/'+stamp+'/'+name
   assert dest not in latest and dest not in prior,(dest,name,h);prior[dest]={'source_path':name,'sha256':h,'archive':origin['archive']}
 snapshot=Path('[historical staging path omitted]');reference=HERE/'snapshot_m5_wip_workspace_twentyfifth_candidate.py';snapshot_raw=snapshot.read_bytes();reference_raw=reference.read_bytes();assert len(reference_raw)==REFERENCE_BYTES and sha(reference_raw)==REFERENCE_SHA256
 if args.target:assert sha(snapshot_raw)==boundary['runtime_snapshot_sha256'],'Live collector differs from root-fixed exact execution hash'
 # Every inherited21/22/23/24 selection and captured25 reference stays a subset.
 verify_scope_subset(snapshot,WORKSPACE/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py')
 verify_scope_subset(snapshot,WORKSPACE/'twentysecond-backup-prep/snapshot_m5_wip_workspace_twentysecond_candidate.py')
 verify_scope_subset(snapshot,WORKSPACE/'twenty-third-backup-prep/snapshot_m5_wip_workspace_twentythird_candidate.py')
 verify_scope_subset(snapshot,WORKSPACE/'twenty-fourth-backup-prep/snapshot_m5_wip_workspace_twentyfourth_candidate.py')
 module,refmodule=verify_scope_subset(snapshot,reference)
 for correction in SCOPE_CORRECTIONS:
  # Current standalone22 already captured the original corrected C.md bytes.
  # Old archives remain authoritative; do not demand their original key empty.
  key=correction['key']+'/C.md';assert key in latest
  assert latest[key]==file_sha(REPO/'review-1619-artifacts/C.md'),'Exact inherited corrected C.md changed; separate review required'
 selection=module.selected_files();roots={}
 for prefix,d in module.RECOVERY_DIRS.items():
  assert not d.absolute().is_relative_to(HERE),'Never scan this whole preparation/fixture tree'
  allfiles={prefix+'/'+f.relative_to(d).as_posix():f for f in d.rglob('*') if f.is_file()} if d.is_dir() else {}
  assert all(selection.get(k)==v for k,v in allfiles.items()),d;roots[prefix]={'path':str(d),'regular_files_selected':len(allfiles)}
 prep_keys={k:str(v) for k,v in selection.items() if v.absolute().is_relative_to(HERE)}
 allow=HERE/'ROOT-ALLOWLIST.json'
 approved=json.loads(allow.read_bytes())['exact_RECOVERY_FILES_additions'] if allow.exists() else {}
 assert all(approved.get(k)==v for k,v in prep_keys.items()),'Only reviewed exact prep additions; never add entire preparation/fixtures'
 for row in boundary['actual_receipt_locks']:
  path=Path(row['path']);b=path.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];receipts.append(row)
 counts=None
 if args.target:
  paths=[s for s in git('ls-tree','-r','--name-only',args.target,'--','translation/en/units').decode().splitlines() if s.endswith('.json')];assert len(paths)==args.drafts
  units={u['source_unit_id']:u for u in map(json.loads,git('show',args.target+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())};paragraphs=sum(units[Path(s).stem]['paragraph_count'] for s in paths);assert paragraphs==args.paragraphs
  packages=json.loads(git('show',args.target+':data/editorial/translation-work-packages.json'))['packages'];produced=[x['scope_id'] for x in packages if x['m5']['status']=='produced'];assert len(produced)==args.produced and len(packages)==14 and all(x['m6']['status']=='not-started' for x in packages)
  counts={'target':args.target,'tree':args.tree,'drafts':len(paths),'source_paragraphs_sum_from_pinned_units_not_body_reaudit':paragraphs,'produced':produced,'m5_not_completed':True,'m6_all_not_started':True}
  assert git('rev-parse','HEAD').decode().strip()==args.target
 assert snapshot.read_bytes()==snapshot_raw,'Actual snapshot changed during observation; retain failed remnants and rerun new report'
 result={'read_only_preparation':True,'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fixed_formal_boundary_checked':counts,'execution_boundary_state':boundary['state'],'execution_boundary':{k:boundary[k] for k in ('target','tree','drafts','paragraphs','produced')},'original_full_git_lfs_baseline':'e237f01bb8ce60911514b29dbae5487f9e495177','config_path':str(config),'config_sha256':sha(raw),'inputs':inputs,'completed_transport_manifest':{'path':str(completed),'bytes':len(completed_raw),'sha256':sha(completed_raw),'logical_whole_archive':logical,'logical_id_not_part_id':True,'remote_part_ids_complete':True,'part_bytes_not_rehashed_again':True},'input_history_metadata_plan':{'old_member_instances':instances,'unique_old_paths':len(latest),'distinct_old_path_hash_versions':sum(len(v) for v in history.values()),'additional_prior_destinations':len(prior),'collisions':0,'inherited_exact_git_refs':len(refs),'not_a_final_new_archive_byte_preservation_audit':True},'current_snapshot':{'path':str(snapshot),'bytes':len(snapshot_raw),'sha256':sha(snapshot_raw),'candidate_reference_copy_identical':snapshot_raw==reference_raw,'immutable_reference_and_old21_old22_old23_old24_scope_preserved_as_subsets_except_recorded_exact_address_correction':True,'root_authorized_exact_nonexistent_address_corrections':SCOPE_CORRECTIONS,'all_snapshot_function_AST_unchanged':True,'not_deployed':True,'selected_files_at_observation':len(selection),'exact_recovery_roots':roots,'only_allowlisted_prep_files_selected':prep_keys},'actual_receipt_locks':receipts,'no_real_backup_restore_or_remote_operation':True}
 with args.report.open('x') as out:json.dump(result,out,indent=2);out.write('\n')
 print(json.dumps({'report':str(args.report),'config_sha256':sha(raw),'selected_files':len(selection),'history_plan':result['input_history_metadata_plan'],'fixed_formal_boundary_checked':counts,'passed':True},indent=2))
if __name__=='__main__':main()
