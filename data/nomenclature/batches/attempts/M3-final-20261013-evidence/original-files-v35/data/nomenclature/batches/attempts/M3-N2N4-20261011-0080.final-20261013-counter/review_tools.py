from pathlib import Path
import json,hashlib,collections,sys
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013.producer.json'
P=json.loads((ROOT/PP).read_text('utf-8-sig'))
ARCH=json.loads((ROOT/P['complete_literary_evidence_archive']['candidate_local_path']).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def resolve(path,h=None):
    p=ROOT/path
    if p.is_file() and (h is None or sha(p)==h):return p
    for a in ARCH['files']:
        if (a['original_path']==path or a.get('formal_target_path')==path or h and a['sha256']==h) and (h is None or a['sha256']==h):
            p=ROOT/a['candidate_local_path']
            if p.is_file() and (h is None or sha(p)==h):return p
    raise FileNotFoundError((path,h))
def asset(name):
    a=next(a for a in P['attachments'] if a['formal_target_path'].endswith('/'+name))
    p=resolve(a['candidate_local_path'],a['sha256'])
    return [json.loads(s) for s in p.read_text('utf-8-sig').splitlines()] if p.suffix=='.jsonl' else json.loads(p.read_text('utf-8-sig'))
def write(name,x):
    p=JOB/name
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def inspect():
    print('P structural keys:',P['item_records'][0].keys())
    for a in P['attachments']+[P['complete_literary_evidence_archive']]:
        p=resolve(a['candidate_local_path'],a['sha256']);print(p.name,sha(p),p.stat().st_size)
    u=asset('actual-use-current.jsonl')
    print('use payload shape counts',collections.Counter(tuple(x['current_projection']['payload']) for x in u))
    for i in [1,2,3,550,554,1040,1529,1530,1551]:
        print('USE',i+1,dump(u[i]['current_projection']))
    print('handoff keys',asset('exact-P-scope-handoffs.jsonl')[0].keys())
if __name__=='__main__':
    if sys.argv[1]=='inspect':inspect()
