from pathlib import Path
import json, sys, hashlib, re, csv
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013-counter'
PP=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json'
def read(p): return Path(p).read_text(encoding='utf-8-sig')
def obj(p): return json.loads(read(p))
def lines(p): return [json.loads(s) for s in read(p).splitlines() if s]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def log(mode,detail):
 with (JOB/'reading-events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'mode':mode,**detail},ensure_ascii=False)+'\n')
def walk(v,p=''):
 if isinstance(v,dict):
  for k,x in v.items(): yield from walk(x,p+'/'+k)
 elif isinstance(v,list):
  for k,x in enumerate(v):yield from walk(x,p+'/'+str(k))
 else:yield p,v
P=obj(PP)
docs=obj(C/'reading-boundary.json')['full_text_documents']
mode=sys.argv[1]
if mode=='doc':
 n=int(sys.argv[2]); start=int(sys.argv[3]) if len(sys.argv)>3 else 1; end=int(sys.argv[4]) if len(sys.argv)>4 else 999999
 d=docs[n]; path=ROOT/d['path']; ss=read(path).splitlines(); end=min(end,len(ss))
 assert sha(path)==d['sha256']
 print('DOCUMENT',n,d['path'],f'LINES {start}-{end}/{len(ss)}')
 for i in range(start-1,end):print(f'{i+1}: {ss[i]}')
 log(mode,{'path':d['path'],'sha256':sha(path),'start':start,'end':end})
elif mode=='norm':
 a,b=map(int,sys.argv[2:4]); rr=lines(C/'normalized-items.jsonl')
 for x in rr[a:b]:
  print('\nITEM',x['index'],x['item'],x['zh'],x['main'],x['selected'],x['owner']);print('VARIABLES',x['substitutions']);print('CANDIDATES',x['candidates'])
  for path,n,z in x['novel']:print(n,path.replace('/exact_current_projection/','/'),z)
  print('REUSED',','.join(sorted(set(n for _,n in x['references'])-set(n for _,n,_ in x['novel']),key=lambda n:int(n[1:]))))
  cr=obj(C/'counter-review.json')['item_reviews'][x['index']]
  print('CURRENT C:',cr['reason'],'NEW:',cr['new_choice_disposition'])
 log(mode,{'start':a,'end_exclusive':b,'source':str(C/'normalized-items.jsonl'),'C':'counter-review.json'})
elif mode=='units':
 a,b=map(int,sys.argv[2:4])
 for x in lines(C/'exact-text-units.jsonl')[a:b]:print(x['id'],x['first'],x['text'])
 log(mode,{'start':a,'end_exclusive':b,'source':'exact-text-units.jsonl'})
elif mode=='remaining':
 a,b=map(int,sys.argv[2:4])
 for x in obj(C/'remaining-chain-texts.json')['unseen'][a:b]:print(x['id'],x['path'],x['pointer'],x['text'])
 log(mode,{'start':a,'end_exclusive':b,'source':'remaining-chain-texts.json'})
elif mode=='verify':
 out=[]
 for x in obj(C/'input-locks.json')['files']:
  p=ROOT/x['resolved_path']; actual=sha(p);out.append({'path':p.relative_to(ROOT).as_posix(),'sha256':actual,'expected_sha256':x['sha256'],'matches':actual==x['sha256']})
 for p in C.iterdir():
  if p.is_file():out.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'purpose':'exact C archive'})
 (JOB/'input-locks.json').write_text(json.dumps({'files':out},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 # Reproduce C navigation dictionary from exact P; source paths and substitutions preserved.
 seen={};regen=[]
 for i,x in enumerate(P['item_records']):
  p=x['exact_current_projection'];sel=p['selection'];it=p['item'];subs=[(sel['english_main'],'{MAIN}'),(it['zh_form'],'{ZH}')]
  for cand in p['rendering_candidates']:
   for pattern,tag in [(r"atonal pinyin '([^']+)'",'CONTROL'),(r"root '([^']+)'",'ROOT'),(r"boundary '([^']+)' \+ '([^']+)'",None)]:
    m=re.search(pattern,cand.get('phonology_review','')+' '+cand.get('semantic_review','')+' '+cand.get('morphology_review',''))
    if m:
     if tag:subs.append((m[1],'{'+tag+'}'))
     else:subs.extend([(m[1],'{ROOT}'),(m[2],'{HEAD}')])
  subs=sorted(set(subs),key=lambda z:-len(z[0])); recorded=lines(C/'normalized-items.jsonl')[i]['substitutions']; assert set(subs)==set(map(tuple,recorded));subs=recorded;novel=[];refs=[]
  for path,v in walk(x):
   if not isinstance(v,str) or not v or re.fullmatch('[A-Fa-f0-9]{64}',v):continue
   if len(v.split())==1 and ('/' in v or '\\' in v):continue
   if len(v)<40 and not any('\u4e00'<=c<='\u9fff' for c in v):continue
   z=v
   for old,new in subs:z=z.replace(old,new)
   if z not in seen:seen[z]='N'+str(len(seen));novel.append([path,seen[z],z])
   refs.append([path,seen[z]])
  regen.append({'index':i,'item':x['item_id'],'zh':it['zh_form'],'main':sel['english_main'],'selected':sel['rendering_id'],'owner':p['promotion']['owner_id'],'substitutions':[list(s) for s in subs],'candidates':[[c['rendering_id'],c['english_form'],c['strategy'],c['status']] for c in p['rendering_candidates']],'novel':novel,'references':refs})
 expected=lines(C/'normalized-items.jsonl')
 # Equal-length substitutions have an arbitrary set order; compare their sets separately.
 bad=[]
 for i,(a,b) in enumerate(zip(regen,expected)):
  if set(map(tuple,a.pop('substitutions')))!=set(map(tuple,b.pop('substitutions'))) or a!=b:bad.append(i)
 print('INPUT DRIFT', [x['path'] for x in out if x.get('matches') is False]);print('NORMALIZED DIFFERENCES',bad)
 print('P',sha(PP),'C',sha(C/'counter-review.json'),'C-lock',sha(C/'output-locks.json'))
 (JOB/'navigation-verification.json').write_text(json.dumps({'input_drift':[x for x in out if x.get('matches') is False],'normalized_differences':bad,'scope':248,'limit':'Mechanical navigation validation; does not establish reading or literary disposition.'},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
