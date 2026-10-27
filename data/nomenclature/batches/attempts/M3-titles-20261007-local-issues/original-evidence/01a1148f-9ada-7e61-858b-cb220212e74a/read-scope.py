"""Read-only source navigation; outputs only this job's bounded input extracts.
No literary decisions, source changes, formal IDs, or acceptance are produced.
"""
import csv, json, hashlib, pathlib, sys, collections
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
def js(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))
def rows(path):
    return list(csv.DictReader((ROOT / path).open(encoding='utf-8-sig'), delimiter='\t'))
def write(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
if sys.argv[1] == 'extract':
    p78='build/cli-construction/m3-reviewed-representation-20261007-n/job-01/items.json'
    p80='build/cli-construction/m3-reviewed-representation-20261007-n/job-03/item-decisions.jsonl'
    ex={x['item_id'] for x in js(p78)['items']}
    ex.update(json.loads(x)['item_id'] for x in (ROOT/p80).read_text(encoding='utf-8-sig').splitlines())
    ex.update(f'NOM-{x:06d}' for x in [5,22,429,509,652,774,794,834,956,1017,1204,1417,1430,1431,1522])
    selected=[x for x in rows('data/nomenclature/items.tsv') if x['research_status']!='deprecated' and (x['kind']=='institution' or x['kind']=='title' and x['item_id'] not in ex)]
    assert collections.Counter(x['kind'] for x in selected)=={'institution':83,'title':260}
    ids={x['item_id'] for x in selected}
    manifest=js('data/nomenclature/manifest.json')
    screening_path=manifest['screening_evidence']['path']
    groups=[x for x in js(screening_path)['dispositions'] if ids.intersection(x.get('item_ids',[])) or any('item:'+i in x['input_ids'] for i in ids)]
    forms=[x for x in rows('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    origins=[x for x in rows('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
    names=[x for x in rows('data/nomenclature/name-analysis.tsv') if x['item_id'] in ids and x['status'] in ['reviewed','approved']]
    write('scope-inputs.json',{'items':selected,'forms':forms,'screening':groups,'supported_chinese_origins':origins,'name_analyses':names})
    paths=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/name-analysis.tsv','data/nomenclature/manifest.json','data/editorial/m2-chinese-nomenclature-snapshot.json','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl',screening_path,p78,p80]
    write('input-locks.json',[{'path':p,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest().upper()} for p in paths])
    surfaces=collections.defaultdict(set)
    for x in selected+forms: surfaces[x['zh_form']].add(x['item_id'])
    counts=collections.Counter(); unique=0; chars=0
    with (JOB/'recall-paragraphs.jsonl').open('w',encoding='utf-8') as out:
        for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
            p=json.loads(line); matches={s:sorted(v) for s,v in surfaces.items() if s in p['zh_critical']}
            if matches:
                out.write(json.dumps({'anchor':p['paragraph_id'],'text':p['zh_critical'],'matches':matches},ensure_ascii=False)+'\n')
                unique+=1;chars+=len(p['zh_critical'])
                counts.update({i for v in matches.values() for i in v})
    write('recall-counts.json',{'warning':'mechanical substring recall only; all unread until explicit literary record','paragraph_count':unique,'characters':chars,'items':dict(counts)})
    print(unique,chars,counts.most_common(20))
elif sys.argv[1]=='items':
    data=json.loads((JOB/'scope-inputs.json').read_text(encoding='utf-8'))
    ids={f'NOM-{int(x):06d}' for x in sys.argv[2].split(',')}
    for x in data['items']:
        if x['item_id'] in ids:
            print(x['item_id'],x['zh_form'],x['notes'])
            for k in ['forms','name_analyses','supported_chinese_origins']:
                for row in data[k]:
                    if row['item_id']==x['item_id']:print(k,json.dumps(row,ensure_ascii=False))
elif sys.argv[1]=='read':
    ids={f'NOM-{int(x):06d}' for x in sys.argv[2].split(',')}
    found=[]
    for line in (JOB/'recall-paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(line)
        if any(ids.intersection(v) for v in p['matches'].values()): found.append(p)
    start=int(sys.argv[3]) if len(sys.argv)>3 else 0
    end=int(sys.argv[4]) if len(sys.argv)>4 else len(found)
    print('MATCH PARAGRAPHS',len(found),'DISPLAY',start,end)
    for n,p in enumerate(found[start:end],start):print(str(n),p['anchor'],p['text'])
elif sys.argv[1]=='extra':
    import re
    ids={f'NOM-{int(x):06d}' for x in sys.argv[2].split(',')}
    seen=set()
    for line in (JOB/'recall-paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(line)
        if any(ids.intersection(v) for v in p['matches'].values()):seen.add(p['anchor'])
    found=[]
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        p=json.loads(line)
        if p['paragraph_id'] not in seen and re.search(sys.argv[3],p['zh_critical']):found.append(p)
    start=int(sys.argv[4]);end=int(sys.argv[5])
    print('INCREMENTAL RECALL',len(found),'DISPLAY',start,end)
    for n,p in enumerate(found[start:end],start):print(n,p['paragraph_id'],p['zh_critical'])
