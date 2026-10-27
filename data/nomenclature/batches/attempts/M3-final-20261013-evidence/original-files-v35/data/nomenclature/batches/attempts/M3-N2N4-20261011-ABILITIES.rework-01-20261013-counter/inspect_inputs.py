import sys, json, hashlib
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
ATTEMPTS = ROOT / 'data/nomenclature/batches/attempts'
NEW = ATTEMPTS / 'M3-N2N4-20261011-ABILITIES.rework-01-20261013.producer.json'
OLD = ATTEMPTS / 'M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
A_DIR = ATTEMPTS / 'M3-N2N4-20261011-ABILITIES.final-20261013-adjudication'
C_DIR = ATTEMPTS / 'M3-N2N4-20261011-ABILITIES.final-20261013-counter'
P_DIR = ROOT / 'build/native-construction/m3-p-species-artifacts-20261013/abilities-adjudication-rework-20261013'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def leafs(x, pointer=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leafs(v, pointer+'/'+k)
    elif isinstance(x, list) and x:
        for i,v in enumerate(x): yield from leafs(v, pointer+'/'+str(i))
    else: yield pointer,x
def show(x):
    seen={}
    for p,v in leafs(x):
        text=json.dumps(v,ensure_ascii=False)
        if len(text)>150 and text in seen: print(p, '= SAME VALUE AS',seen[text])
        else:
            print(p, text)
            seen[text]=p
def diff(a,b,p=''):
    if type(a)!=type(b): return [{'pointer':p,'before':a,'after':b}]
    if isinstance(a,dict):
        result=[]
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b: result.append({'pointer':p+'/'+k,'before':a.get(k),'after':b.get(k)})
            else: result.extend(diff(a[k],b[k],p+'/'+k))
        return result
    if isinstance(a,list) and len(a)==len(b):
        return [z for i,(u,v) in enumerate(zip(a,b)) for z in diff(u,v,p+'/'+str(i))]
    return [] if a==b else [{'pointer':p,'before':a,'after':b}]
def log(p,scope):
    with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':digest(p),'displayed_scope':scope,'note':'Display evidence only; actual reading and truncation recovery declared in reading-scope.md'},ensure_ascii=False)+'\n')
if __name__=='__main__':
    mode=sys.argv[1]
    p=read(NEW)
    if mode=='a':
        start,end=map(int,sys.argv[2:]); x=read(A_DIR/'adjudication.json')
        for i,r in enumerate(x['item_adjudications'][start:end], start):
            print(i,r['item_id'],r['selected_english_main'],r['disposition'],r['reason'])
        log(A_DIR/'adjudication.json',{'item_adjudications':[start,end-1],'fields':'item_id, selected_english_main, disposition, complete reason'})
    elif mode=='item':
        i=int(sys.argv[2]);show(p['item_records'][i]);log(NEW,{'item_records':i,'all_leaves':True,'exact_duplicate_values_referenced':True})
    elif mode=='current':
        i=int(sys.argv[2]); path=next(ROOT/x['candidate_local_path'] for x in p['attachments'] if 'rework-01' in x['formal_target_path'] and x['formal_target_path'].endswith('/actual-use-current.jsonl'))
        show(lines(path)[i]);log(path,{'record_zero_based':i,'all_leaves':True,'exact_duplicate_values_referenced':True})
    elif mode=='source':
        start,end=map(int,sys.argv[2:]);path=A_DIR/'source-2695-current.jsonl'
        for i,x in enumerate(lines(path)[start:end],start):print(i,json.dumps(x,ensure_ascii=False))
        log(path,{'records':[start,end-1]})
    elif mode=='lines':
        path=ROOT/sys.argv[2]; start,end=map(int,sys.argv[3:])
        for n,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
            if start<=n<=end:print(f'{n}: {line}')
        log(path,{'lines':[start,end]})
