"""仅整理本C已经实读的范围、核锁与锚；不生成文学判断或未来读本。"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import subprocess
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01'
OLD_P = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
OLD_C = ROOT / 'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'
TASK = '01a11617-3133-7e11-b189-3fc4482ba87a'
P_TASK = '01a11607-50b7-7973-8b69-ab60b2eba23c'
P_LOCK = 'CD92EA28129D3B2145FB562F68518F357F3FA365692CE5FF809CB51904E82E1E'
SUBJECT = '10665109185B8FD47ED4CB9829CBF60450FB2DB7EB5A7A31EF748F9DB1D8FACD'
RANGES = [(1905,35,53),(1906,1,54),(1907,1,19),(1910,1,50),(1911,1,56),
          (1912,1,7),(1981,30,52),(1982,1,56),(1983,1,10),(1983,47,54),
          (1984,1,54),(1994,1,64),(2020,32,55),(2021,1,30),(2025,1,62)]
OUTPUTS = ['counter-review.md','handoff.md','review-decisions.json','verify_review.py',
           'identity.json','input-locks.json','read-coverage.json','producer-check.json','readonly-qa.json']
HOST = {'prompt.txt','request.json','request.json.tmp','prompt.txt.tmp','stdout.jsonl','stderr.log','result.md','result.md.tmp'}

def stamp(): return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def sha(data): return hashlib.sha256(data).hexdigest().upper()
def fh(path): return sha(path.read_bytes())
def read(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def put(name, value):
    assert name not in HOST and '/' not in name and '\\' not in name
    assert not (JOB/'handoff-locks.json').exists(), '冻结后不再写入'
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def event(base):
    with (base/'stdout.jsonl').open('rb') as f: raw=f.readline()
    obj=json.loads(raw)
    assert obj['type']=='thread.started'
    return {'path':(base/'stdout.jsonl').relative_to(ROOT).as_posix(),
            'scope':'仅首行事件，非持续追加日志的整文件锁','event':obj,'first_line_sha256':sha(raw)}
def read_paragraphs():
    wanted={f'SU-{u:06d}-P{n:04d}' for u,a,b in RANGES for n in range(a,b+1)}
    found={}
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            d=json.loads(line)
            if d['paragraph_id'] in wanted: found[d['paragraph_id']]=d
    assert len(found)==len(wanted)==536
    return [found[f'SU-{u:06d}-P{n:04d}'] for u,a,b in RANGES for n in range(a,b+1)]

def input_records():
    assert fh(P/'handoff-locks.json')==P_LOCK
    lock=read(P/'handoff-locks.json')
    assert lock['task_id']==P_TASK and lock['subject_sha256']==SUBJECT
    records={}
    def add(path,expected,scope):
        assert fh(path)==expected, str(path)
        rel=path.relative_to(ROOT).as_posix()
        records[rel]={'path':rel,'sha256':expected,'bytes':path.stat().st_size,'read_or_check_scope':scope}
    add(P/'handoff-locks.json',P_LOCK,'本轮直接P的精确交接版本')
    for x in lock['artifacts']:
        assert (P/x['path']).stat().st_size==x['bytes']
        add(P/x['path'],x['sha256'],'本轮P产物；文学全文、全部old/new；重复JSON及证据载荷核等值，辅助报告和代码为机械范围')
    for x in read(P/'input-locks.json')['inputs']:
        scope='本轮P输入锁复核；不表示全文实读或重新验收'
        if x['path'].endswith('adjudication.md'): scope='直接旧A全文实读'
        if x['path'].endswith('ay/job-01/producer.md'): scope='行25-32、73-81；仅五点及悼亡族中文依赖'
        if x['path'].endswith('ay/job-01/use-review.md'): scope='行18-24、221-239、250-255；仅本次中文依赖'
        if x['path'].endswith('bm/job-01/counter-review.md'): scope='行46-59；核心53-56，非整稿反审'
        if x['path']=='build/manifests/paragraphs.jsonl': scope='本C实读RANGES的536段，其余仅机械扫描定位'
        if x['path'] in ['AGENTS.md','data/governance/schema.md']: scope='全文实读'
        add(ROOT/x['path'],x['sha256'],scope)
    old_lock=read(OLD_P/'handoff-locks.json')
    for name in ['items.tsv','chinese-origins.tsv','forms.tsv','paragraphs.jsonl']:
        rel='build/inputs/'+name
        x=next(x for x in old_lock['inputs'] if x['path'].replace('\\','/')==rel)
        add(OLD_P/rel,x['sha256'],'旧P冻结输入；仅所选行及当前版本等值比对')
    # 两份旧锁仅验证本次实质受用工件；不扩作组织整包复核。
    for base,names in [(OLD_P,['producer.md','use-review.md']),(OLD_C,['counter-review.md'])]:
        locked=read(base/'handoff-locks.json')
        for name in names:
            x=next(x for x in locked['artifacts'] if x['path']==name)
            assert fh(base/name)==x['sha256']
    add(JOB/'prompt.txt',fh(JOB/'prompt.txt'),'宿主派单和摘入现行入口，仅作只读输入；非本C输出')
    return list(records.values())

def prepare():
    assert not (JOB/'handoff-locks.json').exists()
    assert not (JOB/'input-locks.json').exists(), '不要覆盖已准备材料'
    own=event(JOB); pe=event(P)
    assert own['event']['thread_id']==TASK and pe['event']['thread_id']==P_TASK and TASK!=P_TASK
    entries=input_records()
    put('identity.json',{'task_id':TASK,'role':'counter-reviewer','stage':'M3','identity_evidence':own,
                         'direct_producer_identity_evidence':pe,'context_policy':'full-context'})
    put('input-locks.json',{'task_id':TASK,'role':'counter-reviewer','stage':'M3','producer_task_id':P_TASK,
                           'producer_handoff_sha256':P_LOCK,'reviewed_subject_sha256':SUBJECT,
                           'path_base':'.','inputs':entries,
                           'limits':'全文件哈希只确定输入字节；文学实读限counter-review.md和read-coverage.json。未预签未来版本。'})
    pp=read_paragraphs()
    put('read-coverage.json',{'task_id':TASK,'status':'already-read-by-this-C','source':'build/manifests/paragraphs.jsonl',
        'source_sha256':fh(ROOT/'build/manifests/paragraphs.jsonl'),'ranges':RANGES,'paragraph_count':len(pp),
        'count_meaning':'本C已逐段完整实读的536段，不含导航数量、旧P其他阅读或本轮范围外片段',
        'paragraphs':[{'paragraph_id':d['paragraph_id'],'source_line':d['source_line'],
                       'critical_sha256':d['critical_sha256']} for d in pp],
        'not_read':['1983P11-46','范围外整书正文；其他M2历史和英语候选不作为本轮反审'],
        'inherited':'旧P/C/A只消费counter-review.md明列片段；既有外部背景未重签'})
    proc=subprocess.run([sys.executable,'-B',str(P/'build_submission.py'),'check'],capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode==0,proc.stdout+proc.stderr
    result=json.loads(proc.stdout)
    assert result['status']=='passed-limited-read-only-qa'
    put('producer-check.json',{'invoked_by_task_id':TASK,'command':'python -B '+str(P/'build_submission.py')+' check',
                              'exit_code':proc.returncode,'stderr':proc.stderr,'result':result,
                              'identity_limit':'result.task_id属于直接P脚本；本C身份由自己的identity.json证明'})
    print(json.dumps(check(),ensure_ascii=False,indent=2))

def check():
    identity=read(JOB/'identity.json')
    assert identity['identity_evidence']==event(JOB) and identity['direct_producer_identity_evidence']==event(P)
    assert identity['task_id']==TASK
    manifest=read(JOB/'input-locks.json')
    assert input_records()==manifest['inputs']
    for x in manifest['inputs']:
        assert fh(ROOT/x['path'])==x['sha256']
    pp=read_paragraphs(); byid={d['paragraph_id']:d for d in pp}
    frozen=[json.loads(line) for line in (P/'source-context.jsonl').read_text(encoding='utf-8').splitlines()]
    assert pp==frozen
    display=['# 本次实际连续阅读的中文证据','','来源：当前固定版本段落清单；逐段原样摘出，段首空格不作校正。此文件不是未来读本。','']
    for d in pp: display += [f"{d['paragraph_id']}（baseline L{d['source_line']}）",d['zh_critical'],'']
    assert (P/'source-context.md').read_bytes()==('\n'.join(display)+'\n').encode('utf-8')
    coverage=read(JOB/'read-coverage.json')
    assert coverage['paragraph_count']==536 and coverage['ranges']==[list(x) for x in RANGES]
    assert coverage['paragraphs']==[{'paragraph_id':d['paragraph_id'],'source_line':d['source_line'],'critical_sha256':d['critical_sha256']} for d in pp]
    anchors=read(P/'anchors.json'); patches=read(P/'patch-proposals.json')['patches']; issues=rows(P/'issue-proposals.tsv')
    base=(ROOT/'仙逆.txt').read_text(encoding='utf-8').splitlines(); ledger=read(ROOT/'data/editorial/patches.json')
    assert len(anchors)==5 and len(patches)==4 and len(issues)==5
    for a in anchors:
        old=base[a['source_line']-1]; para=byid[a['paragraph_id']]
        assert old==a['baseline_line']==para['zh_critical']==para['zh_diplomatic']
        assert sha(old.encode('utf-8'))==a['baseline_line_sha256']==a['current_paragraph_sha256']==para['critical_sha256']
        assert old[a['anchor_start_codepoint_0']:a['anchor_end_codepoint_0_exclusive']]==a['anchor_old']
        assert not [x for x in ledger['patches'] if x.get('source_line')==a['source_line']]
        new=a['proposed_line'] or old
        assert not [x for x in ledger['patches'] if x['kind']=='replace_global' and (x['expected'] in old or x['expected'] in new)]
        issue=next(x for x in issues if int(x['source_location'])==a['source_line'])
        if a['anchor_new'] is None:
            assert a['proposed_line'] is None and issue['status']=='open'
            assert not [x for x in patches if x['source_line']==a['source_line']]
        else:
            p=next(x for x in patches if x['source_line']==a['source_line'])
            s=a['edit_start_codepoint_0']; before=a['exact_old_characters']; after=a['exact_new_characters']
            assert old[s:s+len(before)]==before and old[:s]+after+old[s+len(before):]==new
            assert old.replace(a['anchor_old'],a['anchor_new'],1)==new
            assert sha(new.encode('utf-8'))==a['proposed_line_sha256']
            assert p['status']=='proposed' and p['expected']==old and p['replacement']==[new] and p['issue_id']==issue['issue_id']
    attachment=read(P/'chinese-attachment-proposals.json')
    ids=set(x['item_id'] for x in attachment['selected_input_rows']['items.tsv']['rows'])
    for name,info in attachment['selected_input_rows'].items():
        select=lambda path:[x for x in rows(path) if x['item_id'] in ids and x.get('status')!='superseded']
        old=select(OLD_P/'build/inputs'/name); current=select(ROOT/'data/nomenclature'/name)
        assert old==current==info['rows']
        assert fh(OLD_P/'build/inputs'/name)==info['producer_frozen_file_sha256']
        assert fh(ROOT/'data/nomenclature'/name)==info['current_file_sha256']
    assert attachment['old_item_row']['notes']==attachment['item_notes_change']['old']
    assert attachment['claim_successor_proposal']['new_claim_id'] is None
    sys.path.insert(0,str(ROOT/'scripts'))
    import novel_pipeline as pipeline
    subject=read(P/'subject.json')
    assert pipeline.governed_subject_sha256(subject)==SUBJECT
    assert subject['patches']==read(P/'patch-proposals.json') and subject['anchors']==anchors
    assert subject['chinese_attachment_proposal']==attachment and subject['evidence_artifact_sha256']==fh(P/'source-context.jsonl')
    decisions=read(JOB/'review-decisions.json')
    assert decisions['task_id']==TASK and decisions['reviewed_subject_sha256']==SUBJECT
    assert len(decisions['decisions'])==6
    for d,c in zip(decisions['decisions'][:5],subject['cases']):
        for k in ['paragraph_id','patch_id','issue_id','old','new']: assert d[k]==c[k]
        assert all(pid in byid for pid in d['evidence'])
    assert decisions['decisions'][5]['payload_file_sha256']==fh(P/'chinese-attachment-proposals.json')
    assert all(pid in byid for pid in decisions['decisions'][5]['evidence'])
    text=(JOB/'counter-review.md').read_text(encoding='utf-8')
    assert TASK in text and P_LOCK in text and SUBJECT in text
    pqa=read(JOB/'producer-check.json')
    assert pqa['invoked_by_task_id']==TASK and pqa['result']['subject_sha256']==SUBJECT
    report={'task_id':TASK,'role':'counter-reviewer','status':'passed-limited-read-only-qa','checked_at':stamp(),
            'direct_producer_handoff_sha256':P_LOCK,'producer_artifacts_checked':13,
            'producer_declared_inputs_checked':22,'input_files_checked':len(manifest['inputs']),
            'anchors_checked':5,'proposed_patches':4,'open_keep_text_cases':1,'candidate_issues':5,
            'existing_line_conflicts':0,'current_global_rule_hits':0,'paragraph_records_equal':536,
            'selected_items_equal':7,'selected_active_claims_equal':8,'selected_forms':0,
            'reviewed_subject_sha256':SUBJECT,'new_external_conclusions':0,
            'limits':['锁、范围、锚、字段一致性验证；不自动证明文学结论',
                      '未施用补丁、未生成新读本、未更改旧记录或正式表／收据',
                      '未做全书QA、未重验M1/M2/M3；projection仅核冻结声明',
                      '本C已读536段之外的旧文学阅读只继承，不算本C实读']}
    if (JOB/'handoff-locks.json').exists():
        locked=read(JOB/'handoff-locks.json')
        for x in locked['artifacts']: assert fh(JOB/x['path'])==x['sha256'] and (JOB/x['path']).stat().st_size==x['bytes']
        assert locked['input_manifest_sha256']==fh(JOB/'input-locks.json')
    return report

def freeze():
    assert not (JOB/'handoff-locks.json').exists()
    report=check(); put('readonly-qa.json',report)
    actual={x.name for x in JOB.iterdir() if x.is_file() and x.name not in HOST}
    assert actual==set(OUTPUTS), actual ^ set(OUTPUTS)
    artifacts=[{'path':n,'sha256':fh(JOB/n),'bytes':(JOB/n).stat().st_size} for n in sorted(OUTPUTS)]
    put('handoff-locks.json',{'task_id':TASK,'role':'counter-reviewer','stage':'M3','context_policy':'full-context',
        'status':'frozen-counter-review-completed','accepted':False,'entry':'counter-review.md',
        'producer_task_id':P_TASK,'producer_handoff_sha256':P_LOCK,
        'review_of_output_sha256':fh(P/'producer.md'),'reviewed_subject_sha256':SUBJECT,
        'input_manifest_sha256':fh(JOB/'input-locks.json'),'scope':read(P/'handoff-locks.json')['scope'],
        'attachment_scope':'NOM-001434 / ZHOR-005562最小后继',
        'recommendation':'四条窄修、第五条保字限义和中文挂接后继均建议采用；具体第五条源字仍未决',
        'artifacts':artifacts,'frozen_at':stamp(),
        'next':'交适格真实A明确裁定；本C不安装、不写正式收据、不预签未来字节',
        'freeze_rule':'handoff生成后本任务停止；无未来版本或宿主动态文件签认；本锁不自含其哈希'})
    print(json.dumps({'frozen':True,'task_id':TASK,'handoff_sha256':fh(JOB/'handoff-locks.json'),
                      'counter_review_sha256':fh(JOB/'counter-review.md'),'artifacts':len(artifacts)},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare': prepare()
    elif mode=='check': print(json.dumps(check(),ensure_ascii=False,indent=2))
    elif mode=='freeze': freeze()
    else: raise SystemExit('prepare / check / freeze')
