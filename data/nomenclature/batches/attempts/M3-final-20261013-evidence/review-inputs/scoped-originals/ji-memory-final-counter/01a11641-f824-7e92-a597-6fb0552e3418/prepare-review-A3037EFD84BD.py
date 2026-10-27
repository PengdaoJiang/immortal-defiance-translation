"""Package this C's authored prose and observed locks; never write outside this job."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-ji-upper-small-reworks-20261007-cf/job-01'
OLDP = ROOT / 'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03'
OLDC = ROOT / 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-01'
TASK = '01a11641-f824-7e92-a597-6fb0552e3418'
PRODUCER = '01a11630-8995-78a3-90b9-b18c534337f6'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def lock(path):
    b = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(b), 'bytes': len(b)}

def write(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen C package'
    assert Path(name).name == name and name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def main():
    assert JOB == ROOT / 'build/cli-construction/m3-four-ready-local-counters-20261007-ci/job-01'
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen C package'
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    with (JOB / 'stdout.jsonl').open('rb') as f:
        raw = f.readline()
    event = json.loads(raw)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    write('identity-evidence.json', {
        'counter_reviewer_task_id': TASK, 'role': 'counter-reviewer',
        'event_source': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
        'event_line': 1, 'event': event, 'event_raw': raw.decode('utf-8'),
        'event_line_sha256': sha(raw), 'limits': '只锁宿主日志首条身份事件，不锁正在增长的日志；未用owner或继承环境ID。'
    })
    assert sha((P / 'handoff-locks.json').read_bytes()) == '67002BC9CE705300D8A553054ADE7C15B731FC849B417D6AB21133B558709E1E'
    assert sha((P / 'production.md').read_bytes()) == '58EE724BCD6992370ADEB817C01E46B02885EE972EA9CC7649A71ED63278C77C'
    inputs = {}
    def add(path, basis):
        entry = lock(path)
        key = entry['path']
        if key not in inputs:
            inputs[key] = {**entry, 'basis': []}
        assert inputs[key]['sha256'] == entry['sha256']
        if basis not in inputs[key]['basis']:
            inputs[key]['basis'].append(basis)
    for base, basis in [(P, '直接受审P交付锁'), (OLDP, '旧P明确依赖交付锁，仅2314作文学复审'), (OLDC, '旧C明确依赖交付锁，仅R1作文学复审')]:
        add(base / 'handoff-locks.json', basis)
        for entry in read(base / 'handoff-locks.json')['outputs']:
            actual = lock(ROOT / entry['path'])
            assert all(actual[k] == entry[k] for k in ['path', 'sha256', 'bytes'])
            add(ROOT / entry['path'], basis)
    for entry in read(P / 'input-locks.json')['inputs']:
        actual = lock(ROOT / entry['path'])
        assert all(actual[k] == entry[k] for k in ['path', 'sha256', 'bytes'])
        add(ROOT / entry['path'], '直接P内部输入锁实核')
    add(ROOT / 'docs/editorial/codex-governance.md', '本C只读上下文隔离定义36—40行')
    write('input-locks.json', {
        'counter_reviewer_task_id': TASK, 'producer_task_id': PRODUCER,
        'checked_at': now, 'inputs': list(inputs.values()),
        'direct_producer_handoff_sha256': sha((P / 'handoff-locks.json').read_bytes()),
        'direct_producer_production_sha256': sha((P / 'production.md').read_bytes()),
        'direct_producer_subject_sha256': sha((P / 'production-subject.json').read_bytes()),
        'snapshot_declared_chinese_projection_sha256': read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256'],
        'limits': '文件锁包括机械核对的依赖，不表示全文文学实读；实读见reading-scope。未生成新projection或正式收据。'
    })
    prose = (JOB / 'counter-review.md').read_text(encoding='utf-8')
    authored = {}
    for line in prose.splitlines():
        if not line.startswith('| '):
            continue
        cells = [s.strip() for s in line.strip('|').split('|')]
        if len(cells) == 3 and len(cells[0]) == 3 and cells[0][0] in 'FRDE' and cells[0][1:].isdigit():
            authored[cells[0]] = {'location_label': cells[1], 'rationale': cells[2]}
    diff = read(P / 'exact-diff.json')
    dispositions = []
    for group, prefix in [('formal_record_differences', 'F'), ('rejected_proposal_differences', 'R'), ('active_repeat_dispositions', 'D')]:
        for number, item in enumerate(diff[group], 1):
            identifier = f'{prefix}{number:02d}'
            dispositions.append({
                'review_id': identifier, 'producer_diff_group': group, 'producer_diff_index': number - 1,
                **item, **authored[identifier], 'recommendation': 'recommend-adoption-of-locked-proposal',
                'old_utf8_sha256': sha(item['old'].encode('utf-8')),
                'new_utf8_sha256': sha(item['new'].encode('utf-8'))
            })
    oldprop, prop = read(OLDP / 'nomenclature-successors.proposed.json'), read(P / 'nomenclature-successors.proposed.json')
    olddec, dec = read(OLDP / 'decisions.authored.json'), read(P / 'decisions.authored.json')
    olds = next(s for s in oldprop['successors'] if s['item_id'] == 'NOM-002314')
    s = prop['successors'][0]
    extra = [
        {'review_id': 'E01', 'old': olds['effective_successor_check'], 'new': s['effective_successor_check'],
         'source_pointer': '/successors/1/effective_successor_check', 'destination_pointer': '/successors/0/effective_successor_check'},
        {'review_id': 'E02', 'old': {k: v for k, v in oldprop.items() if k != 'successors'},
         'new': {k: v for k, v in prop.items() if k != 'successors'}},
        {'review_id': 'E03', 'new': {k: dec[k] for k in ['unresolved', 'new_external_conclusions', 'source_patches']}},
        {'review_id': 'E04', 'old_successor_ids': [s['item_id'] for s in oldprop['successors']],
         'new_successor_ids': [s['item_id'] for s in prop['successors']],
         'old_source_decision_anchors': [s['anchor'] for s in olddec['source_decisions']],
         'new_source_decisions_present': 'source_decisions' in dec,
         'other_new_decision_metadata': {k: v for k, v in dec.items() if k not in ['nomenclature_decisions', 'unresolved', 'new_external_conclusions', 'source_patches']}}
    ]
    for entry in extra:
        entry.update(authored[entry['review_id']])
        entry['recommendation'] = 'no-objection-with-recorded-scope'
    assert len(authored) == len(dispositions) + len(extra) == 28
    history = [{**h, 'counter_review_disposition': '保原字节、身份、日期与实读层级；不升为本次新结论。'} for h in diff['historical_references_preserved']]
    write('review-decisions.json', {
        'counter_reviewer_task_id': TASK, 'producer_task_id': PRODUCER, 'role': 'counter-reviewer',
        'stage': 'M3', 'scope_id': 'NOM-002314', 'context_policy': 'isolated-context',
        'status': 'completed', 'accepted': False,
        'recommendation': 'recommend-adoption-of-locked-proposal',
        'blocking_findings': [], 'prior_finding': {'id': 'R1', 'resolution': '本次锁定P已补足；旧裁定本身不改。'},
        'reviewed_production': lock(P / 'production.md'), 'reviewed_handoff': lock(P / 'handoff-locks.json'),
        'reviewed_subject': lock(P / 'production-subject.json'),
        'dispositions': dispositions, 'additional_actual_differences': extra,
        'historical_reference_dispositions': history,
        'unresolved': dec['unresolved'], 'new_external_conclusions': [], 'source_patches': [],
        'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
        'future_bytes_approved': False, 'formal_ids_reserved': False,
        'limits': '仅C建议。未决是受审结论的边界，不是自动要求重开全史；正式采用由适格真实A裁定，当前没有安装。'
    })
    write('reading-scope.json', {
        'counter_reviewer_task_id': TASK, 'context_policy': 'isolated-context',
        'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
        'current_entry': '只用宿主摘录；未重读continuation页或历史。',
        'full_reads': ['AGENTS.md', 'data/governance/schema.md'] + [str((P / f).relative_to(ROOT).as_posix()) for f in [
            'production.md', 'exact-diff.md', 'nomenclature-successors.proposed.json', 'decisions.authored.json',
            'direct-evidence.md', 'input-locks.json', 'handoff-locks.json', 'production-subject.json', 'reading-scope.json', 'handoff.md', 'identity-evidence.json', 'verify-package.py'
        ]] + [str((OLDC / f).relative_to(ROOT).as_posix()) for f in ['counter-review.md', 'review-decisions.json']] + [
            'data/nomenclature/batches/attempts/M3-species-20261007-chinese-local/adjudication.md'],
        'targeted_reads': [
            {'path': (OLDP / 'local-chinese-production.md').relative_to(ROOT).as_posix(), 'scope': '2314完整小节，第59—69行'},
            {'path': (OLDP / 'nomenclature-successors.proposed.json').relative_to(ROOT).as_posix(), 'scope': '2314全部old/new、历史字段与元数据；以精确差分呈现并逐字段核原件'},
            {'path': (OLDP / 'decisions.authored.json').relative_to(ROOT).as_posix(), 'scope': '2314六个实际差分字段及封装元数据；旧source_decisions可见不重审'},
            {'path': (OLDP / 'handoff.md').relative_to(ROOT).as_posix(), 'scope': '2314摘要句，经精确差分呈现并核原件'},
            {'path': 'data/nomenclature/items.tsv；chinese-origins.tsv；dossiers.tsv', 'scope': 'NOM-002314全部对应行'},
            {'path': 'data/nomenclature/batches/M2-N1-0116.m2-repair-20260828.producer.json', 'scope': 'NOM-002314整项、生产身份和直接元数据'},
            {'path': 'docs/editorial/codex-governance.md', 'scope': '第36—40行上下文策略定义'},
            {'path': 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'scope': '全文版本／声明数据'},
            {'path': (P / 'exact-diff.json').relative_to(ROOT).as_posix(), 'scope': '全部24组old/new经完整MD实读，JSON结构、额外字段及六历史去向实核'},
            {'path': (P / 'direct-evidence.jsonl').relative_to(ROOT).as_posix(), 'scope': '全部62段内容由MD实读；JSONL每段与根段落表及正文逐字校核'},
            {'path': (P / 'verification.json').relative_to(ROOT).as_posix(), 'scope': '状态与检查数；实际执行已读的只读验证器'}
        ],
        'independent_continuous_ranges': [
            {'source_unit_id': 'SU-001098', 'first_ordinal': 30, 'last_ordinal': 48, 'count': 19},
            {'source_unit_id': 'SU-001112', 'first_ordinal': 1, 'last_ordinal': 11, 'count': 11},
            {'source_unit_id': 'SU-001114', 'first_ordinal': 1, 'last_ordinal': 32, 'count': 32}
        ],
        'actual_unique_paragraphs': 62, 'new_paragraphs_beyond_direct_P': 0,
        'reading_method': '本C独立完整读P所锁62段连续正文；从根paragraphs和B571独立定位核对同字节，并重点回读13段。源行与读本物理行分别核验；机械逐字核验不增加实读计数。',
        'root_focus_rereads': ['SU-001098-P0040', 'SU-001098-P0041', 'SU-001098-P0042', 'SU-001112-P0003', 'SU-001114-P0006', 'SU-001114-P0008', 'SU-001114-P0013', 'SU-001114-P0016', 'SU-001114-P0017', 'SU-001114-P0018', 'SU-001114-P0025', 'SU-001114-P0027', 'SU-001114-P0032'],
        'inherited': [
            {'task_id': '01a115fc-be34-7d21-b611-cfbd58fbd875', 'handoff_sha256': '05E548561868DEEACE3CF66853CDCB5385A5179426175D8D85A18D7CE944FD2F', 'scope': '旧P255段及七点包属原任务；仅2314当前返回理由在本C实审'},
            {'task_id': '01a11617-311d-7501-8aa2-4312fef0fd1d', 'handoff_sha256': '5A854B8FE10A5658C2AE419E0011D8E8FA124D6A0B552B6391A4DCA6DC66ED95', 'scope': '旧C287段、旧ac提醒及其他链归原C；仅R1重新审查'},
            {'task_id': '/root/m2_178_200_close_read', 'artifact_sha256': '983EBDEFC9A02793783156C5D5C7DF94157BD1FD7D3379F9A8B7D801973FEF82', 'scope': '旧M2生产身份；外部检索责任/root/name_rewrite_001_059，原日期与限度不变，本次无亲访'},
            {'task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'artifact_sha256': '0F83C5C2D854308F354E8B3A0E6C9C8096D4226127C1418FF1DE3E24DA37D337', 'scope': '旧A裁定全文读；其他六点不重开，旧A未预接受新P'}
        ],
        'not_read_as_new_literary_work': ['旧ac/ay/bh稿', 'TP/N0全史', '全书其它真实用法', '其余六点源窗', '既有英文版本或英语候选研究'],
        'lock_only_or_mechanical': 'input-locks中超出上述范围的文件只作版本／依赖机械核验；不声明全文阅读或旧外源亲访。'
    })
    print(json.dumps({'status': 'prepared-unfrozen', 'input_files': len(inputs), 'literary_difference_dispositions': len(dispositions), 'additional_dispositions': len(extra)}))

if __name__ == '__main__':
    main()
