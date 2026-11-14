from pathlib import Path
import os,subprocess,hashlib,json,struct,time,csv,io,tarfile,argparse
BASE=Path('[historical staging path omitted]');INITIAL='e237f01bb8ce60911514b29dbae5487f9e495177'
parser=argparse.ArgumentParser(description='Verify exactly original baseline plus one new cumulative bundle in one empty independent bare.')
parser.add_argument('--dest',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);parser.add_argument('--target',required=True);parser.add_argument('--tree',required=True);parser.add_argument('--drafts',type=int,required=True);parser.add_argument('--paragraphs',type=int,required=True);parser.add_argument('--produced',type=int,required=True);parser.add_argument('--increment',type=Path,required=True);args=parser.parse_args()
TARGET=args.target;TREE=args.tree
FULL=BASE/'transfer/immortal-defiance-e237f01b.bundle';INC=args.increment;DEST=args.dest
REPORT=args.report;WORKSPACE=Path('[historical staging path omitted]');CANONICAL=WORKSPACE/'immortal-defiance-translation'
assert DEST.is_absolute() and DEST.resolve().is_relative_to(WORKSPACE) and not DEST.resolve().is_relative_to(CANONICAL),'Restore destination must be a NEW workspace path outside canonical repo'
assert REPORT.is_absolute() and REPORT.parent.is_dir() and REPORT.resolve().is_relative_to(WORKSPACE) and not REPORT.resolve().is_relative_to(CANONICAL)
assert not REPORT.exists(),'Refusing existing twentysecond verification report'
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};ENV.update(GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_OPTIONAL_LOCKS='0')
def git(*args):return subprocess.check_output(['git',*map(str,args)],env=ENV,stderr=subprocess.PIPE)
def g(*args):return git('-C',DEST,*args)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(8*1024*1024):h.update(b)
 return h.hexdigest()
def header(p):
 lines=[]
 with p.open('rb') as f:
  assert f.readline()==b'# v2 git bundle\n'
  while (l:=f.readline()).strip():lines.append(l.decode().strip())
  pack=f.read(12);assert pack[:4]==b'PACK';version,count=struct.unpack('>II',pack[4:])
 return {'lines':lines,'pack_version':version,'pack_object_count':count}
report={'target':TARGET,'expected_tree':TREE,'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'bare_repo':str(DEST)}
assert sha(FULL)=='50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe'
assert not DEST.exists();git('init','--bare',DEST);g('symbolic-ref','HEAD','refs/heads/main')
report['bundles']=[]
for p in [FULL,INC]:
 h=header(p);report['bundles'].append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p),**h})
 if p==INC:
  assert len(h['lines'])==2 and h['lines'][0].startswith('-'+INITIAL+' ') and h['lines'][1]==TARGET+' refs/heads/main',h
 g('bundle','verify',p)
 specs=['refs/heads/main:refs/heads/main']
 if p==FULL:specs.append('refs/tags/source-baseline-v1:refs/tags/source-baseline-v1')
 g('-c','gc.auto=0','-c','fetch.fsckObjects=true','fetch','--no-tags',p,*specs)
 print('IMPORTED',p.name,g('rev-parse','HEAD').decode().strip(),flush=True)
assert g('rev-parse','HEAD').decode().strip()==TARGET and g('rev-parse','HEAD^{tree}').decode().strip()==TREE
assert g('show-ref','--tags').decode().strip()=='fa53c615554e2a1c3b19878787b2f296f97353be refs/tags/source-baseline-v1'
report['head']=TARGET;report['tree']=TREE;report['commits']=int(g('rev-list','--count','HEAD'));report['refs']=g('show-ref').decode();new=g('rev-list','--objects',INITIAL+'..'+TARGET).decode().splitlines();assert len(new)==report['bundles'][1]['pack_object_count'];report['new_objects_in_cumulative']=len(new)
assert not (DEST/'objects/info/alternates').exists() and not (DEST/'shallow').exists() and not g('remote').strip()
for f in (DEST/'objects').rglob('*'):
 if f.is_file():assert f.stat().st_nlink==1
report['isolation']='empty bare, exactly full-base and new cumulative bundle only; no current-repo objects, old incremental bundles, alternates, hardlinks, remote, shallow history or worktree'
print('HEAD_TREE_TAG_AND_ISOLATION_OK',flush=True)
def blob(path,commit=TARGET):return g('show',commit+':'+path)
raw=blob('data/source/history/source-units-8E0A7047DCB2.jsonl');assert hashlib.sha256(raw).hexdigest().upper()=='8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141';units={d['source_unit_id']:d for d in map(json.loads,raw.splitlines())}
status={d['source_unit_id']:d for d in csv.DictReader(io.StringIO(blob('data/alignment/status.tsv').decode()),delimiter='\t')}
files=[x for x in g('ls-tree','-r','--name-only',TARGET,'--','translation/en/units').decode().splitlines() if x.endswith('.json')];assert len(files)==args.drafts;count=0;ids=set()
for path in files:
 d=json.loads(blob(path));uid=d['source_unit_id'];u=units[uid];assert path==f'translation/en/units/{uid}.json';assert d['status']==status[uid]['translation_status']=='draft';assert d['source_critical_sha256']==u['critical_sha256']==status[uid]['source_critical_sha256'];flat=[x for z in d['segments'] for x in z['source_paragraph_ids']];s=set(flat);assert len(flat)==len(s),'Duplicated source coverage: '+uid;expected={f'{uid}-P{i:04d}' for i in range(1,u['paragraph_count']+1)};assert s==expected and all(z['en'].strip() for z in d['segments']);ids|=s;count+=len(s)
assert count==len(ids)==args.paragraphs
pararaw=blob('data/source/history/paragraphs-BFB1F7BD9B4C.jsonl');assert hashlib.sha256(pararaw).hexdigest().upper()=='BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD';actual=0
for l in pararaw.splitlines():
 d=json.loads(l)
 if d['paragraph_id'] in ids:assert hashlib.sha256(d['zh_critical'].encode()).hexdigest().upper()==d['critical_sha256'];actual+=1
assert actual==count;report['drafts']={'files':len(files),'complete_source_paragraphs':count,'source_hashes_and_text_read':True,'literary_approval_not_asserted':True}
control=json.loads(blob('data/editorial/translation-work-packages.json'));produced=[r['scope_id'] for r in control['packages'] if r['m5']['status']=='produced'];assert len(produced)==args.produced and len(control['packages'])==14 and all(r['m6']['status']=='not-started' for r in control['packages']);report['m5_produced']=produced;report['m6_all_not_started']=True
pins=['ce592febedd70fd88947b8b4da36a708eea02119','242df26b1efe6139c420bf3d34b7f1e602ccaccb','340d9c4e502b9ae3a60f0f9593f50b4d82941674','9647643e7a343b8067415bc669c9aabba47c64dd','a8cd685ea9a1ddde81716b18ee4ff2c9c371b436']
for c in pins:assert g('cat-file','-t',c)==b'commit\n'
original=blob('data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.json',pins[1]);assert len(original)==9160934 and hashlib.sha256(original).hexdigest().upper()=='D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692';report['historical_read']={'pinned_commits':pins,'exact_0080_original_bytes':len(original),'exact_0080_original_sha256':hashlib.sha256(original).hexdigest().upper()}
archive=BASE/'transfer/immortal-defiance-lfs.tar.gz';assert sha(archive)=='22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b';ls=[]
with tarfile.open(archive) as t:
 for m in t:
  h=hashlib.sha256();size=0
  with t.extractfile(m) as f:
   while b:=f.read(8*1024*1024):h.update(b);size+=len(b)
  assert h.hexdigest()==Path(m.name).name and size==m.size;ls.append({'path':m.name,'sha256':h.hexdigest(),'bytes':size})
assert len(ls)==3 and sum(x['bytes'] for x in ls)==362913008;report['lfs_backup']={'archive':str(archive),'sha256':sha(archive),'members':ls,'no_actual_lfs_checkout':True}
print('CONTENT_HISTORY_LFS_OK',flush=True);reportpath=REPORT;reportpath.write_text(json.dumps(report,indent=2))
r=subprocess.run(['git','-C',str(DEST),'fsck','--full','--strict','--no-reflogs'],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE);report['fsck']={'exit_code':r.returncode,'stdout':r.stdout.decode(),'stderr':r.stderr.decode()};assert r.returncode==0,report['fsck'];report['finished_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());reportpath.write_text(json.dumps(report,indent=2));print('ALL_OK',reportpath,flush=True)
