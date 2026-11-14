"""Check audit-missing receipt outputs only at eight explicit known project commits."""
import json,csv,re,collections,subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent/'cli-s5-fixture';audit=json.loads((root/'build/reports/source-audit.json').read_bytes());rows=list(csv.DictReader((root/'data/governance/task-receipts.tsv').open(),delimiter='\t'));nums=sorted({int(m.group(1)) for e in audit['task_receipts']['errors'] if (m:=re.match(r'task-receipts.tsv:(\d+):',e))});pending={rows[n-2]['receipt_id']:rows[n-2] for n in nums};hits={}
commits=['3deb0aa5a3878b80332728909b78f96bf1f83745','d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4','d9d3caa43162ad555bc9b6d0e18f6be628f99edc','3a06cf71d4f7d62a5e8d373c0af687610d4daf84','a3d301800c8203b9280f6b2643ff829671409812','981dc05ba1107551270a3ad3f05d25d1cedb414f','1209bce40ed63ce9882b3f33212520af29b0c653','afe9f2b85748cb128efae2f58e2c5e86e0b7b8d8','d87ca7881adb59d9269a7d08a58112b113168153']
for commit in commits:
 pairs=list(pending.items()); proc=subprocess.Popen(['git','--no-replace-objects','-C',str(root),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 for rid,row in pairs:
  proc.stdin.write((commit+':'+row['output_path']+'\n').encode());proc.stdin.flush();head=proc.stdout.readline();parts=head.rstrip(b'\n').split(b' ')
  if len(parts)!=3:continue
  n=int(parts[2]);h=hashlib.sha256();remaining=n
  while remaining:
   chunk=proc.stdout.read(min(remaining,1048576));h.update(chunk);remaining-=len(chunk)
  assert proc.stdout.read(1)==b'\n'
  if h.hexdigest().upper()==row['output_sha256']:
   hits[rid]={'commit':commit,'path':row['output_path'],'sha256':row['output_sha256'],'stage':row['stage'],'role':row['role']};pending.pop(rid)
 proc.stdin.close();assert proc.wait()==0
 print(commit[:12],'matched so far',len(hits),'of',len(nums),flush=True)
print('matched',len(hits),'remaining',len(pending),'matched stages',dict(collections.Counter(x['stage'] for x in hits.values())),'remaining stages',dict(collections.Counter(x['stage'] for x in pending.values())),flush=True)
for rid,row in pending.items():print('UNRESOLVED',rid,row['stage'],row['output_path'],row['output_sha256'],flush=True)
Path(__file__).with_name('missing-dossier-fixed-commit-hits.json').write_text(json.dumps({'hits':hits,'unresolved':pending},ensure_ascii=False,indent=2)+'\n')
