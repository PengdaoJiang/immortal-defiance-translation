"""One-shot WIP delta on the verified standalone base, never the retired chain."""
from pathlib import Path
import argparse,tarfile,json,hashlib,io,datetime,os,subprocess,re
BASE=Path('[historical staging path omitted]');HOME=BASE/'immortal-defiance-restore-20261027.VwZ9Gh';REPO=HOME/'immortal-defiance-translation';OUT=HOME/'backups'
NEW_BASE=OUT/'immortal-defiance-wip-consolidated-thirteenth-473b9f71-20261030-123838.tar.gz'
NEW_BASE_ID='11TyuOvZa3cjSAS-p47K7aoiSjWf3XFOE';NEW_BASE_SHA='00e2904742ebfa9b1cc47f3575d8b15e5e9688d1fba9c4eb66fea1ded8de3305'
PREFIXES=('v0','su','m4-next-locals','m5-local-names','m5-metadata','next-locals','origin-pill','storage-pouch')
VOLUME_CANDIDATE_DIR=re.compile(r'^v(?:0[1-9]|1[0-3])-\d+(?:-\d+)?-')
VOLUME_ROLE_DIR=re.compile(r'^v(?:0[1-9]|1[0-3])-\d+(?:-\d+)?-(?:[a-z0-9]+-)*[pca](?:-\d{8})?$')
EXTRA=('v01-package-input-preparation','v01-plan-reference-correction','su219-221-handoff-check','su222-224-inputs','m4-next-locals-prepared-pilot-20261028','thunder-immortal-hall-preflight-candidate','tianyun-root-preflight-candidate')
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def signature(p):
 s=p.stat();return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def stable_read(p):
 resolved=p.resolve()
 if any(x in ('.aws','.codex','.orbit-os','.git') for x in resolved.parts) or (not resolved.is_relative_to(BASE) and (p.absolute()!=Path(__file__).absolute() or p.is_symlink())):
  raise RuntimeError('Refusing configuration or outside-workspace symlink: '+str(p))
 a=signature(p);b=p.read_bytes();z=signature(p)
 if a!=z or len(b)!=z[3]:raise RuntimeError('Unstable file; retry a new one-shot snapshot: '+str(p))
 return b,{'source_absolute_path':str(p),'captured_at_utc':now(),'stat_before':a,'stat_after':z}
def git(*args):
 env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env['GIT_OPTIONAL_LOCKS']='0'
 return subprocess.check_output(['git','-C',str(REPO),*args],env=env)
def selected_files():
 dirs=[p for p in BASE.iterdir() if p.is_dir() and not p.name.startswith('.') and p.resolve().is_relative_to(BASE) and (('candidate' in p.name and (p.name.startswith(PREFIXES) or VOLUME_CANDIDATE_DIR.match(p.name))) or VOLUME_ROLE_DIR.fullmatch(p.name))]
 dirs += [BASE/n for n in EXTRA if (BASE/n).is_dir()];files={}
 for d in sorted(set(dirs)):
  for p in sorted(d.rglob('*')):
   if p.is_file():files[p.relative_to(BASE).as_posix()]=p
 changed=git('diff','--name-only','-z','HEAD','--').split(b'\0')+git('ls-files','--others','--exclude-standard','-z').split(b'\0')
 for name in set(changed)-{b''}:
  rel=name.decode();p=REPO/rel
  if p.is_file():files['repo-wip/'+rel]=p
 for p in BASE.glob('install_*_m5_producer.py'):files['tools/shared/'+p.name]=p
 files['tools/backup/snapshot_m5_wip.py']=Path(__file__)
 explicit_tool=BASE/'install_frozen_m5_batch.py'
 if explicit_tool.is_file():files['tools/shared/'+explicit_tool.name]=explicit_tool
 return files

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stamp');parser.add_argument('--formal-base',required=True)
 parser.add_argument('--base',type=Path,default=NEW_BASE);parser.add_argument('--base-drive-id',default=NEW_BASE_ID);parser.add_argument('--base-sha256',default=NEW_BASE_SHA)
 parser.add_argument('--parent-delta',nargs=2,action='append',default=[],metavar=('PATH','DRIVE_ID'));parser.add_argument('--check-only',action='store_true');args=parser.parse_args()
 if not args.check_only and not re.fullmatch(r'[0-9]{8}-[0-9]{4,6}',args.stamp):raise RuntimeError('Snapshot stamp must be YYYYMMDD-HHMM[SS]')
 if len(args.parent_delta)>=8:raise RuntimeError('Eight small deltas reached: consolidate again before adding another; do not extend a retired chain')
 if git('rev-parse','HEAD').decode().strip()!=args.formal_base:raise RuntimeError('Actual formal HEAD differs from supplied boundary')
 started=now();old={};parents=[];seen=[]
 for i,(path,drive_id) in enumerate([(args.base,args.base_drive_id),*[(Path(p),d) for p,d in args.parent_delta]]):
  path=Path(path);raw=path.read_bytes();h=sha(raw)
  if i==0 and h.lower()!=args.base_sha256.lower():raise RuntimeError('Standalone base hash differs')
  with tarfile.open(fileobj=io.BytesIO(raw)) as t:
   meta=json.load(t.extractfile('RESTORE-WIP.json'))
   if i==0:
    if meta.get('required_wip_base') is not None or meta.get('required_wip_deltas')!=[]:raise RuntimeError('Base is not self-contained; refusing retired WIP chain')
   elif meta.get('required_wip_base')!=args.base_drive_id or meta.get('required_wip_deltas')!=seen:raise RuntimeError('Parent delta belongs to a different or incomplete new-base chain')
   for row in meta['files']:old[row['path']]={'sha256':row['sha256'].lower(),'archive':path,'bytes':row['bytes']}
  parents.append({'path':str(path),'drive_id':drive_id,'bytes':len(raw),'sha256':h})
  if i:seen.append(drive_id)
 payloads={};files=[];capture={};initial=selected_files()
 for rel,p in sorted(initial.items()):
  b,origin=stable_read(p);h=sha(b);capture[str(p)]=origin['stat_after'];previous=old.get(rel)
  if previous and previous['sha256']==h:continue
  if previous:
   with tarfile.open(previous['archive']) as t:before=t.extractfile(rel).read()
   if sha(before)!=previous['sha256'] or len(before)!=previous['bytes']:raise RuntimeError('Parent member hash differs: '+rel)
   prior='prior-wip/'+args.stamp+'-before/'+rel;payloads[prior]=before;files.append({'path':prior,'bytes':len(before),'sha256':sha(before),'previous_path':rel,'previous_archive':str(previous['archive'])})
  payloads[rel]=b;files.append({'path':rel,'bytes':len(b),'sha256':h,'capture':origin})
 ended=now();after=[{'path':p,'newer_state_not_included':True} for p,s in capture.items() if not Path(p).exists() or signature(Path(p))!=tuple(s)]
 new=[{'path':str(p),'newer_file_not_included':True} for rel,p in selected_files().items() if rel not in initial]
 if git('rev-parse','HEAD').decode().strip()!=args.formal_base:raise RuntimeError('Formal HEAD changed during capture; choose a fresh exact boundary')
 meta={'state':'Small WIP delta on verified standalone base, not formal or accepted. Extract base then these explicitly listed NEW deltas into separate scratch; never overwrite an active formal repo.','required_wip_base':args.base_drive_id,'required_wip_deltas':seen,'parent_archives':parents,'formal_base':args.formal_base,'created_utc':now(),'collection_started_utc':started,'file_capture_finished_utc':ended,'per_file_capture_not_atomic_global_instant':True,'files':files,'changed_after_capture_not_included':after,'new_after_inventory_not_included':new,'small_delta_number_after_standalone_base':len(seen)+1,'consolidate_after_this_delta':len(seen)+1>=8,'rolling_policy':'Consolidate at each safe volume delivery or when eight new small increments are reached, whichever comes first; no timer. Never append the old 21 WIP archives.','filters':'No suffix, source-name or 1MB filter within selected project directories; no hidden home/config directories or unrelated downloads.'}
 dest=OUT/('immortal-defiance-wip-delta-'+args.stamp+'.tar.gz')
 if args.check_only:print(json.dumps({'check_only':True,'base':parents[0],'required_wip_deltas':seen,'would_write_members':len(files),'scope_files_examined':len(initial),'after_capture_changes':after,'new_after_inventory':new,'formal_base':args.formal_base}));return
 if dest.exists():raise RuntimeError('Refusing to overwrite existing backup: '+str(dest))
 with tarfile.open(dest,'w:gz') as t:
  for rel,b in sorted(payloads.items()):i=tarfile.TarInfo(rel);i.size=len(b);i.mode=0o600;t.addfile(i,io.BytesIO(b))
  b=json.dumps(meta,ensure_ascii=False,indent=2).encode();i=tarfile.TarInfo('RESTORE-WIP.json');i.size=len(b);i.mode=0o600;t.addfile(i,io.BytesIO(b))
 print(json.dumps({'path':str(dest),'members':len(files),'bytes':dest.stat().st_size,'sha256':sha(dest.read_bytes()),'required_wip_base':args.base_drive_id,'required_wip_deltas':seen,'consolidate_after_this_delta':meta['consolidate_after_this_delta']}))
if __name__=='__main__':main()
