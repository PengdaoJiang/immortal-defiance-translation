import json, hashlib, csv, collections, sys
from pathlib import Path
ROOT=Path('.'); JOB=Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-02'
OUT=JOB/'audit'; OUT.mkdir(exist_ok=True)
reads={}
def read(p):
    p=Path(p); p=p if p.is_absolute() else ROOT/p
    b=p.read_bytes(); reads[p.relative_to(ROOT).as_posix()]={'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
    return b.decode('utf-8-sig')
def obj(p):return json.loads(read(p))
def save(n,d): (OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def diff(a,b,p=''):
    if type(a)!=type(b): yield p,a,b
    elif isinstance(a,dict):
        for k in a.keys()|b.keys():
            q=p+'/'+k.replace('~','~0').replace('/','~1')
            if k not in a or k not in b:yield q,a.get(k),b.get(k)
            else:yield from diff(a[k],b[k],q)
    elif isinstance(a,list):
        if len(a)!=len(b):yield p,a,b
        else:
            for i,(x,y) in enumerate(zip(a,b)):yield from diff(x,y,p+'/'+str(i))
    elif a!=b:yield p,a,b
def finish():
    target=OUT/'recovery-read-locks.json'
    previous=json.loads(target.read_text(encoding='utf-8')) if target.exists() else {'files':[]}
    combined={r['path']:{k:v for k,v in r.items() if k!='path'} for r in previous['files']}
    combined.update(reads)
    save('recovery-read-locks.json',{'task_id':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id'],'files':[{'path':p,**v} for p,v in sorted(combined.items())]})
if __name__=='__main__':
    lock=obj(OLD/'audit/input-locks.json'); changed=[]
    for f in lock['files']:
        try:
            read(f['path']); actual=reads[f['path']]['sha256']
            if actual!=f['sha256']:changed.append({'path':f['path'],'old_sha256':f['sha256'],'actual':actual})
        except OSError as e:changed.append({'path':f['path'],'error':str(e)})
    outputs=[]
    for p in sorted((OLD/'audit').glob('*.json')):
        obj(p); outputs.append({'path':p.relative_to(ROOT).as_posix(),**reads[p.relative_to(ROOT).as_posix()]})
    failures=obj(OLD/'audit/failures.json')
    classified=[]
    for f in failures:
        a,b=f.get('expected'),f.get('actual')
        onlyempty=f['kind']=='entire-association' and isinstance(a,dict) and {**a,'explicit_dependency_edges':[]}==b
        classified.append({'where':f['where'],'kind':f['kind'],'classification':'only-added-empty-dependency-array' if onlyempty else 'unresolved','differences':list(diff(a,b))})
    packages=obj(OLD/'audit/package-checks.json'); signed=[]
    for name,v in packages.items():
        p='data/nomenclature/batches/attempts/M3-N2N4-20261011-'+name+'.final-20261013.producer.json'
        a=obj(v['producer_path']); b=obj(p)
        dd=list(diff(a,b)); signed.append({'package':name,'old_path':v['producer_path'],'actual_P_path':p,'actual_sha256':reads[p]['sha256'],'item_records_equal':a['item_records']==b['item_records'],'differences':dd})
        print(name,'keys',list(b),'signed_differences',[(x[0],str(x[2])[:180]) for x in dd], 'archive',b['complete_literary_evidence_archive'])
    save('old-evidence-inheritance.json',{'old_task_id':lock['task_id'],'checked_input_files':len(lock['files']),'input_changes':changed,'old_output_locks_now':outputs,'old_failures_classified':classified,'old_counts':obj(OLD/'audit/counts.json'),'note':'Inherited mechanical comparisons only. Old REPORT makes no completed literary verification claim.'})
    save('actual-P-differences.json',signed)
    print('INHERITANCE',len(lock['files']),'changed',len(changed),'old_failures',collections.Counter(x['classification'] for x in classified))
    finish()
