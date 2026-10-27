import json, pathlib, sys, collections, hashlib
ROOT=pathlib.Path('.')
N=ROOT/'build/cli-construction/m3-reviewed-representation-20261007-n/job-03'
AO=ROOT/'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02'
V=ROOT/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def show(x): print(json.dumps(x,ensure_ascii=False))
items=lines(N/'item-decisions.jsonl'); uses=lines(N/'use-delta.jsonl')
templates={};bindings={}
for x in items:
    y=dict(x['six_tests']);s=x.get('accepted_m2_name_split',{})
    for k,v in y.items():
        if s.get('surname') and s.get('given_name'):v=v.replace(s['surname']+'|'+s['given_name'],'{split}')
        v=v.replace(x['producer_selected_english'],'{english}')
        if x.get('local_relationship_scope'):v=v.replace(x['local_relationship_scope'],'{relationship}')
        y[k]=v
    key=json.dumps(y,ensure_ascii=False,sort_keys=True)
    if key not in templates:templates[key]=len(templates)+1
    bindings[x['item_id']]=templates[key]
mode=sys.argv[1]; a=int(sys.argv[2]) if len(sys.argv)>2 else 0;b=int(sys.argv[3]) if len(sys.argv)>3 else 99999
if mode=='templates':
    for k,i in templates.items():
        if a<=i<b:print('T'+str(i),k)
elif mode=='items':
    for i,x in enumerate(items[a:b],a):
        print(i+1,x['item_id'],x['item_surface_zh'],x.get('accepted_m2_name_split',x.get('accepted_m2_structure_or_role')),x['producer_selected_english'],'T'+str(bindings[x['item_id']]),x.get('local_relationship_scope'),x['disclosure_boundary'],sep=' | ')
elif mode=='uses':
    groups={}
    omitted=['delta_id','anchor','span_0_based','paragraph_sha256','read_evidence']
    for x in uses:
        key=json.dumps({k:v for k,v in x.items() if k not in omitted},ensure_ascii=False,sort_keys=True)
        groups.setdefault(key,[]).append({k:x[k] for k in omitted if k in x and k not in ['read_evidence','paragraph_sha256']})
    print('TOTAL GROUPS',len(groups))
    for i,(k,v) in enumerate(groups.items()):
        if a<=i<b: print('GROUP',i,k);show(v)
elif mode=='field':
    field=sys.argv[4];groups={}
    for x in items:groups.setdefault(json.dumps(x.get(field),ensure_ascii=False,sort_keys=True),[]).append(x['item_id'])
    for i,(k,ids) in enumerate(groups.items()):
        if a<=i<b:print('GROUP',i,','.join(ids));print(k)
elif mode=='context':
    wanted=set(sys.argv[2:]);ps=lines(ROOT/'build/manifests/paragraphs.jsonl')
    for p in ps:
        if p.get('paragraph_id',p.get('source_paragraph_id')) in wanted:show(p)
elif mode=='structure':
    for p in [V/'packages/0080/producer-candidate.json',AO/'precise-delta.json']:
        d=read(p);print(p.name);print([(k,type(v).__name__,len(v) if isinstance(v,(list,dict,str)) else v) for k,v in d.items()])
        for k,v in d.items():
            if isinstance(v,list) and v:print(k,'FIRST',str(v[0])[:4200])
elif mode=='verify-locks':
    h=read(AO/'handoff-locks.json');fail=[]
    for x in h['inputs']+[dict(x,path=str(AO/x['path'])) for x in h['outputs']]:
        p=ROOT/x['path']; actual=hashlib.sha256(p.read_bytes()).hexdigest().upper()
        if actual!=x['sha256']:fail.append([str(p),x['sha256'],actual])
    show({'inputs':len(h['inputs']),'outputs':len(h['outputs']),'mismatches':fail})
