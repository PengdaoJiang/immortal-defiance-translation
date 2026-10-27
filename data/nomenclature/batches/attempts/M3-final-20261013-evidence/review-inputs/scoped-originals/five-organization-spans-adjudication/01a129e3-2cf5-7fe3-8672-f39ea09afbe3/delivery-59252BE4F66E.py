"""Serialize this A's explicit decisions and replay bounded read-only checks.

Only this job's unfrozen delivery files may be written. No literary wording is
generated, no original payload is changed, and no formal pipeline is bypassed.
The reused C checker was read in full and is hash-asserted before execution.
"""
import argparse
import csv
import hashlib
import io
import json
import runpy
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
EXPECTED_JOB = ROOT / 'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-02'
P = ROOT / 'build/cli-construction/m3-rolling-source-title-org-closures-20261011-ee/job-03'
C = ROOT / 'build/cli-construction/m3-organizations-counter-title-adjudication-20261011-eg/job-01'
DN = ROOT / 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
DT = ROOT / 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-01'
DZ = ROOT / 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-01'
ARCHIVE = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/adjudication.md'
A_ID = '01a129e3-2cf5-7fe3-8672-f39ea09afbe3'
P_ID = '01a129cd-cb95-7520-9c80-fdb5029140d2'
C_ID = '01a129d9-b433-7283-905f-1a4ddb7b93f0'
DZ_ID = '01a129b9-00ce-76c1-a92b-a0c0e08cc2da'
CHECKER_SHA = 'B4D240A210884A1C3F5CADA2DB6AE96C904F5BED0B26689BBF3DEED8AEBDE249'
DISPATCH = {
    P / 'handoff-locks.json': '13FE2353DC6E43D0D7DC12C3C3870D34A49CE2B56AE6C93B1BAFC5A3BFB20EEA',
    P / 'producer.md': 'D7A1A88B3097DDA4AD4B373F9A2431BCBF11ABF53B11996F03DA3B5D249FF86D',
    P / 'precise-delta.json': '4B7B0673F81F887329D7EEC95D9960C57094ED212A4ABD4603FFFD6D5E886977',
    P / 'construction-units.json': 'D59DB555AA52F97EF00EC13F95C02C8AE5089109F46304AF765636BF37B7D7C7',
    C / 'handoff-locks.json': '7B0038E47B7DBE8604075F8FB31D523137D69C036C44D4CF558AEB5471FDF513',
    C / 'review.md': '2CCAC63421FE158020F54BA6F9FEFDFEBEAF07600B07995BD00C4EEFDA1ADA0C',
    C / 'findings.json': '757A60F0B36F26BA84F6BFC2918A13206DA4EDB0174BD39B6E41F839CF35ACBE',
    C / 'operation-opinions.tsv': 'EE558DCA4571DB6CBA8630916BFBD708931C53FD7F2A2598C2269CBB41E1437D',
    ARCHIVE: '556C6708258D14399FDE547328855D4F26CC558C057AABDEFDAF9761F7A03BBC',
}
UNIT_REASONS = {
    'F01-401P25': '曾牛为听者，组织及弟子为第三方；完整让步和前世辱骂保声源，两次称名共用一次单位，不删随后抢玉说明。',
    'F01-402P11': '老妪为当前听者，集体第二人称保莫非真的及前世讥问；接袋反应、余玉和来源两问保留。',
    'F02-1802P57': '不传在1803可入门学来及背景假说获传的邻文下表示保护教传；采用限定而不认证王林门籍、许可或推测背景。',
    'F04-666P46': '670P23个人援约与672P47未赴援回顾支持本次单数熟称；P41仅续同一老者。接受亲属词回声减弱，排除人数、血亲、结义及真实友谊推论。',
}
OP_REASONS = {
    'UR-F01': '采用局部说明拆分；他称、当面叫阵和讥问各归自己的锚，314用法及402P8条件旧字节保留。',
    'UR-F02': '采用受保护教传的限定及同步说明；不传不是未传历史，1803两解及条件后件不变。',
    'UR-F04': '采用666P46单数熟人求援说明；主据个人援约，其他许家已裁用法及同句千家保留。',
    'OV-F01-401P25': '采用完整他称单位；新增覆盖仅供309/310共享，保王林听者和后文抢玉说明。',
    'OV-F01-402P11': '采用独立第二人称问句覆盖；保莫非真的、前世、全称和讥刺而不认证轮回。',
    'OV-F02-1802P57': '采用原41行的新构式及limits；传授限制不增绝对门规，杜青心理和假说分层。',
    'OV-F04-666P46': '采用局部单数熟人呼语；仅许家单位，不吞同锚千家和要事相求。',
    'UM-309': '第一组织span接第三人称单位，保原主名和署名；与310共同消费一次。',
    'UM-310': '第二组织span保弟子归属与重复称名，仍是309所指同一句，不重复生成。',
    'UM-313': '本锚优先接完整讥问，防止恢复旧共用呼格，后两问不删。',
    'UM-739': '本锚与新说明及override同步，旧untransmitted不得重新流入；主名及原源锚保留。',
    'UM-370': '只将许家span接到有限单数呼语，新构式署EE P，旧姓名责任及同锚Qian不变。',
}
WINDOWS = {'401': [[17, 31]], '402': [[1, 12]], '666': [[40, 54]], '667': [[43, 61]],
           '670': [[21, 25], [39, 42]], '672': [[45, 49]], '1802': [[49, 57]], '1803': [[1, 12]]}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def tsv(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))


def rel(path):
    return path.relative_to(ROOT).as_posix()


def utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def write(name, data):
    assert JOB == EXPECTED_JOB
    assert not (JOB / 'handoff-locks.json').exists(), 'Delivery already frozen'
    assert Path(name).name == name
    assert name not in {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
    (JOB / name).write_bytes(data)


def dump(name, obj):
    write(name, (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def table(name, data):
    s = io.StringIO(newline='')
    w = csv.DictWriter(s, fieldnames=list(data[0]), delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    write(name, s.getvalue().encode('utf-8'))


def record(path, scope=None):
    data = path.read_bytes()
    r = {'path': rel(path), 'sha256': sha(data), 'bytes': len(data)}
    if scope is not None:
        r['consumed_scope'] = scope
    return r


def identity(base, role, expected):
    with (base / 'stdout.jsonl').open('rb') as f:
        raw = f.readline()
    event = json.loads(raw)
    assert event == {'type': 'thread.started', 'thread_id': expected}
    return {'role': role, 'task_id': expected, 'source': rel(base / 'stdout.jsonl'),
            'selector': 'first line / first thread.started', 'event': event,
            'event_line_sha256': sha(raw), 'event_line_utf8': raw.decode('utf-8')}


def input_scopes():
    scopes = {}
    for base in (P, C):
        scopes[base / 'handoff-locks.json'] = '全文读直接handoff；所列输出逐文件机械核hash。'
        for entry in load(base / 'handoff-locks.json')['outputs']:
            scopes[base / entry['path']] = '只作版本和辅助证据机械核验，不声明新的文学阅读。'
    for name in ('producer.md', 'construction-units.json', 'precise-delta.json', 'use-review.md', 'use-overrides.tsv', 'span-overlay.tsv', 'input-locks.json', 'identity-evidence.json'):
        scopes[P / name] = '本A全文读；十二操作全部old/new、四单位及全部limits、五span均无省略。'
    scopes[P / 'source-windows.jsonl'] = '本A三次显示并完整读96段；逐段见read-evidence，核对当前读本及冻结段表。'
    for name in ('review.md', 'findings.json', 'operation-opinions.tsv', 'use-opinions.tsv', 'input-locks.json', 'read-scope.json', 'identity-evidence.json', 'delivery-checks.json'):
        scopes[C / name] = '本A全文读；实质意见全部纳入终裁。'
    scopes[C / 'verify_review.py'] = '全文读只读代码；核固定hash后复用run函数，无上游写入。'
    scopes[C / 'read-evidence.jsonl'] = '机械核96段与本次已读源窗对应；不继承C阅读量为A阅读。'
    # Every additional input touched by the reused checker is explicitly bounded.
    for entry in load(P / 'input-locks.json')['inputs']:
        scopes.setdefault(ROOT / entry['path'], '上游P/input-lock声明的只读完整性核验；未显示正文的不计本A文学阅读。')
    for base in (DN, DZ):
        scopes.setdefault(base / 'handoff-locks.json', '只读核旧handoff及输出锁；继承已裁未变责任。')
        for entry in load(base / 'handoff-locks.json')['outputs']:
            path = base / entry['path']
            if not path.exists():
                path = ROOT / entry['path']
            scopes.setdefault(path, '旧锁输出完整性机械核验；既裁内容沿前A继承，不重审整包。')
    scopes[ROOT / 'AGENTS.md'] = '全文读现行根规则；祖先目录核无另加规则。'
    scopes[ROOT / 'data/governance/schema.md'] = '全文读身份与收据契约；本job不写正式收据。'
    scopes[JOB / 'prompt.txt'] = '当前入口及短任务由宿主用户消息提供；本文件仅锁hash，不改写。'
    scopes[ROOT / 'build/zh-critical.txt'] = '核完整文件hash及96已读段在当前生成读本中存在；不声称全书新读。'
    scopes[ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl'] = '机械扫描核96段ID、全文、hash、source_line及patch_ids；非全段表文学阅读。'
    scopes[ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'] = '仅核当前M2绑定hash；未新研或安装后继。'
    scopes[ARCHIVE] = '全文读前DZ有效归档A，继承未变采用与四锚后继界线。'
    scopes[DZ / 'adjudication.md'] = '核与全文已读归档A逐字相同，不重复计阅读。'
    scopes[DZ / 'field-holds.json'] = '全文读四个旧字段限制、五span和P29/F03保留界线。'
    scopes[DZ / 'successor-instructions.md'] = '全文读最小后继授权和继承范围。'
    scopes[DN / 'producer.md'] = '完整读行1-13、26、32、33、44、52、80；其余继承前A。'
    scopes[DN / 'use-review.md'] = '完整读行1-9、21、25、58、66；受改三行完整old/new另在delta全文读。'
    scopes[DN / 'choices.tsv'] = '完整读表头及9/16/28三行；46行只核总数和锁，未整包重审。'
    scopes[DN / 'use-map.tsv'] = '五改行完整old/new在delta中读；另读表头及311/371/616/619的接口。余1234行机械保留核验。'
    scopes[DN / 'use-overrides.tsv'] = '完整读表头及31/41；101旧覆盖机械保留核验。'
    scopes[DT / 'review.md'] = '全文读旧C主反审以辨旧异议及建议性质；不另接DT第二A。'
    return scopes


def prepare():
    assert not (JOB / 'output-locks.json').exists(), 'Output manifest already fixed'
    for path, digest in DISPATCH.items():
        assert sha(path.read_bytes()) == digest, str(path)
    identities = [identity(P, 'producer', P_ID), identity(C, 'counter-reviewer', C_ID), identity(JOB, 'adjudicator', A_ID)]
    assert len({r['task_id'] for r in identities}) == 3
    dump('identity-evidence.json', {'adjudicator_task_id': A_ID, 'identities': identities,
         'pairwise_distinct': True, 'owner_or_environment_id_used': False,
         'whole_mutable_logs_not_locked': True})
    dump('input-locks.json', {'adjudicator_task_id': A_ID, 'created_at': utc(),
         'inputs': [record(p, s) for p, s in sorted(input_scopes().items(), key=lambda x: str(x[0]))],
         'current_entry_source': '宿主用户消息摘入；未重读continuation页或历史。',
         'identity_selectors': 'identity-evidence.json; only first event locked',
         'historical_rule_policy': '不重写旧manifest；当前AGENTS和本份派单为授权。'})

    units = load(P / 'construction-units.json')['units']
    operations = load(P / 'precise-delta.json')['operations']
    assert {u['unit_id'] for u in units} == set(UNIT_REASONS)
    assert {o['id'] for o in operations} == set(OP_REASONS)
    dump('exact-adoptions.json', {'adjudicator_task_id': A_ID, 'producer_task_id': P_ID,
         'counter_reviewer_task_id': C_ID, 'stage': 'M3', 'disposition': 'adopt-exact-locked-P',
         'P_units': record(P / 'construction-units.json'), 'P_delta': record(P / 'precise-delta.json'),
         'C_review': record(C / 'review.md'), 'units': units, 'operations': operations,
         'copy_policy': 'Nested units and operations are exact parsed copies of P, including its original proposal/status fields; only this A outer disposition establishes local literary adoption.',
         'formal_receipt_written': False, 'formal_merge_performed': False, 'project_acceptance': False})
    opinions = {r['operation_id']: (n, r) for n, r in enumerate(tsv(C / 'operation-opinions.tsv'), 2)}
    op_rows = []
    for op in operations:
        line, opinion = opinions[op['id']]
        digest = sha(canonical(op))
        assert digest == opinion['operation_canonical_json_sha256']
        op_rows.append({'operation_id': op['id'], 'disposition': 'adopt-exact-P', 'adjudicator_task_id': A_ID,
                       'P_delta_path': rel(P / 'precise-delta.json'), 'P_delta_sha256': DISPATCH[P / 'precise-delta.json'],
                       'operation_canonical_json_sha256': digest, 'kind': op['kind'], 'base_path': op['path'],
                       'base_sha256': op['file_sha256'], 'original_line': op.get('line', 'append'),
                       'unit_ids': opinion['unit_ids'], 'C_opinion_reference': rel(C / 'operation-opinions.tsv') + ':' + str(line),
                       'C_disposition': opinion['opinion'], 'A_reason': OP_REASONS[op['id']],
                       'exact_payload_reference': 'exact-adoptions.json#/operations/' + str(len(op_rows)),
                       'governing_reasoning': 'adjudication.md'})
    table('operation-adjudication.tsv', op_rows)

    units_by_id = {u['unit_id']: u for u in units}
    use_rows = []
    for n, row in enumerate(tsv(P / 'span-overlay.tsv'), 2):
        u = units_by_id[row['unit_id']]
        use_rows.append({'P_use_map_line': row['P_use_map_line'], 'anchor': row['anchor'], 'start': row['start'], 'end': row['end'],
                        'surface': row['surface'], 'paragraph_sha256': row['paragraph_sha256'], 'local_key': row['local_key'],
                        'unit_id': u['unit_id'], 'exact_P_english_unit': u['english_unit'], 'exact_P_limits': u['limits'],
                        'disposition': 'adopt-exact-P', 'consume_group': '|'.join((u['anchor'], u['local_key'], u['unit_id'])),
                        'shared_unit_lines': ','.join(map(str, u['P_use_map_lines'])), 'new_construction_producer_task_id': P_ID,
                        'inherited_name_producer_task_id': row['inherited_name_producer_task_id'],
                        'counter_reviewer_task_id': C_ID, 'adjudicator_task_id': A_ID,
                        'C_opinion_reference': rel(C / 'use-opinions.tsv') + ':' + str(n), 'A_reason': UNIT_REASONS[u['unit_id']]})
    table('use-adjudication.tsv', use_rows)

    holds = load(DZ / 'field-holds.json')
    dump('dispositions.json', {'adjudicator_task_id': A_ID, 'stage': 'M3',
         'local_literary_disposition': 'adopt-exact-locked-successor',
         'adopted_unit_ids': list(UNIT_REASONS), 'adopted_operation_ids': list(OP_REASONS),
         'closed_findings': ['F01', 'F02', 'F04'], 'closed_P_use_map_lines': [309, 310, 313, 739, 370],
         'rejected_current_P_units': [], 'rejected_current_P_operations': [], 'true_rework_required': [], 'unresolved_local_holes': [],
         'inherited_exclusion_source': record(DZ / 'field-holds.json'),
         'inherited_excluded_fields': [{'finding': h['finding'], 'fields': h['excluded_or_restricted_fields'],
              'P_use_map_lines': h['P_use_map_lines'], 'disposition': 'continue-excluding-old-fields; local-hole-closed-by-current-locked-P-C-A',
              'replacement_unit_ids': [u['unit_id'] for u in units if u['finding'] == h['finding']]} for h in holds['holds']],
         'not_adopted_as_new_claims_or_alternatives': [
              '遁天耗子辱骂不认证轮回或种属；不把401P29的有效呼格从该锚排除。',
              '不传不指零次传授；不认证王林许可、门籍、深背景，亦不增绝对授徒制度。',
              '许家有限单数呼语不证明全族人数、唯一可响应者、血亲、结义或真实交情。',
              '670P41仅同一老者延续，不另证援约；brother并非必然等于血亲或结义。',
              '旧DT建议和P/C比较项不成为第二活跃译法；本A没有自创替代英语。'],
         'inherited_unchanged': {'adjudicator_task_id': DZ_ID, 'adjudication': record(ARCHIVE),
              'main_choices': 46, 'main_choice_breakdown': [37, 7, 2], 'other_routes': 1234,
              'existing_overrides': 101, 'supplement_heading_rows': 10,
              'P29_use_map_line': 311, 'P29_override_line': 31, 'Qian_use_map_line': 371, 'F03_use_map_lines': [616, 619],
              'no_reopening_or_chain_branch': True},
         'coordinated_consumption': {'operation_count': 12, 'units': 4, 'anchors': 4, 'spans': 5,
              'deduplication_key': ['anchor', 'local_key', 'unit_id'], 'shared_401P25_lines': [309, 310],
              'same_anchor_other_objects_preserved': True, 'new_construction_author': P_ID,
              'original_name_authorship_preserved': True},
         'formal_receipt_written': False, 'formal_merge_performed': False, 'future_subject_presigned': False,
         'M3_PROJECT_accepted': False})

    source = [json.loads(x) for x in (P / 'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    evidence = [{'paragraph_id': r['paragraph_id'], 'source_unit_id': r['source_unit_id'], 'ordinal': r['ordinal'],
                 'source_line': r['source_line'], 'critical_sha256': r['critical_sha256'], 'patch_ids': r['patch_ids'],
                 'reader_task_id': A_ID, 'reading_mode': 'complete-paragraph-displayed-and-read-by-current-A',
                 'source_path': rel(P / 'source-windows.jsonl'), 'source_file_sha256': sha((P / 'source-windows.jsonl').read_bytes()),
                 'source_jsonl_line': n} for n, r in enumerate(source, 1)]
    write('read-evidence.jsonl', ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in evidence).encode('utf-8'))
    dump('read-scope.json', {'adjudicator_task_id': A_ID, 'complete_source_paragraphs': 96, 'windows': WINDOWS,
         'display_batches': [[1, 34], [35, 70], [71, 96]],
         'complete_direct_P_literary_read': ['producer.md', 'construction-units.json', 'precise-delta.json', 'use-review.md', 'use-overrides.tsv', 'span-overlay.tsv', 'source-windows.jsonl'],
         'complete_direct_C_literary_read': ['review.md', 'findings.json', 'operation-opinions.tsv', 'use-opinions.tsv'],
         'complete_prior_boundary_read': [rel(ARCHIVE), rel(DZ / 'field-holds.json'), rel(DZ / 'successor-instructions.md'), rel(DT / 'review.md')],
         'full_C_review_reread_after_initial_tool_truncation': True,
         'other_file_scopes': 'input-locks.json consumed_scope', 'prior_reading_counts_added': False,
         'whole_package_rereview': False, 'new_external_visits': 0, 'prior_web_access_dates_refreshed': False,
         'limits': '继承1234其他路由、101旧覆盖及前A主名，不冒称全包新读；96段均为本A实际新读。'})


def verify():
    checks = []
    def check(name, valid):
        assert valid, name
        checks.append(name)
    check('current-job-only', JOB == EXPECTED_JOB)
    for path, digest in DISPATCH.items():
        check('dispatch:' + rel(path), sha(path.read_bytes()) == digest)
    for base in (P, C):
        for entry in load(base / 'handoff-locks.json')['outputs']:
            data = (base / entry['path']).read_bytes()
            check('direct-output:' + rel(base / entry['path']), sha(data) == entry['sha256'] and len(data) == entry['bytes'])
    check('reused-read-only-checker-lock', sha((C / 'verify_review.py').read_bytes()) == CHECKER_SHA)
    reused = runpy.run_path(str(C / 'verify_review.py'))['run']()
    check('reused-checks-complete', reused['check_count'] == 501)
    for e in load(JOB / 'input-locks.json')['inputs']:
        data = (ROOT / e['path']).read_bytes()
        check('A-input:' + e['path'], sha(data) == e['sha256'] and len(data) == e['bytes'])
    ids = [identity(P, 'producer', P_ID), identity(C, 'counter-reviewer', C_ID), identity(JOB, 'adjudicator', A_ID)]
    check('exact-first-event-identities', ids == load(JOB / 'identity-evidence.json')['identities'])
    check('three-real-distinct-task-ids', len({i['task_id'] for i in ids}) == 3)
    units = load(P / 'construction-units.json')['units']
    ops = load(P / 'precise-delta.json')['operations']
    adopted = load(JOB / 'exact-adoptions.json')
    check('exact-four-P-units-copied', adopted['units'] == units and len(units) == 4)
    check('exact-twelve-P-operations-copied', adopted['operations'] == ops and len(ops) == 12)
    check('actual-A-provenance', adopted['adjudicator_task_id'] == A_ID and adopted['counter_reviewer_task_id'] == C_ID and adopted['producer_task_id'] == P_ID)
    C_ops = tsv(C / 'operation-opinions.tsv')
    A_ops = tsv(JOB / 'operation-adjudication.tsv')
    check('operation-order-and-count', [o['id'] for o in ops] == [r['operation_id'] for r in C_ops] == [r['operation_id'] for r in A_ops])
    for op, c, a in zip(ops, C_ops, A_ops):
        check('P-C-A-operation:' + op['id'], sha(canonical(op)) == c['operation_canonical_json_sha256'] == a['operation_canonical_json_sha256']
              and a['disposition'] == 'adopt-exact-P' and a['adjudicator_task_id'] == A_ID and a['A_reason'] == OP_REASONS[op['id']])
    P_uses, C_uses, A_uses = tsv(P / 'span-overlay.tsv'), tsv(C / 'use-opinions.tsv'), tsv(JOB / 'use-adjudication.tsv')
    check('five-uses-count-and-order', len(P_uses) == len(C_uses) == len(A_uses) == 5 and [r['P_use_map_line'] for r in P_uses] == [r['P_use_map_line'] for r in C_uses] == [r['P_use_map_line'] for r in A_uses])
    for p, c, a in zip(P_uses, C_uses, A_uses):
        check('P-C-A-use:' + p['P_use_map_line'], all(p[k] == c[k] == a[k] for k in ('anchor', 'start', 'end', 'surface', 'paragraph_sha256', 'local_key', 'unit_id'))
              and p['complete_english_unit'] == c['exact_P_english_unit'] == a['exact_P_english_unit']
              and c['exact_P_limits'] == a['exact_P_limits'] and a['A_reason'] == UNIT_REASONS[p['unit_id']])
    check('four-consumption-groups', len({r['consume_group'] for r in A_uses}) == 4 and A_uses[0]['consume_group'] == A_uses[1]['consume_group'])
    findings = load(C / 'findings.json')
    check('C-no-replacement-or-mandatory-rework', not findings['mandatory_rework'] and all(u['proposed_replacement'] is None for u in findings['units']))
    source = [json.loads(x) for x in (P / 'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    A_read = [json.loads(x) for x in (JOB / 'read-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    C_read = [json.loads(x) for x in (C / 'read-evidence.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    check('A-96-read-records', len(source) == len(A_read) == 96)
    for p, a in zip(source, A_read):
        check('A-read-anchor:' + p['paragraph_id'], all(p[k] == a[k] for k in ('paragraph_id', 'source_unit_id', 'ordinal', 'source_line', 'critical_sha256', 'patch_ids')) and a['reader_task_id'] == A_ID)
    check('C-96-read-records', len(C_read) == 96)
    for p, c in zip(source, C_read):
        check('C-evidence-matches-source:' + p['paragraph_id'],
              all(p[k] == c[k] for k in ('paragraph_id', 'source_unit_id', 'ordinal', 'source_line', 'critical_sha256', 'patch_ids'))
              and c['counter_reviewer_task_id'] == C_ID)
    check('A-read-scope-exact', load(JOB / 'read-scope.json')['windows'] == WINDOWS)
    d = load(JOB / 'dispositions.json')
    holds = load(DZ / 'field-holds.json')['holds']
    check('exact-inherited-exclusion-selectors', [h['excluded_or_restricted_fields'] for h in holds] == [h['fields'] for h in d['inherited_excluded_fields']])
    check('adoption-rework-indices-exact', d['adopted_unit_ids'] == list(UNIT_REASONS) and d['adopted_operation_ids'] == list(OP_REASONS)
          and not d['rejected_current_P_units'] and not d['rejected_current_P_operations'] and not d['true_rework_required'] and not d['unresolved_local_holes'])
    prose = (JOB / 'adjudication.md').read_text(encoding='utf-8')
    for u in units:
        check('A-prose-exact-unit:' + u['unit_id'], u['english_unit'] in prose)
    check('no-future-subject-or-project-signature', 'subject_sha256:' not in prose and not d['M3_PROJECT_accepted'] and not d['future_subject_presigned'])
    return {'adjudicator_task_id': A_ID, 'status': 'bounded-mechanical-checks-passed',
            'created_at': utc(), 'reused_checker': record(C / 'verify_review.py'),
            'reused_check_count': reused['check_count'], 'A_additional_check_count': len(checks),
            'total_check_count': reused['check_count'] + len(checks),
            'reused_checks': reused['checks'], 'A_checks': checks,
            'scope': {'units': 4, 'anchors': 4, 'spans': 5, 'operations': 12, 'complete_source_paragraphs': 96},
            'limitations': 'Only identity, bytes, anchors, exact copies, indices and in-memory overlay. Literary decisions are the current A prose; no formal receipt, installation, project QA or future payload certification.',
            'formal_merge_performed': False, 'formal_receipt_written': False, 'M3_PROJECT_accepted': False}


def freeze():
    qa = verify()
    dump('qa.json', qa)
    names = ['adjudication.md', 'exact-adoptions.json', 'operation-adjudication.tsv', 'use-adjudication.tsv',
             'dispositions.json', 'read-scope.json', 'read-evidence.jsonl', 'identity-evidence.json',
             'input-locks.json', 'qa.json', 'delivery.py']
    outputs = []
    for name in names:
        r = record(JOB / name)
        r['path'] = name
        outputs.append(r)
    dump('output-locks.json', {'adjudicator_task_id': A_ID, 'outputs': outputs})
    manifest = record(JOB / 'output-locks.json')
    manifest['path'] = 'output-locks.json'
    handoff = {
        'adjudicator_task_id': A_ID, 'role': 'adjudicator', 'stage': 'M3', 'created_at': utc(),
        'status': 'frozen-completed-local-adjudication', 'literary_disposition': 'adopt-exact-locked-P',
        'identity_source': 'Current job stdout.jsonl first thread.started; exact event in identity-evidence.json',
        'adjudicator_confirmation': 'I read the complete effective locked direct P/C literary chain and all 96 necessary source paragraphs, adopt the exact four P units and twelve coordinated operations, and retain the explicit boundaries in adjudication.md. No new English was authored by this A.',
        'direct_producer': {'task_id': P_ID, 'base_path': rel(P), 'handoff_sha256': DISPATCH[P / 'handoff-locks.json'], 'producer_sha256': DISPATCH[P / 'producer.md'], 'units_sha256': DISPATCH[P / 'construction-units.json'], 'delta_sha256': DISPATCH[P / 'precise-delta.json']},
        'direct_counter_reviewer': {'task_id': C_ID, 'base_path': rel(C), 'handoff_sha256': DISPATCH[C / 'handoff-locks.json'], 'review_sha256': DISPATCH[C / 'review.md'], 'findings_sha256': DISPATCH[C / 'findings.json'], 'operation_opinions_sha256': DISPATCH[C / 'operation-opinions.tsv']},
        'prior_adjudication_inherited': {'task_id': DZ_ID, **record(ARCHIVE), 'no_second_A_on_DT_chain': True},
        'input_manifest': next(r for r in outputs if r['path'] == 'input-locks.json'),
        'output_manifest': manifest, 'outputs': outputs + [manifest],
        'scope': {'findings': ['F01', 'F02', 'F04'], 'unique_anchors': 4, 'units': 4, 'spans': 5, 'operations': 12,
                  'P_use_map_lines': [309, 310, 313, 739, 370], 'complete_source_paragraphs_read': 96,
                  'adopted_units': 4, 'adopted_operations': 12, 'rejected_current_units': 0, 'true_rework': 0, 'unresolved_local_holes': 0},
        'source_bindings': {key: record(ROOT / path) for key, path in {
            'critical_text': 'build/zh-critical.txt',
            'paragraph_table': 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl',
            'M2_snapshot': 'data/editorial/m2-chinese-nomenclature-snapshot.json'}.items()},
        'consumption': ['Only the exact current P units/operations adopted here may close the five local holes.',
            '309/310 share one F01-401P25 utterance; consume once by anchor/local_key/unit_id.',
            '666P46 Xu unit leaves the same-anchor adopted Qian address and the request intact.',
            'Consume all twelve carriers in coordinated scope; keep original name authorship and unchanged prior decisions.',
            'Main task checks scope/versions/interfaces and archives under this A; no repeated whole-package literary A.',
            'No future changed source, Chinese successor, formal subject or assembled project payload is presigned.'],
        'formal_receipt_written': False, 'formal_merge_performed': False, 'formal_subject_presigned': False,
        'M3_PROJECT_accepted': False, 'new_external_visits': 0, 'prior_access_dates_refreshed': False,
        'stop': 'Frozen; all authorized local adjudication work complete. No further edits, delegation, source repair, new FORM, M4/TP5, pilot/full translation or publication.'}
    dump('handoff-locks.json', handoff)
    # No writes follow the handoff freeze.
    print(json.dumps({'status': handoff['status'], 'adjudicator_task_id': A_ID,
                      'adjudication_sha256': next(r['sha256'] for r in outputs if r['path'] == 'adjudication.md'),
                      'handoff_sha256': sha((JOB / 'handoff-locks.json').read_bytes()),
                      'mechanical_checks': qa['total_check_count'], 'adopted_units': 4,
                      'spans': 5, 'adopted_operations': 12, 'true_rework': 0}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--prepare', action='store_true')
    group.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
        print('Unfrozen A indices and manifests prepared; no upstream files written.')
    elif args.freeze:
        freeze()
    else:
        report = verify()
        print(json.dumps({k: v for k, v in report.items() if k not in ('reused_checks', 'A_checks')}, ensure_ascii=False))
