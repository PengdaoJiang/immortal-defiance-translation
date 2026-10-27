"""Read-only source navigation; writes only scope extracts in this job on init.
No semantic decisions, formal identifiers, receipts or acceptance changes.
"""
import csv, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
def rows(name):
    return list(csv.DictReader((ROOT/name).open(encoding='utf-8-sig'), delimiter='\t'))
def js(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()
items = [x for x in rows('data/nomenclature/items.tsv') if x['kind']=='cultural-concept' and x['research_status']!='deprecated']
ids = {x['item_id'] for x in items}
forms = [x for x in rows('data/nomenclature/forms.tsv') if x['item_id'] in ids]
def corpus():
    a=[]
    for name in ['paragraphs','paratext']:
        for line in (ROOT/f'build/manifests/{name}.jsonl').open(encoding='utf-8'):
            x=json.loads(line); a.append({'anchor':x['paragraph_id'],'text':x['zh_critical'],'line':x['source_line']})
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        x=json.loads(line); a.append({'anchor':x['source_unit_id']+'#heading','text':x['heading_critical'],'line':x['source_line_start']})
    return sorted(a,key=lambda x:x['line'])
if sys.argv[1]=='init':
    paths=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/english-precedents.tsv','data/nomenclature/rendering-candidates.tsv','data/nomenclature/dossiers.tsv','data/nomenclature/manifest.json','data/research/sources.tsv','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/paratext.jsonl','build/manifests/source-units.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl']
    m=js('data/nomenclature/manifest.json'); paths.append(m['screening_evidence']['path'])
    s=js(m['screening_evidence']['path'])
    groups=[x for x in s['dispositions'] if ids.intersection(x.get('item_ids',[])) or any('item:'+i in x['input_ids'] for i in ids)]
    origins=[x for x in rows('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
    en=[x for x in rows('data/nomenclature/english-precedents.tsv') if x['item_id'] in ids]
    sourceids={x['source_id'] for x in origins+en}
    scope={'items':items,'forms':forms,'origins':origins,'screening_groups':groups,'old_english_precedents':en,'sources':[x for x in rows('data/research/sources.tsv') if x['source_id'] in sourceids]}
    (JOB/'scope-inputs.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
    ix=[json.loads(x) for x in (ROOT/paths[-2]).read_text(encoding='utf-8').splitlines()]
    assert {x['item_id'] for x in ix if x['current_kind']=='cultural-concept'}==ids
    first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert first['type']=='thread.started'
    locks={'producer_task_id':first['thread_id'],'identity_source':'stdout.jsonl first thread.started','inputs':[{'path':p,'sha256':sha(ROOT/p)} for p in paths],'status':'working; no review or acceptance'}
    (JOB/'input-locks.json').write_text(json.dumps(locks,ensure_ascii=False,indent=2),encoding='utf-8')
    c=corpus(); counts={}
    for x in items:
        names={x['zh_form']}|{f['zh_form'] for f in forms if f['item_id']==x['item_id']}
        hits=[p['anchor'] for p in c if any(n in p['text'] for n in names)]
        counts[x['item_id']]={'zh':x['zh_form'],'surfaces':sorted(names),'candidate_anchors':hits}
    (JOB/'literal-navigation.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2),encoding='utf-8')
    print('items',len(items),'forms',len(forms),'origins',len(origins),'screening groups',len(groups),'sources',len(scope['sources']))
    for i,x in counts.items():print(i,x['zh'],len(x['candidate_anchors']))
elif sys.argv[1]=='items':
    start,stop=map(int,sys.argv[2:4]); s=json.loads((JOB/'scope-inputs.json').read_text(encoding='utf-8'))
    for x in items[start:stop]:
        i=x['item_id']; print(i,x['zh_form'],x['notes'])
        for f in forms:
            if f['item_id']==i:print('FORM',json.dumps(f,ensure_ascii=False))
        for a in s['origins']:
            if a['item_id']==i:print('ZH',a['claim_id'],a['source_id'],a['claim_text'],'LOC',a['locator'])
        for a in s['old_english_precedents']:
            if a['item_id']==i:print('OLD-N2',a['precedent_id'],a['english_form'],a['source_id'],a['locator'],a['evidence_type'])
elif sys.argv[1]=='read':
    pattern=sys.argv[2]; start=int(sys.argv[3]); budget=int(sys.argv[4]); matches=[p for p in corpus() if re.search(pattern,p['text'])]
    # Optional exact query already fully displayed and recorded in this job.
    # Keep original indices; this only avoids redisplaying complete source paragraphs.
    already=sys.argv[5] if len(sys.argv)>5 else None
    n=0; end=start; reused=[]
    for k in range(start,len(matches)):
        p=matches[k]; line=f"[{k}] {p['anchor']} {p['text']}"
        if already and re.search(already,p['text']):
            reused.append(k); end=k+1; continue
        if n and n+len(line)>budget:break
        print(line); n+=len(line);end=k+1
    print('NEXT',end,'TOTAL',len(matches),'PATTERN',pattern)
    if already:print('ALREADY-DISPLAYED',reused,'VIA',already)
elif sys.argv[1]=='span':
    unit=sys.argv[2]; start,stop=map(int,sys.argv[3:5])
    for p in corpus():
        if p['anchor'].startswith(unit+'-P') and start<=int(p['anchor'].split('-P')[1])<=stop:
            print(p['anchor'],p['text'])
elif sys.argv[1]=='anchors':
    allp=corpus(); wanted=set(sys.argv[2:]); indices={k for k,p in enumerate(allp) if p['anchor'] in wanted}
    indices={j for k in indices for j in range(max(0,k-1),min(len(allp),k+2))}
    for k in sorted(indices):print(allp[k]['anchor'],allp[k]['text'])
elif sys.argv[1]=='named':
    names=set(sys.argv[2].split('|')); s=json.loads((JOB/'scope-inputs.json').read_text(encoding='utf-8'))
    for x in items:
        if x['zh_form'] not in names:continue
        i=x['item_id']; print(i,x['zh_form'],x['notes'])
        gs=[g for g in s['screening_groups'] if i in g.get('item_ids',[]) or 'item:'+i in g['input_ids']]
        selected={a for g in gs for a in g['required_claim_ids']}
        for g in gs:print('SCREEN',g['group_id'],g['mode'],g.get('rationale',''),g.get('limits',''))
        for a in s['origins']:
            if a['item_id']==i and (a['claim_id'] in selected or a['source_id']=='SRC-LOCAL-CRITICAL'):print('ZH',a['claim_id'],a['source_id'],a['claim_text'],'LOC',a['locator'])
        for f in forms:
            if f['item_id']==i:print('FORM',json.dumps(f,ensure_ascii=False))
        for a in s['old_english_precedents']:
            if a['item_id']==i:print('OLD-N2',a['precedent_id'],a['english_form'],a['source_id'],a['locator'],a['evidence_type'])
