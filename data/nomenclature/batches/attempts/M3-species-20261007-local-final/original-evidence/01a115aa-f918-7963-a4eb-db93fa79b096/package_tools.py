"""Local evidence/lock verification only; never installs source or nomenclature."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
AC = 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/'
BH = 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-01/'
TASK = '01a115aa-f918-7963-a4eb-db93fa79b096'
A = 'data/nomenclature/batches/attempts/M3-species-20261007-local-issues/adjudication.md'


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(name, data):
    path = JOB / name
    assert path.parent == JOB and not (JOB / 'handoff-locks.json').exists(), 'Frozen package'
    assert not path.exists(), f'Already exists: {name}'
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def ref(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(data), 'bytes': len(data)}


def verify_upstream():
    expected = {
        AY + 'handoff-locks.json': 'B42BEFEEC49CB41DF7096BBCD9975B0C28ECC71F069E2C45C229155054FA942A',
        BH + 'handoff-locks.json': '1367A9DDDB486FA0A1590EF4C29162320D215B82EE25ABDBA1902D11313EE4EE',
    }

    def walk(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                p, h = value['path'], value['sha256']
                assert p not in expected or expected[p] == h, p
                expected[p] = h
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)

    for p in [AY+'handoff-locks.json', AY+'production-subject.json', BH+'handoff-locks.json', BH+'review-subject.json']:
        walk(read(ROOT / p))
    for p, h in expected.items():
        assert sha((ROOT / p).read_bytes()) == h, f'Upstream changed: {p}'
    return expected


def source_rows():
    rows = []
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        unit, para = int(row['source_unit_id'][3:]), row['ordinal']
        if ((unit == 1440 and (12 <= para <= 21 or 40 <= para <= 49))
                or (unit == 1630 and 15 <= para <= 25)
                or unit in (1217, 1218) or (unit == 1237 and 40 <= para <= 48)):
            assert sha(row['zh_critical'].encode('utf-8')) == row['critical_sha256']
            rows.append({'anchor': row['paragraph_id'], 'zh_critical': row['zh_critical'],
                         'critical_sha256': row['critical_sha256'], 'source_line': row['source_line'],
                         'kind': 'paragraph'})
    for line in (ROOT / 'build/manifests/source-units.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        if row['source_unit_id'] == 'SU-001217':
            rows.append({'anchor': row['source_unit_id'] + '-HEADING', 'kind': 'heading',
                         'zh_critical': row['heading_critical'], 'title_zh': row['title_zh'],
                         'source_line': row['source_line_start'],
                         'critical_sha256': sha(row['heading_critical'].encode('utf-8'))})
    critical_lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    # The generated critical text and manifest must contain exactly the same local strings.
    critical_set = set(critical_lines)
    for row in rows:
        assert row['zh_critical'] in critical_set, row['anchor']
    return rows


def prepare():
    assert not (JOB / 'handoff-locks.json').exists()
    expected = verify_upstream()
    first = (JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline().strip()
    event = json.loads(first)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    write('identity-event.json', {
        'producer_task_id': TASK, 'event': event,
        'event_utf8_sha256_without_line_ending': sha(first.encode('utf-8')),
        'source': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
        'selector': 'first JSONL record; host-maintained, read-only',
        'owner_or_environment_identity_used': False,
    })
    scopes = {
        'AGENTS.md': '全文；当前入口由宿主摘入，不重新读取continuation及其历史。',
        'data/governance/schema.md': '全文；身份和未来收据边界，本job不写正式收据。',
        'data/cli-construction/m3-species-two-uses-local-producer-20261007.txt': '本份短任务，宿主提供；核文件字节。',
        A: '全文；仅R1/R2、雷蛙声音勘误及841/343未决边界。',
        AY+'handoff-locks.json': '全文；直接A指定锁。',
        AY+'production-subject.json': '文件清单、消费次序及版本；哈希全核不冒称全包回读。',
        AY+'handoff.md': '全文；消费方式和局部冲突摘要。',
        AY+'species-production.md': '第23/53/105行争议及检索所得有关段落；未全篇重做。',
        AY+'naming-decisions-final.md': '全文；只返修39/41/49及36/37的消费边界。',
        AC+'species-production.md': '第26/29/131/197/239/265行及相关定向检索；第239行排除和第197行主动读法须覆盖。',
        AC+'naming-decisions.md': '第27/51/109行及未决对象相关定向检索；不重做106行。',
        BH+'handoff-locks.json': '全文；直接A指定锁。',
        BH+'review-subject.json': '清单及版本；完整74个上游引用机械验证，不冒称全部文学/外源新读。',
        BH+'counter-review.md': '全文；完整C主稿的R1/R2及未决边界为主要输入。',
        BH+'item-review.md': 'NOM-000415/001033/001883/002017/002720行。',
        BH+'form-review.md': 'FORM-000021行。',
        BH+'reading-notes.md': '第31/35/37/41/43/63/69行；继承C阅读责任，不计入本次回源。',
        BH+'handoff.md': 'R1/R2及841/343/雷蛙交接范围。',
        'build/zh-critical.txt': 'B571版本锁；本次137段和1217题头文字与生成读本一致核验。',
        'build/manifests/paragraphs.jsonl': '1440P12–21/P40–49；1630P15–25；1217P1–46；1218P1–51；1237P40–48，均实际展示阅读。',
        'build/manifests/source-units.jsonl': 'SU-001217题头火蜈及原编号；不把SU号冒充印本章号。',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '仅继承D82B版本锁，不新增M2研究或接受。',
        AC+'use-map.jsonl': '343P11/841P39/1217P41/1218P47/1237P46原定位记录。',
        AY+'use-map.jsonl': '1630P20原判断指向。',
        AY+'supplement-use-map.jsonl': '1217P39原判断指向。',
        AY+'context-use-map.jsonl': '343P11/841P39/1630P20邻文锚及哈希。',
    }
    inputs = []
    for p, scope in scopes.items():
        r = ref(ROOT / p)
        if p in expected:
            assert r['sha256'] == expected[p]
            r['upstream_locked_sha256'] = expected[p]
        r['actual_use_or_read_scope'] = scope
        inputs.append(r)
    write('input-locks.json', {
        'producer_task_id': TASK, 'role': 'producer', 'accepted': False,
        'inputs': inputs,
        'source_versions': {
            'zh_critical_sha256': expected['build/zh-critical.txt'],
            'M2_snapshot_sha256': expected['data/editorial/m2-chinese-nomenclature-snapshot.json'],
            'chinese_projection_sha256_inherited_not_recomputed': 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
            'uninstalled_proposals_consumed_as_source': False,
        },
        'upstream_references_hash_checked': len(expected),
        'new_source_reading': '137 paragraphs + one heading, exact local ranges only; not 106-item/25-form re-review',
    })
    rows = source_rows()
    assert len(rows) == 138
    path = JOB / 'source-excerpts.jsonl'
    assert not path.exists()
    path.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8', newline='\n')
    print(json.dumps({'prepared': True, 'task_id': TASK, 'inputs': len(inputs), 'upstream_hashes': len(expected), 'source_paragraphs': len(rows)-1}))


def check():
    expected = verify_upstream()
    manifest = read(JOB / 'input-locks.json')
    for r in manifest['inputs']:
        assert ref(ROOT / r['path'])['sha256'] == r['sha256'], r['path']
    identity = read(JOB / 'identity-event.json')
    first = (JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline().strip()
    assert json.loads(first) == identity['event']
    assert identity['producer_task_id'] == TASK
    assert sha(first.encode('utf-8')) == identity['event_utf8_sha256_without_line_ending']
    actual = [json.loads(x) for x in (JOB/'source-excerpts.jsonl').read_text(encoding='utf-8').splitlines()]
    assert actual == source_rows()
    delta = read(JOB / 'literary-delta.json')
    assert delta['producer_task_id'] == TASK and delta['accepted'] is False
    assert delta['only_executable_literary_delta'] is True
    assert len({x['id'] for x in delta['changes']}) == len(delta['changes'])
    for operation in delta['changes']:
        target = operation['target']
        text = (ROOT / target['path']).read_text(encoding='utf-8-sig')
        assert sha((ROOT / target['path']).read_bytes()) == target['sha256']
        assert text.splitlines()[target['line']-1].count(operation['old_exact']) == 1, operation['id']
        assert text.count(operation['old_exact']) == 1, operation['id']
        assert operation['new_exact'] and operation['new_exact'] != operation['old_exact']
    for location in delta['retained_or_historical_locations']:
        for target in location['targets']:
            content = (ROOT / target['path']).read_bytes()
            assert sha(content) == target['sha256']
            if 'line' in target:
                assert target['anchor_text'] in content.decode('utf-8-sig').splitlines()[target['line']-1]
    dossier = (JOB / 'producer.md').read_text(encoding='utf-8')
    assert dossier.count('subject_sha256: ') == 1
    assert 'subject_sha256: ' + sha((JOB/'literary-delta.json').read_bytes()) in dossier
    assert 'Dao-spirit elixirs' == delta['decisions']['R1']['selected_phrase']
    assert delta['decisions']['U841']['status'] == 'unresolved'
    assert delta['decisions']['U343']['status'] == 'unresolved'
    assert delta['decisions']['R2']['merge_individuals'] is False
    if (JOB / 'handoff-locks.json').exists():
        for r in read(JOB / 'handoff-locks.json')['outputs']:
            assert ref(ROOT / r['path'])['sha256'] == r['sha256'], r['path']
    return {
        'producer_task_id': TASK, 'status': 'local_mechanical_checks_passed',
        'accepted': False, 'input_files': len(manifest['inputs']),
        'upstream_locked_references': len(expected), 'paragraphs': 137, 'headings': 1,
        'exact_overlay_changes': len(delta['changes']),
        'identity_matches_own_thread_started': True,
        'input_hashes_and_target_fragments_match': True,
        'source_excerpts_reproduce': True,
        'no_source_or_formal_table_installation': True,
        'literary_correctness_certified_by_code': False,
        'note': 'Only checks byte, anchor, identity and local payload linkage; requires distinct bilingual C and eligible A. No whole-table assembly or formal receipt validation claimed.',
    }


def freeze():
    assert not (JOB / 'handoff-locks.json').exists()
    result = check()
    write('verification.json', result)
    outputs = [ref(JOB / name) for name in [
        'identity-event.json', 'input-locks.json', 'source-excerpts.jsonl',
        'literary-delta.json', 'producer.md', 'handoff.md', 'verification.json', 'package_tools.py',
    ]]
    write('handoff-locks.json', {
        'producer_task_id': TASK, 'role': 'producer',
        'status': 'frozen_local_producer_pending_independent_bilingual_C_and_eligible_A',
        'accepted': False, 'frozen_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'identity_source': 'identity-event.json: exact first thread.started event of this job',
        'inputs': ref(JOB / 'input-locks.json'),
        'sole_literary_delta': ref(JOB / 'literary-delta.json'),
        'outputs': outputs,
        'reading_order': ['producer.md', 'literary-delta.json', 'source-excerpts.jsonl', 'input-locks.json', 'verification.json', 'handoff.md'],
        'excluded_host_files': ['prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'],
        'limits': 'Only named local issues. No rewriting historical inputs, no full-table assembly, no formal receipt or acceptance. No self-hash. Freeze is the task endpoint.',
    })
    print(json.dumps({'frozen': True, 'handoff': ref(JOB/'handoff-locks.json')}, ensure_ascii=False))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else '--check-only'
    if mode == '--prepare':
        prepare()
    elif mode == '--check-only':
        print(json.dumps(check(), ensure_ascii=False, indent=2))
    elif mode == '--freeze':
        freeze()
    else:
        raise SystemExit('Use --prepare, --check-only or --freeze')
