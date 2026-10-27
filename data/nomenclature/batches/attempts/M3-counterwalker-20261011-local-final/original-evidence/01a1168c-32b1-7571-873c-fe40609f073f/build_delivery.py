"""Reproduce this bounded P's local carriers; never edit any input or frozen job."""
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
C = ROOT / 'build/cli-construction/m3-four-local-successor-counters-20261007-cq/job-01'
TASK = '01a1168c-32b1-7571-873c-fe40609f073f'
OLD_TASK = '01a11647-9138-7592-b036-506a981d0130'
P_LOCK = '65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE'
C_LOCK = '2BB9FD1C890C40435347905086DB2572A57D62ED996C76D3112D7699590E6FD4'
OLD1 = 'the beads Cangsongzi had used to summon the Counterwalkers'
NEW1 = 'beads of the same kind as those Cangsongzi had used to summon the Counterwalkers'
OLD2 = 'used a Counterwalker bead to calculate a chance of survival'
NEW2 = 'used a Counterwalker bead to divine a way to survive'
WINDOWS = [(1177, 26, 29), (1177, 50, 52), (1179, 11, 14), (1183, 39, 45),
           (1252, 50, 61), (1253, 1, 1), (1267, 46, 49)]
BANNER = (f'> 本次后继载体P：{TASK}。下文是ck/job-01的锁定正文，'
          '仅1253P1英语试句按本job producer.md返修；不是对旧稿的改写。'
          '正文中的旧P身份、第一人称、167段亲读和历史研究声明仅归原作者。'
          '本次另改1183P43位于usage-map.json；两项新选择均待真实新C及适格A。\n\n')


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rel(path):
    return path.relative_to(ROOT).as_posix()


def dump(name, value):
    allowed = {'identity-evidence.json', 'input-manifest.json', 'source-reading.json',
               'rework-deltas.json'}
    assert name in allowed and not (JOB / 'handoff-locks.json').exists()
    (JOB / name).write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def expected_carriers():
    delta = (P / 'exact-deltas.json').read_bytes()
    usage = (P / 'usage-map.json').read_bytes()
    producer = (P / 'producer.md').read_bytes()
    assert delta.count(OLD_TASK.encode()) == usage.count(OLD_TASK.encode()) == 1
    assert delta.count(OLD2.encode()) == 2
    assert usage.count(OLD1.encode()) == usage.count(OLD2.encode()) == 1
    assert producer.count(OLD2.encode()) == 1
    return {
        'exact-deltas.json': delta.replace(OLD_TASK.encode(), TASK.encode(), 1).replace(OLD2.encode(), NEW2.encode()),
        'usage-map.json': usage.replace(OLD_TASK.encode(), TASK.encode(), 1).replace(OLD1.encode(), NEW1.encode(), 1).replace(OLD2.encode(), NEW2.encode(), 1),
        'producer-successor.md': BANNER.encode() + producer.replace(OLD2.encode(), NEW2.encode(), 1),
    }


def main():
    assert ROOT == Path(r'.')
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job; no regeneration allowed.'
    raw_event = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    event = json.loads(raw_event)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    pl, cl = read(P / 'handoff-locks.json'), read(C / 'handoff-locks.json')
    assert sha((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    assert sha((C / 'handoff-locks.json').read_bytes()) == C_LOCK
    assert cl['reviewed_handoff_sha256'] == P_LOCK
    assert cl['reviewed_producer_task_id'] == OLD_TASK
    assert cl['counter_task_id'] != TASK != OLD_TASK
    for lock in [pl, cl]:
        assert lock['frozen'] and not lock['accepted']
        for item in lock['outputs']:
            assert sha((ROOT / item['path']).read_bytes()) == item['sha256'], item['path']

    entries = {}

    def record(path, mode):
        entries[rel(path)] = {'path': rel(path), 'sha256': sha(path.read_bytes()), 'read_scope': mode}

    for directory, lock in [(P, pl), (C, cl)]:
        record(directory / 'handoff-locks.json', 'Parsed exact handoff and verified every listed output hash; not a claim of reading all ancestors.')
        for item in lock['outputs']:
            record(ROOT / item['path'], 'Hash verification only; historical evidence remains attributed to its original task.')
    for name in ['producer.md', 'exact-deltas.json', 'usage-map.json']:
        record(P / name, 'Full newly read carrier and reasoning; no repetition of the whole literary research.')
    for name in ['counter-review.md', 'delta-review.json', 'use-review.json']:
        record(C / name, 'Full newly read locked substantive C, six delta opinions, and 23 use / seven context opinions as applicable.')
    record(C / 'source-reading.json', 'Only the 35 specified local paragraphs newly read against generated text; other 207 paragraphs not claimed newly read.')
    for name in ['AGENTS.md', 'data/governance/schema.md', 'data/nomenclature/batches/attempts/M3-counterwalker-20261007-local-issues/adjudication.md']:
        record(ROOT / name, 'Full newly read.')
    for name in ['build/zh-critical.txt', 'build/manifests/paragraphs.jsonl']:
        record(ROOT / name, 'File hash plus 35 local source paragraphs; other text not claimed newly read.')
    record(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'Version hash only; projection and substantive M2 background inherited through locked P/C.')
    for delta in read(P / 'exact-deltas.json')['deltas']:
        target = ROOT / delta['input_path']
        assert sha(target.read_bytes()) == delta['input_sha256']
        assert target.read_text(encoding='utf-8').splitlines()[delta['line'] - 1] == delta['before_line']
        record(target, 'Only exact delta target line mechanically matched; substantive inherited through P/C, no new whole-file reading.')
    for name in ['仙逆.txt', 'data/editorial/patches.json', 'data/nomenclature/items.tsv',
                 'data/nomenclature/forms.tsv', 'data/nomenclature/english-precedents.tsv',
                 'data/governance/task-receipts.tsv']:
        record(ROOT / name, 'Hash-only unchanged-input witness; not read as literary evidence.')
    source_binding = pl['source_binding']
    assert entries['build/zh-critical.txt']['sha256'] == source_binding['critical']
    assert entries['data/editorial/m2-chinese-nomenclature-snapshot.json']['sha256'] == source_binding['m2_snapshot']
    assert entries['build/manifests/paragraphs.jsonl']['sha256'] == '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'

    carriers = expected_carriers()
    for name, payload in carriers.items():
        (JOB / name).write_bytes(payload)
    identity = {'producer_task_id': TASK, 'source': rel(JOB / 'stdout.jsonl'),
                'selection': 'first physical line; thread.started event only, not owner/environment',
                'event': event, 'raw_event_without_line_ending': raw_event.decode(),
                'line_sha256_without_line_ending': sha(raw_event)}
    dump('identity-evidence.json', identity)
    dump('input-manifest.json', {
        'producer_task_id': TASK, 'stage': 'M3', 'scope': 'R1 U07 and R2 U22 English fragments only',
        'upstream_producer_task_id': OLD_TASK, 'upstream_counter_task_id': cl['counter_task_id'],
        'upstream_handoffs': [{'path': rel(P / 'handoff-locks.json'), 'sha256': P_LOCK},
                              {'path': rel(C / 'handoff-locks.json'), 'sha256': C_LOCK}],
        'current_entry': 'Host supplied current section; no rereading the continuation page or history.',
        'source_binding': source_binding, 'inputs': list(entries.values()),
        'inherited': 'Original P/C research, source reading outside the new 35-paragraph windows, external sources and dates retain original identities and limits. No new external access.',
        'formal_receipt_written': False, 'accepted': False,
    })

    wanted = {f'SU-{s:06d}-P{n:04d}' for s, lo, hi in WINDOWS for n in range(lo, hi + 1)}
    source = [p for p in read(C / 'source-reading.json')['paragraphs'] if p['anchor'] in wanted]
    critical_lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    paragraphs = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if row['paragraph_id'] in wanted:
                paragraphs[row['paragraph_id']] = row
    assert len(source) == len(wanted) == len(paragraphs) == 35
    for row in source:
        p = paragraphs[row['anchor']]
        assert row['text'] == critical_lines[row['generated_critical_line'] - 1] == p['zh_critical']
        assert row['critical_sha256'] == sha(row['text'].encode()) == p['critical_sha256']
        assert row['baseline_source_line'] == p['source_line']
    dump('source-reading.json', {'producer_task_id': TASK, 'source_binding': source_binding,
        'windows': WINDOWS, 'paragraph_count': 35, 'paragraphs': source,
        'method': 'Read the listed text at generated critical lines; match locked paragraph manifest and C evidence. Baseline source_line is provenance only.',
        'limits': 'This 35-paragraph direct reading supplements inherited P/C; not a new 167/242-paragraph or whole-book reading.'})

    operation_specs = [('R1', 'usage-map.json', OLD1, NEW1),
                       ('R2', 'usage-map.json', OLD2, NEW2),
                       ('R2', 'exact-deltas.json', OLD2, NEW2),
                       ('R2', 'producer.md', OLD2, NEW2)]
    operations = []
    for issue, name, before, after in operation_specs:
        blob = (P / name).read_bytes()
        offsets = []
        cursor = 0
        while (index := blob.find(before.encode(), cursor)) != -1:
            offsets.append(index)
            cursor = index + len(before.encode())
        operations.append({'issue_id': issue, 'input_path': rel(P / name), 'input_sha256': sha(blob),
                           'output_path': rel(JOB / ('producer-successor.md' if name == 'producer.md' else name)),
                           'before_utf8': before, 'after_utf8': after,
                           'before_sha256': sha(before.encode()), 'after_sha256': sha(after.encode()),
                           'original_byte_offsets_zero_based': offsets, 'replacement_count': len(offsets)})
    oldd, newd = read(P / 'exact-deltas.json'), read(JOB / 'exact-deltas.json')
    oldu, newu = read(P / 'usage-map.json'), read(JOB / 'usage-map.json')
    producer_old = (P / 'producer.md').read_text(encoding='utf-8')
    line_before = next(line for line in producer_old.splitlines() if OLD2 in line)
    dump('rework-deltas.json', {
        'producer_task_id': TASK, 'status': 'new-local-producer-proposal-not-accepted',
        'issue_anchors': {'R1': 'SU-001183-P0043', 'R2': 'SU-001253-P0001'},
        'operations': operations,
        'D1_full_before_record': oldd['deltas'][0], 'D1_full_after_record': newd['deltas'][0],
        'U07_before': oldu['source_uses'][6], 'U07_after': newu['source_uses'][6],
        'U22_before': oldu['source_uses'][21], 'U22_after': newu['source_uses'][21],
        'producer_body_before_line': line_before,
        'producer_body_after_line': line_before.replace(OLD2, NEW2),
        'metadata_changes': 'Only top-level producer_task_id in exact-deltas/usage-map changed from upstream P to current P. producer-successor has a provenance banner; body otherwise differs in R2 alone.',
        'unchanged': 'D2-D6, all D1 fields except after/after_line, other 21 uses, all other U07/U22 fields, all seven local contexts, history records and interfaces.',
        'no_upstream_write': True, 'new_independent_C_required': True,
    })
    print(json.dumps({'prepared': sorted(carriers), 'source_paragraphs': 35, 'actual_replacements': sum(x['replacement_count'] for x in operations), 'inputs': len(entries)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
