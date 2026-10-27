"""Limited read-only input QA; --emit writes C evidence only before local freeze.

No corpus transformation or acceptance is performed. Run without --emit to verify.
"""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-two-small-final-producers-20261011-dg/job-02'
CX = ROOT / 'build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01'
DD = ROOT / 'build/cli-construction/m3-resumed-four-counters-20261011-dd/job-02'
P_LOCK = 'D63D22305EF2DF6185FBAE2FFC43FDD8480A585FC6A87176F624D2D264F30CEE'
C_ID = '01a12955-fa1f-7d43-b3a8-8e9393d311da'
ROWS = {'R006','R009','R016','E006','R037','E018','R043'}
HOLDS = ['R004','R021','R036','R037','R042','R043','R044']
EXTRA = {233:[54,55],250:[31,32,33,35],258:[39,40,41,43],259:[6,27],314:list(range(38,50)),1498:[15,16,17,19,20],1499:[40,41,43],1502:[17,18,20],1802:[48,49,51,52,53,55,56]}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def get(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def lines(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8-sig').splitlines() if x]

def table(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))

def event(job):
    with (job/'stdout.jsonl').open(encoding='utf-8-sig') as f:
        first = json.loads(next(f))
    assert first['type'] == 'thread.started'
    return first

def emit(name, value, jsonl=False):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen C must not be rewritten'
    assert '/' not in name and '\\' not in name
    data = ''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in value) if jsonl else json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    (JOB/name).write_text(data,encoding='utf-8',newline='\n')

def main():
    assert sha(P/'handoff-locks.json') == P_LOCK
    h = get(P/'handoff-locks.json')
    ids = [event(x)['thread_id'] for x in (JOB,P,CX,DD)]
    assert ids == [C_ID,h['task_id'],h['review_chain']['direct_P']['task_id'],h['review_chain']['direct_C']['task_id']]
    assert len(set(ids + [h['review_chain']['current_root_adjudication']['task_id']])) == 5
    records = []
    for item in h['inputs'] + h['artifacts']:
        f = ROOT/item['path']
        assert sha(f) == item['sha256'], item['path']
        assert f.stat().st_size == item['bytes']
        records.append({'path':item['path'],'sha256':item['sha256'],'bytes':item['bytes']})
    records.append({'path':(P/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':P_LOCK,'bytes':(P/'handoff-locks.json').stat().st_size})
    records.append({'path':'data/governance/schema.md','sha256':sha(ROOT/'data/governance/schema.md'),'bytes':(ROOT/'data/governance/schema.md').stat().st_size})
    old, new = table(CX/'candidate-dispositions.tsv'), table(P/'candidate-dispositions.tsv')
    key = '行键（仅本job）'
    assert len(old) == len(new) == 69
    assert [x[key] for x in old] == [x[key] for x in new]
    assert len({x[key] for x in new}) == 69
    actual = [(a[key],f,a[f],b[f]) for a,b in zip(old,new) for f in a if a[f] != b[f]]
    diff = lines(P/'field-diff.jsonl')
    declared = [(x['row_key'],x['field'],x['old'],x['new']) for x in diff]
    assert len(actual) == len(declared) == len(set(declared)) == 12
    assert set(actual) == set(declared)
    assert {x[0] for x in actual} == ROWS
    ob = (CX/'candidate-dispositions.tsv').read_bytes().splitlines(keepends=True)
    nb = (P/'candidate-dispositions.tsv').read_bytes().splitlines(keepends=True)
    assert len(ob) == len(nb) == 70 and ob[0] == nb[0]
    assert sum(a == b for a,b in zip(ob[1:],nb[1:])) == 62
    assert all(a == b for a,b,row in zip(ob[1:],nb[1:],old) if row[key] not in ROWS)
    cells = sum(len(x) for x in new if x[key] in ROWS)
    assert cells == 70
    counts = {prefix:sum(x[key].startswith(prefix) for x in new) for prefix in 'REX'}
    assert counts == {'R':44,'E':22,'X':3}
    assert [x[key] for x in new if x['处分'].startswith('有界未决')] == HOLDS
    assert all(a['处分'] == b['处分'] for a,b in zip(old,new) if a[key] in HOLDS)
    corrections = {x['correction_key']:x for x in lines(DD/'field-corrections.jsonl')}
    for d in diff:
        if d['diff_key'].startswith('CF'):
            c = corrections[d['diff_key']]
            assert c['old'] == d['old'] and c['new'] == d['new']
    old_h = get(CX/'handoff-locks.json'); old_q = get(CX/'qa.json')
    actual_critical = sha(ROOT/'build/zh-critical.txt')
    assert actual_critical == h['version_clarification']['actual_critical_sha256'] == h['fixed_versions']['critical_sha256']
    wrong = h['version_clarification']['old_wrong_value']
    assert wrong == old_h['fixed_versions']['critical_sha256'] == old_h['evidence_boundary']['new_direct_read']['sha256'] == old_q['fixed_versions']['critical_sha256']
    correct_cx_inputs = [x for x in old_h['inputs'] if x.get('sha256') == actual_critical]
    assert correct_cx_inputs
    for k in ('CF12','CF13','CF14'):
        assert corrections[k]['old'] == wrong and corrections[k]['new'] == actual_critical
    assert get(P/'qa.json')['fixed_versions']['critical_sha256'] == actual_critical
    payloads = lines(CX/'payload-proposals.jsonl'); uses = table(CX/'use-addenda.tsv')
    assert len(payloads) == len({x['提案键'] for x in payloads}) == 37
    assert all('未分配正式ID' in x['状态'] and '未接受' in x['状态'] for x in payloads)
    assert not set(HOLDS).intersection(x['提案键'] for x in payloads)
    assert len(uses) == 2
    assert {next(iter(x.values())) for x in uses} == {'R040-U01','R040-U02'}
    assert not (P/'payload-proposals.jsonl').exists() and not (P/'use-addenda.tsv').exists()
    wanted = set(h['evidence_boundary']['direct_chinese_read']['stable_paragraph_ids'])
    wanted.update(f'SU-{c:06d}-P{p:04d}' for c,pp in EXTRA.items() for p in pp)
    assert len(wanted) == 77
    evidence = []
    critical = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig')
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            row = json.loads(line)
            if row['paragraph_id'] not in wanted:
                continue
            text = row['zh_critical']
            digest = hashlib.sha256(text.encode('utf-8')).hexdigest().upper()
            assert digest == row['critical_sha256'].upper()
            assert text in critical
            evidence.append({'paragraph_id':row['paragraph_id'],'source_path':'build/manifests/paragraphs.jsonl','source_line':row['source_line'],'zh_critical':text,'zh_critical_sha256':digest,'read_by_task_id':C_ID,'read_scope':'本C实际直接阅读此段；不表示全书阅读'})
    assert {x['paragraph_id'] for x in evidence} == wanted and len(evidence) == 77
    # Literary judgments are authored in counter-review.md; code only links them.
    comments = {}
    for line in (JOB/'counter-review.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('|CF') or line.startswith('|ROOT-A-E018-DISPOSITION-SYNC|'):
            parts = line.split('|')[1:-1]
            assert len(parts) == 3
            comments[parts[0]] = parts[2]
    assert set(comments) == {d['diff_key'] for d in diff}
    row_units = {'R006':[250,258,259],'R009':[314,401],'R016':[1802,1803],'E006':[233,250],'R037':[1071],'E018':[1071],'R043':[1498,1499,1502]}
    reviews = []
    for d in diff:
        reviews.append({'diff_key':d['diff_key'],'row_key':d['row_key'],'field':d['field'],'old':d['old'],'new':d['new'],'review_of_handoff_sha256':P_LOCK,'review_of_diff_sha256':sha(P/'field-diff.jsonl'),'counter_reviewer_task_id':C_ID,'C_disposition':'支持本字段返修；待根A裁定；未accepted','C_reason':comments[d['diff_key']],'directly_read_paragraph_ids':[x['paragraph_id'] for x in evidence if int(x['paragraph_id'].split('-')[1]) in row_units[d['row_key']]],'boundary':'只审本次字段及七行接口，不代替37载荷或全表接受；不改P'})
    qa = {'status':'passed-limited-read-only-qa-not-acceptance','task_id':C_ID,'review_of_task_id':h['task_id'],'review_of_handoff_sha256':P_LOCK,'input_locks_verified':len(records),'P_declared_input_locks_verified':18,'P_declared_artifact_locks_verified':6,'identities':ids,'root_task_distinct':True,'table':{'rows':counts,'total':69,'changed_rows':sorted(ROWS),'changed_fields':12,'exact_old_new_match':True,'unaffected_rows_byte_identical':62,'seven_rows_fields_read':70,'seven_rows_other_fields_unchanged':58,'row_order_and_header_identical':True,'bounded_unresolved_rows':HOLDS},'versions':h['fixed_versions'],'old_typo_locations':h['version_clarification']['old_wrong_locations'],'old_typo':wrong,'actual_critical':actual_critical,'old_locks_unchanged':True,'inherited':{'payload_count':37,'payloads_remain_unaccepted_without_ID':True,'use_keys':['R040-U01','R040-U02'],'copies_or_new_payloads':False},'chinese_read':{'count':77,'ids':sorted(wanted),'all_ids_resolved':True,'all_paragraph_hashes_match':True,'all_text_found_in_locked_critical':True,'whole_book_read':False},'scope_limits':{'other_62_rows_literary_rereview':False,'old_142_diffs_replayed':False,'new_external_access':False,'full_211_review':False,'new_IDs':0,'formal_receipts_written':False,'accepted':False,'M3_passed':False}}
    scopes = {
        'AGENTS.md':'全文直接阅读',
        'data/governance/schema.md':'全文直接阅读（首180行显示涵盖完整文件）',
        h['review_chain']['current_root_adjudication']['path']:'全文直接阅读',
    }
    for rec in records:
        path = rec['path']; name = Path(path).name
        scope = scopes.get(path)
        if scope is None and path.startswith(P.relative_to(ROOT).as_posix()):
            scope = {'producer.md':'全文直接阅读','field-diff.jsonl':'全部12条含old/new、basis直接阅读','candidate-dispositions.tsv':'七行全部70字段直接阅读；其余62行仅机械比较','qa.json':'全文直接阅读','handoff-locks.json':'全文直接阅读','identity-evidence.json':'仅核文件锁；另直接读该job首thread.started','build_successor.py':'仅核锁；未执行或代码审查'}[name]
        elif scope is None and path.startswith(CX.relative_to(ROOT).as_posix()):
            scope = {'handoff-locks.json':'身份／版本／inputs必要字段；完整文件只核锁','screening.md':'第3—18、31—70行及定向命中片段；外源链只继承','candidate-dispositions.tsv':'12字段old随diff直接阅读；全表实际字节对比；其他判断继承','payload-proposals.jsonl':'R006/R009/R016三个完整载荷直接阅读；其余34条仅核锁、计数及状态','use-addenda.tsv':'仅核锁、键、记录数；不重审用法语义','exact-diff.jsonl':'仅核锁；未重放142条','exact-diff.md':'仅核锁','qa.json':'仅核锁及版本误抄字段'}[name]
        elif scope is None and path.startswith(DD.relative_to(ROOT).as_posix()):
            scope = {'handoff-locks.json':'仅核完整锁、顶层字段与本次需要的链路；不作全包重读','counter-review.md':'全文直接阅读','field-corrections.jsonl':'CF12—14直接完整阅读；CF01—11与新P diff的old/new逐字段机械核对，措辞已在新diff直接读','item-opinions.md':'七行及搜索返回的相邻接口意见；不冒称69行全读','source-checks.md':'仅核锁，外源意见按DD责任继承；未访问正文'}[name]
        elif scope is None:
            scope = {'build/zh-critical.txt':'完整文件核哈希及77段存在性；未全文文学阅读','build/manifests/paragraphs.jsonl':'仅77个zh_critical段落直接阅读；全文哈希核对','data/editorial/m2-chinese-nomenclature-snapshot.json':'仅核哈希，不重审M2'}[path]
        rec['actual_read_scope'] = scope
    if '--emit' in sys.argv:
        emit('identity-evidence.json',{'task_id':C_ID,'source_path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':event(JOB),'source_record':'first line / thread.started','owner_or_environment_used':False})
        emit('input-manifest.json',{'task_id':C_ID,'review_of_handoff_sha256':P_LOCK,'path_base':'repository root','inputs':records,'host_current_entry':'使用prompt宿主摘入正文；未重新读取continuation页','identity_events_only':'分别直接读取本C、P、CX、DD首thread.started；不哈希动态stdout全文'})
        emit('read-evidence.jsonl',evidence,True)
        emit('field-review.jsonl',reviews,True)
        emit('qa.json',qa)
    if (JOB/'field-review.jsonl').exists():
        assert lines(JOB/'field-review.jsonl') == reviews
    if '--freeze' in sys.argv:
        assert '--emit' not in sys.argv, 'Freeze only the already reviewed local output'
        assert not (JOB/'handoff-locks.json').exists()
        assert get(JOB/'qa.json') == qa
        assert lines(JOB/'read-evidence.jsonl') == evidence
        assert get(JOB/'input-manifest.json')['inputs'] == records
        assert get(JOB/'identity-evidence.json')['event'] == event(JOB)
        files = ['counter-review.md','field-review.jsonl','read-evidence.jsonl','input-manifest.json','identity-evidence.json','qa.json','verify_review.py']
        artifacts = [{'path':(JOB/name).relative_to(ROOT).as_posix(),'sha256':sha(JOB/name),'bytes':(JOB/name).stat().st_size} for name in files]
        frozen = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        lock = {
            'task_id':C_ID,'role':'counter-reviewer','stage':'M3','date':'2026-10-11',
            'status':'completed','package_status':'frozen-independent-chinese-counter-review-not-accepted',
            'frozen_at':frozen,'accepted':False,
            'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'record':'first thread.started','event':event(JOB),'owner_or_inherited_environment_used':False},
            'review_of':{'task_id':h['task_id'],'job_path':P.relative_to(ROOT).as_posix(),'handoff_sha256':P_LOCK,'candidate_dispositions_sha256':sha(P/'candidate-dispositions.tsv'),'field_diff_sha256':sha(P/'field-diff.jsonl')},
            'necessary_upstream_chain':h['review_chain'],
            'recommendation':{'disposition':'建议根A采用本次七行12字段返修及新handoff版本澄清；未发现本次范围内继续返修项','field_keys':[x['diff_key'] for x in diff],'whole_69_or_37_accepted':False,'bounded_unresolved_rows_preserved':HOLDS,'root_A_required':True},
            'scope':{'seven_rows':sorted(ROWS),'seven_rows_all_fields_read':70,'changed_fields_reviewed':12,'seven_rows_unchanged_fields':58,'other_rows_byte_checked_only':62,'R_E_X':counts,'pending_payloads_inherited':37,'payloads_directly_read':['R006','R009','R016'],'white_tiger_uses_inherited_only':['R040-U01','R040-U02'],'formal_IDs_assigned':0},
            'actual_read_boundary':{'direct_chinese_paragraphs':77,'stable_ids':sorted(wanted),'evidence_file':(JOB/'read-evidence.jsonl').relative_to(ROOT).as_posix(),'whole_book_read':False,'full_211_review':False,'other_62_rows_literary_review':False,'new_external_access':False,'artifact_read_scopes':'input-manifest.json各项actual_read_scope；不把核哈希称作全文阅读'},
            'fixed_versions':h['fixed_versions'],
            'version_clarification':{'actual_critical_sha256':actual_critical,'old_wrong_value':wrong,'old_wrong_locations':h['version_clarification']['old_wrong_locations'],'all_three_verified':True,'old_handoff_and_qa_hashes_unchanged':True,'disposition':'F6F3为旧誊写误差，F6E3为当前实物；后继澄清准确，不构成源版本变化'},
            'inherited_unchanged':h['inherited_unchanged'],
            'input_manifest':{'path':(JOB/'input-manifest.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-manifest.json'),'path_base':'repository root'},
            'qa':{'path':(JOB/'qa.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'qa.json'),'status':qa['status']},
            'artifacts':artifacts,
            'governance_boundary':{'accepted':False,'A_signed':False,'formal_receipt_written':False,'formal_tables_changed':False,'source_or_patches_changed':False,'new_IDs':0,'English_candidates_created':False,'M3_passed':False},
            'excluded_host_managed_files':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'],
            'freeze_rule':'本handoff写入即冻结本C产物，立即停止待根A；任何后继另立新稿，不能改此包。'
        }
        emit('handoff-locks.json',lock)
        print(json.dumps({'handoff_sha256':sha(JOB/'handoff-locks.json'),'task_id':C_ID,'status':'frozen; stop for root A','accepted':False},ensure_ascii=False))
        return
    if (JOB/'handoff-locks.json').exists():
        lock = get(JOB/'handoff-locks.json')
        for a in lock['artifacts']:
            assert sha(ROOT/a['path']) == a['sha256'], a['path']
        for a in get(JOB/'input-manifest.json')['inputs']:
            assert sha(ROOT/a['path']) == a['sha256'], a['path']
    print(json.dumps({'status':qa['status'],'verified_input_locks':len(records),'changed_fields':12,'unchanged_rows':62,'chinese_paragraphs':77,'accepted':False},ensure_ascii=False))

if __name__ == '__main__':
    main()
