"""Read-only scoped rendering of locked review inputs; no literary decisions."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(r'.')
P = ROOT / 'build/cli-construction/resume-m2-current-name106-20261004-l/job-01'
K = ROOT / 'build/cli-construction/resume-m2-fullpool-linkage-astra-20261004-k/job-01'
M = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def table(path, key):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter='\t')}
proposal = js(P / 'name-fields-before-after.json')
windows = {p['paragraph_id']: p for r in js(K / 'name-local-windows.json')['rows'] for p in r['window']}
windows.update({p['paragraph_id']: p for p in js(P / 'added-windows.json')['paragraphs']})
items = table(M / 'nomenclature/items.tsv', 'item_id')
claims = table(M / 'nomenclature/chinese-origins.tsv', 'claim_id')
groups = {g['group_id']: g for g in js(M / 'nomenclature/input-dispositions.json')['dispositions']}
if __name__ == '__main__':
    start, end = map(int, sys.argv[1:3])
    for idx, row in enumerate(proposal['rows'][start-1:end], start):
        print('\n###', idx, row['name_analysis_id'], row['item_id'], row['zh_form'])
        for field in proposal['fields']:
            before, after = row['before'][field], row['after'][field]
            print(field, after)
            if before != after:
                print('  BEFORE:', before)
        print('P理由:', row['judgment'], '未定:', row['remaining_uncertainty'])
        print('ITEM:', items[row['item_id']]['notes'])
        for gid in row['current_group_ids']:
            g = groups[gid]
            print('GROUP:', gid, g.get('in_book_interpretation'), '限界:', g.get('limits'))
        for cid in row['required_claim_ids']:
            c = claims[cid]
            print('CLAIM:', cid, c['source_id'], c['accessed_at'], c['claim_text'], '来源事实:', c['evidence_excerpt_or_fact'])
        for anchor in row['read_anchors']:
            w = windows[anchor]
            print(anchor, w['zh_critical'])
