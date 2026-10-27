import json,sys
p='surface-candidates.jsonl'
start=int(sys.argv[1]) if len(sys.argv)>1 else 0
limit=int(sys.argv[2]) if len(sys.argv)>2 else 50
with open(p,encoding='utf-8') as f:
 rows=[json.loads(s) for s in f]
for n,x in enumerate(rows[start:start+limit],start+1):
 hits=';'.join(f"{h['item_id']}:{h['surface']}@{h['start']}" for h in x['hits'])
 print(f"{n:04d}\t{x['paragraph_id']}\t{hits}\t{x['zh_critical']}")
print(f"\nRANGE {start+1}-{min(start+limit,len(rows))} / {len(rows)}")
