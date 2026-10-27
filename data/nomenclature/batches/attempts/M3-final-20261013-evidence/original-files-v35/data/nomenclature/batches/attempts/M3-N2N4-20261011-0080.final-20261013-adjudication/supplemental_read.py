from read_view import *
from review_tools import ARCH
def dedup(v,seen=None):
    if seen is None: seen={}
    if isinstance(v,dict):return {k:dedup(x,seen) for k,x in v.items()}
    if isinstance(v,list):return [dedup(x,seen) for x in v]
    if isinstance(v,str) and len(v)>85:
        if v in seen:return '[exact repeated text '+str(seen[v])+']'
        seen[v]=len(seen)+1
    return v
mode=sys.argv[1]
if mode=='findings':
    f=json.loads((CBASE/'findings.json').read_text('utf-8-sig'))
    print(dump(dedup(f)))
elif mode=='titles':
    u=asset('actual-use-current.jsonl')[2:25]
    seen={}
    for x in u:
        p=x['current_projection']['payload']
        p={k:v for k,v in p.items() if k not in ['P_after_field_as_locked']}
        p['P_record']={k:v for k,v in p['P_record'].items() if k!='old'}
        print(dump(dedup(p,seen)))
elif mode=='source':
    led=json.loads((CBASE/'reading-ledger.json').read_text('utf-8-sig'))
    anchors=set(re.findall(r'SU-\d{6}-P\d{4}',dump(led)))
    rows=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines()]
    rows=[r for r in rows if r.get('paragraph_id') in anchors]
    for r in rows[int(sys.argv[2]):int(sys.argv[3])]:print(r['paragraph_id'],r['zh_critical'])
elif mode=='shared':
    rows=asset('shared-package-bounded-records.jsonl')+asset('shared-additional-source-records.jsonl')
    def prune(v):
        if isinstance(v,dict):return {k:prune(x) for k,x in v.items() if not re.search('sha256|path|old|source_line_exact|materialized_source_payload|full_locked_handoff_record|aggregate_correspondences',k)}
        if isinstance(v,list):return [prune(x) for x in v]
        return v
    seen={}
    for i,r in enumerate(rows):
        if i<int(sys.argv[2]) or i>=int(sys.argv[3]):continue
        p=r.get('current_projection',{}).get('payload',r)
        print(i,dump(dedup(prune(p),seen)))
elif mode=='cover':
    rows=[x['current_projection']['payload'] for x in asset('actual-use-current.jsonl') if 'selected_delta_id' in x['current_projection']['payload']]
    print('schema',dump(rows[0]))
    for r in rows[int(sys.argv[2]):int(sys.argv[3])]:print(dump(r))
elif mode=='locks':
    print(dump(json.loads((CBASE/'input-locks.json').read_text('utf-8-sig'))))
elif mode=='Cstart':
    for r in C['item_reviews'][:6]:print(dump(r))
