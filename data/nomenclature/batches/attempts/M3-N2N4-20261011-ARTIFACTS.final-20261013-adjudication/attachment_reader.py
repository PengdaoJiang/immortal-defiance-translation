import json,sys,re
from review_reader import jd,read,emit,CP
fs=jd(CP+'input-locks.json')['files']
def resolve(p):return fs[int(p)]['path'] if p.isdigit() else p
known={}
def key(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def add(v,path):
    if isinstance(v,(dict,list)):
        if v:known[key(v)]=path
        for k,w in (v.items() if isinstance(v,dict) else enumerate(v)):add(w,path+'/'+str(k))
    elif isinstance(v,str) and len(v)>100:known[key(v)]=path
for i in (126,31,147,149,150,132,137,142):add(jd(resolve(str(i))),str(i))
texts=[]
for i in (36,47,48,49,50,51,5,3,12,14,28,32,35,108,120,122,123):
    s=read(fs[i]['path']);s='\n'.join(s.splitlines()[:639]) if i==51 else s
    texts.append((str(i),s))
def trim(v):
    if isinstance(v,(dict,list,str)) and key(v) in known:return {'exact_already_read':known[key(v)]}
    if isinstance(v,str) and len(v)>100:
        for p,t in texts:
            n=t.find(v)
            if n>=0:return {'exact_already_read_text':p,'character_offset':n,'characters':len(v)}
    if isinstance(v,dict):return {k:trim(w) for k,w in v.items() if not k.endswith('sha256')}
    if isinstance(v,list):return [trim(w) for w in v]
    return v
p=resolve(sys.argv[1]);s=read(p)
try:
    x=json.loads(s)
    if len(sys.argv)>2 and not sys.argv[2].isdigit():x=x[sys.argv[2]];a=0;b=len(x) if isinstance(x,list) else 1
    else:a=int(sys.argv[2]) if len(sys.argv)>2 else 0;b=int(sys.argv[3]) if len(sys.argv)>3 else len(x)
except json.JSONDecodeError:
    x=[json.loads(l) for l in s.splitlines()];a=int(sys.argv[2]) if len(sys.argv)>2 else 0;b=int(sys.argv[3]) if len(sys.argv)>3 else len(x)
if isinstance(x,list):
    for n in range(a,min(b,len(x))):print('RECORD',n);emit(trim(x[n]))
else:emit(trim(x))
