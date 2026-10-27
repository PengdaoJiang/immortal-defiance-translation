import audit_reader as a,json,pathlib,re
b='data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-20261013/'
m=json.loads(a.read(b+'persons-local-necessary-archive-manifest.json'))
rows={};refs=[]
for f in m['files']:
 p=f['original_path']
 if p.endswith('source-evidence.json'):
  d=json.loads(a.read(p))
  def walk(x,ptr=''):
   if isinstance(x,dict):
    if 'paragraph_id' in x and 'zh_critical' in x:
     key=(x['paragraph_id'],x['zh_critical']);rows.setdefault(key,[]).append([p,ptr,x.get('critical_sha256')]);return
    for k,v in x.items():walk(v,ptr+'/'+k)
   elif isinstance(x,list):
    for i,v in enumerate(x):walk(v,ptr+'/'+str(i))
  walk(d)
a.write('local-source-paragraphs.json',[{'paragraph_id':k[0],'zh_critical':k[1],'locations':v} for k,v in rows.items()])
ordered=sorted(rows)
for j in range(0,len(ordered),45):
 (a.JOB/f'local-source-{j//45}.txt').write_text('\n'.join(k[0]+' '+k[1] for k in ordered[j:j+45]),encoding='utf-8')
print('unique paragraphs',len(rows),'chars',sum(len(k[1]) for k in rows))
known='\n'.join((a.JOB/n).read_text('utf-8') for n in ['asset-unique-long-text.json','asset-short-values.json'])
paths=[x['original_path'] for x in m['files'] if x['original_path'].endswith(('old-new-payload.json','precise-delta.json'))]
out=[];seen={};links=[]
def walk(x,ptr):
 if isinstance(x,dict):
  for k,v in x.items():walk(v,ptr+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,ptr+'/'+str(i))
 elif isinstance(x,str) and len(x)>40 and not x.startswith(('build/','data/')) and not re.fullmatch('[a-fA-F0-9]{64}',x):
  if x in seen:links.append([ptr,seen[x]])
  elif x in known:links.append([ptr,'exact in already read attachment values'])
  else:out.append([ptr,x])
  seen[x]=ptr
for p in paths:walk(json.loads(a.read(p)),p)
a.write('local-payload-nonduplicate.json',out);a.write('local-payload-inheritance.json',links)
pages=[];buf=''
for ptr,x in out:
 s=ptr+'\n'+x+'\n'
 if len(buf)+len(s)>10000 and buf:pages.append(buf);buf=''
 buf+=s
if buf:pages.append(buf)
for i,s in enumerate(pages):(a.JOB/f'local-payload-{i}.txt').write_text(s,encoding='utf-8')
print('payload unique',len(out),'pages',len(pages),'chars',sum(map(len,pages)))
