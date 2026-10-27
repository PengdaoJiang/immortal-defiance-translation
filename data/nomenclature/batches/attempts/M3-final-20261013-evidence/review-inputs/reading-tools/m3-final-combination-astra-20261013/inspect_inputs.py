import sys,json,re,hashlib
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
ALIASES={
 'tc':'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02',
 'tp':'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07',
 'th':'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02',
 'pp':'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06',
 'ph':'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01',
 'pc':'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02',
 '80p':'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02',
 '80n':'build/cli-construction/m3-reviewed-representation-20261007-n/job-03',
 '80c':'build/cli-construction/m3-resume-review-rework-20261007-ax/job-04',
 '79p':'build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01',
 '79n':'build/cli-construction/m3-reviewed-representation-20261007-n/job-02',
 '79c':'build/cli-construction/m3-ready-independent-counters-20261007-bf/job-03',
 'wp':'build/cli-construction/m3-bounded-closeout-20261007-bg/job-01',
 'wc':'build/cli-construction/m3-final-clause-counters-20261007-bi/job-01',
 'wx':'build/cli-construction/m3-resume-review-rework-20261007-ax/job-01',
 'wa':'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01',
 'wd':'build/cli-construction/m3-ready-literary-closures-20261007-bd/job-01',
}
def path(s):
 a,_,b=s.partition('/')
 return ROOT/(ALIASES[a]+'/'+b if a in ALIASES else s)
def log(p,mode,detail):
 with (JOB/'read-events.jsonl').open('a',encoding='utf-8') as f:
  f.write(json.dumps(dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest().upper(),mode=mode,detail=detail),ensure_ascii=False)+'\n')
def walk(x,p=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from walk(v,p+'/'+str(k).replace('~','~0').replace('/','~1'))
 elif isinstance(x,list):
  for k,v in enumerate(x):yield from walk(v,p+'/'+str(k))
 else:yield p,x
if __name__=='__main__':
 mode,s,*args=sys.argv[1:];p=path(s)
 if mode=='ls':
  for x in p.iterdir():print(x.name,x.stat().st_size)
 elif mode in ('read','match'):
  lines=p.read_text(encoding='utf-8-sig').splitlines()
  if mode=='read':
   a,b=(map(int,args) if args else (1,len(lines))); selected=list(range(a-1,min(b,len(lines))))
  else:selected=[i for i,l in enumerate(lines) if re.search(args[0],l)]
  log(p,mode,args)
  for i in selected:print(f'{i+1}: {lines[i]}')
 elif mode=='json':
  x=json.loads(p.read_text(encoding='utf-8-sig'));log(p,mode,args)
  for k,v in walk(x):
   if re.search(args[0],str(v)):print(k,json.dumps(v,ensure_ascii=False))
 elif mode=='locks':
  x=json.loads(p.read_text(encoding='utf-8-sig'));log(p,mode,[]);bad=[];n=0
  def check(v):
   global n
   if isinstance(v,dict):
    if 'path' in v and 'sha256' in v and isinstance(v['path'],str):
     q=ROOT/v['path']
     if not q.is_file():q=p.parent/v['path']
     if q.is_file():
      n+=1;h=hashlib.sha256(q.read_bytes()).hexdigest().upper()
      if h!=v['sha256']:bad.append([v['path'],v['sha256'],h])
    for w in v.values():check(w)
   elif isinstance(v,list):
    for w in v:check(w)
  check(x);print(json.dumps(dict(path=s,sha256=hashlib.sha256(p.read_bytes()).hexdigest().upper(),refs=n,bad=bad),ensure_ascii=False))
 elif mode=='source':
  allp=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
  unit,start,end=map(int,s.split(':'));sel=[r for r in allp if r['source_unit_id']==f'SU-{unit:06d}' and start<=r['ordinal']<=end]
  log(ROOT/'build/manifests/paragraphs.jsonl','source',[s])
  for r in sel:print(r['paragraph_id'],r['zh_critical'])
