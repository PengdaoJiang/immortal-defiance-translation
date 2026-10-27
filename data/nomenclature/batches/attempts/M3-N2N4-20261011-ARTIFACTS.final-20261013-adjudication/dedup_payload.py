import json,sys
from review_reader import jd,CP,emit
fs=jd(CP+'input-locks.json')['files'];seen={}
def resolve(p):return fs[int(p)]['path'] if p.isdigit() else p
def key(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def collect(v,path):
    if isinstance(v,(dict,list)):
        seen[key(v)]=path
        for k,w in (v.items() if isinstance(v,dict) else enumerate(v)):collect(w,path+'/'+str(k))
def trim(v):
    if isinstance(v,(dict,list)) and key(v) in seen:return {'same_exact_payload':seen[key(v)]}
    if isinstance(v,dict):return {k:trim(w) for k,w in v.items()}
    if isinstance(v,list):return [trim(w) for w in v]
    return v
for p in sys.argv[2].split(','):collect(jd(resolve(p)),p)
x=jd(resolve(sys.argv[1]))
if len(sys.argv)>3:x=x[sys.argv[3]]
if isinstance(x,list):
    for i,y in enumerate(x):print(i);emit(trim(y))
else:emit(trim(x))
