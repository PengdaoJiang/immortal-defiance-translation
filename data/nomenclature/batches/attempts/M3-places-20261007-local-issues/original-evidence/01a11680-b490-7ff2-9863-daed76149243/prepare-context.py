"""Read-only extraction for this C; writes only previously unfrozen local evidence."""
from pathlib import Path
import json, hashlib, collections

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02'
assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: stop'
def digest(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
uses = read(P / 'use-bindings.json')['records']
producer_context = [json.loads(s) for s in (P/'source-context.jsonl').read_text(encoding='utf-8').splitlines()]
needed = {x['anchor'] for x in producer_context}
for u in uses:
    a = u['source_anchor']
    if '-P' in a:
        su, n = a.split('-P')
        for v in range(max(1,int(n)-1),int(n)+2): needed.add(f'{su}-P{v:04}')
    else: needed.add(a)
for su,lo,hi in [('001951',46,50),('001952',1,35),('001953',53,58),('001972',1,8),('001946',49,61)]:
    needed.update(f'SU-{su}-P{n:04}' for n in range(lo,hi+1))
para = {}
for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    x=json.loads(s)
    if x['paragraph_id'] in needed: para[x['paragraph_id']] = x
units = {x['source_unit_id']:x for x in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'))}
group=collections.defaultdict(list)
for i,u in enumerate(uses): group[u['source_anchor']].append(i)
rows=[]
for a in sorted(needed):
    if a in para:
        t=para[a]['zh_critical']; h=para[a]['critical_sha256']
    elif a.endswith('#heading'):
        t=units[a.split('#')[0]]['heading_critical'];h=digest(t.encode())
    else: continue
    rows.append({'anchor':a,'text':t,'text_sha256':h,'binding_indices_0_based':group.get(a,[]),'extraction_only_not_read_claim':True})
(JOB/'review-source-context.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
locks=[]
for x in read(P/'input-locks.json')['inputs']:
    f=ROOT/x['path'];locks.append({'path':x['path'],'sha256':digest(f.read_bytes()),'producer_expected_sha256':x['sha256']})
for f in [P/'handoff-locks.json']+[ROOT/x['path'] for x in read(P/'handoff-locks.json')['outputs']]:
    locks.append({'path':f.relative_to(ROOT).as_posix(),'sha256':digest(f.read_bytes())})
(JOB/'initial-input-observations.json').write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'extracted_rows':len(rows),'binding_anchors_extracted':len(group.keys() & {x['anchor'] for x in rows}),'binding_anchor_count':len(group),'chars':sum(len(x['text']) for x in rows),'P_context_rows':len(producer_context),'headings':list(units['SU-001912'].keys()),'distribution':dict(collections.Counter(x['anchor'][:9] for x in rows))},ensure_ascii=False))
