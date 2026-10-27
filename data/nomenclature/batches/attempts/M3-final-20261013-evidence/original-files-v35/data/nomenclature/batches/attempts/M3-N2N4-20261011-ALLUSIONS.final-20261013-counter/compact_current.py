import inspect_review as s
import json,re
out=s.JOB/'reading-views'
seen={};repeats=[];sections=[]
def flatten(o,p=''):
 if isinstance(o,dict):
  for k,v in o.items():yield from flatten(v,p+'/'+k)
 elif isinstance(o,list):
  for n,v in enumerate(o):yield from flatten(v,p+'/'+str(n))
 else:yield p,o
for n,i in enumerate(s.P['item_records']):
 x=i['exact_current_projection'];row=x['item'];main=x['selection']['english_main'];ctx={}
 def reg(value,token):
  if value and value not in ctx:ctx[value]=token
 reg(main,'MAIN');reg(row['zh_form'],'ZH');reg(row['kind'],'KIND');reg(i['item_id'],'ITEM');reg(row['context_anchor'],'ANCHOR')
 for j,c in enumerate(x['rendering_candidates']):reg(c['english_form'],'E'+str(j))
 for j,owner in enumerate(x['promotion']['owner_rows']):
  reg(owner.get('en_preferred'),'OWNER'+str(j));reg(owner.get('pinyin'),'PIN'+str(j))
 # Exact quoted recall pinyin varies by item and is made visible in context.
 for c in x['rendering_candidates']:
  m=re.search("; '([^']+)' remains a recall control",c.get('phonology_review',''))
  if m:reg(m[1],'RECALL')
 pp=['\nITEM '+str(n)+' '+i['item_id']+' '+s.dump({v:k for k,v in ctx.items()}).replace('\n','')]
 for path,v in flatten(i):
  if v in [None,'',False] or isinstance(v,(int,float,bool)):continue
  if re.fullmatch(r'[A-F0-9]{64}',v) or v.startswith(('data/','build/','/root/')) or re.fullmatch(r'(?:RCP|REND|ENPR|ZHOR|DOS|TERM|NAME|NIE|NOM|ENT|FORM|ALIAS)-[\d;-]+',v):continue
  norm=v
  for value,token in sorted(ctx.items(),key=lambda t:-len(t[0])):norm=norm.replace(value,'{'+token+'}')
  key=path.rsplit('/',1)[-1]
  # All repetitions of the exact same text/template are mapped losslessly.
  if norm in seen:repeats.append([n,path,seen[norm],ctx]);continue
  seen[norm]=[n,path];pp.append(path.replace('/exact_current_projection','').replace('/rendering_candidates','/REND').replace('/promotion/owner_rows','/OWNER').replace('/english_precedents','/ENPR')+' '+norm)
 sections.append('\n'.join(pp))
 (out/('current-'+str(n//20).zfill(2)+'.txt')).open('a',encoding='utf-8').write('\n'.join(pp)+'\n')
(out/'current-sections.json').write_text(s.dump(sections),encoding='utf-8')
(out/'compact-current-dedup.json').write_text(s.dump(repeats),encoding='utf-8')
print('sections',len(sections),'chars',sum(map(len,sections)))
