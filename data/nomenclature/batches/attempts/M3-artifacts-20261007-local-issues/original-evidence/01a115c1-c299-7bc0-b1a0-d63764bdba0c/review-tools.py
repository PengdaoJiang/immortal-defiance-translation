import json, hashlib, re, sys
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
W = ROOT / 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()

if sys.argv[1] == 'verify':
    p = AY / 'handoff-locks.json'
    lock = json.loads(p.read_text(encoding='utf-8-sig'))
    checks = []
    for group in ['effective_output_order', 'inputs', 'outputs']:
        for item in lock.get(group, []):
            f = ROOT / item['path']
            checks.append({'group':group,'path':item['path'],'actual_sha256':sha(f),'match':sha(f)==item['sha256'],'bytes_match':f.stat().st_size==item['bytes']})
    result = {'producer_lock_sha256':sha(p),'expected_lock_match':sha(p)=='27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950','checks':checks}
    (JOB/'input-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'expected_lock_match':result['expected_lock_match'],'checks':len(checks),'failures':[x for x in checks if not x['match'] or not x['bytes_match']]},ensure_ascii=False))
elif sys.argv[1]=='read':
    f = (W if sys.argv[2]=='w' else AY) / 'artifact-naming.md'
    a,b=map(int,sys.argv[3:5])
    print('\n'.join(f'{i}: {s}' for i,s in enumerate(f.read_text(encoding='utf-8-sig').splitlines(),1) if a<=i<=b))
elif sys.argv[1]=='shape':
    j=json.loads((W/'artifact-inputs.json').read_text(encoding='utf-8-sig'))
    print(type(j).__name__)
    if isinstance(j,dict):
        for k,v in j.items():
            print(k,type(v).__name__,len(v) if hasattr(v,'__len__') else '')
            if isinstance(v,list) and v: print(json.dumps(v[0],ensure_ascii=False)[:4000])
elif sys.argv[1]=='forms':
    j=json.loads((W/'artifact-inputs.json').read_text(encoding='utf-8-sig'))
    a,b=map(int,sys.argv[2:4])
    for n,r in enumerate(j['forms'],1):
        if a<=n<=b: print(f"{n} | {r['form_id']} | {r['item_id']} | {r['zh_form']} | {r['relation_type']} | {r['context_anchor']} | {r['notes']}")
elif sys.argv[1]=='context':
    ranges=[]
    for arg in sys.argv[2:]:
        su,a,b=map(int,arg.split(':'))
        ranges.append((f'SU-{su:06}',a,b))
    selected=[]
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        r=json.loads(line)
        pid=r.get('paragraph_id',r.get('id',''))
        for su,a,b in ranges:
            if pid.startswith(su+'-P') and a<=int(pid.split('-P')[1])<=b:
                print(pid,r.get('zh_critical',r.get('text',r.get('critical_text',''))))
                selected.append(r)
                break
    log=JOB/'source-rereads.jsonl'
    with log.open('a',encoding='utf-8') as f:
        for r in selected: f.write(json.dumps(r,ensure_ascii=False)+'\n')
