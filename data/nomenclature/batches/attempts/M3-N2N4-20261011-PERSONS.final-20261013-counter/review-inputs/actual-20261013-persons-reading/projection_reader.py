import audit_reader as a,json,re,pathlib
known='\n'.join(p.read_text('utf-8-sig') for p in (a.ROOT/'data/nomenclature/batches/attempts/M3-persons-20261007-complete').glob('*.md'))
known+='\n'+'\n'.join(p.read_text('utf-8-sig') for p in (a.JOB/'compact-pages').glob('00[0-4].txt'))
known+='\n'+'\n'.join(p.read_text('utf-8-sig') for p in a.JOB.glob('current-table-*.jsonl'))
known+='\n'+'\n'.join(t for p,t in json.loads((a.JOB/'asset-unique-long-text.json').read_text('utf-8')))
known+='\n'+'\n'.join(t for p,t in json.loads((a.JOB/'asset-short-values.json').read_text('utf-8')))
seen={};out=[];mapped=[]
def w(v,p,k,subs):
 if isinstance(v,dict):
  for z,t in v.items():w(t,p+'/'+z,z,subs)
 elif isinstance(v,list):
  for i,t in enumerate(v):w(t,p+'/'+str(i),k,subs)
 elif isinstance(v,str) and v:
  if v in known:mapped.append([p,'read exact substring']);return
  if re.fullmatch(r'[A-Fa-f0-9]{64}',v) or v.startswith(('build/','data/','docs/','/root/','https://')):return
  norm=v
  for original,symbol in subs:norm=norm.replace(original,symbol)
  if norm in seen:mapped.append([p,'template',seen[norm],subs]);return
  seen[norm]=p;out.append([p,norm])
for i,z in enumerate(a.P['item_records']):
 p=z['exact_current_projection']; params=[(p['item']['item_id'],'{ITEM}'),(p['item']['zh_form'],'{ZH}'),(p['item']['context_anchor'],'{ANCHOR}'),(p['item']['kind'],'{KIND}')]
 params += [(c['english_form'],'{C'+str(j)+'}') for j,c in enumerate(p['rendering_candidates'])]
 params.sort(key=lambda x:len(x[0]),reverse=True)
 w(p,f'P/item_records/{i}/exact_current_projection','root',params)
a.write('projection-template-map.json',mapped);a.write('projection-new-values.json',out)
b='';pages=[]
for i,(p,t) in enumerate(out):
 s=str(i)+' item'+p.split('/')[2]+' '+p.split('/')[-1]+'='+t+'\n'
 if len(b)+len(s)>14000 and b:pages.append(b);b=''
 b+=s
if b:pages.append(b)
for i,t in enumerate(pages):(a.JOB/f'projection-new-{i}.txt').write_text(t,encoding='utf-8')
print(len(out),'values',len(pages),'pages')
