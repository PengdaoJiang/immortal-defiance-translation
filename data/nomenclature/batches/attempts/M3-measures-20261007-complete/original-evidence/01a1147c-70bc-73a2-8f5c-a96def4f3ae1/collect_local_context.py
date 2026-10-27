"""Copy only explicitly selected critical-text paragraphs for this P's local reading.
No corpus edits, classification or validation bypass; originals remain immutable.
"""
import json
from pathlib import Path

ROOT = Path(r'.')
FIXED = ROOT / 'build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl'
RANGES = [(125,28,32),(874,8,13),(1850,50,54),(1486,1,7),(1567,27,31),
          (1859,5,9),(1867,30,38),(1925,7,11),(1969,1,5),(1316,28,40),
          (942,52,55),(944,21,23),(143,26,30),(626,48,51),(856,39,43),
          (849,1,3),(1118,25,29),(1220,26,30),(1615,3,9),(1696,5,8),
          (1827,53,55),(1828,4,6),(1761,20,22),(1776,34,36),(1781,54,57),
          (2027,40,45),(1395,51,54),(1245,30,33),(1927,45,59)]
ids = {f'SU-{u:06d}-P{p:04d}' for u,a,b in RANGES for p in range(a,b+1)}
rows = [json.loads(s) for s in FIXED.read_text('utf-8-sig').splitlines()]
selected = [r for r in rows if r['paragraph_id'] in ids]
assert len(selected) == len(ids)
changed = {'SU-000169-P0097','SU-000289-P0026','SU-000298-P0025'}
current = [json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines()]
out = {'purpose':'Exact selected inputs, not a new Chinese critical edition',
       'fixed_path':str(FIXED.relative_to(ROOT)), 'ranges':RANGES,'paragraphs':selected,
       'version_comparison':[{'old':r,'current':next(c for c in current if c['paragraph_id']==r['paragraph_id'])} for r in rows if r['paragraph_id'] in changed]}
Path('inputs/local-context.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf-8')
print('Copied',len(selected),'selected paragraphs and three version comparisons')
