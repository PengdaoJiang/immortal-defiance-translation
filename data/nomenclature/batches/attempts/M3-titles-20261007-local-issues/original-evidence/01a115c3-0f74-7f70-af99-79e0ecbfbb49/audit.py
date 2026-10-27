import pathlib, json, hashlib, re, sys, csv
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
AY=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07'
AH=ROOT/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def lines(p,a,b):
    ss=p.read_text(encoding='utf-8-sig').splitlines()
    print('\n'.join(f'{n}: {ss[n-1]}' for n in range(a,min(b,len(ss))+1)))
if __name__=='__main__':
    if sys.argv[1]=='read': lines((AY if sys.argv[2]=='ay' else AH)/sys.argv[3],int(sys.argv[4]),int(sys.argv[5]))
    if sys.argv[1]=='source':
        ps=[json.loads(x) for x in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        found=[]
        for spec in sys.argv[2:]:
            unit,start,end=map(int,spec.split(':'))
            for p in ps:
                if p['source_unit_id']==f'SU-{unit:06d}' and start<=p['ordinal']<=end:
                    print(p['paragraph_id']+' '+p['zh_critical'])
                    found.append(p['paragraph_id'])
        lp=JOB/'source-read-log.json'
        log=json.loads(lp.read_text(encoding='utf-8')) if lp.exists() else []
        log.append({'requested_ranges':sys.argv[2:],'paragraph_ids_displayed':found,'note':'Full paragraph output; reviewer must account for any tool truncation before claiming read.'})
        lp.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if sys.argv[1]=='inventory':
        allrows=[]
        for tag,p in [('AH',AH/'producer.md'),('AY',AY/'producer.md')]:
            group=0
            inrows=False
            for n,line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
                m=re.match(r'\|(NOM-\d{6})\s+([^|]+)\|([^|]+)\|',line)
                if m:
                    if not inrows: group+=1
                    inrows=True
                    allrows.append(dict(item_id=m[1],zh=m[2],rendering=m[3],producer=tag,group=f'{tag}{group:02d}',line=n))
                else: inrows=False
        (JOB/'producer-row-inventory.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        scope=json.loads((AH/'scope-inputs.json').read_text(encoding='utf-8-sig'))
        ids=[r['item_id'] for r in allrows]; expected={r['item_id'] for r in scope['items']}
        print('rows',len(ids),'unique',len(set(ids)),'missing',sorted(expected-set(ids)),'extra',sorted(set(ids)-expected))
        from collections import Counter
        print(Counter(r['group'] for r in allrows))
    if sys.argv[1]=='init':
        expected={
          AY/'producer.md':'A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405',
          AY/'sources.md':'CB2E8FE81139CBD221B3B45D5F0516E4BF89C895DB710F4B5E87804F9492DAC3',
          AY/'verification.json':'DE84A05D315EBF62C33CBF064440B42CB61417CD6EB2EA5F525ED79A0863234E',
        }
        ver=json.loads((AY/'verification.json').read_text(encoding='utf-8-sig'))
        for x in ver['old_artifacts_observed']: expected[ROOT/x['path']]=x['sha256']
        for x in json.loads((AH/'input-locks.json').read_text(encoding='utf-8-sig')): expected[ROOT/x['path']]=x['sha256']
        rows=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),expected_sha256=h,match=sha(p)==h) for p,h in expected.items()]
        for rel in ['data/governance/schema.md','docs/editorial/codex-governance.md']:
            rows.append(dict(path=rel,sha256=sha(ROOT/rel),expected_sha256=None,match=None))
        event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
        output=dict(counter_reviewer_task_id=event['thread_id'],identity_event=event,identity_source='own stdout.jsonl first thread.started',stage='M3',context_policy='isolated-context',input_lock_origin='Counter-reviewer observation of dispatch-pinned existing bytes; not an original producer handoff',direct_producer_handoff_exists=(AY/'handoff-locks.json').exists(),inputs=rows)
        (JOB/'input-locks.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(output,ensure_ascii=False,indent=2))
        for path in [AY/'producer.md',AH/'producer.md',AH/'scope-inputs.json',AH/'recall-paragraphs.jsonl']:
            print(path.name,path.parent.parent.name,path.stat().st_size)
        scope=json.loads((AH/'scope-inputs.json').read_text(encoding='utf-8-sig'))
        print('scope_type',type(scope).__name__)
        print(str(scope)[:5000])
        print((ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig').readline())
