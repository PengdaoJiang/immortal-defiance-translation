"""Prepare this five-field local overlay, or lock completed local files.

No source/formal transformation is performed. All dependency files are read-only.
After handoff-locks.json exists this script refuses every writing operation.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
C = 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02'
A = 'data/nomenclature/batches/attempts/M3-titles-20261007-explanation-issues/adjudication.md'
PID = '01a115ea-4430-7811-9d81-0e1e74a8775f'
CID = '01a11607-50b7-7f92-8895-d5b36e00b858'
TASK = '01a1166a-465b-7e30-a6db-e7d0af48238e'
PHASH = '6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4'
CHASH = 'D2B970F0BE61EA56A914DB066E39E8B76B9C93D0CD797CF6487B5CA509F994BC'
DHASH = '1DE78D613E46B9AD2B5E2378BA31BCFD54615331EC2D6605BACA1B1B1A45B81A'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md'
BINDING = {
    'zh_critical_sha256': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'm2_snapshot_sha256': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'chinese_projection_sha256': 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
}
POINTERS = [
    '/form_completions/0/reason', '/exact_use_priorities/16/reason',
    '/exact_use_priorities/17/reason', '/exact_use_priorities/18/reason',
    '/operations/21/new',
]
NEW_REASONS = [
    '保仙罡地理限定与集合，不补Venerables；采用既有仙罡大陆地名接口表达仙罡的地理所指。SU-001652-P0039–P0040有前文全称，P0042本段全称在仙罡九阳之后；SU-001763-P0049与SU-001999-P0020本段无全称，沿已确立的大陆简称。三处分别保王林反驳、掌尊惊呼和道古族人当时认知；1999P19–22的九人与新增一人不解释为永久九席。',
    '保仙罡地理限定与集合，不补Venerables；SU-001652-P0039–P0040紫霞的劝说已有仙罡大陆全称，P0042王林反驳本段的全称在仙罡九阳之后，采用既有全地名接口；保王林以七彩仙尊道侣二人与九阳相比较的反驳口吻，不改成旁白认证。',
    '保仙罡地理限定与集合，不补Venerables；SU-001763-P0049本段无仙罡大陆全称，仙罡沿已确立的大陆简称。保掌尊面对神通化为实物的惊呼，以及紧随的九大天尊才可以做到这一人物判断；不将后接解释提前并入九阳名称，也不改成旁白断言。',
    '保仙罡地理限定与集合，不补Venerables；SU-001999-P0020本段无仙罡大陆全称，仙罡沿已确立的大陆简称。保P0019在道古族人看来、当今天下的认知与时间限定，P0020–P0021承接这九人，P0022才写王林成为又一位能无视皇城禁制进入者；不把能力上的新增一人写成九阳更名或永久九席。',
]


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))


def file_lock(rel, expected=None):
    data = (ROOT / rel).read_bytes()
    actual = sha_bytes(data)
    if expected is not None:
        assert actual == expected, (rel, actual, expected)
    return {'path': rel, 'sha256': actual, 'bytes': len(data)}


def write_json(name, data):
    assert (JOB / name).parent == JOB
    (JOB / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def get_pointer(data, pointer):
    for part in pointer.lstrip('/').split('/'):
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def spans(text, token):
    result, offset = [], 0
    while True:
        start = text.find(token, offset)
        if start < 0:
            return result
        result.append([start, start + len(token)])
        offset = start + len(token)


def identity():
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        first = json.loads(stream.readline())
    assert first == {'type': 'thread.started', 'thread_id': TASK}, first
    return first


def prepare():
    event = identity()
    locked = {}

    def keep(rel, expected=None):
        locked[rel] = file_lock(rel, expected)

    keep(P + '/handoff-locks.json', PHASH)
    keep(C + '/handoff-locks.json', CHASH)
    ph, ch = read_json(P + '/handoff-locks.json'), read_json(C + '/handoff-locks.json')
    assert ph['producer_task_id'] == PID and ch['reviewer_task_id'] == CID
    for handoff in (ph, ch):
        assert handoff['current_binding'] == BINDING
        for entry in handoff['outputs']:
            keep(entry['path'], entry['sha256'])
    for rel in ('AGENTS.md', 'data/governance/schema.md', A):
        keep(rel)
    upstream = {x['path']: x for x in read_json(P + '/input-locks.json')['inputs']}
    for rel in (AY, 'build/zh-critical.txt', 'build/manifests/paragraphs.jsonl',
                'data/editorial/m2-chinese-nomenclature-snapshot.json'):
        keep(rel, upstream[rel]['sha256'])
    assert locked[P + '/precise-delta.json']['sha256'] == DHASH
    manifest = {
        'producer_task_id': TASK, 'role': 'producer', 'stage': 'M3',
        'identity_source': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix() + ': first thread.started',
        'identity_event': event,
        'scope': 'F01/F02 exactly five explanatory JSON string fields; no complete 54-operation adjudication',
        'current_binding': BINDING,
        'projection_check': 'existing snapshot field only; no full projection recomputation',
        'root_adjudication': locked[A],
        'inputs': list(locked.values()),
        'reading_scope': 'reading-scope.md; hash-only inputs are not claimed as literary reading',
        'external_access': 'none in this task; retain original BX/CB source records, dates, identities and limits',
    }
    write_json('input-locks.json', manifest)

    base = read_json(P + '/precise-delta.json')
    findings = read_json(C + '/findings.json')
    corrections = [x for f in findings['findings'] for x in f['corrections']]
    assert [x['json_pointer'] for x in corrections] == POINTERS
    f02_old = get_pointer(base, POINTERS[-1])
    assert f02_old.count('不机械升回Grand') == 1
    values = NEW_REASONS + [f02_old.replace('不机械升回Grand', '不机械补成Great Heavenly Venerable')]
    anchor_lists = [
        ['SU-001652-P0042', 'SU-001763-P0049', 'SU-001999-P0020'],
        ['SU-001652-P0042'], ['SU-001763-P0049'], ['SU-001999-P0020'],
        ['SU-002075-P0012'],
    ]
    operations = []
    for index, (pointer, value, correction, anchors) in enumerate(zip(POINTERS, values, corrections, anchor_lists)):
        old = get_pointer(base, pointer)
        assert correction['reviewed_value'] == old
        assert correction['reviewed_path'] == P + '/precise-delta.json'
        assert correction['reviewed_file_sha256'] == DHASH
        operations.append({
            'id': 'E%02d' % (index + 1), 'finding_id': 'F01' if index < 4 else 'F02',
            'action': 'replace-existing-json-string-in-successor-only',
            'path': P + '/precise-delta.json', 'expected_file_sha256': DHASH,
            'json_pointer': pointer, 'old': old, 'new': value,
            'affected_anchors': anchors,
            'effect_limit': ('reason only; English selection, IDs, anchors and spans unchanged' if index < 4 else
                             'inside the full table-line value, only 不机械升回Grand becomes 不机械补成Great Heavenly Venerable'),
        })
    origin = base['operations'][21]
    ay_lines = (ROOT / AY).read_text(encoding='utf-8-sig').splitlines()
    assert ay_lines[337] == origin['old']
    assert sha_bytes(ay_lines[337].encode('utf-8')) == origin['selector']['line_sha256']
    payload = {
        'producer_task_id': TASK, 'role': 'producer', 'stage': 'M3',
        'status': 'local P proposal; no independent C/A or acceptance for these new bytes',
        'scope': 'F01 four reasons and F02 one explanatory phrase inside an existing new-line field',
        'current_binding': BINDING,
        'parent_producer': {'task_id': PID, 'handoff': locked[P + '/handoff-locks.json'],
                            'payload': locked[P + '/precise-delta.json']},
        'parent_review': {'task_id': CID, 'handoff': locked[C + '/handoff-locks.json'],
                          'findings': locked[C + '/findings.json']},
        'root_adjudication': locked[A],
        'operations': operations,
        'downstream_line_provenance': {
            'rule': 'E05 changes BX operations[21].new only; AY old line and BX selector/old/reason remain untouched',
            'origin_file': locked[AY],
            'selector': origin['selector'],
            'original_AY_line': origin['old'],
            'BX_proposed_line_before_this_overlay': origin['new'],
            'after_this_overlay': values[-1],
        },
        'application_rule': 'Verify exact input file hash and all five old values; compose in a future authorized candidate only. Never rewrite the old BX/CB/AY files. All other fields inherit their existing responsibilities and unresolved states.',
        'not_claimed': 'No formal subject, complete 54-operation reissue, adjudication, acceptance or installed representation.',
    }
    write_json('precise-delta.json', payload)

    selected = []
    windows = {1652: (35, 44), 1763: (40, 50), 1999: (14, 24), 2075: (7, 13)}
    single = {'SU-002042-P0040', 'SU-002073-P0013', 'SU-002073-P0021', 'SU-002073-P0023',
              'SU-002073-P0027', 'SU-002073-P0046', 'SU-002074-P0008', 'SU-002074-P0029',
              'SU-002074-P0030', 'SU-002075-P0037'}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            unit, ordinal = int(row['source_unit_id'][3:]), row['ordinal']
            if not ((unit in windows and windows[unit][0] <= ordinal <= windows[unit][1])
                    or row['paragraph_id'] in single):
                continue
            text = row['zh_critical']
            assert sha_bytes(text.encode('utf-8')) == row['critical_sha256']
            selected.append({
                'anchor': row['paragraph_id'], 'zh_critical': text,
                'paragraph_sha256': row['critical_sha256'],
                'source_file': 'build/zh-critical.txt',
                'source_file_sha256': BINDING['zh_critical_sha256'],
                'manifest_path': 'build/manifests/paragraphs.jsonl',
                'full_place_name_spans_0_based': spans(text, '仙罡大陆'),
                'nine_suns_spans_0_based': spans(text, '仙罡九阳'),
                'jigu_great_title_spans_0_based': spans(text, '极古大天尊'),
                'jigu_dao_title_spans_0_based': spans(text, '极古道尊'),
                'reading': 'actually read in this task; scope and voice interpretation in producer.md/reading-scope.md',
                'evidence_limit': ('incidental local reading; geographic 极古大地 is not personal-title evidence'
                                   if row['paragraph_id'] == 'SU-002075-P0037' else
                                   'local source evidence only; no new Chinese correction or complete object history'),
            })
    assert len(selected) == 49
    (JOB / 'source-evidence.jsonl').write_text(
        ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in selected), encoding='utf-8', newline='\n')
    print(json.dumps({'prepared_fields': len(operations), 'read_paragraphs': len(selected),
                      'input_files': len(locked), 'producer_task_id': TASK}, ensure_ascii=False))


def freeze():
    sys.dont_write_bytecode = True
    import verify
    report = verify.run()
    assert report['failure_count'] == 0, report['failures']
    write_json('verification.json', report)
    names = ['producer.md', 'precise-delta.json', 'reading-scope.md', 'source-evidence.jsonl',
             'input-locks.json', 'verification.json', 'build_delivery.py', 'verify.py']
    outputs = [file_lock((JOB / name).relative_to(ROOT).as_posix()) for name in names]
    handoff = {
        'producer_task_id': TASK, 'identity_event': identity(),
        'identity_source': 'own host stdout.jsonl first thread.started.thread_id; host log is mutable and is not frozen',
        'role': 'producer', 'stage': 'M3', 'context_policy': 'full-context',
        'status': 'completed and frozen local P; awaiting new independent real bilingual C and qualified A; not accepted',
        'frozen_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'scope': 'F01/F02 five explanatory fields only; 54-operation complete adjudication remains outside this task',
        'current_binding': BINDING,
        'input_manifest': file_lock((JOB / 'input-locks.json').relative_to(ROOT).as_posix()),
        'parent_producer': {'task_id': PID, 'handoff_path': P + '/handoff-locks.json', 'sha256': PHASH},
        'parent_review': {'task_id': CID, 'handoff_path': C + '/handoff-locks.json', 'sha256': CHASH,
                          'relation': 'input C; did not review these new bytes'},
        'root_adjudication': file_lock(A),
        'payload': file_lock((JOB / 'precise-delta.json').relative_to(ROOT).as_posix()),
        'outputs': outputs,
        'limited_qa': {'checks': report['check_count'], 'failed': report['failure_count'],
                       'changed_fields': 5, 'actually_read_paragraphs': 49,
                       'scope': 'input bytes, exact old values, five-field in-memory diff, protected values, source hashes and anchors; not literary or project acceptance'},
        'external_access': '0 new visits; inherited access dates, identities, page scopes and limits remain in locked BX/CB sources',
        'formal_subject': 'not allocated or certified; local file byte locks only',
        'authority_limit': 'Only own job outputs written; no host files, source, inputs, old locks, formal tables or receipts changed. No helpers. No C/A signature, M4/TP5 or chapter translation.',
        'next': 'Freeze and stop. Main task may dispatch these exact files to a new real independent bilingual C, then a qualified real A. No user editorial work required.',
    }
    write_json('handoff-locks.json', handoff)
    print(json.dumps({'handoff_sha256': file_lock((JOB / 'handoff-locks.json').relative_to(ROOT).as_posix())['sha256'],
                      'outputs': len(outputs), 'qa_checks': report['check_count'], 'qa_failures': report['failure_count']}))


if __name__ == '__main__':
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no further writes authorized by this script'
    assert len(sys.argv) == 2 and sys.argv[1] in ('prepare', 'freeze')
    prepare() if sys.argv[1] == 'prepare' else freeze()
