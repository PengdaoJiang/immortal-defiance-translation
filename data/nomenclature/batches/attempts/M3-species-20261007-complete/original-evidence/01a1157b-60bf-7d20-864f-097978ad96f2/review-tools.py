import sys, json, hashlib, pathlib, re
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
OLD = ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
NEW = ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04'
FILES = {'old':OLD/'species-production.md','new':NEW/'species-production.md','names':OLD/'naming-decisions.md','final':NEW/'naming-decisions-final.md'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def save(name,obj):
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
mode=sys.argv[1]
if mode=='read':
    p=FILES.get(sys.argv[2],ROOT/sys.argv[2]); a=int(sys.argv[3]); b=int(sys.argv[4])
    ls=p.read_text(encoding='utf-8-sig').splitlines()
    print(str(p.relative_to(ROOT)),len(ls),'lines')
    for n in range(a,min(b,len(ls))+1): print(f'{n}: {ls[n-1]}')
elif mode=='verify':
    sub=json.loads((NEW/'production-subject.json').read_text(encoding='utf-8-sig'))
    locks=json.loads((NEW/'handoff-locks.json').read_text(encoding='utf-8-sig'))
    checked=[]
    def walk(x):
        if isinstance(x,dict):
            if 'path' in x and 'sha256' in x:
                p=ROOT/x['path']; actual=sha(p)
                checked.append({'path':x['path'],'expected':x['sha256'],'actual':actual,'match':actual==x['sha256']})
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(sub);walk(locks)
    own=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
    out={'counter_task_id':own['thread_id'],'producer_task_id':sub['producer_task_id'],'subject_sha256':sha(NEW/'production-subject.json'),'handoff_locks_sha256':sha(NEW/'handoff-locks.json'),'checked':checked,'all_match':all(x['match'] for x in checked)}
    save('input-verification.json',out)
    print(json.dumps({k:v for k,v in out.items() if k!='checked'},ensure_ascii=False));print('checks',len(checked))
elif mode=='context':
    data=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    got=[]
    for arg in sys.argv[2:]:
        su,ab=arg.split(':'); a,b=map(int,ab.split('-')); prefix=f'SU-{int(su):06d}-P'
        for r in data:
            if r['paragraph_id'].startswith(prefix) and a<=r['ordinal']<=b:
                print(r['paragraph_id'],r['zh_critical']);got.append({'paragraph_id':r['paragraph_id'],'critical_sha256':r['critical_sha256']})
    log=JOB/'context-displays.jsonl'
    with log.open('a',encoding='utf-8') as f:f.write(json.dumps({'requested':sys.argv[2:],'displayed':got,'note':'display event only; completed reasoning is in reading-notes.md'},ensure_ascii=False)+'\n')
elif mode=='outline':
    for key,p in FILES.items():
        ls=p.read_text(encoding='utf-8-sig').splitlines(); print(key,len(ls),'lines',len(p.read_text(encoding='utf-8-sig')),'chars')
        if key in ['old','new']:
            for i,l in enumerate(ls):
                if l.strip():print(i+1,l[:110])
elif mode=='search':
    pat=re.compile(sys.argv[2])
    for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines():
        r=json.loads(l)
        if pat.search(r['zh_critical']):print(r['paragraph_id'],r['zh_critical'])
