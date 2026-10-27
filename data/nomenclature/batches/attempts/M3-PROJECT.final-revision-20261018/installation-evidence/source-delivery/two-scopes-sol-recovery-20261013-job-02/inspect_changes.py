from recovery_audit import *
d=obj(OLD/'audit/all-current-differences.json')
groups=collections.defaultdict(list)
for r in d:groups[tuple(r['packages'])+(r['json_pointer'],)].append(r)
print('TOTAL',len(d),'groups',len(groups))
for k,v in groups.items():print(k,len(v),'sample',json.dumps({a:v[0][a] for a in ('linked_item_ids','before','after')},ensure_ascii=False)[:450])
finish()
