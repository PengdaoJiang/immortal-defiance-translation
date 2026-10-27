import sys,json
sys.dont_write_bytecode=True
import compact_reader as c
# Render an already lossless exact-interned view; repeated text references are
# a reading reuse, not a literary summary or approval. Full source remains locked.
def squeeze(v):
 if isinstance(v,dict):return {k:squeeze(w) for k,w in v.items() if not(isinstance(w,str) and w.startswith('@')) and k not in ('candidates',)}
 if isinstance(v,list):return [squeeze(x) for x in v]
 return v
for x in c.vs[int(sys.argv[1]):int(sys.argv[2])]:
 z=squeeze(x);z['candidates']=x.get('candidates',[])
 z['candidate_reasoning']=[squeeze(y) for y in x.get('candidate_reasoning',[]) if not(isinstance(y['value'],str) and y['value'].startswith('@'))]
 print(json.dumps(z,ensure_ascii=False,separators=(',',':')))
