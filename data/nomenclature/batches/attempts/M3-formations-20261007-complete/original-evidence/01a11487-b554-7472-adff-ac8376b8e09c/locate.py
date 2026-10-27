"""Read-only corpus locator; writes only this job's bounded input extracts.
No English choices, identities, acceptance, or literary coverage are inferred.
"""
import csv, hashlib, json, pathlib, sys

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def js(p): return json.loads((ROOT / p).read_text(encoding='utf-8-sig'))
def table(p): return list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig'), delimiter='\t'))
def lines(p): return [json.loads(s) for s in (ROOT/p).read_text(encoding='utf-8-sig').splitlines()]
def save(name, data): (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if (JOB/'handoff-locks.json').exists() and sys.argv[1] in ('inputs','shorts','supplement','seal-gaps'):
    raise SystemExit('Frozen job: extraction may be reproduced in a copy, not overwritten here.')

if sys.argv[1] == 'inputs':
    items=[x for x in table('data/nomenclature/items.tsv') if x['kind']=='formation' and x['research_status']!='deprecated']
    ids={x['item_id'] for x in items}
    paths=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/english-precedents.tsv','data/research/sources.tsv','data/nomenclature/manifest.json','data/editorial/m2-chinese-nomenclature-snapshot.json','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl']
    manifest=js('data/nomenclature/manifest.json'); paths.append(manifest['screening_evidence']['path'])
    groups=[x for x in js(paths[-1])['dispositions'] if ids.intersection(x.get('item_ids',[])) or ids.intersection(s.removeprefix('item:') for s in x['input_ids'])]
    forms=[x for x in table('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    origins=[x for x in table('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
    prec=[x for x in table('data/nomenclature/english-precedents.tsv') if x['item_id'] in ids]
    source_ids={x['source_id'] for x in origins+prec}
    sources=[x for x in table('data/research/sources.tsv') if x['source_id'] in source_ids]
    index=[x for x in lines(paths[-2]) if x['item_id'] in ids]
    old=[]
    for p in sorted({a['dossier_path'] for x in index for a in x['old_m3_dossier_locations']}):
        paths.append(p)
        old.extend({'path':p,'record':x} for x in js(p)['item_records'] if x['item_id'] in ids)
    assert len(items)==78
    save('inputs.json',dict(items=items,forms=forms,origins=origins,screening_groups=groups,sources=sources,old_precedents=prec,old_m3=old))
    save('input-locks.json',[dict(path=p,sha256=sha(ROOT/p)) for p in dict.fromkeys(paths)])
    spellings=sorted({x['zh_form'] for x in items+forms},key=len,reverse=True)
    ps=lines('build/manifests/paragraphs.jsonl')+lines('build/manifests/paratext.jsonl')
    ps.extend(dict(paragraph_id=x['source_unit_id']+'#heading',source_unit_id=x['source_unit_id'],source_line=x['source_line_start'],zh_critical=x['heading_critical']) for x in lines('build/manifests/source-units.jsonl'))
    ps.sort(key=lambda x:x['source_line'])
    hits=[]
    for p in ps:
        found=[s for s in spellings if s in p['zh_critical']]
        if found:hits.append(dict(anchor=p['paragraph_id'],text=p['zh_critical'],forms=found))
    (JOB/'located.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in hits),encoding='utf-8')
    print('fixed',len(items),'items',len(forms),'forms',len(hits),'paragraph/heading hits')
elif sys.argv[1]=='read':
    ps=[json.loads(s) for s in (JOB/'located.jsonl').read_text(encoding='utf-8').splitlines()]
    start,end=map(int,sys.argv[2:4])
    for n in range(start-1,min(end,len(ps))):
        p=ps[n];print(f"{n+1} {p['anchor']} [{','.join(p['forms'])}]\n{p['text']}")
elif sys.argv[1]=='context':
    ps=lines('build/manifests/paragraphs.jsonl')
    for p in ps:
        if any(p['paragraph_id'].startswith(s) for s in sys.argv[2:]): print(p['paragraph_id'],p['zh_critical'])
elif sys.argv[1]=='shorts':
    old={json.loads(s)['anchor'] for s in (JOB/'located.jsonl').read_text(encoding='utf-8').splitlines()}
    ps=lines('build/manifests/paragraphs.jsonl')+lines('build/manifests/paratext.jsonl')
    ps.extend(dict(paragraph_id=x['source_unit_id']+'#heading',source_line=x['source_line_start'],zh_critical=x['heading_critical']) for x in lines('build/manifests/source-units.jsonl'))
    ps.sort(key=lambda x:x['source_line'])
    hits=[dict(anchor=p['paragraph_id'],text=p['zh_critical']) for p in ps if '阵' in p['zh_critical'] and p['paragraph_id'] not in old]
    (JOB/'shorts.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in hits),encoding='utf-8')
    print('additional unjudged candidates',len(hits))
elif sys.argv[1]=='shortread':
    ps=[json.loads(s) for s in (JOB/'shorts.jsonl').read_text(encoding='utf-8').splitlines()]
    start,end=map(int,sys.argv[2:4])
    for n in range(start-1,min(end,len(ps))):
        p=ps[n];print(f"S{n+1} {p['anchor']}\n{p['text']}")
elif sys.argv[1]=='supplement':
    # Explicit literary questions determine these windows; no semantic inference.
    windows={139:(1,15),144:(1,99),166:(1,99),171:(1,30),193:(1,99),194:(1,99),260:(35,65),602:(10,25),603:(1,35),609:(40,60),815:(1,99),911:(1,31),929:(20,45),944:(15,50),992:(20,35),1014:(35,55),1070:(1,24),1111:(1,40),1116:(1,99),1119:(1,99),1166:(1,40),1171:(25,55),1172:(1,52),1270:(1,99),1291:(25,65),1331:(1,40),1341:(25,99),1342:(1,99),1469:(1,99),1471:(1,99),1563:(15,40),1642:(1,55),1643:(1,40),1649:(15,55),1650:(1,40),1719:(20,60),1720:(1,99),1721:(1,99),1722:(1,99),1723:(1,99),1724:(1,99),1725:(1,99),1726:(1,99),1727:(1,99),1728:(1,99),1757:(1,99),1758:(1,99),1759:(1,99),1760:(1,99),1761:(1,99),1762:(1,99),1763:(1,99),1764:(1,99),1765:(1,99),1766:(1,99),1767:(1,99),1768:(1,99),1769:(1,99),1770:(1,99),1771:(1,99),1772:(1,99),1773:(1,99),1774:(1,99),1775:(1,99),1845:(50,75),1847:(1,99),1862:(1,99),1871:(15,99)}
    old={json.loads(s)['anchor'] for f in ('located.jsonl','shorts.jsonl') for s in (JOB/f).read_text(encoding='utf-8').splitlines()}
    hits=[]
    for p in lines('build/manifests/paragraphs.jsonl'):
        a=p['paragraph_id'];c=int(a[3:9]);n=int(a[11:]);t=p['zh_critical']
        selected=(c in windows and windows[c][0]<=n<=windows[c][1]) or ('残影' in t and ('禁' in t or '圈' in t)) or ('莲花' in t and '禁' in t) or ('心轮' in t) or ('花' in t and any(s in t for s in ('第一花','第二花','第三花','第四花','第五花','八门')))
        if selected and a not in old:hits.append(dict(anchor=a,text=t))
    (JOB/'supplement.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in hits),encoding='utf-8')
    print('unread supplement paragraphs',len(hits))
elif sys.argv[1]=='suppread':
    ps=[json.loads(s) for s in (JOB/'supplement.jsonl').read_text(encoding='utf-8').splitlines()]
    start,end=map(int,sys.argv[2:4])
    for n in range(start-1,min(end,len(ps))):
        p=ps[n];print(f"N{n+1} {p['anchor']}\n{p['text']}")
elif sys.argv[1]=='seal-gaps':
    # Explicitly selected and read by P; stable anchors, not a semantic recognizer.
    chosen='''000602-P0033,000602-P0034,000602-P0039,000762-P0030,000762-P0055,000763-P0004,000764-P0033,000764-P0034,000764-P0035,000764-P0036,000764-P0038,000764-P0039,000764-P0040,000764-P0043,000764-P0050,000765-P0039,000765-P0040,000765-P0045,000765-P0059,000766-P0001,000766-P0049,000766-P0051,000767-P0005,000767-P0073,000769-P0021,000771-P0006,000771-P0012,000771-P0014,000771-P0016,000772-P0036,000772-P0037,000772-P0038,000772-P0040,000772-P0041,000772-P0042,000772-P0044,000772-P0047,000773-P0003,000773-P0005,000773-P0007,000773-P0021,000773-P0022,000773-P0024,000773-P0027,000773-P0033,000773-P0034,000773-P0039,000773-P0054,000773-P0055,000774-P0016,000774-P0021,000774-P0023,000774-P0032,000774-P0035,000775-P0002,000776-P0019,000776-P0021,000776-P0023,000776-P0033,000780-P0049,000780-P0073,001563-P0007'''
    wanted={'SU-'+a for a in chosen.split(',')}
    rows=[dict(anchor=p['paragraph_id'],text=p['zh_critical']) for p in lines('build/manifests/paragraphs.jsonl') if p['paragraph_id'] in wanted]
    assert len(rows)==len(wanted)==62
    (JOB/'seal-gaps.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
