import csv, json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
items = list(csv.DictReader((JOB/'selected-realm-items.tsv').open(encoding='utf-8-sig', newline=''), delimiter='\t'))
anchor_to_items = {}
for row in items:
    anchor_to_items.setdefault(row['context_anchor'], []).append(row['item_id'])
paragraph_ids = {a for a in anchor_to_items if '#heading' not in a}
unit_ids = {a.split('#', 1)[0] for a in anchor_to_items if '#heading' in a}
paragraphs = {}
with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    for line in f:
        r = json.loads(line)
        if r['paragraph_id'] in paragraph_ids:
            paragraphs[r['paragraph_id']] = r
units = {}
with (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8') as f:
    for line in f:
        r = json.loads(line)
        if r['source_unit_id'] in unit_ids:
            units[r['source_unit_id']] = r
missing = sorted(paragraph_ids - paragraphs.keys()) + sorted(unit_ids - units.keys())
if missing:
    raise SystemExit(f'missing target anchors: {missing}')

records = []
for row in items:
    a = row['context_anchor']
    if a.endswith('#heading'):
        u = units[a.split('#',1)[0]]
        records.append({'kind':'heading','anchor':a,'item_id':row['item_id'],'zh_form':row['zh_form'],'title_critical':u['heading_critical'],'volume_id':u['volume_id'],'volume_title_zh':u['volume_title_zh']})
    else:
        p = paragraphs[a]
        records.append({'kind':'paragraph','anchor':a,'paragraph_id':p['paragraph_id'],'item_id':row['item_id'],'zh_form':row['zh_form'],'zh_critical':p['zh_critical']})
with (JOB/'selected-realm-contexts-by-item.jsonl').open('w',encoding='utf-8',newline='') as f:
    for r in records:
        f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
unique_records = {}
for r in records:
    unique_records.setdefault(r['anchor'], r)
with (JOB/'selected-realm-contexts-unique.jsonl').open('w',encoding='utf-8',newline='') as f:
    for a in anchor_to_items:
        r = dict(unique_records[a]); r['item_ids'] = anchor_to_items[a]
        f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
print(json.dumps({'items':len(items),'unique_anchors':len(anchor_to_items),'paragraph_ids_read':len(paragraphs),'headings_read':len(units),'missing':missing,'context_ids':list(anchor_to_items)},ensure_ascii=False,indent=2))
