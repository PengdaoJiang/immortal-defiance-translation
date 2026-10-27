import json,sys
from review_reader import jd,CP,emit
fs=jd(CP+'input-locks.json')['files']
p=sys.argv[1];p=fs[int(p)]['path'] if p.isdigit() else p
x=jd(p)
if len(sys.argv)==2:
    print([(k,len(v) if isinstance(v,(list,dict)) else v) for k,v in x.items()]);sys.exit()
k=sys.argv[2];y=x[k]
if isinstance(y,list):
    a=int(sys.argv[3]) if len(sys.argv)>3 else 0;b=int(sys.argv[4]) if len(sys.argv)>4 else len(y)
    for i in range(a,min(b,len(y))):print(i);emit(y[i])
else:emit(y)
