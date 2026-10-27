"""Read-only source extraction for the assigned 106 items; no formal projection."""
import csv, hashlib, json, pathlib

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
OUT = JOB / 'inputs'
OUT.mkdir(exist_ok=True)
locks = []
def read(path):
    p = ROOT / path
    b = p.read_bytes()
    locks.append({'path': path, 'sha256': hashlib.sha256(b).hexdigest().upper()})
    return b.decode('utf-8-sig')
def table(path):
    return list(csv.DictReader(read(path).splitlines(), delimiter='\t'))
def write(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

items = [x for x in table('data/nomenclature/items.tsv') if x['kind']=='species' and x['research_status']!='deprecated']
ids = {x['item_id'] for x in items}
assert len(ids)==106
write('items.json', items)
for name in ['forms', 'chinese-origins', 'dossiers', 'english-precedents', 'rendering-candidates', 'name-analysis']:
    rows = [x for x in table('data/nomenclature/'+name+'.tsv') if x['item_id'] in ids]
    write(name+'.json', rows)
manifest = json.loads(read('data/nomenclature/manifest.json'))
write('manifest.json', manifest)
screen = json.loads(read(manifest['screening_evidence']['path']))
groups = [g for g in screen['dispositions'] if ids.intersection(g.get('item_ids',[])) or any('item:'+i in g['input_ids'] for i in ids)]
write('screening-groups.json', groups)
sources = table('data/research/sources.tsv')
source_ids = {x['source_id'] for n in ['chinese-origins', 'english-precedents'] for x in json.loads((OUT/(n+'.json')).read_text(encoding='utf-8'))}
write('sources.json', [x for x in sources if x['source_id'] in source_ids])
index = [json.loads(x) for x in read('build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl').splitlines()]
assert {x['item_id'] for x in index if x['current_kind']=='species' and x['research_status']!='deprecated'} == ids
write('navigation.json', [x for x in index if x['item_id'] in ids])
snapshot = json.loads(read('data/editorial/m2-chinese-nomenclature-snapshot.json'))
write('snapshot-metadata.json', {k:v for k,v in snapshot.items() if not isinstance(v,list) and k!='items'})
read('build/zh-critical.txt')
paragraphs = [json.loads(x) for x in read('build/manifests/paragraphs.jsonl').splitlines()]
paragraphs += [json.loads(x) for x in read('build/manifests/paratext.jsonl').splitlines()]
units = [json.loads(x) for x in read('build/manifests/source-units.jsonl').splitlines()]
paragraphs += [{'paragraph_id': x['source_unit_id']+'#heading','source_unit_id':x['source_unit_id'],'source_line':x['source_line_start'],'zh_critical':x['heading_critical']} for x in units]
paragraphs.sort(key=lambda p:p['source_line'])
forms = json.loads((OUT/'forms.json').read_text(encoding='utf-8'))
terms = {x['item_id']:[x['zh_form']] + [f['zh_form'] for f in forms if f['item_id']==x['item_id']] for x in items}
hits = []
for p in paragraphs:
    matched = {i:[f for f in fs if f in p['zh_critical']] for i,fs in terms.items()}
    matched = {i:fs for i,fs in matched.items() if fs}
    if matched:
        hits.append({'anchor':p['paragraph_id'],'text':p['zh_critical'],'matches':matched})
(OUT/'lexical-hits.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in hits),encoding='utf-8')
write('input-locks.json',locks)
print('106 items; lexical navigation only, not read or disambiguated:', len(hits), 'paragraphs', sum(len(x['text']) for x in hits), 'characters')
for x in items:
    n=sum(x['item_id'] in h['matches'] for h in hits)
    print(x['item_id'],x['zh_form'],n)
