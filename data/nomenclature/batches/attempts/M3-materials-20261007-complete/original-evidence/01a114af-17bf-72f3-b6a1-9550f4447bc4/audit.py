"""Finite read-only navigation / hash audit. Writes only explicitly named own-job reports."""
from pathlib import Path
import json, hashlib, csv, sys
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def emit(x): print(json.dumps(x,ensure_ascii=False))
def tables(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
cmd=sys.argv[1]
if cmd=='verify':
    h=j(P/'handoff-locks.json'); checks=[]
    for typ,base in [('inputs',ROOT),('outputs',P)]:
        for row in h[typ]:
            path=base/row['path']; actual=sha(path)
            checks.append({'kind':typ,'path':str(path.relative_to(ROOT)).replace('\\','/'),'expected':row['sha256'],'actual':actual,'match':actual==row['sha256']})
    ids={x['item_id'] for x in tables('data/nomenclature/items.tsv') if x['kind']=='material' and x['research_status']!='deprecated'}
    inp=j(P/'inputs.json')
    formrows=[x for x in tables('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    report={'producer_manifest_sha256':sha(P/'handoff-locks.json'),'checks':checks,'scope_count':len(ids),'scope_equal':ids=={x['item_id'] for x in inp['items']},'forms':formrows}
    (JOB/'mechanical-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    emit({k:v for k,v in report.items() if k!='checks'}); emit({'checks':len(checks),'mismatches':[x for x in checks if not x['match']]})
elif cmd=='structure':
    inp=j(P/'inputs.json'); emit({k: {'type':type(v).__name__,'len':len(v) if hasattr(v,'__len__') else None,'example':v[0] if isinstance(v,list) and v else list(v)[:4] if isinstance(v,dict) else None} for k,v in inp.items()})
elif cmd=='source':
    data={x['paragraph_id']:x for x in lines(ROOT/'build/manifests/paragraphs.jsonl')}
    for spec in sys.argv[2:]:
        unit,ps=spec.split(':'); a,*b=ps.split('-')
        for p in range(int(a),int(b[0] if b else a)+1):
            key=f'SU-{int(unit):06d}-P{p:04d}'
            if key in data: emit({'anchor':key,'text':data[key]['zh_critical']})
            else: emit({'missing':key})
elif cmd=='file':
    name,start,end=sys.argv[2:]; rows=lines(P/name)
    for x in rows[int(start)-1:int(end)]: emit(x)
elif cmd=='items':
    inp=j(P/'inputs.json'); wanted={f'NOM-{int(v):06d}' for v in sys.argv[2:]}
    for x in inp['items']:
        if x['item_id'] in wanted: emit(x)
elif cmd=='uses':
    wanted={f'NOM-{int(v):06d}' for v in sys.argv[2:]}
    for x in lines(P/'candidate-paragraphs.jsonl'):
        if any(wanted.intersection(h['item_ids']) for h in x['hits']): emit(x)
elif cmd=='current':
    inp=j(P/'inputs.json'); a,b=map(int,sys.argv[2:]); wanted=inp['items'][a-1:b]
    req={c for g in inp['screening_groups'] for c in g['required_claim_ids']}
    for item in wanted:
        claims=[]
        for x in inp['origins']:
            if x['item_id']==item['item_id'] and x['claim_id'] in req:
                claims.append({k:x[k] for k in ['claim_id','source_id','claim_text']})
                import re
                claims[-1]['member_limits']=re.findall(r'(?:成员行原文|锁定C成员行|A/C逐项采用语义)=([^；]+)',x.get('notes',''))
        emit({'id':item['item_id'],'zh':item['zh_form'],'sense':item['notes'],'required_claims':claims})
elif cmd=='groups':
    inp=j(P/'inputs.json'); wanted={f'NOM-{int(v):06d}' for v in sys.argv[2:]}
    for g in inp['screening_groups']:
        if wanted.intersection(g['item_ids']): emit(g)
elif cmd=='low':
    with (P/'item-use-index.tsv').open(encoding='utf-8-sig',newline='') as f: idx=list(csv.DictReader(f,delimiter='\t'))
    wanted={x['item_id'] for x in idx if int(x['literal_candidate_paragraph_count_NOT_net_uses'])<=3}
    rows=[x for x in lines(P/'candidate-paragraphs.jsonl') if any(wanted.intersection(h['item_ids']) for h in x['hits'])]
    emit({'low_item_count':len(wanted),'main_paragraphs':len(rows)})
    if len(sys.argv)>2:
        a,b=map(int,sys.argv[2:])
        for x in rows[a-1:b]: emit(x)
