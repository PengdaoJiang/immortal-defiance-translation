import inspect_review as s
import json,re,pathlib,collections
out=s.JOB/'reading-views';out.mkdir(exist_ok=True)
templates={};metadata=[];dedups=[]
def scalar_view(v,p,context,parts):
 if isinstance(v,dict):
  for k,x in v.items():scalar_view(x,p+'/'+k,context,parts)
 elif isinstance(v,list):
  for n,x in enumerate(v):scalar_view(x,p+'/'+str(n),context,parts)
 elif isinstance(v,str):
  if not v:return
  if re.fullmatch(r'[A-F0-9]{64}',v) or v.startswith(('data/','build/','/root/')) or re.fullmatch(r'(?:RCP|REND|ENPR|ZHOR|DOS|TERM|NAME|NIE|NOM|ENT|FORM|ALIAS)-[\d;-]+',v):
   metadata.append([p,v]);return
  norm=v
  for a,b in context:
   if a:norm=norm.replace(a,b)
  if len(norm)>60:
   if norm not in templates:
    templates[norm]='T'+str(len(templates)+1);parts.append(p+' = '+templates[norm]+' '+norm)
   else:dedups.append([p,templates[norm],context])
  else:parts.append(p+' = '+v)
 elif v not in [None,False]:parts.append(p+' = '+str(v))
parts=[]
for n,i in enumerate(s.P['item_records']):
 x=i['exact_current_projection'];main=x['selection']['english_main'];zh=x['item']['zh_form'];kind=x['item']['kind'];iid=i['item_id']
 parts.append('\n### '+str(n)+' '+iid+' ZH='+zh+' MAIN='+main+' KIND='+kind)
 ctx=[(main,'{MAIN}'),(zh,'{ZH}'),(iid,'{ITEM}'),(kind,'{KIND}')]
 scalar_view(i,'/'+str(n),ctx,parts)
(out/'current-P.txt').write_text('\n'.join(parts),encoding='utf-8')
(out/'dedup-map.json').write_text(s.dump({'templates':{v:k for k,v in templates.items()},'omitted_exact_templates':dedups,'metadata':metadata}),encoding='utf-8')
for n in [4795,4796,779,782,791,4920,4921,4925,4926]:
 a=s.ARCH['files'][n];b=(s.ROOT/a['candidate_local_path']).read_bytes();assert s.sha(b)==a['sha256'];text=b.decode('utf-8-sig')
 known='\n'.join(s.read(s.ARCH['files'][j]['candidate_local_path']) for j in [605,4918,4919])
 pp=[];dm=[]
 for ln,line in enumerate(text.splitlines(),1):
  q=line.strip().removeprefix('> ').strip()
  if len(q)>35 and q in known:dm.append([ln,q])
  else:pp.append(str(ln)+': '+line)
 (out/('archive-'+str(n)+'.txt')).write_text('\n'.join(pp),encoding='utf-8')
 (out/('archive-'+str(n)+'.dedup.json')).write_text(s.dump(dm),encoding='utf-8')
 print(n,len(text),sum(len(x) for x in pp),'dedup-lines',len(dm))
print('P',sum(len(x) for x in parts),'templates',len(templates),'exact-repeats',len(dedups))
