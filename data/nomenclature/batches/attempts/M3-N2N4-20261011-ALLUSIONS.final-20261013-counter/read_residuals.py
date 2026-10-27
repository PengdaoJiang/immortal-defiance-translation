import inspect_review as s
import json,re,collections
out=s.JOB/'reading-views'
known_ids=[605,4918,4919,777,779,4794,4795,4797,4798,4921,4925,4926,1264,1265,1266,1267]
known='\n'.join(s.read(s.ARCH['files'][i]['candidate_local_path']) for i in known_ids)
seen={};audit=[]
def metadata(v):
 return bool(re.fullmatch(r'[A-Fa-f0-9]{64}',v) or v.startswith(('data/','build/','/root/')) or re.fullmatch(r'(?:RCP|REND|ENPR|ZHOR|DOS|TERM|NAME|NIE|NOM|ENT|FORM|ALIAS|SU|PT)-[\d;P-]+',v))
def visit(v,p,parts):
 if isinstance(v,dict):
  for k,x in v.items():visit(x,p+'/'+k,parts)
 elif isinstance(v,list):
  for n,x in enumerate(v):visit(x,p+'/'+str(n),parts)
 elif isinstance(v,str) and v:
  if metadata(v):audit.append([p,'metadata',v]);return
  if len(v)>15 and v in known:audit.append([p,'exact-substring-in-read-chain',v]);return
  if v in seen:audit.append([p,'exact-repeat-of',seen[v]]);return
  seen[v]=p;parts.append(p+' '+v)
for fn in ['actual-use-current.jsonl','exact-P-promotion-representations.jsonl','current-P-use-carrier-operations.jsonl','shared-package-bounded-records.jsonl','shared-additional-source-records.jsonl']:
 rows=s.lines(s.attachment(fn));parts=[]
 for n,row in enumerate(rows):
  pp=[];visit(row,fn+':'+str(n+1),pp)
  if pp:parts+=['\nRECORD '+str(n+1)]+pp
 text='\n'.join(parts);(out/('residual-'+fn+'.txt')).write_text(text,encoding='utf-8')
 print(fn,len(rows),len(text))
(out/'residual-audit.json').write_text(s.dump(audit),encoding='utf-8')
for aid in [4796,782,791,4920]:
 text=(out/('archive-'+str(aid)+'.txt')).read_text(encoding='utf-8');parts=[]
 for line in text.splitlines():
  k,_,v=line.partition(': ')
  if len(v)>15 and v in known:audit.append([str(aid)+':'+k,'known',v]);continue
  if v and v in seen:audit.append([str(aid)+':'+k,'repeat',seen[v]]);continue
  if v:seen[v]=str(aid)+':'+k
  parts.append(line)
 (out/('residual-archive-'+str(aid)+'.txt')).write_text('\n'.join(parts),encoding='utf-8')
 print('archive',aid,sum(map(len,parts)))
(out/'residual-audit.json').write_text(s.dump(audit),encoding='utf-8')
