"""Read-only bounded audit; writes only review attachments beside this script.
No corpus transformation or formal pipeline/acceptance substitution.
"""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01'
OLD = ROOT / 'build/cli-construction/m3-organizations-additions-chinese-20261007-cd/job-01'
C = ROOT / 'build/cli-construction/m3-four-ready-local-counters-20261007-ci/job-03'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p): return p.read_text(encoding='utf-8-sig')
def js(p): return json.loads(read(p))
def jl(p): return [json.loads(s) for s in read(p).splitlines() if s]
def tsv(p): return list(csv.DictReader(io.StringIO(read(p)), delimiter='\t'))
def write(name, data):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; no writes allowed'
    (JOB/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def audit():
    event=json.loads(read(JOB/'stdout.jsonl').splitlines()[0])
    assert event['type']=='thread.started'
    write('identity-evidence.json', {'source':'本job宿主stdout.jsonl首记录（只读复制事件；非owner）','event':event})
    locks=[]
    for d in [P,OLD,C]:
        h=js(d/'handoff-locks.json')
        for a in h['artifacts']:
            q=d/a['path'];locks.append({'path':q.relative_to(ROOT).as_posix(),'expected':a['sha256'],'actual':sha(q),'matches':sha(q)==a['sha256']})
    for a in js(P/'handoff-locks.json')['inputs']:
        q=ROOT/a['path'];locks.append({'path':q.relative_to(ROOT).as_posix(),'expected':a['sha256'],'actual':sha(q),'matches':sha(q)==a['sha256']})
    old_rows={a['行键（仅本job）']:a for a in tsv(OLD/'candidate-dispositions.tsv')}
    rows={a['行键（仅本job）']:a for a in tsv(P/'candidate-dispositions.tsv')}
    old_pay={a['提案键']:a for a in jl(OLD/'payload-proposals.jsonl')}
    pay={a['提案键']:a for a in jl(P/'payload-proposals.jsonl')}
    expected=[]
    for fn,before,after in [('candidate-dispositions.tsv',old_rows,rows),('payload-proposals.jsonl',old_pay,pay)]:
        for key,b in before.items():
            if key not in after: expected.append({'source':fn,'row_key':key,'operation':'remove_record','old':b,'new':None})
            else:
                for field,v in b.items():
                    if v != after[key][field]:expected.append({'source':fn,'row_key':key,'field':field,'old':v,'new':after[key][field]})
    diff=jl(P/'exact-diff.jsonl'); typed=[d for d in diff if d['source'] in ['candidate-dispositions.tsv','payload-proposals.jsonl']]
    def canon(v):return json.dumps(v,ensure_ascii=False,sort_keys=True)
    diff_qa={'actual_changes':len(expected),'listed_changes':len(typed),'missing':[d for d in expected if canon(d) not in {canon(x) for x in typed}],'extra':[d for d in typed if canon(d) not in {canon(x) for x in expected}]}
    old_screen=read(OLD/'screening.md'); new_screen=read(P/'screening.md'); current=old_screen; screen_checks=[]
    for i,d in enumerate(diff,1):
        if d['source']!='screening.md':continue
        v=d.get('old'); n=d.get('new')
        rec={'line':i,'operation':d['operation'],'old_in_original':v in old_screen if isinstance(v,str) else None,'new_in_final':n in new_screen if isinstance(n,str) else None}
        if v is not None:
            rec['old_in_sequential_state']=v in current
            if v in current:current=current.replace(v,n,1)
        elif isinstance(n,str):current+='\n'+n
        screen_checks.append(rec)
    write('qa.json',{'scope':'有限只读QA；文学处分另见counter-review.md；非accepted','task_id':event['thread_id'],'input_lock_checks':locks,'lock_mismatches':[x for x in locks if not x['matches']], 'actual_critical_sha256':sha(ROOT/'build/zh-critical.txt'),'P_declared_fixed_critical_sha256':js(P/'handoff-locks.json')['fixed_versions']['critical_sha256'],'P_handoff_sha256':sha(P/'handoff-locks.json'),'row_counts':{k:sum(x.startswith(k) for x in rows) for k in ['R','E','X']},'payloads':len(pay),'missing_payload_rows':sorted(set(k for k in rows if k.startswith('R'))-set(pay)),'all_payloads_pending':all('未接受' in p['状态'] and '未分配正式ID' in p['状态'] for p in pay.values()),'two_use_addenda':tsv(P/'use-addenda.tsv'),'structured_diff':diff_qa,'screening_ledger_checks':screen_checks,'screening_sequential_replay_equal':current==new_screen,'scope_limit':'未跑PROJECT／未签文学QA；旧request生命周期沿根A与旧C继承，不重验宿主代码。'})
    print(json.dumps({'locks':len(locks),'mismatches':[x for x in locks if not x['matches']],'diff':diff_qa,'screen':screen_checks,'critical':sha(ROOT/'build/zh-critical.txt')},ensure_ascii=False,indent=2))

# Only these dispatched local anchors are extracted. A range is inclusive.
GROUPS={
 'identity':{83:'1-8',219:'60-64',221:'83-88',1358:'10-17',1506:'38-39',1997:'5-10'},
 'consistency':{233:'56',250:'27,34',258:'42',259:'6,27',401:'17-21',1802:'50,54,57',1803:'1-11',1071:'40-48',1498:'18',1499:'42',1502:'19'},
 'tiger':{1391:'42,45,47,50,55,57',1392:'43',1393:'34-35',1404:'29',1446:'33',1545:'50',1633:'18-24,25-31,39-46'},
 'other':{130:'97',313:'18,20,28,41',1427:'45',1760:'51,55',1762:'60',1386:'27-30',972:'6,11,12,15',973:'16-19',1345:'19,26-27',1472:'24-28',1474:'1,11,46',1480:'20,24,26,42-45',646:'18',650:'53',651:'31',663:'36',685:'26',196:'80',866:'59',1992:'17-25',1512:'18,22-23,25-26,33,38-42',1195:'1-3',1509:'51-55',185:'59',676:'12-16',1638:'44',1455:'11,13-14',1451:'2-3'}
}
def wanted():
    out={}
    for g,parts in GROUPS.items():
        for chapter,s in parts.items():
            for z in s.split(','):
                b=z.split('-');a=int(b[0]);end=int(b[-1])
                for p in range(a,end+1):out[f'SU-{chapter:06d}-P{p:04d}']=g
    return out
def extract():
    ids=wanted(); critical=read(ROOT/'build/zh-critical.txt').splitlines(); positions={}
    for i,s in enumerate(critical,1):positions.setdefault(s,[]).append(i)
    out=[]
    for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(s);key=p['paragraph_id']
        if key in ids:
            text=p['zh_critical'];out.append({'paragraph_id':key,'group':ids[key],'zh_critical':text,'paragraph_sha256':p['critical_sha256'],'paragraph_hash_ok':hashlib.sha256(text.encode()).hexdigest().upper()==p['critical_sha256'],'critical_line_positions':positions.get(text,[]),'accessed_at':'2026-10-11'})
    assert len(out)==len(ids),(len(out),len(ids))
    assert all(x['paragraph_hash_ok'] and x['critical_line_positions'] for x in out)
    (JOB/'read-evidence.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf-8')
    print('Extracted for direct reading:',len(out))

if __name__=='__main__':
    import sys
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
    if len(sys.argv)>1 and sys.argv[1]=='extract':extract()
    else:audit()
