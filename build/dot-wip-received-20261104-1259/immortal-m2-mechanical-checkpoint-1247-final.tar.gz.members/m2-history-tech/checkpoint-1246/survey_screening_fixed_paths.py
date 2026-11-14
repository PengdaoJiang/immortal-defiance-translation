"""Mechanical screening evidence path/SHA survey at explicit project commits."""
import json,subprocess,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;root=H/'new-m1-fixture';ref=json.loads((root/'data/nomenclature/manifest.json').read_bytes())['screening_evidence'];raw=subprocess.check_output(['git','-C',str(root),'show','d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4:'+ref['path']]);document=json.loads(raw)
allrefs=[(kind,x) for kind,values in [('migration',document['tp_source_migration']['evidence']),('group',[x for group in document['dispositions'] for x in group['evidence']])] for x in values if isinstance(x,dict) and set(x)=={'path','sha256'}]
unique={(x['path'],x['sha256']):kind for kind,x in allrefs}; missing={(path,sha):kind for (path,sha),kind in unique.items() if not (root/path).exists()}; hits={}
commits=['d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4','d87ca7881adb59d9269a7d08a58112b113168153','981dc05ba1107551270a3ad3f05d25d1cedb414f','afe9f2b85748cb128efae2f58e2c5e86e0b7b8d8','3a06cf71d4f7d62a5e8d373c0af687610d4daf84','a3d301800c8203b9280f6b2643ff829671409812','d9d3caa43162ad555bc9b6d0e18f6be628f99edc']
for commit in commits:
 proc=subprocess.Popen(['git','--no-replace-objects','-C',str(root),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 for (path,sha),kind in list(missing.items()):
  proc.stdin.write((commit+':'+path+'\n').encode());proc.stdin.flush();head=proc.stdout.readline().rstrip(b'\n').split(b' ')
  if len(head)!=3:continue
  n=int(head[2]);digest=hashlib.sha256();remaining=n
  while remaining:
   chunk=proc.stdout.read(min(1048576,remaining));digest.update(chunk);remaining-=len(chunk)
  assert proc.stdout.read(1)==b'\n'
  if digest.hexdigest().upper()==sha:
   hits[path]={'sha256':sha,'commit':commit,'kind':kind};missing.pop((path,sha))
 proc.stdin.close();assert proc.wait()==0
 print(commit[:12],'same-path exact',len(hits),'remaining',len(missing),flush=True)
out={'hits':hits,'unresolved':[{'path':path,'sha256':sha,'kind':kind} for (path,sha),kind in missing.items()]};(H/'screening-fixed-path-survey.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('results only exact named paths, no semantic substitution or acceptance',flush=True)
