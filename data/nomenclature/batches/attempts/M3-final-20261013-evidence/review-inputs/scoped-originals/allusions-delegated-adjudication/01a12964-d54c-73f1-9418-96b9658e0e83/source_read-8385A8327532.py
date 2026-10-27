"""Read-only selection from the locked generated Chinese manifests for this A.

This is an evidence reader, not a source transformer or formal pipeline.
It writes only a delivered selection record in this job while unfrozen.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01'

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('Frozen: reader will not create or replace evidence.')
assert digest((ROOT/'build/zh-critical.txt').read_bytes()) == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
mode = sys.argv[1]
paras = [json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
if mode.startswith('soul'):
    docs = [json.loads(l) for l in (P/'literal-occurrences.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    anchors = sorted(d['anchor'] for d in docs if any(m['item_id']=='NOM-002009' for m in d['matches']))
    assert len(anchors)==129
    part=int(mode[-1]); chosen=set(anchors[(part-1)*43:part*43])
elif mode=='focused':
    windows={
      674:[(56,69)], 932:[(55,61)], 933:[(7,15)], 1389:[(51,55)],
      1344:[(1,10)], 1473:[(1,14)], 2030:[(1,4)],
      1170:[(1,4)], 2056:[(24,29)], 2079:[(44,49)],
      1471:[(21,32)], 162:[(40,46)], 1380:[(29,34)], 1381:[(1,5)],
      1935:[(17,23)], 1928:[(16,19)], 1929:[(23,26)], 1755:[(12,18)],
      2014:[(60,64)], 1598:[(20,38)], 805:[(25,31)],
    }
    chosen={d['paragraph_id'] for d in paras if any(a<=d['ordinal']<=b for a,b in windows.get(int(d['source_unit_id'][3:]),[]))}
else:
    raise SystemExit('Unknown selection')
selected=[]
for d in paras:
    if d['paragraph_id'] in chosen:
        selected.append({'anchor':d['paragraph_id'],'text':d['zh_critical'],'text_sha256':d['critical_sha256'],'source':'build/manifests/paragraphs.jsonl'})
assert len(selected)==len(chosen)
out=JOB/f'source-read-{mode}.jsonl'
assert not out.exists()
out.write_text(''.join(json.dumps(d,ensure_ascii=False)+'\n' for d in selected),encoding='utf-8')
for d in selected:
    print(d['anchor'],d['text'])
print('READ SELECTION',mode,len(selected))
