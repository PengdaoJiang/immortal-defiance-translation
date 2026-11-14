from pathlib import Path,PurePosixPath
import os,sys,tarfile,json,hashlib,io,datetime,re,subprocess,stat,argparse,importlib.util
BASE=Path('[historical staging path omitted]');HOME=BASE/'immortal-defiance-restore-20261027.VwZ9Gh';WORKSPACE=Path('[historical staging path omitted]');REPO=WORKSPACE/'immortal-defiance-translation';OUT=WORKSPACE/'backups'
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(REPO),*map(str,a)],env=ENV)
def safe(s):
 p=PurePosixPath(s);assert not p.is_absolute() and all(x not in ('','.','..') for x in s.split('/')) and '\\' not in s,s
 return s
parser=argparse.ArgumentParser(description='Twentyfourth one-shot WIP consolidation using only the previous verified standalone base plus its eight actual post23 deltas; never retired chains.')
parser.add_argument('--inputs-json',type=Path,required=True);parser.add_argument('--output-dir',type=Path,required=True);parser.add_argument('--stamp',required=True,help='Root-chosen YYYYMMDD-HHMMSS output label, not an inferred formal boundary');parser.add_argument('--target',required=True);parser.add_argument('--tree',required=True);parser.add_argument('--snapshot-sha256',required=True,help='Exact root-frozen current snapshot tool hash; scope remains entirely its existing selected_files/stable_read');args=parser.parse_args()
TARGET=args.target;TREE=args.tree;OUT=args.output_dir
assert OUT.is_dir() and not OUT.is_symlink() and OUT.resolve().is_relative_to(WORKSPACE) and not OUT.resolve().is_relative_to(REPO),'Output must be an existing explicit workspace backup directory outside canonical repo'
assert re.fullmatch('[0-9]{8}-[0-9]{6}',args.stamp)
source_dir=Path(__file__).resolve().parent
assert re.fullmatch('[0-9a-f]{40}',TARGET) and re.fullmatch('[0-9a-f]{40}',TREE)
SUMMARY=OUT/f'WIP-consolidation-twentyfourth-summary-{args.stamp}.json'
assert not SUMMARY.exists(),'Refusing existing twentyfourth summary; never overwrite older round or candidate'
started=now();assert git('rev-parse','HEAD').decode().strip()==TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
input_config=json.loads(args.inputs_json.read_bytes());assert input_config['schema']=='immortal-defiance-consolidation-inputs-v1'
input_rows=input_config['archives'];assert len(input_rows)==9
assert len({r['path'] for r in input_rows})==len(input_rows) and len({r['drive_id'] for r in input_rows})==len(input_rows)
for row in input_rows:
 assert Path(row['path']).is_absolute() and row['drive_id'] and re.fullmatch('[0-9a-f]{64}',row['sha256']) and type(row['bytes']) is int and row['bytes']>0
input_specs=[(r['path'],r['drive_id'],r['sha256']) for r in input_rows]
archives=[Path(path) for path,_,_ in input_specs]

latest={};prior={};history={};inputs=[];inherited_gitrefs={}
for archive in archives:
 raw=archive.read_bytes();ah=sha(raw);ix=archives.index(archive);assert ah==input_specs[ix][2] and len(raw)==input_rows[ix]['bytes'],archive
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
  meta=json.load(t.extractfile('RESTORE-WIP.json'));assert (meta.get('required_wip_base') is None and meta.get('required_wip_deltas')==[]) if ix==0 else (meta.get('required_wip_base')==input_specs[0][1] and meta.get('required_wip_deltas')==[z[1] for z in input_specs[1:ix]]),archive
  for ref in meta.get('necessary_git_inputs',[]):
   key=(ref['commit_oid'],ref['path']);assert key not in inherited_gitrefs or inherited_gitrefs[key]==ref;inherited_gitrefs[key]=ref
  expected={r['path']:r for r in meta['files']};assert len(expected)==len(meta['files'])
  members={m.name:m for m in t.getmembers()};assert len(members)==len(t.getmembers())
  assert set(members)==set(expected)|{'RESTORE-WIP.json'},(archive,set(members)-set(expected))
  for name,row in expected.items():
   safe(name);m=members[name];assert m.isfile();b=t.extractfile(m).read();h=sha(b);assert len(b)==row['bytes'] and h.lower()==row['sha256'].lower(),(archive,name)
   entry={'bytes':b,'sha256':h,'origin':{'kind':'prior-wip','archive':archive.name,'archive_sha256':ah,'source_path':name,'original_entry':row}}
   history.setdefault(name,{})[h]=entry;latest[name]=entry
 inputs.append({'path':str(archive),'name':archive.name,'bytes':len(raw),'sha256':ah,'drive_id':input_specs[ix][1],'drive_locator_kind':input_rows[ix].get('drive_locator_kind','tar-gz'),'files':len(expected),'captured_at_utc':meta.get('created_utc',meta.get('captured_at_utc',''))})
print('EXPLICIT_STANDALONE_BASE_PLUS_DELTAS_VERIFIED',len(archives),'unique_paths',len(latest),flush=True)
# Delegate scope AND secure stable reads to the current repaired existing tool.
snapshot_path=Path('[historical staging path omitted]');snapshot_sha=sha(snapshot_path.read_bytes())
assert re.fullmatch('[0-9a-f]{64}',args.snapshot_sha256) and snapshot_sha==args.snapshot_sha256,'Current snapshot tool differs from exact root-frozen boundary'
spec=importlib.util.spec_from_file_location('snapshot_current_scope',snapshot_path);snapshot=importlib.util.module_from_spec(spec);spec.loader.exec_module(snapshot)
# Finite one-shot utility-source additions only. Existing scope and stable-read
# implementations are unchanged; these exact files are declared to their existing
# RECOVERY_FILES allowlist, not scanned through a broader backup/temp directory.
BACKUP_SOURCE_NAMES=('consolidate_m5_wip_twentyfourth_20261101.py', 'verify_consolidated_wip_twentyfourth_20261101.py', 'build_m5_cumulative_twentyfourth_20261101.py', 'verify-cumulative-twentyfourth-20261101.py', 'archive_transport.py', 'snapshot_m5_wip_workspace_twentyfourth_candidate.py', 'audit_wip_input_preservation.py')
backup_source_files={'tools/backup/'+name:source_dir/name for name in BACKUP_SOURCE_NAMES}
assert all(p.is_file() and not p.is_symlink() for p in backup_source_files.values()),'Place all exact twentyfourth utility sources before capture'
snapshot.RECOVERY_FILES.update(backup_source_files)
scanned_dirs=[];unstable=[];gone=[];captured_stats={};live_paths={};excluded=[]
def snapstat(st):return {'device':st.st_dev,'inode':st.st_ino,'mode':st.st_mode,'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'ctime_ns':st.st_ctime_ns}
def readstable(path):
 attempts=[]
 for _ in range(3):
  at=now()
  try:b,source=snapshot.stable_read(path)
  except (FileNotFoundError,IsADirectoryError) as e:gone.append({'path':str(path),'at_utc':at,'reason':str(e)});return None
  except RuntimeError as e:
   if not str(e).startswith('Unstable file;'):raise
   attempts.append({'at_utc':at,'reason':str(e)});continue
  keys=('device','inode','mode','bytes','mtime_ns','ctime_ns')
  aa=dict(zip(keys,source['stat_before']));zz=dict(zip(keys,source['stat_after']));assert aa==zz
  return b,{'source_absolute_path':str(path),'read_started_utc':at,'read_finished_utc':now(),'stat_before':aa,'stat_after':zz,'existing_snapshot_stable_read_evidence':source,'source_symlink_target':os.readlink(path) if path.is_symlink() else None,'earlier_unstable_attempts':attempts}
 unstable.append({'path':str(path),'attempts':attempts,'not_included':True});return None

def capture(path,tarpath,kind):
 safe(tarpath);value=readstable(path)
 if value is None:return
 b,source=value;h=sha(b);entry={'bytes':b,'sha256':h,'origin':{'kind':kind,**source}}
 if tarpath in latest:history.setdefault(tarpath,{})[latest[tarpath]['sha256']]=latest[tarpath]
 latest[tarpath]=entry;history.setdefault(tarpath,{})[h]=entry;captured_stats[str(path)]=source['stat_after'];live_paths[str(path)]=tarpath

def selection():
 files={}
 for rel,p in snapshot.selected_files().items():
  kind='current-repo-uncommitted-relative-to-target' if rel.startswith('repo-wip/') else ('necessary-project-temporary-tool' if rel.startswith('tools/') else 'current-candidate-role-or-explicit-preparation')
  files[str(p)]=(p,rel,kind)
  if not rel.startswith(('repo-wip/','tools/')):
   directory=next((str(d) for prefix,d in snapshot.RECOVERY_DIRS.items() if rel.startswith(prefix+'/')),str(BASE/rel.split('/')[0]) if p.absolute().is_relative_to(BASE) else None)
   if directory is not None and directory not in scanned_dirs:scanned_dirs.append(directory)
 # Explicit existing project reception utility; transport only, not a literary dependency.
 p=BASE/'install_frozen_m5_batch.py'
 assert p.is_file();files[str(p)]=(p,'tools/shared/'+p.name,'necessary-project-temporary-tool')
 return files
initial=selection();enumeration_start=now()
for _,(path,name,kind) in sorted(initial.items()):capture(path,name,kind)
# One terminal inventory absorbs files created during the initial pass; later work is explicit outside scope.
terminal=selection();added=set(terminal)-set(initial)
for path in sorted(added):capture(*terminal[path])
last_inventory_utc=now();ended=now();after=[]
for name,old in captured_stats.items():
 p=Path(name)
 try:z=snapstat(p.stat())
 except FileNotFoundError:z=None
 if z!=old:after.append({'source_absolute_path':name,'tar_path':live_paths[name],'captured_stat':old,'observed_after_capture_stat':z,'not_included_newer_state':True})
# Preserve every distinct older byte version instead of silently losing an old frozen P/C input.
for name,versions in history.items():
 current=latest[name]['sha256']
 for h,e in versions.items():
  if h==current:continue
  origin=e['origin'];archive=origin.get('archive')
  if not archive:continue
  stamp=re.search(r'(2026\d{4}-\d{4})',archive)[1];dest=safe('prior-wip/'+stamp+'/'+name)
  assert dest not in latest and dest not in prior;prior[dest]=e
latest.update(prior)
# Only these exact Git inputs are required externally; the target carries their bodies/history.
deps=['AGENTS.md','docs/workflow/continuation-20260919.md','data/source/baseline.json','仙逆.txt','data/editorial/patches.json','data/source/history/source-units-8E0A7047DCB2.jsonl','data/source/history/paragraphs-BFB1F7BD9B4C.jsonl','data/source/history/zh-critical-B180D6461297.txt','scripts/novel_pipeline.py','scripts/editorial_delta.py','scripts/project_paths.py','scripts/pipeline_governance.py','data/editorial/pilot-approval.json','data/editorial/style-freeze.json','data/editorial/translation-work-packages.json','data/governance/task-receipts.tsv','data/nomenclature/items.tsv','data/nomenclature/forms.tsv']
gitrefs=[]
# Retain and actually read every prior required historical Git byte reference.
for ref in inherited_gitrefs.values():
 commit=ref['commit_oid'];assert re.fullmatch('[0-9a-f]{40}',commit);safe(ref['path']);git('merge-base','--is-ancestor',commit,TARGET)
 b=git('show',commit+':'+ref['path']);oid=git('rev-parse',commit+':'+ref['path']).decode().strip()
 assert len(b)==ref['bytes'] and sha(b)==ref['sha256'].lower() and oid==ref['git_blob_oid'];gitrefs.append(ref)
for path in deps:
 b=git('show',TARGET+':'+path);oid=git('rev-parse',TARGET+':'+path).decode().strip();gitrefs.append({'path':path,'commit_oid':TARGET,'git_blob_oid':oid,'bytes':len(b),'sha256':sha(b),'not_duplicated_in_wip':True})
gitrefs=list({(r['commit_oid'],r['path']):r for r in gitrefs}.values())
files=[]
for name,e in sorted(latest.items()):files.append({'path':name,'bytes':len(e['bytes']),'sha256':e['sha256'],'provenance':e['origin']})
meta={'schema_version':1,'scope_and_stable_read_tool':{'path':str(snapshot_path),'sha256':snapshot_sha,'uses_current_selected_files_and_stable_read':True,'exact_one_shot_backup_source_additions':{k:str(v) for k,v in backup_source_files.items()}},'state':'Self-contained consolidated WIP/candidates, not formal delivery or literary acceptance. Unpack ONLY into a separate scratch directory. Never overlay an active formal repo automatically.','formal_base':TARGET,'formal_tree':TREE,'required_wip_base':None,'required_wip_deltas':[],'created_utc':now(),'collection_started_utc':started,'file_capture_started_utc':enumeration_start,'file_capture_finished_utc':ended,'terminal_inventory_utc':last_inventory_utc,'per_file_capture_not_atomic_global_instant':True,'restoration':'Restore original e237 complete Git baseline (its 17 binary transport parts plus historical LFS archive) and the single new cumulative bundle. Extract this tar into a separate scratch directory; verify every files[] member SHA/bytes. Main candidate paths retain their workspace-relative names; repo-wip/ is later uncommitted material, not part of formal_base; prior-wip/ preserves older different bytes at the same candidate path; tools/ holds only project-specific temporary tools. Read actual role scopes and frozen judgments, do not treat candidates as accepted. No earlier WIP tar is required.','input_archives':inputs,'scanned_project_directories':scanned_dirs,'initial_live_file_count':len(initial),'added_in_terminal_inventory':len(added),'preserved_prior_same_path_versions':len(prior),'files':files,'necessary_git_inputs':gitrefs,'unstable_not_included':unstable,'vanished_or_deleted':gone,'changed_after_capture_newer_bytes_not_included':after,'excluded_unrelated_paths':excluded,'explicit_exclusions':'No home directories, credentials, .aws/.codex/.orbit-os configuration, unrelated downloads, original .git, whole repo clone or build tree. No suffix/source-name/1MB filtering within selected candidate and preparation directories. Selected source excerpts are retained when they are unique input files; full canonical source/norms are exact target Git references, not duplicated as an engineering tree.','legacy_reference_limit':'Frozen literary/provenance bytes are unchanged. This transport does not regenerate retired build paths or recursively re-adjudicate old embedded references; their supplied Git history and existing exact readers remain available.'}
assert git('rev-parse','HEAD').decode().strip()==TARGET,'HEAD changed during capture; do not label WIP with old target'
raw=(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode();stamp=args.stamp;dest=OUT/f'immortal-defiance-wip-consolidated-twentyfourth-{TARGET[:8]}-{stamp}.tar.gz'
assert not dest.exists(),'Refusing existing twentyfourth archive'
manifest=OUT/(dest.name.removesuffix('.tar.gz')+'-manifest.json');assert not manifest.exists(),'Refusing existing twentyfourth manifest'
with tarfile.open(dest,'w:gz',compresslevel=6) as t:
 for name,e in sorted(latest.items()):
  ti=tarfile.TarInfo(name);ti.size=len(e['bytes']);ti.mode=0o600;t.addfile(ti,io.BytesIO(e['bytes']))
 ti=tarfile.TarInfo('RESTORE-WIP.json');ti.size=len(raw);ti.mode=0o600;t.addfile(ti,io.BytesIO(raw))
manifest.write_bytes(raw)
summary={'path':str(dest),'bytes':dest.stat().st_size,'sha256':sha(dest.read_bytes()),'manifest':str(manifest),'manifest_bytes':len(raw),'manifest_sha256':sha(raw),'members':len(files),'uncompressed_member_bytes':sum(x['bytes'] for x in files),'prior_versions':len(prior),'old_archives_verified':len(inputs),'candidate_and_preparation_directories':len(scanned_dirs),'collection_started_utc':started,'file_capture_started_utc':enumeration_start,'file_capture_finished_utc':ended,'unstable_not_included':len(unstable),'changed_after_capture':len(after),'formal_base':TARGET}
summary.update(transport_materialization_limit_bytes=32*1024*1024,transport_parts_plan_threshold_bytes=24*1024*1024,binary_transport_parts_required_before_upload=dest.stat().st_size>=32*1024*1024,upload_blocked_until_binary_parts_verified=dest.stat().st_size>=32*1024*1024,suggested_binary_part_bytes=16*1024*1024)
SUMMARY.write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
