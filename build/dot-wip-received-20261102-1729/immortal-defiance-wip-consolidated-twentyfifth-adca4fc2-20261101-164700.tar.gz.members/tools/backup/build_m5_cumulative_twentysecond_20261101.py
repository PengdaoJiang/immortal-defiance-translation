from pathlib import Path
import os,subprocess,hashlib,json,struct,datetime,argparse,re
B=Path('[historical staging path omitted]')
R=B.parent/'immortal-defiance-translation'
BASE='e237f01bb8ce60911514b29dbae5487f9e495177'
parser=argparse.ArgumentParser(description='Build one twentysecond cumulative bundle from explicit fixed target minus the original complete baseline.');parser.add_argument('--output-dir',type=Path,required=True);parser.add_argument('--stamp',required=True);parser.add_argument('--target',required=True);parser.add_argument('--tree',required=True);args=parser.parse_args()
TARGET=args.target;TREE=args.tree;B=args.output_dir
assert B.is_dir() and not B.is_symlink() and B.resolve().is_relative_to(R.parent) and not B.resolve().is_relative_to(R)
assert re.fullmatch('[0-9]{8}-[0-9]{6}',args.stamp)
assert re.fullmatch('[0-9a-f]{40}',TARGET) and re.fullmatch('[0-9a-f]{40}',TREE)
DEST=B/f'immortal-defiance-cumulative-e237f01b-twentysecond-{args.stamp}.bundle'
REPORT=B/f'BUILD-cumulative-twentysecond-{args.stamp}.json'
LOG=B/f'BUILD-cumulative-twentysecond-{args.stamp}.log'
assert not DEST.exists() and not REPORT.exists() and not LOG.exists(),'Refusing existing twentysecond output'
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1')
def git(*args):return subprocess.check_output(['git','-C',str(R),*args],env=ENV,stderr=subprocess.PIPE)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
started=now()
assert git('rev-parse',TARGET+'^{commit}').decode().strip()==TARGET
assert git('rev-parse',TARGET+'^{tree}').decode().strip()==TREE
subprocess.run(['git','-C',str(R),'merge-base','--is-ancestor',BASE,TARGET],env=ENV,check=True)
objects=git('rev-list','--objects',BASE+'..'+TARGET).decode().splitlines()
commits=int(git('rev-list','--count',BASE+'..'+TARGET))
header=(f'# v2 git bundle\n-{BASE} original complete baseline\n{TARGET} refs/heads/main\n\n').encode()
with LOG.open('x') as log,DEST.open('xb') as out:
 out.write(header);out.flush()
 proc=subprocess.run(['git','-C',str(R),'-c','gc.auto=0','pack-objects','--thin','--stdout','--revs','--delta-base-offset'],input=(TARGET+'\n^'+BASE+'\n').encode(),stdout=out,stderr=log,env=ENV)
 assert proc.returncode==0,proc.returncode
with DEST.open('rb') as f:
 assert f.read(len(header))==header
 pack=f.read(12);assert pack[:4]==b'PACK'
 version,count=struct.unpack('>II',pack[4:]);assert version==2 and count==len(objects),(version,count,len(objects))
h=hashlib.sha256()
with DEST.open('rb') as f:
 while b:=f.read(8*1024*1024):h.update(b)
report={'path':str(DEST),'bytes':DEST.stat().st_size,'sha256':h.hexdigest(),'original_baseline':BASE,'target':TARGET,'target_tree':TREE,'commits_after_baseline':commits,'new_objects_only':len(objects),'pack_version':version,'pack_object_count':count,'construction':'Thin pack from explicit TARGET minus original BASE only; no ref/index writes. Restore verifies original baseline and this single cumulative only, no current-repo object source.','started_utc':started,'finished_utc':now(),'materialization_limit_bytes':32*1024*1024,'parts_planning_threshold_bytes':24*1024*1024,'binary_parts_required_before_upload':DEST.stat().st_size>=32*1024*1024,'upload_blocked_until_binary_parts_verified':DEST.stat().st_size>=32*1024*1024}
with REPORT.open('x') as f:f.write(json.dumps(report,indent=2)+'\n')
with LOG.open('a') as f:f.write(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
