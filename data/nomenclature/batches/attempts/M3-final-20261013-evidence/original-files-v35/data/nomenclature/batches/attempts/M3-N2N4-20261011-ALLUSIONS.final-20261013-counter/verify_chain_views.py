import inspect_review as s
import re,json
out=s.JOB/'reading-views'
known='\n'.join(s.read(s.ARCH['files'][i]['candidate_local_path']) for i in [605,4918,4919,777,779,4794,4795,4797,4798,4921,4925,4926,1264,1265,1266,1267])
uses=s.lines(s.attachment('actual-use-current.jsonl'))
leaves=[]
def walk(v):
 if isinstance(v,dict):
  for x in v.values():walk(x)
 elif isinstance(v,list):
  for x in v:walk(x)
 elif isinstance(v,str):leaves.append(v)
for u in uses:walk(u)
known+='\n'+'\n'.join(leaves)
audit=[]
for aid in [4796,791]:
 src=s.read(s.ARCH['files'][aid]['candidate_local_path']);rem=[]
 for ln,line in enumerate(src.splitlines(),1):
  t=line.strip().removeprefix('> ').strip()
  if not t or re.match(r'^#+ U\d+',t) or re.match(r'^完整行UTF-8 SHA-256：',t):audit.append([aid,ln,'structural',line]);continue
  probe=re.sub(r'^C NOM-\d+（[^）]+）：','',t)
  if len(probe)>12 and probe in known:audit.append([aid,ln,'exact text in read chain or current348',line]);continue
  if t.startswith('A处分：'):
   a=t.removeprefix('A处分：').split('。理由：')[0]
   if a in known:audit.append([aid,ln,'exact disposition, group mapping separately retained',line]);continue
  if t in [x[3] for x in audit]:audit.append([aid,ln,'exact repeat',line]);continue
  rem.append(str(ln)+': '+line);audit.append([aid,ln,'shown residual',line])
 (out/('last-residual-'+str(aid)+'.txt')).write_text('\n'.join(rem),encoding='utf-8')
 print(aid,len(src.splitlines()),len('\n'.join(rem)))
(out/'last-chain-view-audit.json').write_text(s.dump(audit),encoding='utf-8')
