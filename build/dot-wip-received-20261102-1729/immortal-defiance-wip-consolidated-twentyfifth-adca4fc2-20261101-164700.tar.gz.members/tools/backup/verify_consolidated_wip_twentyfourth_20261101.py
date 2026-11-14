from pathlib import Path,PurePosixPath
import tarfile,hashlib,json,os,subprocess,io,datetime,re,argparse
B=Path('[historical staging path omitted]')
parser=argparse.ArgumentParser(description='Independently expand twentyfourth standalone WIP and its exact historical Git references; no retired WIP archive is read.')
parser.add_argument('--summary',type=Path,required=True);parser.add_argument('--dest',type=Path,required=True);parser.add_argument('--git-dir',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
summary=json.loads(args.summary.read_bytes());archive=Path(summary['path']);TARGET=summary['formal_base'];DEST=args.dest;GIT=args.git_dir;REPORT=args.report
WORKSPACE=B.parent;CANONICAL=WORKSPACE/'immortal-defiance-translation'
for p in (DEST,GIT,REPORT):assert p.is_absolute() and p.resolve().is_relative_to(WORKSPACE) and not p.resolve().is_relative_to(CANONICAL)
assert GIT.is_dir() and not GIT.is_symlink() and REPORT.parent.is_dir();assert not REPORT.exists(),'Refusing existing twentyfourth report';assert not DEST.exists();DEST.mkdir()

def sha(b):return hashlib.sha256(b).hexdigest()
raw=archive.read_bytes();assert sha(raw)==summary['sha256'] and len(raw)==summary['bytes'];data_index={};orig_index={}
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
 ms=t.getmembers();assert len(ms)==len({m.name for m in ms});meta=json.load(t.extractfile('RESTORE-WIP.json'));assert meta['required_wip_base'] is None and meta['required_wip_deltas']==[] and meta['formal_base']==TARGET
 rows={x['path']:x for x in meta['files']};assert len(rows)==len(meta['files']);assert {m.name for m in ms}==set(rows)|{'RESTORE-WIP.json'}
 for m in ms:
  assert m.isfile() and not m.issym() and not m.islnk()
  assert not PurePosixPath(m.name).is_absolute() and all(z not in ('','.','..') for z in m.name.split('/'))
  p=DEST/m.name;assert p.resolve().is_relative_to(DEST);b=t.extractfile(m).read();p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.stat().st_nlink==1
  if m.name=='RESTORE-WIP.json':assert sha(b)==summary['manifest_sha256'];continue
  row=rows[m.name];assert len(b)==row['bytes'] and sha(b)==row['sha256'];assert sha(p.read_bytes())==row['sha256'];data_index[m.name]=row['sha256']
  origin=row['provenance']
  if origin['kind']=='prior-wip':orig_index[(origin['source_path'],row['sha256'])]=m.name
# Independent restoration uses only this new archive and the new isolated bare.
# Run audit_wip_input_preservation.py separately against authoritative old inputs.

ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_OPTIONAL_LOCKS='0')
assert subprocess.check_output(['git','-C',str(GIT),'rev-parse','HEAD'],env=ENV).decode().strip()==TARGET
for row in meta['necessary_git_inputs']:
 commit=row['commit_oid'];b=subprocess.check_output(['git','-C',str(GIT),'show',commit+':'+row['path']],env=ENV);assert len(b)==row['bytes'] and sha(b)==row['sha256'];oid=subprocess.check_output(['git','-C',str(GIT),'rev-parse',commit+':'+row['path']],env=ENV).decode().strip();assert oid==row['git_blob_oid']
repo_rows=[r for r in meta['files'] if r['path'].startswith('repo-wip/')]
report={'archive':str(archive),'archive_sha256':summary['sha256'],'archive_bytes':len(raw),'independent_expand_path':str(DEST),'formal_git_target':TARGET,'all_data_members_read_written_rehashed':len(rows),'total_tar_members_with_manifest':len(ms),'data_member_bytes':sum(r['bytes'] for r in meta['files']),'all_members_regular_files_no_hardlinks_or_symlinks':True,'old_archives_externally_read':0,'old_input_preservation_audit':'not performed in pure recovery; separate explicit audit script required','necessary_git_references_read_from_new_independent_bare':len(meta['necessary_git_inputs']),'no_earlier_wip_needed':True,'necessary_git_input_commits':sorted({r['commit_oid'] for r in meta['necessary_git_inputs']}),'prior_same_path_versions_retained':meta['preserved_prior_same_path_versions'],'candidate_directories':len(meta['scanned_project_directories']),'repo_wip_members':len(repo_rows),'retained_repo_wip_history_is_not_formal_checkpoint_or_auto_overlay':True,'capture_started_utc':meta['file_capture_started_utc'],'capture_finished_utc':meta['file_capture_finished_utc'],'unstable_not_included':meta['unstable_not_included'],'changed_after_capture_at_end':meta['changed_after_capture_newer_bytes_not_included'],'vanished_or_deleted':meta['vanished_or_deleted'],'excluded_unrelated_paths':meta['excluded_unrelated_paths'],'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':'Transport/content recovery only, not literary approval or restoration of running processes. Exact canonical Git dependencies verified; old signed embedded retired build references are not regenerated or globally re-resolved.'}
p=REPORT;p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
