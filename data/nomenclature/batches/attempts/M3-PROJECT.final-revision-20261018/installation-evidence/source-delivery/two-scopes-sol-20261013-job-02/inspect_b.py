import json, csv, hashlib
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
def read(p):
    p=Path(p); p=p if p.is_absolute() else ROOT/p
    return json.loads(p.read_text(encoding='utf-8-sig'))
handoff=read('build/native-construction/m3-final-combination-astra-20261013/handoff-bounded-species-culture-v12-20261013.json')
paths=[v['path'] for v in handoff['protected_actual_P'].values()]
paths += [p['producer_path'] for k in ('species_latest','culture_latest') for p in handoff[k]['packages']]
for path in paths:
    d=read(path)
    print('\nPATH',path)
    print('items',len(d['item_records']), 'keys',list(d))
    print('attachments',json.dumps(d['attachments'],ensure_ascii=False))
    print('archive',json.dumps(d['complete_literary_evidence_archive']))
    print('chain paths',sorted({r['effective_inherited_literary_chain']['effective_package_A_path'] for r in d['item_records']}))
    a=read(d['complete_literary_evidence_archive']['candidate_local_path'])
    print('archive keys',list(a))
    for k,v in a.items():
        if isinstance(v,list): print('index',k,len(v),json.dumps(v[:1],ensure_ascii=False)[:2200])
