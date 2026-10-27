"""Read-only source navigation. Writes only job-local mechanical reading inputs.
No literary decisions, formal rows, subjects, receipts or acceptance generated.
"""
import csv, hashlib, json, pathlib, sys, collections, re
ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
def rows(p):
    return list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig'), delimiter='\t'))
def lines(p):
    return [json.loads(s) for s in (ROOT/p).read_text(encoding='utf-8-sig').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(p,v): (JOB/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def init():
    items=[x for x in rows('data/nomenclature/items.tsv') if x['kind']=='technique' and x['research_status']!='deprecated']
    ids={x['item_id'] for x in items}
    index=lines('build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl')
    assert ids=={x['item_id'] for x in index if x['current_kind']=='technique'}
    expected={'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','build/manifests/paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD','data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl':'31DE4F3324EB534FB247B7DAB32F3F09AE9C8490D48DE76B6123B56AAB186131'}
    manifest=json.loads((ROOT/'data/nomenclature/manifest.json').read_text(encoding='utf-8-sig'))
    expected[manifest['screening_evidence']['path']]=manifest['screening_evidence']['sha256']
    paths=list(expected)+['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/manifest.json','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/english-precedents.tsv','data/nomenclature/dossiers.tsv','data/research/sources.tsv','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl']
    locks=[]
    for p in paths:
        h=sha(ROOT/p)
        if p in expected: assert h==expected[p],(p,h)
        locks.append({'path':p,'sha256':h})
    write('input-locks.json',locks)
    forms=[x for x in rows('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    screening=json.loads((ROOT/manifest['screening_evidence']['path']).read_text(encoding='utf-8-sig'))
    groups=[x for x in screening['dispositions'] if ids.intersection(x.get('item_ids',[]))]
    claims=[x for x in rows('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
    precedents=[x for x in rows('data/nomenclature/english-precedents.tsv') if x['item_id'] in ids and x['source_id']]
    sids={x['source_id'] for x in claims+precedents}
    write('scope-inputs.json',{'items':items,'forms':forms,'screening':groups,'claims':claims,'precedents':precedents,'sources':[x for x in rows('data/research/sources.tsv') if x['source_id'] in sids],'old_dossiers':[x for x in index if x['item_id'] in ids]})
    surfaces=collections.defaultdict(set)
    for x in items+forms:surfaces[x['zh_form']].add(x['item_id'])
    corpus=[{'anchor':x['paragraph_id'],'text':x['zh_critical'],'line':x['source_line']} for x in lines('build/manifests/paragraphs.jsonl')]
    for x in lines('build/manifests/source-units.jsonl'):
        corpus.append({'anchor':x['source_unit_id']+'#heading','text':x['heading_critical'],'line':x['source_line_start']})
    for x in lines('build/manifests/paratext.jsonl'):
        corpus.append({'anchor':x.get('paratext_id',x.get('paragraph_id','')),'text':x.get('zh_critical',x.get('text','')),'line':x.get('source_line',0)})
    candidates=[]
    for x in sorted(corpus,key=lambda x:x['line']):
        hits=[{'form':f,'item_ids':sorted(owners)} for f,owners in surfaces.items() if f in x['text']]
        if hits:candidates.append(dict(x,hits=hits))
    with (JOB/'candidate-passages.jsonl').open('w',encoding='utf-8') as f:
        for n,x in enumerate(candidates,1):f.write(json.dumps(dict(n=n,**x),ensure_ascii=False)+'\n')
    print('items',len(items),'forms',len(forms),'candidates',len(candidates),'characters',sum(len(x['text']) for x in candidates))
    print('candidate display is not reading or acceptance')
def scope(start,end):
    d=json.loads((JOB/'scope-inputs.json').read_text(encoding='utf-8'))
    for x in d['items'][start-1:end]:
        i=x['item_id']; print(i,x['zh_form'],x['context_anchor'],'\n'+x['notes'])
        for f in d['forms']:
            if f['item_id']==i:print('FORM',f['zh_form'],f['relation_type'],f['context_anchor'],f['notes'])
        selected=set()
        for g in d['screening']:
            if i in g['item_ids']: print('M2',g['group_id'],g['mode'],g.get('limits',''),g.get('required_claim_ids',[]))
            if i in g['item_ids']: selected.update(g.get('required_claim_ids',[]))
        for c in d['claims']:
            if c['item_id']==i and c['claim_id'] in selected: print('CLAIM',c['claim_id'],c['source_id'],c['claim_text'],c['locator'],c['accessed_at'])
def read(start,chars):
    total=0;last=start-1
    for s in (JOB/'candidate-passages.jsonl').read_text(encoding='utf-8').splitlines()[start-1:]:
        x=json.loads(s)
        out=f"[{x['n']}] {x['anchor']} {'/'.join(h['form'] for h in x['hits'])}\n{x['text']}\n"
        if total+len(out)>chars and total:break
        print(out);total+=len(out);last=x['n']
    print('END',last,'NEXT',last+1,'CHARS',total)
def context(unit,start,end):
    for x in lines('build/manifests/paragraphs.jsonl'):
        a=x['paragraph_id']
        if a.startswith(f'SU-{unit:06d}-') and start<=int(a.rsplit('P',1)[1])<=end:
            print(a+'\n'+x['zh_critical']+'\n')
def locate(words):
    for x in lines('build/manifests/paragraphs.jsonl'):
        if any(w in x['zh_critical'] for w in words):print(x['paragraph_id']+' '+x['zh_critical'])
def supplement():
    d=json.loads((JOB/'scope-inputs.json').read_text(encoding='utf-8'))
    queries=collections.defaultdict(set)
    for x in d['items']+d['forms']:
        f=x['zh_form']
        g=re.sub(r'(?:之术|之法|大法|神通|仙术|功法|印诀|法诀|之力|术|诀|决)$','',f)
        if len(g)>=2 and g!=f:queries[g].add(x['item_id'])
    extras={'NOM-000894':['攻灵'],'NOM-000875':['残阳之术','残夜信术','海日升残夜'],'NOM-001388':['速神决'],'NOM-001172':['焚天古伞'],'NOM-002216':['六指妖剑'],'NOM-002214':['十崩战意','十崩拳','十崩'],'NOM-001659':['阴月宗之术'],'NOM-001087':['青云灵'],'NOM-000583':['转轮大法'],'NOM-001513':['七彩之术'],'NOM-000921':['第一变','第二变','第三变','第四变','第五变','第六变','第七变','第八变','第九变'],'NOM-001194':['九生血葵'],'NOM-003122':['鬼幻人'],'NOM-001603':['四欲指'],'NOM-002558':['九欲指'],'NOM-000932':['辰皇斗仙轰'],'NOM-001329':['八极'],'NOM-001590':['闭心']}
    for i,fs in extras.items():
        for f in fs:queries[f].add(i)
    # These are not ellipses licensed by the literary reading: removing the
    # head changes a technique into a race, person, cultivation realm or item.
    # Search their genuine alternative full constructions instead.
    for f in ['朱雀','古神','天运','化神','魂幡']:
        queries.pop(f,None)
    for i,fs in {'NOM-000494':['朱雀决','朱雀之诀'],'NOM-000302':['古神决'],'NOM-000562':['古神术'],'NOM-000126':['化神之术'],'NOM-001746':['天运神通'],'NOM-000470':['魂幡术']}.items():
        for f in fs:queries[f].add(i)
    prior={json.loads(s)['anchor'] for s in (JOB/'candidate-passages.jsonl').read_text(encoding='utf-8').splitlines()}
    corpus=[{'anchor':x['paragraph_id'],'text':x['zh_critical'],'line':x['source_line']} for x in lines('build/manifests/paragraphs.jsonl')]
    corpus += [{'anchor':x['source_unit_id']+'#heading','text':x['heading_critical'],'line':x['source_line_start']} for x in lines('build/manifests/source-units.jsonl')]
    corpus += [{'anchor':x.get('paratext_id',x.get('paragraph_id','')),'text':x.get('zh_critical',x.get('text','')),'line':x.get('source_line',0)} for x in lines('build/manifests/paratext.jsonl')]
    out=[]; overlaps=[]
    for x in sorted(corpus,key=lambda x:x['line']):
        hits=[{'form':f,'item_ids':sorted(v)} for f,v in queries.items() if f in x['text']]
        if hits:
            (overlaps if x['anchor'] in prior else out).append(dict(x,hits=hits))
    for name,rs in [('supplement-passages.jsonl',out),('supplement-overlaps.jsonl',overlaps)]:
        with (JOB/name).open('w',encoding='utf-8') as f:
            for n,x in enumerate(rs,1):f.write(json.dumps(dict(n=n,**x),ensure_ascii=False)+'\n')
    write('supplement-queries.json',[{'form':f,'item_ids':sorted(v)} for f,v in queries.items()])
    print('navigation only',len(queries),'queries',len(out),'new paragraphs',sum(len(x['text']) for x in out),'chars',len(overlaps),'already displayed paragraphs')
def supplement_read(start,chars):
    total=0;last=start-1
    for s in (JOB/'supplement-passages.jsonl').read_text(encoding='utf-8').splitlines()[start-1:]:
        x=json.loads(s);out=f"[S{x['n']}] {x['anchor']} {'/'.join(h['form'] for h in x['hits'])}\n{x['text']}\n"
        if total+len(out)>chars and total:break
        print(out);total+=len(out);last=x['n']
    print('END',last,'NEXT',last+1,'CHARS',total)
if __name__=='__main__':
    if sys.argv[1]=='init':init()
    elif sys.argv[1]=='scope':scope(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='read':read(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='context':context(*map(int,sys.argv[2:5]))
    elif sys.argv[1]=='locate':locate(sys.argv[2:])
    elif sys.argv[1]=='supplement':supplement()
    elif sys.argv[1]=='sread':supplement_read(int(sys.argv[2]),int(sys.argv[3]))
