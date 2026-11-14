from pathlib import Path,PurePosixPath
import os,sys,tarfile,json,hashlib,io,datetime,re,subprocess,stat,argparse
BASE=Path('[historical staging path omitted]');HOME=BASE/'immortal-defiance-restore-20261027.VwZ9Gh';REPO=HOME/'immortal-defiance-translation';OUT=HOME/'backups'
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(REPO),*map(str,a)],env=ENV)
def safe(s):
 p=PurePosixPath(s);assert not p.is_absolute() and all(x not in ('','.','..') for x in s.split('/')) and '\\' not in s,s
 return s
parser=argparse.ArgumentParser(description='Third one-shot WIP consolidation using only prior standalone base plus its three new deltas; never the retired 21 chain.')
parser.add_argument('--target',required=True);parser.add_argument('--tree',required=True);args=parser.parse_args()
TARGET=args.target;TREE=args.tree
assert re.fullmatch('[0-9a-f]{40}',TARGET) and re.fullmatch('[0-9a-f]{40}',TREE)
started=now();assert git('rev-parse','HEAD').decode().strip()==TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
input_specs=[
 ('immortal-defiance-wip-consolidated-5918fe41-20261029-032636.tar.gz','1iDkEYpwkYjPU5x_jeAHirrLZJjyKQfjx','03d4119aa4a568666269fdff957d392c63519fc6c3c395ec31f10eb8f7c28ae3'),
 ('immortal-defiance-wip-delta-20261029-054142.tar.gz','1dT0MQkTA06pkub6R5ZQpd-A_rsSyGr6e','8ab7d8d1d3019cb064b8a59bedca8e9bb3db99570a956a5f377dd724b4378036'),
 ('immortal-defiance-wip-delta-20261029-060853.tar.gz','1LxnZ8fZrCSETQj17lin53DgtEeMUuWln','786962764e8f4b814a62e65e1729d72f92c79cebfa0f36ae4bb5b4e93851694b'),
 ('immortal-defiance-wip-delta-20261029-063956.tar.gz','1ozUChN-xvZRFNusA5lO56rapOLuC5Aji','8bf10ba7b78ed9d3a58a4aa9748d58cd3152ccbbf882c7c0152ec029210f947f')]
archives=[OUT/name for name,_,_ in input_specs]

latest={};prior={};history={};inputs=[]
for archive in archives:
 raw=archive.read_bytes();ah=sha(raw);ix=archives.index(archive);assert ah==input_specs[ix][2],archive
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
  meta=json.load(t.extractfile('RESTORE-WIP.json'));assert (meta.get('required_wip_base') is None and meta.get('required_wip_deltas')==[]) if ix==0 else (meta.get('required_wip_base')==input_specs[0][1] and meta.get('required_wip_deltas')==[z[1] for z in input_specs[1:ix]]),archive
  expected={r['path']:r for r in meta['files']};members={m.name:m for m in t.getmembers()};assert len(members)==len(t.getmembers())
  assert set(members)==set(expected)|{'RESTORE-WIP.json'},(archive,set(members)-set(expected))
  for name,row in expected.items():
   safe(name);m=members[name];assert m.isfile();b=t.extractfile(m).read();h=sha(b);assert len(b)==row['bytes'] and h.lower()==row['sha256'].lower(),(archive,name)
   entry={'bytes':b,'sha256':h,'origin':{'kind':'prior-wip','archive':archive.name,'archive_sha256':ah,'source_path':name,'original_entry':row}}
   history.setdefault(name,{})[h]=entry;latest[name]=entry
 inputs.append({'name':archive.name,'bytes':len(raw),'sha256':ah,'drive_id':input_specs[ix][1],'files':len(expected),'captured_at_utc':meta.get('created_utc',meta.get('captured_at_utc',''))})
print('BASE_PLUS_THREE_DELTAS_VERIFIED',len(archives),'unique_paths',len(latest),flush=True)
extra=['v01-package-input-preparation','v01-plan-reference-correction','su219-221-handoff-check','su222-224-inputs','m4-next-locals-prepared-pilot-20261028']
prefixes=('v0','su','m4-next-locals','m5-local-names','m5-metadata','next-locals','origin-pill','storage-pouch')
scanned_dirs=[];unstable=[];gone=[];captured_stats={};live_paths={};excluded=[]
def snapstat(st):return {'device':st.st_dev,'inode':st.st_ino,'mode':st.st_mode,'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'ctime_ns':st.st_ctime_ns}
def readstable(path):
 attempts=[]
 for _ in range(3):
  at=now()
  try:
   resolved=path.resolve();assert not any(p in ('.aws','.codex','.orbit-os','.git') for p in resolved.parts),'Refusing private configuration: '+str(path)
   assert not path.is_symlink() or resolved.is_relative_to(BASE),'Refusing outside-workspace symlink: '+str(path)
   a=path.stat();b=path.read_bytes();z=path.stat()
  except (FileNotFoundError,IsADirectoryError) as e:gone.append({'path':str(path),'at_utc':at,'reason':str(e)});return None
  aa=snapstat(a);zz=snapstat(z)
  if aa==zz and len(b)==z.st_size:return b,{'source_absolute_path':str(path),'read_started_utc':at,'read_finished_utc':now(),'stat_before':aa,'stat_after':zz,'source_symlink_target':os.readlink(path) if path.is_symlink() else None,'earlier_unstable_attempts':attempts}
  attempts.append({'stat_before':aa,'stat_after':zz,'at_utc':at})
 unstable.append({'path':str(path),'attempts':attempts,'not_included':True});return None

def capture(path,tarpath,kind):
 safe(tarpath);value=readstable(path)
 if value is None:return
 b,source=value;h=sha(b);entry={'bytes':b,'sha256':h,'origin':{'kind':kind,**source}}
 if tarpath in latest:history.setdefault(tarpath,{})[latest[tarpath]['sha256']]=latest[tarpath]
 latest[tarpath]=entry;history.setdefault(tarpath,{})[h]=entry;captured_stats[str(path)]=source['stat_after'];live_paths[str(path)]=tarpath

def selection():
 ds=[]
 for p in BASE.iterdir():
  if p.is_dir() and not p.name.startswith('.') and 'candidate' in p.name:
   if p.name.startswith(prefixes):ds.append(p)
   else:excluded.append({'path':str(p),'reason':'Unrelated candidate directory outside explicit project prefix selection; not traversed'})
 ds+= [BASE/n for n in extra if (BASE/n).is_dir()]
 files={}
 for d in sorted(set(ds)):
  if str(d) not in scanned_dirs:scanned_dirs.append(str(d))
  for p in sorted(d.rglob('*')):
   if p.is_file():files[str(p)]=(p,p.relative_to(BASE).as_posix(),'current-candidate-or-explicit-preparation')
 changed=git('diff','--name-only','-z',TARGET,'--').split(b'\0');untracked=git('ls-files','--others','--exclude-standard','-z').split(b'\0')
 for q in set(changed+untracked)-{b''}:
  rel=q.decode();p=REPO/rel
  if p.is_file():files[str(p)]=(p,'repo-wip/'+rel,'current-repo-uncommitted-relative-to-target')
  elif not p.exists():gone.append({'path':str(p),'at_utc':now(),'reason':'Tracked deletion relative to target; record only, never auto-delete formal files'})
 for p in sorted(BASE.glob('install_*_m5_producer.py')):
  files[str(p)]=(p,'tools/shared/'+p.name,'necessary-project-temporary-installer')
 for p in [Path('[historical staging path omitted]'),Path('[historical staging path omitted]'),Path(__file__)]:
  if p.is_file():files[str(p)]=(p,'tools/backup/'+p.name,'existing-snapshot-or-this-one-shot-backup-verification-tool')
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
for path in deps:
 b=git('show',TARGET+':'+path);oid=git('rev-parse',TARGET+':'+path).decode().strip();gitrefs.append({'path':path,'commit_oid':TARGET,'git_blob_oid':oid,'bytes':len(b),'sha256':sha(b),'not_duplicated_in_wip':True})
files=[]
for name,e in sorted(latest.items()):files.append({'path':name,'bytes':len(e['bytes']),'sha256':e['sha256'],'provenance':e['origin']})
meta={'schema_version':1,'state':'Self-contained consolidated WIP/candidates, not formal delivery or literary acceptance. Unpack ONLY into a separate scratch directory. Never overlay an active formal repo automatically.','formal_base':TARGET,'formal_tree':TREE,'required_wip_base':None,'required_wip_deltas':[],'created_utc':now(),'collection_started_utc':started,'file_capture_started_utc':enumeration_start,'file_capture_finished_utc':ended,'terminal_inventory_utc':last_inventory_utc,'per_file_capture_not_atomic_global_instant':True,'restoration':'Restore original e237 complete Git baseline (its 17 binary transport parts plus historical LFS archive) and the single new cumulative bundle. Extract this tar into a separate scratch directory; verify every files[] member SHA/bytes. Main candidate paths retain their workspace-relative names; repo-wip/ is later uncommitted material, not part of formal_base; prior-wip/ preserves older different bytes at the same candidate path; tools/ holds only project-specific temporary tools. Read actual role scopes and frozen judgments, do not treat candidates as accepted. No earlier WIP tar is required.','input_archives':inputs,'scanned_project_directories':scanned_dirs,'initial_live_file_count':len(initial),'added_in_terminal_inventory':len(added),'preserved_prior_same_path_versions':len(prior),'files':files,'necessary_git_inputs':gitrefs,'unstable_not_included':unstable,'vanished_or_deleted':gone,'changed_after_capture_newer_bytes_not_included':after,'excluded_unrelated_paths':excluded,'explicit_exclusions':'No home directories, credentials, .aws/.codex/.orbit-os configuration, unrelated downloads, original .git, whole repo clone or build tree. No suffix/source-name/1MB filtering within selected candidate and preparation directories. Selected source excerpts are retained when they are unique input files; full canonical source/norms are exact target Git references, not duplicated as an engineering tree.','legacy_reference_limit':'Frozen literary/provenance bytes are unchanged. This transport does not regenerate retired build paths or recursively re-adjudicate old embedded references; their supplied Git history and existing exact readers remain available.'}
assert git('rev-parse','HEAD').decode().strip()==TARGET,'HEAD changed during capture; do not label WIP with old target'
raw=(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode();stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S');dest=OUT/f'immortal-defiance-wip-consolidated-{TARGET[:8]}-{stamp}.tar.gz'
with tarfile.open(dest,'w:gz',compresslevel=6) as t:
 for name,e in sorted(latest.items()):
  ti=tarfile.TarInfo(name);ti.size=len(e['bytes']);ti.mode=0o600;t.addfile(ti,io.BytesIO(e['bytes']))
 ti=tarfile.TarInfo('RESTORE-WIP.json');ti.size=len(raw);ti.mode=0o600;t.addfile(ti,io.BytesIO(raw))
manifest=OUT/(dest.name.removesuffix('.tar.gz')+'-manifest.json');manifest.write_bytes(raw)
summary={'path':str(dest),'bytes':dest.stat().st_size,'sha256':sha(dest.read_bytes()),'manifest':str(manifest),'manifest_bytes':len(raw),'manifest_sha256':sha(raw),'members':len(files),'uncompressed_member_bytes':sum(x['bytes'] for x in files),'prior_versions':len(prior),'old_archives_verified':len(inputs),'candidate_and_preparation_directories':len(scanned_dirs),'collection_started_utc':started,'file_capture_started_utc':enumeration_start,'file_capture_finished_utc':ended,'unstable_not_included':len(unstable),'changed_after_capture':len(after),'formal_base':TARGET}
(OUT/'WIP-consolidation-third-summary-20261029.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
