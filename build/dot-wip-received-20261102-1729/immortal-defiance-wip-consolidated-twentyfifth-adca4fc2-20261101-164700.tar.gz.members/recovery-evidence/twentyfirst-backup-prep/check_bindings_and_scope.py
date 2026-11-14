"""Read-only bounded metadata check; writes only one new report in this prep directory."""
from pathlib import Path
import argparse,hashlib,json,tarfile,re,subprocess,os,importlib.util,datetime,sys,ast
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;WORKSPACE=HERE.parent;REPO=WORKSPACE/'immortal-defiance-translation';B=WORKSPACE/'backups'
ROOT_RECEIPT_DRIVE_ID='private-drive-c78a9aa2ff53011b87'
TARGET='9535519f4662a8b0ed9fc13d52676fdba4ee27c0';TREE='c07c9db12976d9fb1e5527257589effef9e70cff'
EXPECTED_DRAFTS=1587;EXPECTED_PARAGRAPHS=92846;EXPECTED_PRODUCED=10
EIGHTH_RECEIPT_NAME='RESTORE-increment-9535519f-20261031-1937.md';EIGHTH_RECEIPT_BYTES=1802;EIGHTH_RECEIPT_SHA256='b8b160f2038d2e52831992ed7ae728830e4caa63bd911f678dcce5b6d758ae2a'
def sha(b):return hashlib.sha256(b).hexdigest()
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
def git(*args):return subprocess.check_output(['git','-C',str(REPO),*args],env=ENV)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);args=p.parse_args();assert args.report.parent==HERE and not args.report.exists()
 assert ROOT_RECEIPT_DRIVE_ID and not ROOT_RECEIPT_DRIVE_ID.startswith('PENDING_'), 'Root eighth metadata finalization still pending'
 assert re.fullmatch('[0-9a-f]{40}',TARGET) and re.fullmatch('[0-9a-f]{40}',TREE), 'Root fixed formal boundary still pending'
 assert all(type(n) is int and n>0 for n in (EXPECTED_DRAFTS,EXPECTED_PARAGRAPHS,EXPECTED_PRODUCED,EIGHTH_RECEIPT_BYTES)) and re.fullmatch('[0-9a-f]{64}',EIGHTH_RECEIPT_SHA256) and not EIGHTH_RECEIPT_NAME.startswith('PENDING_'), 'Root actual counts/receipt bindings still pending'
 assert git('rev-parse','HEAD').decode().strip()==TARGET and git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
 config=HERE/'inputs-twentieth-plus-eight.json';raw=config.read_bytes();rows=json.loads(raw)['archives'];assert len(rows)==9
 completed=Path(rows[0]['path']+'.complete.transport.json');completed_raw=completed.read_bytes();assert len(completed_raw)==1903 and sha(completed_raw)=='335666f472f781590f4d8ad9f696cb6a1297d9be3b76002d672ca3f44f1bb563'
 import archive_transport
 trans=archive_transport.validate_manifest(json.loads(completed_raw));logical=trans['logical_archive'];assert logical=={'name':Path(rows[0]['path']).name,'bytes':rows[0]['bytes'],'sha256':rows[0]['sha256']}
 assert all(r.get('drive_id') for r in trans['transport_files']) and rows[0]['drive_id'] not in [r['drive_id'] for r in trans['transport_files']]
 latest={};history={};refs={};inputs=[];instances=0
 for ix,row in enumerate(rows):
  path=Path(row['path']);assert path.stat().st_size==row['bytes']
  if ix==0:
   sidecar=B/(path.name.removesuffix('.tar.gz')+'-manifest.json');source_summary=json.loads((B/'WIP-consolidation-twentieth-summary-20261031-165900.json').read_bytes());meta_raw=sidecar.read_bytes();assert sha(meta_raw)==source_summary['manifest_sha256'] and len(meta_raw)==source_summary['manifest_bytes'];meta=json.loads(meta_raw)
  else:
   with tarfile.open(path,'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  assert meta.get('required_wip_base')==(None if ix==0 else rows[0]['drive_id']) and meta.get('required_wip_deltas')==[r['drive_id'] for r in rows[1:ix]]
  if ix:
   assert meta['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
   bt=meta['base_transport_manifest'];assert bt['drive_id']==rows[0]['drive_id'] and bt['manifest_sha256']==sha(completed_raw) and bt['manifest_bytes']==len(completed_raw) and bt['logical_archive']==logical
   assert len(meta['parent_archives'])==ix
   for a,b in zip(meta['parent_archives'],rows[:ix]):
    assert all(a[k]==b[k] for k in ('path','drive_id','drive_locator_kind','bytes','sha256'))
  seen=set()
  for f in meta['files']:
   name=f['path'];assert name not in seen;seen.add(name);instances+=1
   history.setdefault(name,{})[f['sha256'].lower()]={'archive':path.name,'row':f};latest[name]=f['sha256'].lower()
  for ref in meta.get('necessary_git_inputs',[]):
   key=(ref['commit_oid'],ref['path']);assert key not in refs or refs[key]==ref;refs[key]=ref
  inputs.append({'path':str(path),'bytes':path.stat().st_size,'root_preverified_whole_sha256':row['sha256'],'drive_id':row['drive_id'],'drive_locator_kind':row['drive_locator_kind'],'manifest_data_members':len(meta['files']),'formal_base':meta['formal_base'],'lineage_verified_from_actual_manifest':True,'whole_archive_and_payload_not_rehashed_again':True})
 prior={}
 for name,versions in history.items():
  for h,origin in versions.items():
   if h==latest[name]:continue
   stamp=re.search(r'(2026\d{4}-\d{4})',origin['archive'])[1];dest='prior-wip/'+stamp+'/'+name
   assert dest not in latest and dest not in prior,(dest,name,h);prior[dest]={'source_path':name,'sha256':h,'archive':origin['archive']}
 snapshot=Path('[historical staging path omitted]');reference=HERE/'snapshot_m5_wip_workspace_twentyfirst_candidate.py';snapshot_raw=snapshot.read_bytes();reference_raw=reference.read_bytes()
 assert len(reference_raw)==41510 and sha(reference_raw)=='fd5418b1eb5fa6ffdd9daf538fe0cbbb9946cd3c2add7c711f43b0a7a78ff8bf'
 # Reuse twentieth independent-audit reference-subset / unchanged-function checks:
 # root may append exact current scope; never replace its actual tool with this reference.
 functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 assert functions(snapshot_raw)==functions(reference_raw)
 spec=importlib.util.spec_from_file_location('current_snapshot_readonly_metadata',snapshot);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 refspec=importlib.util.spec_from_file_location('immutable_snapshot_reference',reference);refmodule=importlib.util.module_from_spec(refspec);refspec.loader.exec_module(refmodule)
 assert all(module.RECOVERY_DIRS.get(k)==v for k,v in refmodule.RECOVERY_DIRS.items())
 for key,value in refmodule.RECOVERY_FILES.items():
  expected=snapshot.resolve().with_name('archive_transport.py') if key=='tools/backup/archive_transport.py' else value
  assert module.RECOVERY_FILES.get(key)==expected,(key,value)
 selection=module.selected_files()
 roots={}
 for prefix,d in module.RECOVERY_DIRS.items():
  allfiles={prefix+'/'+f.relative_to(d).as_posix():f for f in d.rglob('*') if f.is_file()} if d.is_dir() else {}
  assert all(selection.get(k)==v for k,v in allfiles.items()),d;roots[prefix]={'path':str(d),'regular_files_selected':len(allfiles)}
 for name in ('v10-1516-1523-resumed','v10-1524-1531-resumed','v10-1532-1539-resumed','v10-1540-1547-resumed','v10-1548-1555-resumed','v10-1556-1563-resumed','v10-1564-1571-resumed','v10-1572-1579-resumed','v10-1580-1587-resumed','v10-1588-1595-resumed','v10-1596-1603-resumed','review-1580-source-surfaces','review-1583-1584-earth-god'):
  assert 'recovery-candidates/workspace/'+name in roots and roots['recovery-candidates/workspace/'+name]['regular_files_selected']>0
 assert not any(f.absolute().is_relative_to(HERE) for f in selection.values())
 paths=[s for s in git('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines() if s.endswith('.json')];assert len(paths)==EXPECTED_DRAFTS
 units={u['source_unit_id']:u for u in map(json.loads,git('show',TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())};paragraphs=sum(units[Path(s).stem]['paragraph_count'] for s in paths);assert paragraphs==EXPECTED_PARAGRAPHS
 packages=json.loads(git('show',TARGET+':data/editorial/translation-work-packages.json'))['packages'];produced=[x['scope_id'] for x in packages if x['m5']['status']=='produced'];assert len(produced)==EXPECTED_PRODUCED and len(packages)==14 and all(x['m6']['status']=='not-started' for x in packages)
 receipt=B/EIGHTH_RECEIPT_NAME;receipt_raw=receipt.read_bytes();assert len(receipt_raw)==EIGHTH_RECEIPT_BYTES and sha(receipt_raw)==EIGHTH_RECEIPT_SHA256
 assert git('rev-parse','HEAD').decode().strip()==TARGET and snapshot.read_bytes()==snapshot_raw
 result={'read_only_preparation':True,'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'target':TARGET,'tree':TREE,'draft_files':len(paths),'source_paragraphs_sum_from_pinned_units_not_body_reaudit':paragraphs,'m5_produced':produced,'m5_not_completed':True,'m6_all_not_started':True,'original_full_git_lfs_baseline':'e237f01bb8ce60911514b29dbae5487f9e495177','config_path':str(config),'config_sha256':sha(raw),'inputs':inputs,'completed_transport_manifest':{'path':str(completed),'bytes':len(completed_raw),'sha256':sha(completed_raw),'logical_whole_archive':logical,'remote_part_ids_complete':True,'logical_id_not_part_id':True,'part_bytes_not_rehashed_again':True},'input_history_metadata_plan':{'old_member_instances':instances,'unique_old_paths':len(latest),'distinct_old_path_hash_versions':sum(len(v) for v in history.values()),'additional_prior_destinations':len(prior),'collisions':0,'inherited_exact_git_refs':len(refs),'not_a_final_new_archive_byte_preservation_audit':True},'current_snapshot':{'path':str(snapshot),'bytes':len(snapshot_raw),'sha256':sha(snapshot_raw),'candidate_reference_copy_identical':snapshot_raw==reference_raw,'immutable_reference_scope_preserved_as_subset':True,'all_snapshot_function_AST_unchanged':True,'not_deployed':True,'selected_files_at_observation':len(selection),'exact_recovery_roots':roots,'prep_fixture_directory_not_selected':True},'final_eighth_receipt':{'path':str(receipt),'bytes':len(receipt_raw),'sha256':sha(receipt_raw),'root_preverified_drive_id':ROOT_RECEIPT_DRIVE_ID},'no_real_backup_restore_or_remote_operation':True}
 args.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'report':str(args.report),'config_sha256':sha(raw),'selected_files':len(selection),'history_plan':result['input_history_metadata_plan'],'passed':True},indent=2))
if __name__=='__main__':main()
