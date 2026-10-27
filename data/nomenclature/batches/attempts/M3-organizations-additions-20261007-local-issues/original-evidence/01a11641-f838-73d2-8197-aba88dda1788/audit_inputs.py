"""Bounded read-only QA; writes review evidence only inside this job."""
import csv, hashlib, json, pathlib
from datetime import datetime, timezone
from read_scope import ROOT, P, AY, rows, paragraphs, anchors

JOB=pathlib.Path(__file__).resolve().parent
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def write(name,obj):
    q=JOB/name
    assert q.parent==JOB
    q.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run():
    lock=json.loads((P/'handoff-locks.json').read_text('utf-8-sig'))
    refs=[{'path':str(P/'handoff-locks.json'),'sha256':'F03D0D297B924800BA454EEC46C607C5EA2B0B1D32FB51978E1CF99238E1509F'}]
    refs+=lock['inputs']
    refs+=[dict(r,path=str(P/r['path'])) for r in lock['artifacts']]
    checks=[]
    for r in refs:
        q=pathlib.Path(r['path']); b=q.read_bytes()
        checks.append({'path':q.as_posix(),'expected_sha256':r['sha256'],'actual_sha256':sha(b),'actual_bytes':len(b),'match':sha(b)==r['sha256']})
    request=json.loads((P/'request.json').read_text('utf-8-sig'))
    initial=dict(request); initial['status']='running'; initial['task_id']=None; initial['usage']=[]
    for k in ['exit_code','result_sha256','finished_at','elapsed_seconds']:initial.pop(k)
    old=(json.dumps(initial,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode('utf-8')
    metadata={'reconstruction_basis':'scripts/research/translation-preparation/cli_parallel.py:41-44,127-158,164-190,212-213; initial running/null task/empty usage then final host write; Windows CRLF',
              'reconstructed_old_bytes':len(old),'reconstructed_old_sha256':sha(old),
              'expected_old_sha256':'24EE6A77ACF57E3C5011B51B7C34CB67057176E32BE1ED021F5789BF418C4921',
              'actual_new_sha256':sha((P/'request.json').read_bytes()),
              'changes':{k:{'old':initial.get(k),'new':request[k]} for k in request if k not in initial or request[k]!=initial[k]},
              'note':'旧文件未改写；在内存中按宿主已读代码重建旧字节且匹配旧锁。usage只用于元数据差分，不作预算监控。'}
    metadata['old_hash_matches']=metadata['reconstructed_old_sha256']==metadata['expected_old_sha256']
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    pevent=json.loads((P/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert event['type']==pevent['type']=='thread.started'
    assert event['thread_id']=='01a11641-f838-73d2-8197-aba88dda1788'
    assert pevent['thread_id']==lock['task_id'] and event['thread_id']!=pevent['thread_id']
    rr=rows(); pp=paragraphs(); reasons={}
    def add(a,why):reasons.setdefault(a,[]).append(why)
    for r in rr:
        for a in anchors(r['稳定锚']):add(a,r['行键（仅本job）']+'：P声明直接锚独立读')
    contexts=[(1071,38,48),(1480,40,54),(1358,10,19),(972,6,15),(973,1,8),(1802,47,58),(1803,1,11),(83,1,8),(1997,5,10),(1512,18,37),(1633,18,24),(1633,39,46),(676,12,16),(1472,20,28),(973,16,19)]
    for u,a,b in contexts:
        for n in range(a,b+1):add(f'SU-{u:06}-P{n:04}','已独立读的连续局部／有限排除样本；不扩候选发现')
    for a in ['SU-001455-P0011','SU-001455-P0013','SU-001455-P0014']:add(a,'X003：只在旧P已报告1450—1482段定位天门三道／星门')
    evidence=[]
    critical=(AY/'build/inputs/zh-critical.txt').read_text('utf-8-sig').splitlines()
    critical_positions={}
    for n,line in enumerate(critical,1):critical_positions.setdefault(line,[]).append(n)
    for a,why in sorted(reasons.items()):
        r=pp[a]; positions=critical_positions.get(r['zh_critical'],[])
        evidence.append({'paragraph_id':a,'baseline_source_line':r['source_line'],'zh_critical':r['zh_critical'],'critical_sha256':r['critical_sha256'],'paragraph_hash_ok':sha(r['zh_critical'].encode())==r['critical_sha256'],'critical_exact_text_line_positions':positions,'critical_exact_text_present':bool(positions),'read_at':'2026-10-07','read_level':'独立阅读全文段；非全书复读','purpose':why})
    proposals=[json.loads(s) for s in (P/'payload-proposals.jsonl').read_text('utf-8-sig').splitlines()]
    audit={'task_id':event['thread_id'],'identity_event':event,'producer_identity_event':pevent,'checked_at_utc':'2026-10-07T12:13:41.564806+00:00','direct_P_references':checks,'direct_P_reference_count':len(checks),'mismatches':[r for r in checks if not r['match']], 'metadata_change':metadata,
           'scope_counts':{'R':sum(r['行键（仅本job）'].startswith('R') for r in rr),'E':sum(r['行键（仅本job）'].startswith('E') for r in rr),'X':sum(r['行键（仅本job）'].startswith('X') for r in rr),'proposals':len(proposals),'P_bounded_unresolved':sum(r['处分']=='有界未决' for r in rr),'independently_read_unique_paragraphs':len(evidence)},
           'paragraph_hash_failures':[r['paragraph_id'] for r in evidence if not r['paragraph_hash_ok']],'critical_text_absent':[r['paragraph_id'] for r in evidence if not r['critical_exact_text_present']],
           'source_line_limit':'paragraphs.source_line指向底本文本行；不能当生成critical的行号。核对完整固定文件hash、段hash与critical实字存在，重复短段不靠文字搜索另判身份。',
           'proposal_row_keys_ok':set(r['提案键'] for r in proposals)=={r['行键（仅本job）'] for r in rr if r['行键（仅本job）'].startswith('R') and r['处分']!='有界未决'},
           'reviewer_observed_category_field_issue_rows':[r['提案键'] for r in proposals],
           'limits':'机械核存在、字节、锚和集合，不决定称名含义、同指、血缘、文化采用或接受。未运行总项目验收。'}
    write('input-audit.json',audit)
    (JOB/'read-evidence.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in evidence),encoding='utf-8')
    print(json.dumps({k:audit[k] for k in ['direct_P_reference_count','scope_counts','paragraph_hash_failures','critical_text_absent','proposal_row_keys_ok']},ensure_ascii=False))
    print('metadata old hash matches',metadata['old_hash_matches'])
if __name__=='__main__':run()
