import json,pathlib,hashlib,sys,re
R=pathlib.Path('.'); J=pathlib.Path(__file__).resolve().parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-OTHER.final-20261013.producer.json'; CP='data/nomenclature/batches/attempts/M3-N2N4-20261011-OTHER.final-20261013-counter'
def read(p):return p.read_text('utf-8-sig')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
P=json.loads(read(R/PP)); B=[json.loads(x) for x in read(R/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl').splitlines()]
def resolve(s):
 if s=='P':return R/PP
 if s=='C':return R/CP/'counter-review.json'
 if s.isdigit():
  x=B[int(s)]; p=R/x['original_path']
  if p.exists():assert sha(p)==x['sha256'];return p
  print('MISSING',s,x);raise ValueError(s)
 if '/' not in s:
  for x in P['attachments']:
   if x['formal_target_path'].endswith('/'+s):
    p=R/x['candidate_local_path'];assert sha(p)==x['sha256'];return p
 return R/s
def log(p,scope):
 with (J/'reading-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'path':p.relative_to(R).as_posix(),'sha256':sha(p),'display_scope':scope},ensure_ascii=False)+'\n')
def walk(x,ptr=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from walk(v,ptr+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from walk(v,ptr+'/'+str(i))
 else:yield ptr,x
if __name__=='__main__':
 mode=sys.argv[1]; p=resolve(sys.argv[2])
 if mode=='text':
  ls=read(p).splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
  print('FILE',p.relative_to(R),'TOTAL',len(ls),'READ',a,b)
  for i in range(a-1,min(b,len(ls))):print(str(i+1)+': '+ls[i])
  log(p,{'lines':[a,min(b,len(ls))]})
 elif mode=='make':
  d=[json.loads(x) for x in read(p).splitlines()] if p.suffix=='.jsonl' else json.loads(read(p));u=[];mapping=[];seen={}
  for ptr,v in walk(d):
   key=json.dumps(v,ensure_ascii=False)
   if key not in seen:seen[key]=len(u);u.append({'pointer':ptr,'value':v})
   mapping.append([ptr,seen[key]])
  dest=J/('view-'+hashlib.sha256(str(p).encode()).hexdigest()[:12]+'.json');dest.write_text(json.dumps({'source':p.relative_to(R).as_posix(),'sha256':sha(p),'unique':u,'mapping':mapping},ensure_ascii=False),encoding='utf-8')
  print(dest.name,'unique',len(u),'chars',sum(len(str(x['value'])) for x in u));print('path',p)
 elif mode=='view':
  dest=J/('view-'+hashlib.sha256(str(p).encode()).hexdigest()[:12]+'.json');d=json.loads(read(dest));a=int(sys.argv[3]);b=int(sys.argv[4]);print('FILE',p.relative_to(R),'TOTAL',len(d['unique']),'READ',a,b)
  for i in range(a,min(b,len(d['unique']))):
   x=d['unique'][i];v=x['value']
   if isinstance(v,str) and (re.fullmatch('[A-Fa-f0-9]{64}',v) or v.startswith(('build/','data/'))):continue
   print(str(i)+' '+x['pointer']+': '+str(v))
  log(p,{'exact_unique_values':[a,min(b,len(d['unique']))],'mapping':dest.name,'omitted_display':'hashes and repository paths checked mechanically; all other values displayed'})
