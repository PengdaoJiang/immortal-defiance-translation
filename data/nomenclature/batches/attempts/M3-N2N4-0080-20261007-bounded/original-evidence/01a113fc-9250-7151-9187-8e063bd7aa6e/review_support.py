import json, hashlib, pathlib, sys, csv, collections
ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-0080-bounded-rework-producer-20261006-ah/job-01'
C = ROOT / 'build/cli-construction/m3-0080-literary-counter-20261006-ab/job-01'
FIXED = ROOT / 'build/cli-construction/root-m3-read-source-20261007-a'
OLD = ROOT / 'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-02'
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name, data): (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
DELTA = jl(P/'use-delta.jsonl')
PARA = {x['paragraph_id']:x for x in jl(FIXED/'build/manifests/paragraphs.jsonl')}
def verify():
    h=js(P/'handoff-locks.json'); records=[]
    for typ in ['input_artifacts','outputs']:
        for x in h[typ]:
            rel=pathlib.Path(x['path']); fixed=FIXED/rel; path=fixed if fixed.is_file() else ROOT/rel
            actual=sha(path) if path.is_file() else None
            records.append(dict(kind=typ,declared_path=x['path'],read_path=str(path),expected=x['sha256'],actual=actual,match=actual==x['sha256']))
    anchor_errors=[]; overlap=[]
    for d in DELTA:
        q=PARA[d['anchor']]; a,b=d['span_0_based']
        if q['zh_critical'][a:b]!=d['surface'] or q['critical_sha256']!=d['paragraph_sha256']:anchor_errors.append(d['delta_id'])
    for a,ds in collections.defaultdict(list, {a:[d for d in DELTA if d['anchor']==a] for a in {d['anchor'] for d in DELTA}}).items():
        for i,x in enumerate(ds):
            for y in ds[i+1:]:
                if max(x['span_0_based'][0],y['span_0_based'][0])<min(x['span_0_based'][1],y['span_0_based'][1]):overlap.append([x['delta_id'],y['delta_id']])
    cover=jl(P/'coverage-map.jsonl'); dm={x['delta_id']:x for x in DELTA}; cover_errors=[]
    for x in cover:
        q=PARA[x['anchor']]; a,b=x['span_0_based']; d=dm.get(x['selected_delta_id'])
        if q['zh_critical'][a:b]!=x['surface'] or not d or x['anchor']!=d['anchor'] or not(d['span_0_based'][0]<=a<b<=d['span_0_based'][1]):cover_errors.append(x)
    old={x['item_id']:x for x in jl(OLD/'item-decisions.jsonl')}; new=jl(P/'item-decisions.jsonl'); diff=[]
    ignore={'producer_task_id','producer_model','artifact_status','inherited_from','source_explanation_revision'}
    for x in new:
        o=old[x['item_id']]; fields=[k for k in set(x)|set(o) if k not in ignore and x.get(k)!=o.get(k)]
        if fields:diff.append({'item_id':x['item_id'],'fields':sorted(fields)})
    result=dict(P_handoff_sha256=sha(P/'handoff-locks.json'),records=records,anchor_errors=anchor_errors,overlap_errors=overlap,coverage_errors=cover_errors,delta_count=len(DELTA),coverage_count=len(cover),delta_unique_paragraphs=len({x['anchor'] for x in DELTA}),base_choice_changes=[x['item_id'] for x in new if x['producer_selected_english']!=old[x['item_id']]['producer_selected_english']],substantive_changes=diff,fixed_critical_sha256=sha(FIXED/'build/zh-critical.txt'))
    write('input-verification.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False,indent=2));print('input mismatches',json.dumps([r for r in records if not r['match']],ensure_ascii=False));print('families',dict(collections.Counter(d['family'] for d in DELTA)))
def packet(families):
    rows=[d for d in DELTA if any(d['family'].startswith(f) for f in families)]
    scope=js(JOB/'reading-scope.json') if (JOB/'reading-scope.json').exists() else {'counter_task_id':None,'completed_body_anchors':[],'completed_delta_ids':[],'notes':[]}
    seen=set(scope['completed_body_anchors'])
    for a in sorted({d['anchor'] for d in rows}):
        print('\n'+a)
        print(PARA[a]['zh_critical'] if a not in seen else '[本C此前已完整展示的同段；本次不重复计数]')
        for d in rows:
            if d['anchor']==a:print(f"{d['delta_id']} {d['span_0_based']} {d['surface']} => {d['english']} | {d['role']} | {d['route']} | {d['note']}")
def items(start,end):
    rows=jl(P/'item-decisions.jsonl'); cr={x['item_id']:x for x in csv.DictReader((C/'item-review.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
    for i,x in enumerate(rows[start-1:end],start):
        old=cr[x['item_id']]
        print(i,x['item_id'],x['item_surface_zh'],'=>',x['producer_selected_english'])
        print('prior C:',json.dumps({k:v for k,v in old.items() if k not in ['item_id','source_surface','P_selected_english','P_use_binding','C_first_anchor_read']},ensure_ascii=False))
        if x.get('bounded_rework'): print('new',json.dumps({k:x[k] for k in ['bounded_rework','local_use_overrides','whole_book_use_binding','disclosure_boundary','inherited_local_use_boundary','owner_link_limit','local_title_source_limit'] if k in x},ensure_ascii=False))
def mark(families,note):
    path=JOB/'reading-scope.json'; s=js(path) if path.exists() else {'counter_task_id':json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])['thread_id'],'completed_body_anchors':[],'completed_delta_ids':[],'notes':[]}
    rows=[d for d in DELTA if any(d['family'].startswith(f) for f in families)]
    s['completed_body_anchors']=sorted(set(s['completed_body_anchors'])|{x['anchor'] for x in rows});s['completed_delta_ids']=sorted(set(s['completed_delta_ids'])|{x['delta_id'] for x in rows});s['notes'].append({'families':families,'review_note':note});s['unread_delta_ids']=[x['delta_id'] for x in DELTA if x['delta_id'] not in s['completed_delta_ids']];write('reading-scope.json',s)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='verify':verify()
    elif mode=='packet':packet(sys.argv[2:])
    elif mode=='items':items(int(sys.argv[2]),int(sys.argv[3]))
    elif mode=='mark':mark(sys.argv[2].split(','),sys.argv[3])
