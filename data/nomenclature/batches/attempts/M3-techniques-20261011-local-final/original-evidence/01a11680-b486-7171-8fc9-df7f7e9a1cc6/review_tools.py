"""Read-only repository checks; output only in this job. No installation."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-01'
BL = ROOT / 'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01'
BZ = ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03'
R5_IDS = {f'NOM-{n:06}' for n in [232,576,726,921,1223,1361,1613,1629,1685,1723,2666,2905,3011,3134]}
# Human-selected after reading all 219 additional navigation rows. These are
# context requests, not an automatic classification of every raw string hit.
CONTEXT_INDICES = list(range(7))+[30,31,32,42,43]+list(range(44,76))+list(range(78,89))+[122,124,125,126,130,132,133,134,138,179,180,181,182,184,186,202,203]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def readjson(path):
    return json.loads(path.read_text(encoding='utf-8'))

def writejson(name, value):
    target = JOB / name
    assert target.parent == JOB and not (JOB / 'handoff-locks.json').exists()
    target.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def paragraphs():
    return {x['paragraph_id']:x for x in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines())}

def navigation():
    out = {}
    for name in ['candidate-passages.jsonl','supplement-passages.jsonl','supplement-overlaps.jsonl']:
        for row in map(json.loads,(BL/name).read_text(encoding='utf-8').splitlines()):
            hits = [h for h in row.get('hits',[]) if R5_IDS.intersection(h.get('item_ids',[]))]
            if hits:
                v = out.setdefault(row['anchor'],{'anchor':row['anchor'],'text':row['text'],'hits':[],'navigation_files':[]})
                v['hits'].extend(h for h in hits if h not in v['hits'])
                v['navigation_files'].append(name)
    return out

def extra_rows():
    already = {x['paragraph_id'] for x in readjson(P/'source-evidence.json')['paragraphs']}
    return [x for a,x in sorted(navigation().items()) if a not in already]

def context_ids():
    by=paragraphs(); selected=set();extras=extra_rows()
    for i in CONTEXT_INDICES:
        a=extras[i]['anchor']
        if '-P' not in a:continue
        unit,p=a.split('-P');ordinal=int(p)
        for k in range(max(1,ordinal-2),ordinal+3):
            b=f'{unit}-P{k:04}'
            if b in by:selected.add(b)
    for unit,lo,hi in [(25,30,36),(26,1,8),(795,33,40),(1069,38,57),(1070,14,32),(1194,27,44),(1363,29,38),(1512,30,34)]:
        selected.update(f'SU-{unit:06}-P{k:04}' for k in range(lo,hi+1) if f'SU-{unit:06}-P{k:04}' in by)
    return selected

def context_unread():
    already={x['paragraph_id'] for x in readjson(P/'source-evidence.json')['paragraphs']} | set(navigation())
    return sorted(context_ids()-already)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'extra':
        start,end = map(int,sys.argv[2:4]); rows=extra_rows(); by=paragraphs()
        for n,x in enumerate(rows[start:end],start):
            if x['anchor'] in by:
                assert by[x['anchor']]['zh_critical']==x['text']
            print(n,x['anchor'],'|'.join(h['form'] for h in x['hits']),x['text'].strip())
        print('range',start,min(end,len(rows)),'total',len(rows))
    elif mode == 'windows':
        by=paragraphs()
        for spec in sys.argv[2:]:
            unit,limits=spec.split(':');lo,hi=map(int,limits.split('-'))
            for ordinal in range(lo,hi+1):
                a=f'SU-{int(unit):06}-P{ordinal:04}'
                if a in by: print(a,by[a]['zh_critical'].strip())
    elif mode == 'context':
        start,end=map(int,sys.argv[2:4]); rows=context_unread();by=paragraphs()
        for a in rows[start:end]:print(a,by[a]['zh_critical'].strip())
        print('context range',start,min(end,len(rows)),'total',len(rows))
