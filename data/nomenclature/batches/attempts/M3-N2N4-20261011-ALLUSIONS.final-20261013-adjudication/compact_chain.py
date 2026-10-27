import inspect_a as s
import re,json
J=s.J;C=s.C
ids=[605,4918,4919,777,779,4794,4795,4797,4798,4921,4925,4926,1264,1265,1266,1267]
known='\n'.join(s.resolve(str(i)).read_text(encoding='utf-8-sig') for i in ids)
for f in ['residual-archive-4920.short.txt','last-residual-4796.txt','last-residual-791.txt','residual-archive-782.short.txt','structured-chain-residual.txt']:
 known+='\n'+(C/'reading-views'/f).read_text(encoding='utf-8')
known+='\n'+(C/'item-opinions.md').read_text(encoding='utf-8')
seen={};out=[];audit=[]
for aid in [4922,4923,4924,4920,4796,782,791]:
 for n,line in enumerate(s.resolve(str(aid)).read_text(encoding='utf-8-sig').splitlines()):
  raw=line;ln=f'{aid}:{n+1}'
  chunks=re.split(r'\s*\|\s*',line) if line.startswith('|') else [re.sub(r'^>\s*','',line)]
  remaining=[]
  for k,v in enumerate(chunks):
   if not v.strip():continue
   if v in known:audit.append([ln,k,'read-fragment',v]);continue
   if v in seen:audit.append([ln,k,'exact-repeat',seen[v]]);continue
   seen[v]=[ln,k];remaining.append(str(k)+'='+v)
  if remaining:out.append(ln+' '+' | '.join(remaining))
  audit.append([ln,'original',raw])
(J/'chain-fragments-view.txt').write_text('\n'.join(out),encoding='utf-8')
(J/'chain-fragments-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(len(out),sum(map(len,out)))
