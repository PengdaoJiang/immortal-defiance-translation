"""本 job 的有限只读核验与封装；不改源文、正式表、旧锁或宿主文件。"""
from pathlib import Path
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone

JOB = Path(__file__).resolve().parent
ROOT = Path(r'.')
P = ROOT / 'build/cli-construction/m3-artifacts-east-sea-small-reworks-20261007-dc/job-02'
CS = ROOT / 'build/cli-construction/m3-places-minimum-chinese-20261007-cs/job-01'
CY = ROOT / 'build/cli-construction/m3-three-local-downstream-20261007-cy/job-01'
EXPECTED_C = '01a1292c-315d-79d0-985a-fcd6aadf9c4a'
EXPECTED_P = '01a116a5-e389-7fe3-bd14-7c27c873e6e2'
EXPECTED_HANDOFF = '3153378C927B1054D51F0E1EFC8AA9DB831C6C35D9499085A928B514523225D9'

def digest_bytes(value):
    return hashlib.sha256(value).hexdigest().upper()

def digest(path):
    return digest_bytes(path.read_bytes())

def readj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def write_text(name, value):
    target = (JOB / name).resolve()
    assert target.parent == JOB
    assert name not in {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
    assert not (JOB / 'handoff-locks.json').exists(), '已冻结；不再改写任何产物'
    target.write_text(value, encoding='utf-8', newline='\n')

def writej(name, value):
    write_text(name, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def event(path):
    with path.open(encoding='utf-8-sig') as f:
        record = json.loads(next(f))
    assert record['type'] == 'thread.started'
    return record

def record(path, scope):
    return {'path': str(path), 'sha256': digest(path), 'bytes': path.stat().st_size, 'reading_scope': scope}

def row(path, key, value):
    with path.open(encoding='utf-8-sig', newline='') as f:
        matches = [r for r in csv.DictReader(f, delimiter='\t') if r[key] == value]
    assert len(matches) == 1
    return matches[0]

def audit():
    assert event(JOB / 'stdout.jsonl')['thread_id'] == EXPECTED_C
    assert event(P / 'stdout.jsonl')['thread_id'] == EXPECTED_P
    assert EXPECTED_C != EXPECTED_P
    assert digest(P / 'handoff-locks.json') == EXPECTED_HANDOFF
    lock = readj(P / 'handoff-locks.json')
    checked = []
    for entry in lock['inputs'] + lock['outputs']:
        path = Path(entry['path'])
        assert digest(path) == entry['sha256'], str(path)
        assert path.stat().st_size == entry['bytes'], str(path)
        checked.append({'path': str(path), 'sha256': digest(path), 'matched_producer_lock': True})
    payload = readj(P / 'field-successors.json')
    assert len(payload['field_successors']) == 1
    field = payload['field_successors'][0]
    assert field['row_key'] == {'item_id': 'NOM-000544'} and field['field'] == 'notes'
    assert not any(payload['acceptance'].values())
    prior = next(x for x in readj(CS / 'field-successors.json')['field_successors'] if x['change_key'] == 'successor-05')
    assert field['old'] == prior['old']
    assert field['rationale_old'] == prior['rationale']
    assert field['rationale_new'] == field['rationale']
    for name, hashkey in [('old', 'old_value_sha256_utf8'), ('new', 'new_value_sha256_utf8'), ('rationale_old', 'rationale_old_sha256_utf8')]:
        assert digest_bytes(field[name].encode('utf-8')) == field[hashkey]
    producer = (P / 'producer.md').read_text(encoding='utf-8-sig')
    assert all(field[k] in producer for k in ['old', 'new', 'rationale_old', 'rationale_new'])
    item = row(ROOT / 'data/nomenclature/items.tsv', 'item_id', 'NOM-000544')
    assert item['notes'] == field['old']
    metadata = {
        'item': item,
        'origin': row(ROOT / 'data/nomenclature/chinese-origins.tsv', 'claim_id', 'ZHOR-006578'),
        'dossier': row(ROOT / 'data/nomenclature/dossiers.tsv', 'dossier_id', 'DOS-007135')
    }
    for entry in readj(CS / 'handoff-locks.json')['inputs']:
        path = Path(entry['path'])
        if path in [ROOT / 'data/nomenclature/chinese-origins.tsv', ROOT / 'data/nomenclature/dossiers.tsv']:
            assert digest(path) == entry['sha256']
            checked.append({'path': str(path), 'sha256': digest(path), 'matched_CS_lock': True})
    assert metadata['origin']['accessed_at'] == '2026-08-28'
    assert metadata['origin']['evidence_receipt_id'] == 'RCP-20260828-0523'
    assert metadata['dossier']['status'] == 'accepted'
    assert [metadata['dossier'][k] for k in ['producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id']] == ['RCP-20260828-0523', 'RCP-20260828-0524', 'RCP-20260828-0525']
    wanted = [f'SU-000485-P{n:04d}' for n in range(74, 81)] + [f'SU-000500-P{n:04d}' for n in range(1, 12)]
    evidence = [json.loads(s) for s in (CY / 'source-read-evidence.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    selected = [r for r in evidence if r['paragraph_id'] in wanted]
    assert [r['paragraph_id'] for r in selected] == wanted == field['evidence_ids']
    manifested = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            r = json.loads(line)
            if r['paragraph_id'] in wanted:
                manifested[r['paragraph_id']] = r
    assert len(manifested) == 18
    for r in selected:
        assert all(manifested[r['paragraph_id']][k] == v for k, v in r.items())
        assert digest_bytes(r['zh_critical'].encode('utf-8')) == r['critical_sha256']
    lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    windows = []
    for unit in ['SU-000485', 'SU-000500']:
        rows = [r for r in selected if r['source_unit_id'] == unit]
        texts = [r['zh_critical'] for r in rows]
        locations = [i for i, text in enumerate(lines) if text == texts[0] and lines[i:i+len(texts)] == texts]
        assert len(locations) == 1
        start = locations[0] + 1
        windows.append({'first': rows[0]['paragraph_id'], 'last': rows[-1]['paragraph_id'], 'paragraph_count': len(rows), 'critical_line_first_1based': start, 'critical_line_last_1based': start + len(rows) - 1})
        for offset, r in enumerate(rows):
            r['generated_critical_line_1based'] = start + offset
    snapshot = readj(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == payload['base_versions']['captured_chinese_projection_sha256']
    return field, prior, metadata, selected, windows, checked, payload['base_versions']

def prepare():
    field, prior, metadata, selected, windows, checked, versions = audit()
    write_text('source-read-evidence.jsonl', ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in selected))
    writej('preserved-metadata.json', {'counter_reviewer_task_id': EXPECTED_C, 'read_at_utc': now(), 'scope': '只读三个目标行；旧日期和旧收据不为新版候选背书', 'rows': metadata})
    oldhash = digest_bytes(prior['new'].encode('utf-8'))
    blocks = [('正式表完整 old（尚未安装任一候选）', field['old']), ('CS 被退回候选（历史，不改写）', prior['new']), ('本次 P 完整 new（受审候选）', field['new']), ('直接理由完整 old（CS 原理由）', field['rationale_old']), ('直接理由完整 new（同时等于 rationale）', field['rationale_new'])]
    write_text('reviewed-diffs.md', '# NOM-000544 受审完整载体\n\n本文件仅逐字转录已锁定的字段和直接理由，供 C/A 比对；不是安装载荷。\n\n' + '\n\n'.join('## ' + title + '\n\n' + value for title, value in blocks) + '\n')
    reasons = [
        ('D01', '星外位置、东部方位', '支持现字', '500P1、P11明确星外及东部；撤回星面水域／沿岸模型有据，没有撤去东部关系。'),
        ('D02', '远望海状比拟', '支持现字', '500P2的远望、好似保留；无边受远望好似统摄，不成为测得的物理无限。未改为王林目击或传闻声源。'),
        ('D03', '吸收周期、明述物类与开放列举', '支持现字', '500P4—P6支持五千年周期及吸入物；有尸骸、有法宝仍为明确陈述，后半开放其他可能，不断言仅有两类。'),
        ('D04', '凌天候、旧约与三个月门前选人', '支持现字', '485P78明确凌天候对天运子的要求；P79点头及转向王林不证明三个月后的履行。'),
        ('D05', '构形、专名义及海门区别', '支持现字', '[东]＋[海]保留，不泛指所有东方海洋；门前为约期地标而门不等海，未合并对象、owner或类别。'),
        ('D06', '形成史与传闻', '支持现字', '500P7未知如何形成且早已存在为据说；P8—P10两类来历说仍标为传闻，P11未知何时存在。不是历史事实认证。'),
        ('D07', '门的精确位置这一旧义限', '建议局部返修', '正式 old 明留妖灵之门精确坐标未说明；CS 被退回候选亦留门的精确位置未明。本次 new 只留海的边界、形成时间与方式未明，完整理由也未补回门坐标限制。门海不同物，海界未知不能代替门址未知。不是新版已给错坐标，而是本次要求保留的准确限制被删。仅恢复本次证据窗未说明门的精确位置，不引入其他章节或沿岸势力调查。'),
        ('D08', '证据锚及适用范围', '支持现字', '首锚485P78保留在连续窗中；新增500P1—P11作意义互证，不以首锚窄 claim 独担新构成和方位。'),
        ('D09', '直接重复理由 old/new', '支持所审理由现字；随字段最小返修另锁新链', 'rationale_old精确继承CS原理由；rationale_new与rationale、可读P全文一致。它纠正旧的过弱模态并保东部、声源、未证履行和传闻；自身没有新增相反判断，但不能补足D07被删的显式限制。')
    ]
    writej('field-dispositions.json', {
        'counter_reviewer_task_id': EXPECTED_C, 'producer_task_id': EXPECTED_P, 'role': 'counter-reviewer', 'status': 'completed',
        'recommendation': '仅建议successor-05最小返修：补回门的精确位置未明这一旧义限；其余已修正语义支持',
        'producer_handoff_sha256': EXPECTED_HANDOFF,
        'producer_payload_sha256': digest(P / 'field-successors.json'),
        'fields': [{'change_key': 'successor-05', 'item_id': 'NOM-000544', 'field': 'notes', 'old': field['old'], 'reviewed_new': field['new'], 'old_value_sha256_utf8': field['old_value_sha256_utf8'], 'reviewed_new_value_sha256_utf8': field['new_value_sha256_utf8'], 'prior_rejected_new_sha256_utf8': oldhash, 'disposition': '建议局部返修', 'finding': 'R1 / D07', 'rationale_old': field['rationale_old'], 'rationale_new': field['rationale_new'], 'rationale_new_sha256_utf8': digest_bytes(field['rationale_new'].encode('utf-8')), 'semantic_deltas': [{'delta_id': i, 'subject': s, 'disposition': d, 'reason': r} for i, s, d, r in reasons]}],
        'future_revised_bytes_supported': False, 'adjudication_signed': False, 'accepted': False, 'M3_passed': False
    })
    scope = {
        'counter_reviewer_task_id': EXPECTED_C, 'read_at_date_local': '2026-10-11', 'windows': windows, 'total_paragraphs_read': 18,
        'fully_read': [str(P / n) for n in ['producer.md', 'field-successors.json', 'reading-scope.json', 'handoff-locks.json', 'qa.json', 'handoff.md']],
        'governing_read': [str(ROOT / 'AGENTS.md'), str(ROOT / 'data/governance/schema.md'), '宿主贴入当前执行入口；未重新读入口页或历史'],
        'prior_chain_read': 'CS只取successor-05完整字段及理由；CY只取第五项处分、R1相关连续段落及18段原文；根adjudication.md已读，文学复核只限第五项，不复审另七字段。CS/CY从属宿主日志未重审。',
        'source_validation': '18段与当前paragraphs manifest逐字段比对、逐段文本SHA256核对，并在B571正式读本中唯一连续匹配。source_line是继承来源行号，不当作当前生成读本行号；另存实际生成行号。最初直接套用来源行号比对失败，定位后明确两窗口均偏移一行，连续精确文本比对通过。',
        'base_versions': versions, 'projection_limit': 'F0CA为D82B快照声明值及锁定继承值；本局部C未重算全项目projection。',
        'exclusions': ['未读完整369地名或全书', '未复审已A的另七字段', '未新增外源或英语', '未改源字或正式表', '未核三月承诺后续是否兑现；只判本证据窗未证明', '未将这18段充作全量真实用法新审'],
        'input_checks': checked
    }
    writej('reading-scope.json', scope)
    print('准备完成：18段证据、完整载体、逐差分处分、旧元数据与实际阅读范围。')

def qa():
    field, prior, metadata, selected, windows, checked, versions = audit()
    assert readj(JOB / 'preserved-metadata.json')['rows'] == metadata
    assert [json.loads(s) for s in (JOB / 'source-read-evidence.jsonl').read_text(encoding='utf-8').splitlines()] == selected
    scope = readj(JOB / 'reading-scope.json')
    assert scope['windows'] == windows and scope['input_checks'] == checked
    disposition = readj(JOB / 'field-dispositions.json')
    assert len(disposition['fields']) == 1
    f = disposition['fields'][0]
    assert f['old'] == field['old'] and f['reviewed_new'] == field['new']
    assert f['rationale_new'] == field['rationale_new'] and f['rationale_old'] == field['rationale_old']
    carrier = (JOB / 'reviewed-diffs.md').read_text(encoding='utf-8')
    assert all(x in carrier for x in [field['old'], field['new'], prior['new'], field['rationale_old'], field['rationale_new']])
    for name in ['counter-review.md', 'handoff.md']:
        text = (JOB / name).read_text(encoding='utf-8')
        assert EXPECTED_C in text and 'R1' in text
    assert not disposition['accepted'] and not disposition['adjudication_signed'] and not disposition['future_revised_bytes_supported']
    assert metadata['origin']['accessed_at'] == '2026-08-28'
    writej('qa.json', {
        'counter_reviewer_task_id': EXPECTED_C, 'performed_at_utc': now(), 'status': '有限机械检查通过；文学结论为建议最小返修',
        'identity': {'C_first_event': event(JOB / 'stdout.jsonl'), 'P_first_event': event(P / 'stdout.jsonl'), 'distinct': True, 'owner_or_environment_identity_used': False},
        'producer_handoff_sha256': EXPECTED_HANDOFF, 'locked_files_checked': checked,
        'checks': {'one_formal_field_only': True, 'formal_old_exact': True, 'old_and_new_full_carriers_exact': True, 'rationale_old_matches_CS': True, 'rationale_new_equals_duplicate_and_readable_P': True, 'selected_source_paragraphs': 18, 'selected_source_hashes_and_manifest_match': True, 'critical_windows_unique_and_continuous': True, 'historical_origin_date_and_receipts_unchanged': True, 'no_A_or_acceptance': True},
        'initial_probe_correction': 'source_line直接当当前生成读本行号的初查不通过；未隐瞒为通过。已改用18段连续精确定位和manifest稳定锚核对，当前生成行号另记，均通过。',
        'base_versions': versions, 'projection_recomputed': False,
        'limits': ['机械检查不判文学正确；R1由C阅读判断', '未调用全项目验证器或重算中文projection', '只验证声明的输入锁及本次证据；不宣称旧CS/CY所有宿主从属文件零差异', '未写正式表、源文、收据或历史工件；未签A']
    })
    print('有限QA通过；R1仍是文学返修建议。')

def freeze():
    qa()
    scope = readj(JOB / 'reading-scope.json')
    paths = [Path(r['path']) for r in scope['input_checks']]
    paths += [P / 'handoff-locks.json', CY / 'counter-review.md', ROOT / 'data/governance/schema.md', ROOT / 'build/manifests/paragraphs.jsonl']
    inputs = [record(p, '以reading-scope.json记载的阅读范围为准；文件散列不等于全文实读') for p in dict.fromkeys(paths)]
    names = ['counter-review.md', 'field-dispositions.json', 'reviewed-diffs.md', 'source-read-evidence.jsonl', 'reading-scope.json', 'preserved-metadata.json', 'qa.json', 'handoff.md', 'verify_review.py']
    manifest = {
        'artifact': '东海NOM-000544单字段中文返修独立C交接', 'counter_reviewer_task_id': EXPECTED_C, 'producer_task_id': EXPECTED_P,
        'role': 'counter-reviewer', 'status': 'completed-frozen', 'recommendation': '建议局部返修；仅R1门的精确位置旧义限遗漏', 'frozen_at_utc': now(),
        'identity_source': {'path': str(JOB / 'stdout.jsonl'), 'first_event': event(JOB / 'stdout.jsonl'), 'host_log_not_whole_file_locked': True},
        'assigned_model': 'Astra/xhigh（按派单记录；不覆盖旧P的模型记录）',
        'producer_handoff': {'path': str(P / 'handoff-locks.json'), 'sha256': EXPECTED_HANDOFF},
        'scope': {'change_key': 'successor-05', 'item_id': 'NOM-000544', 'field': 'notes', 'direct_rationale_included': True, 'source_paragraphs': 18, 'other_seven_fields_reviewed': False},
        'base_versions': scope['base_versions'], 'inputs': inputs, 'outputs': [record(JOB / n, '本次C产物') for n in names],
        'authority': {'counter_review_completed': True, 'adjudication_signed': False, 'accepted': False, 'M3_passed': False, 'formal_tables_or_receipts_written': False, 'future_bytes_preapproved': False},
        'freeze_rule': '仅冻结上述本job产物；清单不自哈希；宿主文件不改写不整文件锁定。冻结后停止，不改本稿；由主任务交适格A，后续返修另起精确P/C/A链。'
    }
    writej('handoff-locks.json', manifest)
    print('FROZEN_HANDOFF_SHA256', digest(JOB / 'handoff-locks.json'))

if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in {'prepare', 'qa', 'freeze'}
    assert not (JOB / 'handoff-locks.json').exists(), '冻结后禁止重跑写产物'
    {'prepare': prepare, 'qa': qa, 'freeze': freeze}[sys.argv[1]]()
