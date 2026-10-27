from pathlib import Path
import json
import sys

ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-artifact-counter-daomo-titles-20261011-dy/job-02'
C = ROOT / 'build/cli-construction/m3-daomo-counter-residual-title-producer-20261011-ea/job-01'
def jrows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]

paragraphs = {}
for path in (P / 'source-windows.jsonl', C / 'supplemental-source-windows.jsonl'):
    for row in jrows(path):
        if row['paragraph_id'] in paragraphs:
            assert row['zh_critical'] == paragraphs[row['paragraph_id']]['zh_critical']
        paragraphs[row['paragraph_id']] = row
uses = jrows(C / 'use-review.jsonl')
mode = sys.argv[1]
if mode == 'source':
    first, last = map(int, sys.argv[2:4])
    for n, (pid, row) in enumerate(sorted(paragraphs.items())):
        if first <= n < last:
            print(f'[{n}] {pid} {row["zh_critical"].strip()}')
            for u in uses:
                p = u['reviewed_producer_record']
                if p.get('paragraph_id') == pid:
                    print(' USE', u['producer_record_index_zero_based'], p['span_codepoints_zero_based'], p['old_zh'], '=>', p['english_naming_fragment'], '|', p['disposition'])
                    print(' C:', u['C_disposition'], u['C_reason'])
elif mode == 'extras':
    keys = {'paragraph_id','source_line','source_sha256','paragraph_sha256','span_codepoints_zero_based','old_zh','item_id','disposition','english_naming_fragment','reason','scope'}
    for u in uses:
        p = u['reviewed_producer_record']
        extra = {k:v for k,v in p.items() if k not in keys}
        if extra:
            print(u['producer_record_index_zero_based'], json.dumps(extra, ensure_ascii=False))
    for label, values in [('P reason', [u['reviewed_producer_record']['reason'] for u in uses]), ('P scope',[u['reviewed_producer_record'].get('scope') for u in uses])]:
        for value in dict.fromkeys(values):
            print(label, value)
elif mode == 'reviews':
    for name in ['field-review.json','combination-review.json']:
        print(name)
        print((C/name).read_text(encoding='utf-8'))
