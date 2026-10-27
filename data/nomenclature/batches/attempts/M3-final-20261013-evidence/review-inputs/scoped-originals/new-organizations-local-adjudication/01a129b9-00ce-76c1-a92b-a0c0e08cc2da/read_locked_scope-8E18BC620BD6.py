"""Read-only, deduplicated display of locked source paragraphs and effective P/C fields."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(r'.')
P = ROOT / 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
C = ROOT / 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-01'

def table(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig'), delimiter='\t'))

packets = {}
for filename in ('source-packets.jsonl', 'additional-source-windows.jsonl'):
    for line in (C / filename).read_text(encoding='utf-8-sig').splitlines():
        row = json.loads(line)
        old = packets.get(row['paragraph_id'])
        assert old is None or old['critical_sha256'] == row['critical_sha256']
        packets[row['paragraph_id']] = row
uses = table(P / 'use-map.tsv')
cuses = table(C / 'use-dispositions.tsv')
overrides = table(P / 'use-overrides.tsv')
coverrides = table(C / 'override-dispositions.tsv')
for p, c in zip(uses, cuses):
    assert all(p[k] == c[k] for k in ('anchor', 'start', 'end', 'surface', 'paragraph_sha256', 'local_key'))
    assert p['english_name_fragment'] == c['P_english_name_fragment']
    assert p['disposition'] == c['P_disposition']
for p, c in zip(overrides, coverrides):
    assert p['english_construction'] == c['P_english_construction']
    assert p['limits'] == c['P_limits']
start, stop = map(int, sys.argv[1:3])
for n, anchor in list(enumerate(sorted(packets), 1))[start:stop]:
    row = packets[anchor]
    print(f'[{n}/{len(packets)} {anchor}] {row["zh_critical"]}')
    for line, (p, c) in enumerate(zip(uses, cuses), 2):
        if p['anchor'] != anchor:
            continue
        print(f' P{line} {p["start"]}:{p["end"]} {p["surface"]} {p["local_key"]} {p["disposition"]} => {p["english_name_fragment"]} | C={c["C_disposition"]} {c["finding_id"]}')
    for line, (p, c) in enumerate(zip(overrides, coverrides), 2):
        if p['anchor'] != anchor:
            continue
        print(f' O{line} {p["local_key"]} [{p["chinese_unit_or_context"]}] => {p["english_construction"]} | {p["limits"]} | C={c["C_disposition"]} {c["finding_id"]}')
