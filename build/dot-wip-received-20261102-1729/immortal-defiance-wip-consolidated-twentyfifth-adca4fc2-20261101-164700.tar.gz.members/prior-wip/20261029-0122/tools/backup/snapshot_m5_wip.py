from pathlib import Path
import tarfile,json,hashlib,io,datetime,sys
base=Path('[historical staging path omitted]');out=Path('[historical staging path omitted]');old={}
parents=['immortal-defiance-wip-20261028-0928.tar.gz','immortal-defiance-wip-delta-20261028-1010.tar.gz','immortal-defiance-wip-delta-20261028-1331.tar.gz','immortal-defiance-wip-delta-20261028-1353.tar.gz','immortal-defiance-wip-delta-20261028-1417.tar.gz','immortal-defiance-wip-delta-20261028-1440.tar.gz','immortal-defiance-wip-delta-20261028-1510.tar.gz','immortal-defiance-wip-delta-20261028-1542.tar.gz','immortal-defiance-wip-delta-20261028-1614.tar.gz','immortal-defiance-wip-delta-20261028-1653.tar.gz','immortal-defiance-wip-delta-20261028-2001.tar.gz','immortal-defiance-wip-delta-20261028-2033.tar.gz','immortal-defiance-wip-delta-20261028-2104.tar.gz','immortal-defiance-wip-delta-20261028-2137.tar.gz','immortal-defiance-wip-delta-20261028-2209.tar.gz','immortal-defiance-wip-delta-20261028-2342.tar.gz','immortal-defiance-wip-delta-20261029-0007.tar.gz','immortal-defiance-wip-delta-20261029-0037.tar.gz','immortal-defiance-wip-delta-20261029-0107.tar.gz']
for n in parents:
 with tarfile.open(out/n) as t:
  for f in json.load(t.extractfile('RESTORE-WIP.json'))['files']:old[f['path']]=f['sha256']
files=[];dest=out/('immortal-defiance-wip-delta-'+sys.argv[1]+'.tar.gz')
with tarfile.open(dest,'w:gz') as t:
 for d in sorted(base.glob('v0*-*candidate*')):
  if not d.is_dir():continue
  for p in sorted(d.rglob('*')):
   if p.is_symlink() or not p.is_file() or p.suffix not in ('.md','.json','.jsonl','.txt'):continue
   if p.name.startswith(('source-selected','source-extract','source-paragraph','source-units')) or p.name in ('source.json','source.txt'):continue
   a=p.stat();b=p.read_bytes();z=p.stat();assert(a.st_size,a.st_mtime_ns)==(z.st_size,z.st_mtime_ns),str(p)
   if len(b)>1000000:continue
   rel=str(p.relative_to(base));h=hashlib.sha256(b).hexdigest()
   if old.get(rel)==h:continue
   i=tarfile.TarInfo(rel);i.size=len(b);t.addfile(i,io.BytesIO(b));files.append({'path':rel,'bytes':len(b),'sha256':h})
 meta={'state':'Incremental WIP/candidates only, not formal or accepted. Restore preceding WIP chain into separate scratch then overlay; never overwrite newer work.','required_wip_base':'1InoyXcOPpJmkXlG5EHcQm4AebNpF9Sl3','required_wip_deltas':['1aYgqtBcp3ZEm51D1RuJFjLATO0aBatkJ','1g_JUz4sCEnZK3d5-l-8oV_-EF0lYbmBE','1h3QXi6wZRDlWt2rpic-UE2Q5DAqhABUM','1YBstOX1VCmU1F79ulNqpqJ5aLR6dXMI8','1ST0RziMLvTzBDNbACIHx8JYyvevPf5dJ','1gTZgTdO9mTFq56GGhOPPW9kfMQdidf6C','1kOpfSJ77CQCkLutO4WvrKkF5bz10MI6h','1yUUIza-OeGPwA6vLx190I8Cvq4iZTG4u','1m3re2ehw2QLhCBV1gbryGcSEJ8jb5-cv','1SiotUFqRGSnOvwsioqo31rkNjO_qew7t','16qugkKfwlXyZee85UQCQmg05CG5B--Rb','1krSv0wTdQQFBdLuJNwfTnVUutTmB9t9W','1XI7ckf-325Th3pw3CqdFt_pvnX4Huz0I','1HmnA_qJnl1QobbBMOyALcRPurDFfO9Cb','1fYBsKLEVv--iry58oJoGQxd6RE_34r9F','1bs2_VIljLwwnyr9h9rbfdY8PmFWfdVq5','1tLp_7hnAbw-Q7Dkm8bUwf26D9lfWWsXL','1QyXuyM1izKsRu7lXAlsAQmznfW9C5q5w'],'formal_base':'2c67638faaa6317dfbe6747507ac0d4d33cda632','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files};b=json.dumps(meta,ensure_ascii=False,indent=2).encode();i=tarfile.TarInfo('RESTORE-WIP.json');i.size=len(b);t.addfile(i,io.BytesIO(b))
print(len(files),dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
