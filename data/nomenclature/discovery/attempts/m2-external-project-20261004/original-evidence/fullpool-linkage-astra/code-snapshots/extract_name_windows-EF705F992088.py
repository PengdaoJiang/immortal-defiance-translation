"""Mechanical, Chinese-only reading aid for the 106 unresolved name rows."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path('.')
JOB=Path(__file__).parent
audit=json.loads((JOB/'dependency-audit.json').read_text(encoding='utf-8'))
critical=ROOT/'build/zh-critical.txt'
assert hashlib.sha256(critical.read_bytes()).hexdigest().upper()=='D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
anchors={r['item']['context_anchor'] for r in audit['name_rows']}
wanted=set()
for anchor in anchors:
    if anchor.endswith('#heading'):
        unit=anchor.split('#')[0]
        wanted.update(f'{unit}-P{i:04d}' for i in (1,2))
        continue
    unit,ordinal=anchor.rsplit('-P',1)
    wanted.update(f'{unit}-P{i:04d}' for i in (int(ordinal)-1,int(ordinal),int(ordinal)+1) if i>0)
paragraphs={}
with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    for line in f:
        p=json.loads(line)
        if p['paragraph_id'] in wanted:
            assert hashlib.sha256(p['zh_critical'].encode('utf-8')).hexdigest().upper()==p['critical_sha256']
            paragraphs[p['paragraph_id']]={k:p[k] for k in ('paragraph_id','source_unit_id','source_line','zh_critical','critical_sha256')}
with (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8') as f:
    for line in f:
        u=json.loads(line);key=u['source_unit_id']+'#heading'
        if key in anchors:
            text=u['heading_critical']
            paragraphs[key]=dict(paragraph_id=key,source_unit_id=u['source_unit_id'],source_line=u['source_line_start'],zh_critical=text,critical_sha256=hashlib.sha256(text.encode('utf-8')).hexdigest().upper())
assert anchors<=set(paragraphs)
rows=[]
for r in audit['name_rows']:
    anchor=r['item']['context_anchor']
    if anchor.endswith('#heading'):
        unit=anchor.split('#')[0];keys=[anchor]+[f'{unit}-P{i:04d}' for i in (1,2)]
    else:
        unit,ordinal=anchor.rsplit('-P',1)
        keys=[f'{unit}-P{i:04d}' for i in (int(ordinal)-1,int(ordinal),int(ordinal)+1) if i>0]
    rows.append(dict(name_analysis_id=r['name']['name_analysis_id'],item_id=r['item']['item_id'],line=r['line'],anchor=anchor,window=[paragraphs[k] for k in keys if k in paragraphs]))
if len(sys.argv)>1:rows=rows[int(sys.argv[1]):int(sys.argv[2])]
print(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
