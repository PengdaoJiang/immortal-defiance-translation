"""Local read-only input extraction and full-paragraph display; no literary judgments."""
import csv, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rows(p): return list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig'), delimiter='\t'))
def jl(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def write(name, value):
    (JOB/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
if sys.argv[1]=='prepare':
    items=[x for x in rows('data/nomenclature/items.tsv') if x['kind']=='material' and x['research_status']!='deprecated']
    ids={x['item_id'] for x in items}; assert len(ids)==146
    forms=[x for x in rows('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    files=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/manifest.json','data/nomenclature/chinese-origins.tsv','data/nomenclature/english-precedents.tsv','data/research/sources.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl']
    expected={'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','build/manifests/paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD','data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl':'31DE4F3324EB534FB247B7DAB32F3F09AE9C8490D48DE76B6123B56AAB186131'}
    for p,h in expected.items(): assert sha(ROOT/p)==h,(p,sha(ROOT/p))
    idx=jl(ROOT/files[-1]); assert {x['item_id'] for x in idx if x['current_kind']=='material' and x['research_status']!='deprecated'}==ids
    manifest=json.loads((ROOT/'data/nomenclature/manifest.json').read_text(encoding='utf-8-sig'))
    sp=manifest['screening_evidence']['path']; assert sha(ROOT/sp)==manifest['screening_evidence']['sha256']; files.append(sp)
    screen=json.loads((ROOT/sp).read_text(encoding='utf-8-sig'))
    groups=[g for g in screen['dispositions'] if ids.intersection(g.get('item_ids',[])) or ids.intersection(x.removeprefix('item:') for x in g['input_ids'])]
    origins=[x for x in rows('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
    en=[x for x in rows('data/nomenclature/english-precedents.tsv') if x['item_id'] in ids]
    sources=[x for x in rows('data/research/sources.tsv') if x['source_id'] in {a['source_id'] for a in origins+en}]
    write('inputs.json',dict(items=items,forms=forms,screening_groups=groups,origins=origins,english_precedents=en,sources=sources))
    ps=jl(ROOT/'build/manifests/paragraphs.jsonl')+jl(ROOT/'build/manifests/paratext.jsonl')
    units=jl(ROOT/'build/manifests/source-units.jsonl')
    ps += [{'paragraph_id':x['source_unit_id']+'#heading','source_unit_id':x['source_unit_id'],'source_line':x['source_line_start'],'zh_critical':x['heading_critical']} for x in units]
    ps.sort(key=lambda x:x['source_line'])
    surfaces={}
    for x in items+forms:surfaces.setdefault(x['zh_form'],set()).add(x['item_id'])
    pat=re.compile('|'.join(re.escape(x) for x in sorted(surfaces,key=len,reverse=True)))
    candidates=[]
    for p in ps:
        # Independently collect overlapping surfaces; lexical exclusion is a reader decision.
        if not pat.search(p['zh_critical']):continue
        hits=[{'surface':s,'item_ids':sorted(ii),'spans':[[m.start(),m.end()] for m in re.finditer(re.escape(s),p['zh_critical'])]} for s,ii in surfaces.items() if s in p['zh_critical']]
        candidates.append(dict(anchor=p['paragraph_id'],text=p['zh_critical'],hits=hits))
    with (JOB/'candidate-paragraphs.jsonl').open('w',encoding='utf-8') as f:
        for n,p in enumerate(candidates,1):f.write(json.dumps(dict(n=n,**p),ensure_ascii=False)+'\n')
    old=[]
    for path in sorted({v['dossier_path'] for x in idx if x['item_id'] in ids for v in x['old_m3_dossier_locations']}):
        files.append(path); d=json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
        for x in d['item_records']:
            if x['item_id'] in ids:old.append(dict(path=path,record=x))
    write('old-m3-selected.json',old)
    write('input-locks.json',dict(task_id='01a11480-8322-7002-baa8-c97771439947',identity_source='stdout.jsonl:first thread.started',status='reading; not submitted',inputs=[dict(path=p,sha256=sha(ROOT/p)) for p in files]))
    print('items/forms/paragraph candidates/chars:',len(items),len(forms),len(candidates),sum(len(p['text']) for p in candidates))
    for x in items:
        pp=[p for p in candidates if any(x['item_id'] in h['item_ids'] for h in p['hits'])]
        print(x['item_id'],x['zh_form'],len(pp))
elif sys.argv[1]=='read':
    a,b=map(int,sys.argv[2:4])
    for p in jl(JOB/'candidate-paragraphs.jsonl')[a-1:b]:print(f"{p['n']} {p['anchor']} [{'/'.join(h['surface'] for h in p['hits'])}]\n{p['text']}")
elif sys.argv[1]=='anchors':
    wanted=set(sys.argv[2:])
    for p in jl(ROOT/'build/manifests/paragraphs.jsonl'):
        if p['paragraph_id'] in wanted:print(p['paragraph_id'],p['zh_critical'])
elif sys.argv[1]=='window':
    u,a,b=map(int,sys.argv[2:5])
    for p in jl(ROOT/'build/manifests/paragraphs.jsonl'):
        if p['source_unit_id']==f'SU-{u:06}' and a<=int(p['paragraph_id'].split('-P')[-1])<=b:
            print(p['paragraph_id'],p['zh_critical'])
elif sys.argv[1]=='index':
    d=json.loads((JOB/'inputs.json').read_text(encoding='utf-8'))
    cs=jl(JOB/'candidate-paragraphs.jsonl')
    choices={}
    for line in (JOB/'choices.md').read_text(encoding='utf-8').splitlines():
        if re.match(r'^\|NOM-\d{6} ',line):
            parts=line.split('|'); iid=parts[1].split()[0]
            assert iid not in choices
            assert all(k in parts[3] for k in ['义：','生态：','声：','形：','域：','误：'])
            choices[iid]=parts[2].split('；')[0]
    assert set(choices)=={x['item_id'] for x in d['items']} and len(choices)==146
    with (JOB/'item-use-index.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow(['item_id','zh_form','producer_choice','registered_forms','literal_candidate_paragraph_count_NOT_net_uses','candidate_numbers','anchors','literary_route'])
        for x in d['items']:
            pp=[p for p in cs if any(x['item_id'] in h['item_ids'] for h in p['hits'])]
            assert pp
            w.writerow([x['item_id'],x['zh_form'],choices[x['item_id']],';'.join(a['zh_form'] for a in d['forms'] if a['item_id']==x['item_id']),len(pp),','.join(str(p['n']) for p in pp),';'.join(p['anchor'] for p in pp),'choices.md + usage-map.md; exclusions before rendering; supplementary ranges retain local owners'])
    locks=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    drift=[x['path'] for x in locks['inputs'] if sha(ROOT/x['path'])!=x['sha256']]
    assert not drift,drift
    baseline={p['paragraph_id']:p['zh_critical'] for p in jl(ROOT/'build/manifests/paragraphs.jsonl')+jl(ROOT/'build/manifests/paratext.jsonl')}
    baseline.update({p['source_unit_id']+'#heading':p['heading_critical'] for p in jl(ROOT/'build/manifests/source-units.jsonl')})
    read_files=['candidate-paragraphs.jsonl','supplement-paragraphs.jsonl','sparse-context.jsonl','additional-shortforms.jsonl','component-variants.jsonl','fluid-context.jsonl','possessive-variants.jsonl']
    all_read_anchors=set()
    for fn in read_files:
        for p in jl(JOB/fn):assert baseline[p['anchor']]==p['text'],(fn,p['anchor'])
        all_read_anchors.update(p['anchor'] for p in jl(JOB/fn))
    surfaces={x['zh_form'] for x in d['items']+d['forms']}
    pat=re.compile('|'.join(re.escape(s) for s in sorted(surfaces,key=len,reverse=True)))
    assert {a for a,t in baseline.items() if pat.search(t)}=={p['anchor'] for p in cs}
    for p in cs:
        for h in p['hits']:
            for a,b in h['spans']:assert p['text'][a:b]==h['surface']
    print('146 choices; 9 forms; six named tests per item; all stored paragraphs/anchors/spans match locked generated Chinese; no input drift. This checks mechanics, not literary acceptance.')
    print('Stored full-paragraph files:', {fn:len(jl(JOB/fn)) for fn in read_files}, 'unique anchors:',len(all_read_anchors))
