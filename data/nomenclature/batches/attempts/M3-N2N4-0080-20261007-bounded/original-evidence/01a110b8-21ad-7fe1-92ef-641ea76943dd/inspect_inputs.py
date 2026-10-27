import json, hashlib, pathlib, sys, csv
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent.parent
P = ROOT/'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-02'
C = ROOT/'build/cli-construction/m3-0080-literary-counter-20261006-ab/job-01'
def jl(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
mode=sys.argv[1]
if mode=='verify':
    records=[]
    for f,expected in [(P/'producer-locks.json','EFD8345221FE1C4A754FCD2D9D4A8A2883D33BF4B68D5BF04ECB4A96FDF95ADA'),(C/'handoff-locks.json','059D1279AB3473D21EA3DA82B851510371A7E08D7DFCC0452C95F1F1DB57B902')]:
        d=json.loads(f.read_text(encoding='utf-8-sig'))
        for r in [{'path':str(f.relative_to(ROOT)),'sha256':expected}]+d['input_artifacts']+d['outputs']:
            actual=sha(ROOT/r['path']); records.append(dict(r,actual_sha256=actual,match=actual==r['sha256'],declared_by=str(f.relative_to(ROOT))))
    (JOB/'build/input-verification.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'checks':len(records),'mismatches':[x for x in records if not x['match']]},ensure_ascii=False))
elif mode=='cases':
    for r in jl(C/'review-cases.jsonl')[int(sys.argv[2]):int(sys.argv[3])]:
        r['related_actual_audit_rows']=[{k:v for k,v in x.items() if k in ['input_line','candidate_id','item_id','anchor','span_0_based','surface','p_bound_english_unit']} for x in r['related_actual_audit_rows']]
        print(json.dumps(r,ensure_ascii=False))
elif mode=='packet':
    rows=jl(C/'read-packets'/sys.argv[2]); start=int(sys.argv[3]); end=int(sys.argv[4])
    print('rows',len(rows),'slice',start,end)
    for r in rows[start:end]: print(r['anchor'],r.get('text',r))
elif mode=='items':
    rows=jl(P/'item-decisions.jsonl')
    for r in rows[int(sys.argv[2]):int(sys.argv[3])]:print(json.dumps(r,ensure_ascii=False))
elif mode=='review':
    rows=list(csv.DictReader((C/'item-review.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    for r in rows[int(sys.argv[2]):int(sys.argv[3])]: print(json.dumps(r,ensure_ascii=False))
elif mode=='inventory':
    for f in (C/'read-packets').glob('*.jsonl'):
        rs=jl(f);print(f.name,len(rs),sum(len(str(r)) for r in rs),list(rs[0]))
    print('P-item-keys',list(jl(P/'item-decisions.jsonl')[0]))
elif mode=='compact':
    def norm(r):
        r=json.loads(json.dumps(r)); n=r['producer_selected_english'];s=r.get('accepted_m2_name_split',{});role=r.get('local_relationship_scope','')
        for k,v in r.get('six_tests',{}).items():
            if isinstance(v,str):
                v=v.replace(n,'{selected_english}')
                if s.get('surname'): v=v.replace(s['surname']+'|'+s['given_name'],'{surname}|{given_name}')
                if role:v=v.replace(role,'{local_relationship_scope}')
                r['six_tests'][k]=v
        if isinstance(r.get('whole_book_use_binding'),dict):
            r['whole_book_use_binding']['selector']=r['whole_book_use_binding'].get('selector','').replace(r['item_id'],'{item_id}')
        return r
    def diff(a,b):
        if isinstance(a,dict) and isinstance(b,dict):return {k:diff(v,b.get(k)) for k,v in a.items() if v!=b.get(k)}
        return a
    rows=[norm(r) for r in jl(P/'item-decisions.jsonl')];start=int(sys.argv[2]);end=int(sys.argv[3])
    if start==0:print('TEMPLATE',json.dumps(rows[0],ensure_ascii=False))
    for r in rows[start:end]: print(json.dumps(diff(r,rows[0]),ensure_ascii=False))
elif mode=='review-compact':
    rows=list(csv.DictReader((C/'item-review.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    for k in ['C_base_selection','C_base_reason','C_local_use_disposition','limit']:
        groups={}
        for r in rows:groups.setdefault(r[k],[]).append(r['item_id'])
        print(k,json.dumps(groups,ensure_ascii=False))
    for r in rows: print(r['item_id'],r['source_surface'],r['P_selected_english'],r['C_cases'],r['C_first_anchor_read'],r['P_source_ids'])
    p={r['item_id']:r for r in jl(P/'item-decisions.jsonl')}
    for r in rows:
        for ck,pk in [('P_use_binding','whole_book_use_binding'),('P_pronunciation_residual','pronunciation_review')]:
            if r[ck] and json.loads(r[ck])!=p[r['item_id']].get(pk,{}): print('DIFFERING P COPY',r['item_id'],ck,r[ck])
