import audit_nav as n
import json,collections,sys,re
def out(obj): print(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
act=sys.argv[1]
if act=='projection':
    groups=collections.defaultdict(list)
    for i,z in enumerate(n.P['item_records']):
        q=z['exact_current_projection']; it=q['item']
        candidates=q['rendering_candidates']
        variables={'ITEM':z['item_id'],'ZH':it['zh_form'],'ANCHOR':it['context_anchor']}
        for j,c in enumerate(candidates): variables['EN'+str(j)]=c['english_form']
        if candidates: variables['HEAD']=candidates[0]['english_form'].split()[-1]
        def normalized(v):
            if isinstance(v,str):
                for k,s in sorted(variables.items(),key=lambda x:-len(x[1])):
                    if len(s)>2: v=v.replace(s,'{'+k+'}')
                return v
            if isinstance(v,dict): return {k:normalized(x) for k,x in v.items() if k not in ('precedent_id','rendering_id','review_receipt_id')}
            if isinstance(v,list): return [normalized(x) for x in v]
            return v
        fields={'N2':z['n2_correspondence'],'N4':z['n4_system_review'],'N3':z['n3_rendering_design'],'precedents':q['english_precedents'],'sources':q['linked_sources']}
        for j,c in enumerate(candidates):
            for k,v in c.items():
                if k not in ('rendering_id','item_id','english_form','strategy','status','review_receipt_id') and v:
                    groups[(k,json.dumps(normalized(v),ensure_ascii=False))].append([i,j])
        for k in ('N2','precedents','sources'):
            if fields[k]:
                if isinstance(fields[k],list):
                    for v in fields[k]: groups[(k,json.dumps(normalized(v),ensure_ascii=False,sort_keys=True))].append(i)
                else: groups[(k,json.dumps(normalized(fields[k]),ensure_ascii=False,sort_keys=True))].append(i)
    rows=[{'n':j,'field':k[0],'literal':json.loads(k[1]),'references':v} for j,(k,v) in enumerate(groups.items())]
    (n.JOB/'projection-residual-navigation.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in rows)+'\n',encoding='utf-8')
    out({'groups':len(rows),'characters':sum(len(str(x)) for x in rows)})
elif act=='show':
    p=n.JOB/sys.argv[2]; a,b=map(int,sys.argv[3:5]); rows=p.read_text(encoding='utf-8').splitlines()
    for i in range(a,min(b,len(rows))): print(i,rows[i])
elif act=='literals':
    rows=[json.loads(s) for s in (n.JOB/'projection-residual-navigation.jsonl').read_text(encoding='utf-8').splitlines()]
    a,b=map(int,sys.argv[2:4])
    for r in rows[a:b]:
        refs=r.pop('references'); r['reference_count']=len(refs)
        if len(refs)<=15: r['references']=refs
        out(r)
elif act=='uses':
    a,b=map(int,sys.argv[2:4])
    for i,u in enumerate(n.USES[a:b],a):
        cp=u['current_projection']; pl=cp['payload']
        out({'line':i+1,'projection':n.compact(cp),'outer_current_P':n.compact(u.get('current_P_naming_composition'))})
elif act=='table':
    import csv,io
    path=n.resolve(sys.argv[2]); rows=list(csv.DictReader(io.StringIO(n.read(path)),delimiter='\t')); a,b=map(int,sys.argv[3:5])
    for i,r in enumerate(rows[a:b],a): out({'row':i+2,**r})
elif act=='cg':
    import csv,io
    path='build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/item-review.tsv'
    rows=list(csv.DictReader(io.StringIO(n.read(path)),delimiter='\t'))
    groups=collections.defaultdict(list)
    for i,r in enumerate(rows):
        k=tuple((key,r[key]) for key in ('c_shared_reason','c_specific_reason','c_rework_refs','c_recommendation'))
        groups[k].append(r['item_id'])
    bounds=list(map(int,sys.argv[2:4])) if len(sys.argv)>3 else [0,len(groups)]
    for j,(k,ids) in enumerate(groups.items()):
        if bounds[0]<=j<bounds[1]: out({'group':j,'opinion':dict(k),'members':ids})
    # Exact A limit comparison; report unequal values only, not a substitute for reading C reasoning above.
    current={u['current_projection'].get('item_id'):u['current_projection']['payload'] for u in n.USES if 'package_specific_actual_use_payload' in u['current_projection']['payload']}
    dif=[]
    for r in rows:
        p=current[r['item_id']]['package_specific_actual_use_payload']['effective_A_disposition_row']
        if r['inherited_p_limit']!=p['effective_local_limit']: dif.append({'item':r['item_id'],'C_inherited':r['inherited_p_limit'],'A_limit':p['effective_local_limit']})
    if len(sys.argv)<=3: out({'C_P_limit_vs_read_current_A_differences':dif})
elif act=='source':
    ranges=[]
    for s in sys.argv[2:]:
        unit,a,b=map(int,s.split(':')); ranges.append((f'SU-{unit:06}',a,b))
    rows=[]
    with (n.ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            x=json.loads(line)
            if any(x['source_unit_id']==unit and a<=x['ordinal']<=b for unit,a,b in ranges):
                print(x['paragraph_id'],x['zh_critical']); rows.append(x)
    name='source-window-'+str(len(list(n.JOB.glob('source-window-*.json')))+1)+'.json'
    (n.JOB/name).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
