import inspect_a as s
import json,re,hashlib,pathlib
J=s.J; R=s.R; C=s.C; P=s.P
def dump(x):return json.dumps(x,ensure_ascii=False,indent=2)
def flat(x,p=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from flat(v,p+'/'+k)
 elif isinstance(x,list):
  for k,v in enumerate(x):yield from flat(v,p+'/'+str(k))
 else:yield p,x
seen={}; sections=[]; selection=[]
for n,i in enumerate(P['item_records']):
 x=i['exact_current_projection'];ctx={}
 def reg(v,t):
  if v and v not in ctx:ctx[v]=t
 for v,t in [(x['selection']['english_main'],'MAIN'),(x['item']['zh_form'],'ZH'),(x['item']['kind'],'KIND'),(i['item_id'],'ITEM'),(x['item']['context_anchor'],'ANCHOR')]:reg(v,t)
 for k,c in enumerate(x['rendering_candidates']):reg(c['english_form'],'E'+str(k))
 for k,c in enumerate(x['promotion']['owner_rows']):reg(c.get('en_preferred'),'OWNER'+str(k));reg(c.get('pinyin'),'PIN'+str(k))
 for c in x['rendering_candidates']:
  m=re.search("; '([^']+)' remains a recall control",c.get('phonology_review',''))
  if m:reg(m[1],'RECALL')
 lines=['\nITEM '+str(n)+' '+i['item_id']+' '+dump({v:k for k,v in ctx.items()}).replace('\n','')]
 for p,v in flat(i):
  if v in [None,'',False] or isinstance(v,(int,float,bool)):continue
  if re.fullmatch(r'[A-F0-9]{64}',v) or v.startswith(('data/','build/','/root/')) or re.fullmatch(r'(?:RCP|REND|ENPR|ZHOR|DOS|TERM|NAME|NIE|NOM|ENT|FORM|ALIAS)-[\d;-]+',v):continue
  norm=v
  for value,t in sorted(ctx.items(),key=lambda t:-len(t[0])):norm=norm.replace(value,'{'+t+'}')
  if norm not in seen:
   seen[norm]=[n,p];lines.append(p.replace('/exact_current_projection','').replace('/rendering_candidates','/REND').replace('/promotion/owner_rows','/OWNER').replace('/english_precedents','/ENPR')+' '+norm)
 sections.append('\n'.join(lines))
 c=next(c for c in x['rendering_candidates'] if c['rendering_id']==i['selected_rendering_id'])
 selection.append(' | '.join([str(n),i['item_id'],x['item']['zh_form'],x['selection']['english_main'],i['selected_rendering_id'],c['strategy'],i['n4_system_review']['canonical_owner_id'],','.join(o.get('en_preferred','') for o in x['promotion']['owner_rows'])]))
assert sections==s.js(C/'reading-views/current-sections.json')
for n in range(9):assert (C/f'reading-views/current-{n:02}.txt').read_text(encoding='utf-8')==''.join(t+'\n' for t in sections[n*20:n*20+20])
(J/'selections-view.txt').write_text('\n'.join(selection),encoding='utf-8')
# Every substantive scalar in the exact P is visible through the verified template view.
# Full original sources already read are the exact-substring base, never a paraphrase base.
known_ids=[605,4918,4919,777,779,4794,4795,4797,4798,4921,4925,4926,1264,1265,1266,1267]
known_paths=[s.resolve(str(i)) for i in known_ids]+[C/'item-opinions.md',C/'review.md',C/'current-field-findings.json']+[s.resolve('l:'+str(i)) for i in range(66,72)]
known='\n'.join(p.read_text(encoding='utf-8-sig') for p in known_paths)+'\n'+'\n'.join(v for p,v in flat(P) if isinstance(v,str))
audit=[]; unique={}; parts=[]
def add(v,p):
 if not isinstance(v,str) or not v.strip():return
 if len(v)>10 and v in known:audit.append([p,'exact-substring-read',v]);return
 if re.fullmatch(r'[A-Fa-f0-9]{64}',v) or v.startswith(('data/','build/','/root/')) or re.fullmatch(r'(?:RCP|REND|ENPR|ZHOR|DOS|TERM|NAME|NIE|NOM|ENT|FORM|ALIAS|SU|PT)-[\d;P-]+',v):audit.append([p,'binding-metadata',v]);return
 if v in unique:audit.append([p,'exact-repeat',unique[v]]);return
 unique[v]=p;parts.append(p+' '+v)
def write(name):
 (J/name).write_text('\n'.join(parts),encoding='utf-8');print(name,len(parts),sum(map(len,parts)));parts.clear()
for aid in [4922,4923,4924,4920,4796,782,791]:
 for n,v in enumerate(s.resolve(str(aid)).read_text(encoding='utf-8-sig').splitlines()):add(v,str(aid)+':'+str(n+1))
write('chain-residual-own.txt')
for aid in [785,1531,4928]:
 for p,v in flat(s.js(s.resolve(str(aid)))):add(v,str(aid)+p)
write('structured-chain-own.txt')
for idx in [21,22,23,24,25,26,28,29,33,37,38]:
 rows=[json.loads(t) for t in s.resolve('l:'+str(idx)).read_text(encoding='utf-8-sig').splitlines() if t.strip()]
 for n,row in enumerate(rows):
  for p,v in flat(row):add(v,'l'+str(idx)+':'+str(n+1)+p)
 write('attachment-'+str(idx)+'-own.txt')
(J/'reading-dedup-audit.json').write_text(dump({'template_reproduction':True,'base_paths':[str(p) for p in known_paths],'entries':audit,'unique_strings':unique,'limits':'Exact scalar/line matching only; bindings are retained separately. This is a mechanical coverage record, not evidence of literary reading.'}),encoding='utf-8')
print('template reproduced all174; attachment unique and metadata association kept')
