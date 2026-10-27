"""Read-only by default; --write writes this A job's finite QA before freeze."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-artifact-counter-daomo-titles-20261011-dy/job-02'
C=ROOT/'build/cli-construction/m3-daomo-counter-residual-title-producer-20261011-ea/job-01'
AID='01a129cd-cbab-7983-9db2-33f09a0fe328'
PID='01a129ab-2e6b-7341-8a82-d662ff7a9061'
CID='01a129ba-f0d8-7003-9fe6-722162ed9352'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')

def main():
    checks=[]
    def ck(ok,label):checks.append({'check':label,'pass':bool(ok)})
    pins=[(P/'handoff-locks.json','F76C74A7B60AC4504DDB3388DB1926B40D6C906FC28CEF4EAA075D8163431CBB'),
          (P/'producer.md','6D49504683C6601D6E2292B7B2067174D920DEA890B14BB12EC3C286D02F9C2F'),
          (P/'precise-delta.json','56015C7D128AFC086C03D658738F18949377D5DB440B87CEDFB6AE28F7D7A797'),
          (C/'handoff-locks.json','7E7081EC096C1C2A6E90527DB95BF6A5B7CE01AD1A4BBCEE6E8C55A129B3324A'),
          (C/'counter-review.md','BAFB042AFCDE1072E2B78C7DA0AD16088C98948E3110DE10938CA3BDE44FF960')]
    for p,h in pins:ck(sha(p.read_bytes())==h,'dispatch pin '+str(p))
    for x in get(JOB/'input-locks.json')['locks']:
        b=(ROOT/x['path']).read_bytes();ck(len(b)==x['bytes'] and sha(b)==x['sha256'],'input '+x['path'])
    for x in get(JOB/'identity.json')['events']:
        with (ROOT/x['path']).open('rb') as f:b=f.readline().rstrip(b'\r\n')
        ck(json.loads(b)==x['event']=={'type':'thread.started','thread_id':x['task_id']} and sha(b)==x['first_event_sha256'],'runtime identity '+x['role'])
    ck(len({AID,PID,CID})==3 and all(re.fullmatch(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}',t) for t in [AID,PID,CID]),'three distinct canonical runtime IDs')
    d=get(P/'precise-delta.json');pc=get(P/'combinations.json')['combinations'];pu=rows(P/'use-dispositions.jsonl');cu=rows(C/'use-review.jsonl')
    af=get(JOB/'field-adjudication.json');ac=get(JOB/'combination-adjudication.json');au=rows(JOB/'use-adjudication.jsonl');idx=get(JOB/'acceptance-index.json')
    for name,v in [('fields',af),('combinations',ac),('index',idx),('inputs',get(JOB/'input-locks.json')),('reading',get(JOB/'source-reading-register.json')),('recall',get(JOB/'recall-adjudication.json'))]:
        ck(v['adjudicator_task_id']==AID and v['producer_task_id']==PID and v['counter_task_id']==CID and v['role']=='adjudicator' and v['stage']=='M3' and v['context_policy']=='full-context','A metadata '+name)
        ck(v['input_sha256']==pins[4][1] and v['reviewed_subject_sha256']==pins[2][1] and v['formal_receipt_written'] is False and v['formal_project_acceptance'] is False,'chain binding '+name)
    ck(len(af['operations'])==3 and len(ac['combinations'])==18 and len(au)==260,'exact A scope counts')
    for kind,alist,plist,clist,pkey in [('field',af['operations'],d['operations'],get(C/'field-review.json')['operations'],'reviewed_operation'),('combination',ac['combinations'],pc,get(C/'combination-review.json')['combinations'],'reviewed_combination')]:
        for i,(a,p,c) in enumerate(zip(alist,plist,clist)):
            ck(a['index_zero_based']==i and a[pkey]==p and a['P_record_sha256']==sha(canon(p)) and a['C_record']==c and a['C_record_sha256']==sha(canon(c)),f'exact P/C {kind} {i}')
            ck(a['A_disposition']=='adopt-exact-P-with-stated-limits' and bool(a['A_reason']) and a['A_reason']!=c['C_reason'],f'own explicit A {kind} {i}')
    for i,(a,p,c) in enumerate(zip(au,pu,cu)):
        ck(a['adjudicator_task_id']==AID and a['P_index_zero_based']==a['C_index_zero_based']==i and a['P_record']==p and a['P_record_sha256']==sha(canon(p)),f'exact P use {i}')
        ck(a['C_record_sha256']==sha(canon(c)) and a['C_disposition']==c['C_disposition'] and a['C_reason']==c['C_reason'] and c['reviewed_producer_record']==p,f'exact C use {i}')
        ck(bool(a['A_reason']) and a['A_reason']!=a['C_reason'] and a['A_replacement_english'] is None,f'own A reason no replacement {i}')
    ex=[0,5,7,8,82,83,84,100,102,112,114,115,116,117,118,119,179,232,233,234,235,236,237,238,239,240,241,242,243,245,246,247,248,249,250,251,252,253,254]
    partitions={k:[a['P_index_zero_based'] for a in au if a['A_disposition']==k] for k in idx['use_partitions_zero_based']}
    ck(partitions==idx['use_partitions_zero_based'],'exact partition index')
    ck(partitions['exclude-from-two-titles']==ex and all(pu[i]['english_naming_fragment'] is None for i in ex),'39 exact exclusions no English')
    ck(partitions['retain-inherited-bounded-unresolved']==[178,190,218,224] and all(pu[i]['english_naming_fragment'] is None for i in [178,190,218,224]),'four exact unresolved forms no full English')
    ck(partitions['adopt-with-uninstalled-source-dependency']==[159,214],'two source dependencies')
    ck(len(partitions['adopt-exact-P-use-with-stated-limits'])==215,'215 ordinary uses')
    ck(sorted(sum(partitions.values(),[]))==list(range(260)),'all 260 partitioned once')
    ck(idx['field_indexes_zero_based']==list(range(3)) and idx['combination_indexes_zero_based']==list(range(18)),'field and combination acceptance indexes')
    ck(idx['counts']=={k:len(v) for k,v in partitions.items()},'partition counts match')
    ck(idx['scope']==['NOM-001370','NOM-001386'] and idx['interface']=='IF10 only' and not idx['new_english_authored_by_A'] and not idx['source_dependencies_installed'] and idx['future_whole_source_sha256'] is None,'scope and no future signing')
    ck(idx['main_forms']=={'NOM-001370':'leader of the Daomo School','NOM-001386':'Heavenly Venerable Ancestor of the Daomo School'},'exact two main forms')
    tsv=list(csv.DictReader((JOB/'use-adjudication.tsv').open(encoding='utf-8',newline=''),delimiter='\t'))
    ck(len(tsv)==260,'TSV 260 rows')
    for i,(t,a) in enumerate(zip(tsv,au)):
        p=a['P_record'];start,end=p['span_codepoints_zero_based']
        ck(int(t['P_index_zero_based'])==i and t['paragraph_id']==p['paragraph_id'] and [int(t['span_start']),int(t['span_end'])]==[start,end]
           and t['old_zh']==p['old_zh'] and t['P_english']==(p['english_naming_fragment'] or '') and all(t[k]==a[k] for k in ['C_disposition','A_disposition','A_reason','P_record_sha256','C_record_sha256']),f'readable TSV equality {i}')
    source={}
    for path in [P/'source-windows.jsonl',C/'supplemental-source-windows.jsonl']:
        for p in rows(path):source[p['paragraph_id']]=p
    reg=get(JOB/'source-reading-register.json'); cr=get(C/'source-reading-register.json')
    ck(len(source)==len(reg['paragraphs'])==506 and sum(len(p['zh_critical']) for p in source.values())==reg['unicode_character_count']==31085,'actually displayed 506 paragraph register')
    for n,(r,pid) in enumerate(zip(reg['paragraphs'],sorted(source))):
        p=source[pid]
        ck(r['display_index_zero_based']==n and r['paragraph_id']==pid and r['source_line']==p['source_line'] and r['paragraph_sha256']==sha(p['zh_critical'].encode()) and r['reading_basis']=='newly-displayed-and-read-by-this-A',f'A read register {n}')
    ck({r['paragraph_id'] for r in reg['paragraphs']}=={r['paragraph_id'] for r in cr['paragraphs']},'A newly read same exact C evidence set')
    ck(len(reg['headings'])==2 and reg['headings'][0]['A_disposition']=='adopt-P-heading-name-fragment-only' and reg['headings'][1]['A_disposition']=='exclude-event-heading-without-office-title','two heading dispositions')
    rr=get(JOB/'recall-adjudication.json')['extra_hits'];rc=get(C/'recall-review.json')['extra_hits']
    ck(len(rr)==len(rc)==4,'four finite recall dispositions')
    for i,(a,c) in enumerate(zip(rr,rc)):
        ck(a['reviewed_C_record']==c and a['C_record_sha256']==sha(canon(c)) and c['paragraph_id'] in source and bool(a['A_reason']),f'recall exact C and A {i}')
    observed=get(JOB/'registry-scope-observation.json')
    now=[line for line in (ROOT/'data/governance/task-receipts.tsv').read_text(encoding='utf-8-sig').splitlines() if any(t in line for t in [PID,CID,AID])]
    ck(now==observed['matching_rows']==[],'no existing direct P/C/A receipt rows in scoped query; no old C branch created')
    # The locked reviewer verifier is reusable, default read-only, and was inspected before execution.
    run=subprocess.run([sys.executable,'-B',str(C/'verify_review.py')],capture_output=True,text=True,encoding='utf-8')
    upstream=json.loads(run.stdout) if run.returncode==0 else {'result':'fail','stdout':run.stdout,'stderr':run.stderr}
    ck(run.returncode==0 and upstream.get('result')=='pass' and upstream.get('check_count')==2233,'reused locked C verifier read-only 2233 checks')
    doc=(JOB/'adjudication.md').read_text(encoding='utf-8')
    ck(all(h in doc for _,h in pins) and AID in doc and PID in doc and CID in doc,'readable A exact chain declarations')
    ck(not re.search(r'^subject_sha256:',doc,re.M),'A does not invent replacement governed subject')
    if (JOB/'handoff-locks.json').exists():
        for x in get(JOB/'handoff-locks.json')['outputs']:
            p=ROOT/x['path'];ck(sha(p.read_bytes())==x['sha256'] and p.stat().st_size==x['bytes'],'frozen A output '+x['path'])
    failures=[x for x in checks if not x['pass']]
    report={'adjudicator_task_id':AID,'role':'adjudicator','stage':'M3','result':'pass' if not failures else 'fail',
            'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'check_count':len(checks),'failures':failures,'checks':checks,
            'reused_locked_C_verifier':{'command':['python','-B',str(C/'verify_review.py')],'exit_code':run.returncode,'read_only':True,'result':upstream},
            'counts':{'fields':3,'combinations':18,'uses':260,'ordinary':215,'source_dependent':2,'exclusions':39,'unresolved':4,'paragraphs':506,'headings':2},
            'pre_freeze_process_note':'Initial assembler compared a lock record including extra expected_sha256 metadata to a three-key digest record and stopped. Corrected only own unfrozen code to compare path/hash/bytes and separately assert expected_sha256. No upstream drift or literary change.',
            'limits':'Finite binding/coverage QA; literary judgment is in A prose and indexes. No source installation, formal stage validation, receipt, PROJECT acceptance, or future payload certification.'}
    if '--write' in sys.argv:
        assert not (JOB/'handoff-locks.json').exists(),'cannot overwrite frozen QA'
        (JOB/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['checks','reused_locked_C_verifier']},ensure_ascii=False,indent=2))
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
