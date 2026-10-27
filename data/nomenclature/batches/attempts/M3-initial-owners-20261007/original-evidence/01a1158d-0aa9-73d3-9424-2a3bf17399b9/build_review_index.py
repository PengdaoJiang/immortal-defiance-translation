"""Serialize this C's authored per-item opinions; never modify a candidate."""
import csv, hashlib, json
from pathlib import Path
J=Path(__file__).resolve().parent
if (J/'handoff-locks.json').exists(): raise SystemExit('Frozen C: index regeneration forbidden.')
P=Path('./build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01')
assert hashlib.sha256((P/'owner-promotion.json').read_bytes()).hexdigest().upper()=='11B39B6D61D78A6A305AB2B54F13D6C46A73CC252C131CB9BD60AAADFF896AC1'
p=json.loads((P/'owner-promotion.json').read_text('utf-8'))
opinions={}
for line in (J/'counter-decisions.txt').read_text('utf-8').splitlines():
    iid,reason=line.split('|',1)
    assert iid not in opinions and reason
    opinions[iid]=reason
ops={o['item_id']:o for o in p['entity_operations']}
assert len(opinions)==171 and set(opinions)==set(ops)
with (J/'item-review.tsv').open('w',encoding='utf-8',newline='') as f:
    cols=['item_id','package','zh_form','formal_old','candidate_old_json','proposed_owner','entity_operation','en_preferred','pinyin','entity_status','first_source_unit','counter_opinion','counter_reason']
    writer=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n');writer.writeheader()
    for u in p['item_field_updates']:
        iid=u['key']['item_id'];o=ops[iid];e=o['new']
        writer.writerow(dict(item_id=iid,package=u['package'],zh_form=e['zh_canonical'],formal_old=u['old'],candidate_old_json=json.dumps(u['candidate_owner_precondition']),proposed_owner=u['new'],entity_operation=o['operation'],en_preferred=e['en_preferred'],pinyin=e['pinyin'],entity_status=e['status'],first_source_unit=e['first_source_unit'],counter_opinion='support-with-existing-limits',counter_reason=opinions[iid]))
print(json.dumps({'items':len(opinions),'sha256':hashlib.sha256((J/'item-review.tsv').read_bytes()).hexdigest().upper()}))
