"""Job-local dossier indexes and read-only checks; no corpus/table installation."""
import csv
import hashlib
import json
import runpy
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-02'
C = ROOT / 'build/cli-construction/m3-technique-local-counter-retry-20261011-dw/job-01'
A = '01a129b9-00ac-7bb3-9808-fa22ea693ce8'
OLD_AGENTS = 'B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E'
CURRENT_AGENTS = 'BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80'

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def js(p): return json.loads(p.read_text('utf-8-sig'))
def rel(p): return p.relative_to(ROOT).as_posix()
def record(p):
    b = p.read_bytes()
    return {'path': rel(p), 'sha256': sha(b), 'bytes': len(b)}
def write(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output'
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', 'utf-8')
def identity(d):
    with (d / 'stdout.jsonl').open('rb') as f: first = f.readline()
    return {'path': rel(d / 'stdout.jsonl'), 'first_line_sha256': sha(first), 'hash_convention': 'exact first line including line terminator', 'event': json.loads(first)}

def inputs():
    expected = {}
    def add(p, h):
        if p in expected: assert expected[p] == h
        expected[p] = h
    for d, h in [(P, 'F7916FC46785E3AB33F806C50C77A0E7619F9D5FCA85EBDA45D3C386B06A37AE'), (C, 'CFBFD01B52397019649B72CB9F3A88E1B89F910497EF505E0ABDDFDC24D1DA8A')]:
        add(d / 'handoff-locks.json', h)
        hm = js(d / 'handoff-locks.json')
        for x in hm['outputs'] + [hm['input_manifest']]: add(d / x['path'], x['sha256'])
        im = js(d / 'input-locks.json')
        for key in ['inputs', 'protected_interface_authorities']:
            for x in im.get(key, []): add(ROOT / x['path'], x['sha256'])
        for path, h in im.get('expected_task_locks', {}).items(): add(ROOT / path, h)
    out = []
    for p, h in sorted(expected.items()):
        x = record(p)
        x['upstream_expected_sha256'] = h
        if x['sha256'] != h:
            assert p == ROOT / 'AGENTS.md' and h == OLD_AGENTS and x['sha256'] == CURRENT_AGENTS
            x['disposition'] = '已读现行规则；仅并发/分工授权变化，旧锁保留。非文学载荷漂移。'
        else: x['disposition'] = 'exact-match'
        out.append(x)
    for path in ['data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/adjudication.md', 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-n2-sources.md']:
        p = ROOT / path
        if p not in expected: out.append({**record(p), 'disposition': 'additional-direct-dependency'})
    assert sha((ROOT / 'data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/adjudication.md').read_bytes()) == 'D92BD8FACA09E617CD233AF852B270F0441B3071633CDE70DAFEEFE14612B9C5'
    assert sha((ROOT / 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-n2-sources.md').read_bytes()) == '1239E1F9BAE95F61368465C6120F9B900F732B940EA107D4E6532FD2AEC714AD'
    return out

def prepare():
    ident = {k: identity(d) for k, d in [('P', P), ('C', C), ('A', JOB)]}
    ids = [v['event']['thread_id'] for v in ident.values()]
    assert ids == ['01a1298d-4d73-7a81-9cec-2283c2936b35', '01a129a7-2f5b-72b2-95d7-88b02ee37be1', A] and len(set(ids)) == 3
    write('input-locks.json', {'role': 'adjudicator', 'task_id': A, 'access_date': '2026-10-11', 'root': ROOT.as_posix(), 'identity_evidence': ident, 'inputs': inputs(), 'rule_drift': {'old_sha256': OLD_AGENTS, 'current_sha256': CURRENT_AGENTS, 'checked_event': 'P stdout completed Get-Content AGENTS.md output; only relevant command inspected', 'finding': '旧四A/两Luna安排改为10–12就绪滚动、职责分拆及准确冻结；未改本案文学标准或源版本。'}, 'entry': '用户提供当前执行入口；未重读该页或历史。', 'not_a_formal_receipt': True})
    cn, en = js(P / 'chinese-successor.json'), js(P / 'english-span-successor.json')
    cr, er = record(P / 'chinese-successor.json'), record(P / 'english-span-successor.json')
    fields = []
    for i, x in enumerate(cn['条目说明候选']):
        fields.append({'id': x['编号'], 'item_id': x['对象'], 'field': 'notes', 'payload': cr, 'pointer': f'/条目说明候选/{i}/完整新值', 'value_sha256': sha(x['完整新值'].encode()), 'disposition': 'adopt-exact-value', 'destination': '中文后继载荷/条目notes；保身份、类别、首锚。'})
    for i, x in enumerate(cn['来源挂接候选']):
        for f, v in x['文学字段完整候选'].items():
            fields.append({'id': x['编号'] + ':' + f, 'item_id': x['对象'], 'predecessor_claim': x['原记录']['claim_id'], 'field': f, 'payload': cr, 'pointer': f'/来源挂接候选/{i}/文学字段完整候选/{f}/新值', 'value_sha256': sha(v['新值'].encode()), 'disposition': 'adopt-exact-successor-field', 'destination': '中文来源后继追加/关联；不覆旧日期、原作者、收据和supported历史。'})
    ops = []
    for i, x in enumerate(en['operations']):
        ops.append({'id': x['operation_id'], 'payload': er, 'pointer': f'/operations/{i}', 'action': x['action'], 'old_span_sha256': x['old_span_sha256'], 'new_span_sha256': x['new_span_sha256'], 'destination': '英文候选唯一组合出口；' + ('保史，不执行替换' if 12 <= i <= 24 else '排除根替换，原字节保留' if i == 25 else '依完整用法及前置古魔span组合'), 'adjudication': '采用此处分；不重新签原主名/共享根的旧A。'})
    exclusions = [
        {'id': 'X1', 'payload': cr, 'pointer': '/条目说明候选/0/理由', 'excluded_reading': '把“旧说明把银目误排第一曲”消费为早期源文所有银目为曲说法均错误。', 'disposition': '不采用该概括的全时段读法；采用8字段不变。', 'effective_authority': '1790叙述层及1768人物原话保留；DW review/usage及本A的分时限制。'},
        {'id': 'X2', 'payload': record(P / 'producer.md'), 'locator': 'L2节首段，唯一片段', 'exact_fragment': 'P45将古族身体用途写为王林推想，1909P7—16才有身体速度及残影的实践。', 'excluded_reading': '把“才有身体速度”作为1908尚无身体效用的排他断言。', 'disposition': '不采用该时间排他义；notes中的“1909已有”及DW对1908P53—54的意见采用，不新写候选。', 'effective_authority': '1908P53—54已述身体改变；1909残影实践；晚期能力沿原链。'}
    ]
    write('adoption-index.json', {'task_id': A, 'scope': 'L1/L2/U1/U2 only', 'new_Chinese_fields': fields, 'shared_root_dispositions': ops, 'necessary_English_usages': [{'index_1based': i+1, 'payload': er, 'pointer': f'/necessary_usage/{i}', 'disposition': 'adopt-exact-existing-P-construction-with-full-limit'} for i in range(4)], 'full_previews': [{'index_1based': i+1, 'payload': er, 'pointer': f'/combination_previews/{i}', 'disposition': 'adopt-composition-as-preview-only-no-whole-line-replay'} for i in range(8)], 'inherited_overlays': [{'id': x['operation_id'], 'payload': er, 'pointer': f'/upstream_same_line_overlays/{i}', 'disposition': 'inherit-original-A-before-new-spans'} for i,x in enumerate(en['upstream_same_line_overlays'])], 'preserved': [{'payload': er, 'pointer': '/unchanged_exceptions', 'entries': 10}, {'payload': er, 'pointer': '/other_protected_interfaces', 'entries': 3}], 'nonoperative_exclusions': exclusions, 'C_actual_use_index': {**record(C / 'actual-use-review.tsv'), 'data_rows': 193, 'disposition': '采用本范围逐锚意见及完整限制；含8同字排除，不计作193次称名或新全书负审。'}, 'new_literary_rework': [], 'future_formal_subject_signed': False})
    ranges = {515:[(19,31)],1502:[(24,37)],1528:[(34,37)],1768:[(34,44)],1790:[(34,36)],1858:[(40,46)],1859:[(30,42)],1908:[(49,56)],1909:[(6,18)],1910:[(43,50)],1924:[(12,19),(24,29),(42,48)],2006:[(20,55)],2007:[(1,57)],2010:[(1,8)],2023:[(43,55)],2056:[(35,65)],2057:[(1,14)]}
    with (C / 'actual-use-review.tsv').open(encoding='utf-8-sig') as f: rows = list(csv.DictReader(f, delimiter='\t'))
    wanted = {x['paragraph_id'] for x in rows}
    for u, rs in ranges.items():
        for a,b in rs: wanted.update(f'SU-{u:06d}-P{n:04d}' for n in range(a,b+1))
    seen=[]
    for s in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        x=json.loads(s)
        if x['paragraph_id'] in wanted: seen.append({'paragraph_id': x['paragraph_id'], 'sha256': sha(x['zh_critical'].encode())})
    assert len(seen) == len(wanted) == 322
    write('source-reading.json', {'task_id': A, 'manifest': record(ROOT / 'build/manifests/paragraphs.jsonl'), 'selection': 'DW实际用法表全部193锚，加下列连续窗；均完整显示到段尾并由A阅读。', 'additional_windows': ranges, 'paragraphs': seen, 'count': len(seen), 'limit': '不是重读P321或C647的声明；不计作322次称名。未改全书用法继承原责任。'})

def verify():
    m=js(JOB / 'input-locks.json')
    for x in m['inputs']:
        b=(ROOT / x['path']).read_bytes()
        assert sha(b)==x['sha256'] and len(b)==x['bytes'], x['path']
    for d,k in [(P,'P'),(C,'C'),(JOB,'A')]: assert identity(d)==m['identity_evidence'][k]
    # Reuse the original read-only P validation. Only the diagnosed policy-file
    # record is updated IN MEMORY, explicitly reported; no historical lock changes.
    scope=runpy.run_path(str(P / 'verify_delivery.py'))
    fn=scope['main']; g=fn.__globals__; old_read=g['read_json']
    def current_policy_only(path):
        obj=old_read(path)
        if path==P / 'input-locks.json':
            for x in obj['inputs']:
                if x['path']=='AGENTS.md':
                    assert x['sha256']==OLD_AGENTS and sha((ROOT/'AGENTS.md').read_bytes())==CURRENT_AGENTS
                    x.update(sha256=CURRENT_AGENTS, bytes=(ROOT/'AGENTS.md').stat().st_size)
        return obj
    g['read_json']=current_policy_only
    p_qa=fn()
    en=js(P/'english-span-successor.json')
    with (ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/selections.tsv').open(encoding='utf-8-sig') as f: choices={x['item_id']:x for x in csv.DictReader(f,delimiter='\t')}
    for op in en['operations'][12:25]:
        x=op['superseding_choice']; assert {k:v for k,v in x.items() if k not in ['path','sha256']}==choices[x['item_id']]
    sr=js(JOB/'source-reading.json');wanted={x['paragraph_id']:x['sha256'] for x in sr['paragraphs']}
    c_paragraphs={x['paragraph_id']:x['sha256'] for x in js(C/'reading-scope.json')['paragraphs']}
    assert len(c_paragraphs)==647 and wanted.keys()<=c_paragraphs.keys()
    for pid,h in wanted.items():assert h==c_paragraphs[pid]
    with (C/'actual-use-review.tsv').open(encoding='utf-8-sig') as f: c_uses=list(csv.DictReader(f,delimiter='\t'))
    assert len(c_uses)==193
    for x in c_uses:assert wanted[x['paragraph_id']]==x['sha256']
    c_seen=set()
    for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        x=json.loads(s)
        if x['paragraph_id'] in wanted: assert sha(x['zh_critical'].encode())==wanted[x['paragraph_id']]
        if x['paragraph_id'] in c_paragraphs:
            assert sha(x['zh_critical'].encode())==c_paragraphs[x['paragraph_id']]
            c_seen.add(x['paragraph_id'])
    assert c_seen==c_paragraphs.keys()
    idx=js(JOB/'adoption-index.json')
    for key in ['new_Chinese_fields','shared_root_dispositions','necessary_English_usages','full_previews','inherited_overlays','preserved']:
        for x in idx[key]:
            payload=x['payload']; assert sha((ROOT/payload['path']).read_bytes())==payload['sha256']
            value=js(ROOT/payload['path'])
            for p in x['pointer'].split('/')[1:]: value=value[int(p)] if isinstance(value,list) else value[p]
            if 'value_sha256' in x:assert sha(value.encode())==x['value_sha256']
    assert len(idx['new_Chinese_fields'])==8 and len(idx['shared_root_dispositions'])==26
    assert (P/'producer.md').read_text('utf-8').count(idx['nonoperative_exclusions'][1]['exact_fragment'])==1
    if (JOB/'handoff-locks.json').exists():
        h=js(JOB/'handoff-locks.json')
        for x in h['outputs']:
            b=(JOB/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes']
    return {'status':'pass-with-documented-policy-drift', 'task_id':A, 'current_input_locks':len(m['inputs']), 'upstream_policy_exception_only':'AGENTS historical B4B7989F -> current BEEA3016; read/compared, no locked artifact edited', 'reused_P_read_only_check_with_in_memory_policy_record':p_qa, 'additional_checks':{'identities_pairwise_distinct':True,'Chinese_fields':8,'span_dispositions':26,'previews':8,'English_usages':4,'superseding_choices':13,'source_paragraphs':322,'C_use_rows_read':193,'C_recorded_paragraph_hashes_verified':647}, 'formal_pipeline_run':False,'limit':'身份/字节/锚/指针/组合核验；非文学判义、非PROJECT QA。'}

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--prepare'
    if mode=='--prepare':
        prepare(); report=verify();write('verification.json',report);print(json.dumps(report,ensure_ascii=False,indent=2))
    elif mode=='--verify': print(json.dumps(verify(),ensure_ascii=False,indent=2))
    elif mode=='--freeze':
        report=verify()
        names=['adjudication.md','adoption-index.json','input-locks.json','reading-scope.md','source-reading.json','verification.json','prepare_records.py']
        outputs=[]
        for name in names:
            b=(JOB/name).read_bytes();assert b;outputs.append({'path':name,'sha256':sha(b),'bytes':len(b)})
        write('handoff-locks.json', {'artifact_type':'M3-technique-L1-L2-U1-U2-local-final-adjudication','role':'adjudicator','adjudicator_task_id':A,'identity_evidence':identity(JOB),'stage':'M3','frozen':True,'frozen_at_utc':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'status':'completed-local-final-adjudication','literary_disposition':'adopt-eight-Chinese-fields-and-declared-English-composition-with-explicit-nonoperative-exclusions','formal_receipt_written':False,'PROJECT_accepted':False,'review_of':{'producer_task_id':js(P/'handoff-locks.json')['producer_task_id'],'counter_reviewer_task_id':js(C/'handoff-locks.json')['counter_reviewer_task_id'],'P_handoff':record(P/'handoff-locks.json'),'C_handoff':record(C/'handoff-locks.json'),'C_review':record(C/'review.md')},'adjudication_input_sha256':sha((C/'review.md').read_bytes()),'reviewed_existing_payloads':[record(P/'chinese-successor.json'),record(P/'english-span-successor.json')],'source_binding':js(P/'handoff-locks.json')['source_binding'],'output_path_base':JOB.as_posix(),'input_path_base':ROOT.as_posix(),'scope_counts':{'Chinese_fields':8,'span_dispositions':26,'changed_spans':6,'Origin_same_bytes':6,'history_only':13,'excluded_name':1,'complete_previews':8,'English_usages':4,'inherited_Ancient_Demon_overlays':4},'new_literary_rework':[],'nonoperative_exclusions':['X1','X2'],'remaining_work':'主任务原署归档、中文后继与单一英文候选组合、源版本绑定及既有标准QA；不由本A预签。','consumption':'adoption-index.json + adjudication.md; preview仅核对，旧链按exact span继承，不分叉旧C第二A。','outputs':outputs,'writes':'仅本job本人未冻草稿与最后handoff；无正式表/源文/旧锁/收据/宿主文件修改。','helpers_dispatched':0,'stop':'冻结停止于M3；无M4/TP5、试译、全文翻译、外发或推送。'})
        print('FROZEN',sha((JOB/'handoff-locks.json').read_bytes()))
    else: raise SystemExit('unknown mode')
