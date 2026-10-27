"""Limited source/lock checks. No corpus generation, patch application or formal writes.

Run once without arguments to create this job's evidence; --check repeats checks
without writing. A frozen job cannot regenerate its outputs.
"""
import argparse
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = 'build/cli-construction/m3-1518-camp-source-20261007-db/job-01'
UP = 'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02'
UC = 'build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-03'
PID = '01a1169f-da04-7db3-885f-ad43b617566f'
CID = '01a1292c-315c-7bb0-b100-babdff0fe8cd'
PHASH = '36CDF6735400500C10B30A2B2155A3EEA6B598C018D6E607D92E78A816F648E7'

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def first_event(path):
    with path.open(encoding='utf-8-sig') as handle:
        event = json.loads(next(handle))
    assert event['type'] == 'thread.started'
    return event

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not args.check:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no regeneration'
    records = []
    def lock(rel, scope, expected=None):
        data = (ROOT / rel).read_bytes()
        got = digest(data)
        if expected is not None:
            assert got == expected, (rel, got, expected)
        records.append(dict(path=rel, sha256=got, bytes=len(data), actual_scope=scope,
                            expected_sha256=expected))
        return data

    own_event = first_event(JOB / 'stdout.jsonl')
    p_event = first_event(ROOT / P / 'stdout.jsonl')
    assert own_event['thread_id'] == CID and p_event['thread_id'] == PID and CID != PID
    h = json.loads(lock(P + '/handoff-locks.json', '完整受审交接锁', PHASH))
    assert h['producer_task_id'] == PID
    for item in h['outputs']:
        lock(item['path'], '全文亲读的本次中文P受审产物', item['sha256'])
    candidate = read_json(ROOT / P / 'patch-candidate.json')
    for item in h['upstream_handoffs']:
        lock(item['path'], '直接上游锁；旧A全文仅读其1518返修范围，不继承为本字A', item['sha256'])
    for directory, names in [
        (UP, ['producer.md', 'source-context.jsonl']),
        (UC, ['counter-review.md', 'review-source-context.jsonl']),
    ]:
        uh = read_json(ROOT / directory / 'handoff-locks.json')
        by_path = {item['path']: item for item in uh['outputs']}
        for name in names:
            rel = directory + '/' + name
            lock(rel, '仅1518中文问题段及P0001–P0014中文证据；其余不作文学复审', by_path[rel]['sha256'])
    b = h['binding']
    baseline_bytes = lock(b['immutable_baseline_path'], '全文hash；实读范围见reading-scope.md', b['immutable_baseline_sha256'])
    critical_bytes = lock(b['zh_critical_path'], '全文hash；目标行和56段当前正文等值核验', b['zh_critical_sha256'])
    manifest_bytes = lock(b['paragraph_manifest_path'], '全文hash；56个连续正文段实读及精确锚校核', b['paragraph_manifest_sha256'])
    snapshot = json.loads(lock(b['m2_snapshot_path'], '完整版本字段；不重算中文projection', b['m2_snapshot_sha256']))
    ledger = json.loads(lock('data/editorial/patches.json', 'hash及目标局部冲突检查', h['patch_ledger_read_only_check']['sha256']))
    issues = lock('data/editorial/issues.tsv', 'hash及候选issue ID有无检查').decode('utf-8-sig')
    lock('data/governance/task-receipts.tsv', '仅hash观测，不读全表、不签收据')
    lock('AGENTS.md', '全文亲读')
    lock('data/governance/schema.md', '全文亲读')
    lock('scripts/novel_pipeline.py', '2137附近补丁契约定位；实际读2140–2165、2180–2265、2280–2360；未执行')
    # The mutable host summary is diagnostic only, not part of P's frozen payload.
    summary = (ROOT / P / 'result.md').read_bytes()
    assert '裁定' in summary.decode('utf-8-sig')

    baseline = baseline_bytes.decode('utf-8-sig').splitlines()
    critical = critical_bytes.decode('utf-8-sig').splitlines()
    rows = []
    for line in manifest_bytes.decode('utf-8-sig').splitlines():
        row = json.loads(line)
        if (row['source_unit_id'] == 'SU-001517' and 44 <= row['ordinal'] <= 53
                or row['source_unit_id'] == 'SU-001518' and 1 <= row['ordinal'] <= 46):
            rows.append(row)
    assert len(rows) == 56 and len({row['paragraph_id'] for row in rows}) == 56
    critical_set = set(critical)
    for row in rows:
        assert baseline[row['source_line'] - 1] == row['zh_diplomatic'] == row['zh_critical']
        assert digest(row['zh_critical'].encode('utf-8')) == row['critical_sha256']
        assert row['zh_critical'] in critical_set
        assert row['patch_ids'] == []
    target = next(row for row in rows if row['paragraph_id'] == 'SU-001518-P0010')
    anchor = candidate['target']['exact_original_anchor']
    old, new = '界外之修', '界内之修'
    proposed = anchor.replace(old, new)
    changes = [{'index_0_based': n, 'old': a, 'new': z}
               for n, (a, z) in enumerate(zip(anchor, proposed)) if a != z]
    assert candidate['baseline']['sha256'] == b['immutable_baseline_sha256'] == ledger['baseline_sha256']
    assert target['source_line'] == candidate['target']['baseline_physical_line'] == 93501
    assert target['zh_critical'] == anchor == baseline[93500]
    assert target['critical_sha256'] == candidate['target']['paragraph_manifest_critical_sha256']
    assert baseline[93490] == candidate['target']['display_heading'] == '第1528章 召河女修'
    assert baseline.count(anchor) == critical.count(anchor) == 1
    assert anchor.count(old) == 1 and anchor.count(new) == 0
    assert len(anchor) == len(proposed) and len(changes) == 1
    assert changes[0]['old'] == '外' and changes[0]['new'] == '内'
    patch = candidate['candidate_patch_record']
    assert patch['status'] == 'proposed' and patch['kind'] == 'replace_text'
    assert patch['source_line'] == 93501 and patch['expected'] == old and patch['replacement'] == new
    assert patch['expected_occurrences'] == 1 and patch['depends_on'] == []
    assert snapshot['source_critical_sha256'] == b['zh_critical_sha256']
    assert snapshot['chinese_projection_sha256'] == b['chinese_projection_sha256']
    collisions = [p['patch_id'] for p in ledger['patches']
                  if p.get('source_line') == 93501 or p['patch_id'] == patch['patch_id']
                  or p.get('issue_id') == patch['issue_id']]
    # Check current ordered global expectations on both the old and proposed local anchor.
    globals_old = [p['patch_id'] for p in ledger['patches']
                   if p['kind'] == 'replace_global' and p['expected'] in anchor]
    globals_new = [p['patch_id'] for p in ledger['patches']
                   if p['kind'] == 'replace_global' and p['expected'] in proposed]
    assert not collisions and not globals_old and not globals_new
    assert patch['issue_id'] not in issues
    by_id = {row['paragraph_id']: row for row in rows}
    copied_counts = {}
    for rel in [UP + '/source-context.jsonl', UC + '/review-source-context.jsonl']:
        selected = [json.loads(line) for line in (ROOT / rel).read_text(encoding='utf-8-sig').splitlines()
                    if 'SU-001518-P' in line]
        assert len(selected) == 14
        for row in selected:
            current = by_id[row['anchor']]
            assert row['text'] == current['zh_critical'] and row['text_sha256'] == current['critical_sha256']
        copied_counts[rel] = len(selected)
    unchanged = all(digest((ROOT / item['path']).read_bytes()) == item['sha256'] for item in records)
    assert unchanged
    input_manifest = dict(counter_reviewer_task_id=CID, producer_task_id=PID,
                          identity_source='own stdout.jsonl first thread.started; host file read-only',
                          identity_event=own_event, producer_identity_event=p_event,
                          inputs=records,
                          diagnostic_summary=dict(path=P + '/result.md', sha256=digest(summary),
                              note='只核误用“裁定”这一状态事件；宿主摘要不代替冻结P，也不建立A'))
    report = dict(counter_reviewer_task_id=CID, status='limited_read_only_checks_passed',
                  scope='SU-001518-P0010候选及必要中文上下文；不构成A或安装QA',
                  inputs_unchanged_during_check=unchanged, read_paragraph_count=56,
                  baseline_line=93501, target_id=target['paragraph_id'],
                  exact_original_anchor=anchor, proposed_anchor_preview=proposed,
                  target_current_sha256=target['critical_sha256'], target_patch_ids=target['patch_ids'],
                  exact_full_anchor_occurrences_in_baseline=baseline.count(anchor),
                  exact_full_anchor_occurrences_in_critical=critical.count(anchor),
                  old_slice_occurrences_within_anchor=anchor.count(old), character_changes=changes,
                  uniqueness_note='唯一性指完整目标锚及锚内一次替换，不声称全书仅一处界外之修',
                  line_or_id_conflicts=collisions, ordered_globals_matching_old_anchor=globals_old,
                  ordered_globals_matching_proposed_anchor=globals_new,
                  registered_issue=False, installed=False, accepted=False, A_signed=False,
                  direct_upstream_Chinese_copies_equal_current=copied_counts,
                  chinese_projection_check='仅核snapshot与直接锁所声明F0CA相同；未独立重算',
                  pipeline_validation='未运行正式生成或完整patch validator；候选issue尚未登记，不能声称可直接安装',
                  formal_mutations_performed=False, literary_judgment='见counter-review.md，不由本脚本决定')
    context = ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows)
    if args.check:
        assert read_json(JOB / 'input-locks.json') == input_manifest
        assert read_json(JOB / 'qa-report.json') == report
        assert (JOB / 'source-context.jsonl').read_text(encoding='utf-8') == context
    else:
        for name, value in [('input-locks.json', input_manifest), ('qa-report.json', report)]:
            with (JOB / name).open('x', encoding='utf-8', newline='\n') as handle:
                handle.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
        with (JOB / 'source-context.jsonl').open('x', encoding='utf-8', newline='\n') as handle:
            handle.write(context)
    print(json.dumps(dict(status='passed', mode='check' if args.check else 'create-job-evidence',
                          input_files=len(records), paragraphs=len(rows), changes=changes), ensure_ascii=False))

if __name__ == '__main__':
    main()
