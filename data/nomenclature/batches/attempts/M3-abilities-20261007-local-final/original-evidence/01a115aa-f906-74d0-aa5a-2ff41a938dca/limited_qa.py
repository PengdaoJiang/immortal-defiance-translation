"""Read-only bounded C verification. Prints JSON only; never rewrites reports.

No source transformations, formal tables, receipts, subject or literary gate.
Run from any directory with Python's standard library.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P_REL = 'build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01'
P = ROOT / P_REL
P_LOCK = '319D321A691203252A689BDE7E0BBDCAF8221300D8B84B8EB030A959625F5074'
TASK = '01a115aa-f906-74d0-aa5a-2ff41a938dca'
AF = 'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/producer.md'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def first_event(path):
    with path.open(encoding='utf-8-sig') as stream:
        event = json.loads(stream.readline())
    assert event['type'] == 'thread.started'
    return event


def main():
    assert ROOT == Path(r'.')
    checks = []
    locked_inputs = []
    lock_path = P / 'handoff-locks.json'
    assert sha(lock_path) == P_LOCK
    locked_inputs.append({'path': lock_path.relative_to(ROOT).as_posix(), 'sha256': P_LOCK})
    handoff = read(lock_path)
    for section in ('inputs', 'outputs'):
        for ref in handoff[section]:
            path = ROOT / ref['path']
            assert sha(path) == ref['sha256'], ref['path']
            if 'bytes' in ref:
                assert path.stat().st_size == ref['bytes']
            locked_inputs.append({'path': ref['path'], 'sha256': ref['sha256']})
    checks.append('Specified P handoff and its 54 input / 6 output references match')

    ids = {}
    for label, rel, expected in [
        ('af', AF.rsplit('/', 1)[0], '01a11487-b58d-7141-8072-09e21240baa6'),
        ('ay', AY.rsplit('/', 1)[0], '01a1154b-062a-76e2-a579-8b55c69f7f61'),
        ('bf', 'build/cli-construction/m3-ready-independent-counters-20261007-bf/job-02', '01a11568-c37d-7b10-8e17-54ee3a918880'),
        ('bn', P_REL, '01a11596-f3e7-7752-87bf-eddd842c9820'),
        ('current_C', JOB.relative_to(ROOT).as_posix(), TASK),
    ]:
        event = first_event(ROOT / rel / 'stdout.jsonl')
        assert event['thread_id'] == expected
        ids[label] = {'path': rel + '/stdout.jsonl', 'first_event': event}
    actual_ids = [v['first_event']['thread_id'] for v in ids.values()]
    assert len(set(actual_ids)) == 5
    assert TASK != '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
    checks.append('Own thread.started and four upstream CLI identities verified; C distinct from P and prior chain')

    delta = read(P / 'precise-delta.json')
    assert delta['producer_task_id'] == actual_ids[3]
    assert delta['formal_acceptance'] is False
    expected_operations = ['R1-form', 'R1-early-2021', 'R1-early-combination',
                           'R1-primary', 'R1-combination', 'R2-shared-boundary',
                           'R1R2-ay-inheritance']
    assert [o['id'] for o in delta['operations']] == expected_operations
    original = {rel: (ROOT / rel).read_text(encoding='utf-8-sig') for rel in (AF, AY)}
    effective = original.copy()
    op_results = []
    for op in delta['operations']:
        rel = op['input_path']
        assert sha(ROOT / rel) == op['input_sha256']
        assert original[rel].count(op['old']) == 1
        assert op['old'] in original[rel].splitlines()[op['line_at_locked_input'] - 1]
        assert effective[rel].count(op['old']) == 1
        effective[rel] = effective[rel].replace(op['old'], op['new'], 1)
        op_results.append({'id': op['id'], 'input_path': rel,
                           'original_line': op['line_at_locked_input'],
                           'unique_old_match': True})
    reverse = effective.copy()
    for op in reversed(delta['operations']):
        assert reverse[op['input_path']].count(op['new']) == 1
        reverse[op['input_path']] = reverse[op['input_path']].replace(op['new'], op['old'], 1)
    assert reverse == original
    checks.append('Seven old/new operations uniquely located and reversible in decoded-text memory; no input write')

    old_name_lines = [i for i, line in enumerate(original[AF].splitlines(), 1) if 'Shift Forms' in line]
    assert old_name_lines == [129, 257, 271, 454, 468]
    remaining = [line for line in effective[AF].splitlines() if 'Shift Forms' in line]
    assert len(remaining) == 1 and '反例Shift Forms' in remaining[0]
    assert 'Shift Forms' not in effective[AY]
    for line_number in (193, 397):
        assert original[AF].splitlines()[line_number - 1] in effective[AF]
    assert original[AF].splitlines()[364] in effective[AF]
    assert '| 2330 换位 | Exchange Places；Shift, Exchange Places' in effective[AF]
    assert '本局部返修覆盖接口' in effective[AY]
    assert 'the shift toward truth and falsity' in effective[AY]
    checks.append('All five old-name loci and ay interface synchronized; retained consciousness / Exchange Places fields preserved')

    evidence = read(P / 'source-evidence.json')
    reading = read(JOB / 'reading-scope.json')
    assert reading['counter_task_id'] == TASK
    assert reading['actual_continuous_windows'] == evidence['windows']
    by_id = {row['paragraph_id']: row for row in evidence['paragraphs']}
    assert len(by_id) == evidence['paragraph_count'] == 77
    assert {row['paragraph_id'] for row in reading['read_paragraphs']} == set(by_id)
    expected_ids = {f"{w['unit']}-P{i:04}" for w in reading['actual_continuous_windows']
                    for i in range(w['start'], w['end'] + 1)}
    assert expected_ids == set(by_id)
    manifest = ROOT / evidence['source']
    assert sha(manifest) == evidence['sha256'] == delta['source_locks']['paragraphs']
    critical_path = ROOT / 'build/zh-critical.txt'
    assert sha(critical_path) == delta['source_locks']['critical'] == evidence['critical_sha256']
    critical = critical_path.read_text(encoding='utf-8-sig')
    matched = 0
    with manifest.open(encoding='utf-8-sig') as stream:
        for line in stream:
            row = json.loads(line)
            if row['paragraph_id'] in by_id:
                stored = by_id[row['paragraph_id']]
                assert all(row[k] == v for k, v in stored.items())
                assert hashlib.sha256(stored['zh_critical'].encode('utf-8')).hexdigest().upper() == stored['critical_sha256']
                assert stored['zh_critical'] in critical
                matched += 1
    assert matched == 77
    for row in reading['read_paragraphs']:
        assert row['critical_sha256'] == by_id[row['paragraph_id']]['critical_sha256']
    checks.append('77 declared read paragraphs match frozen evidence, paragraph manifest and generated critical text; reading itself is C attestation')

    assert [u['key'] for u in delta['uses']] == [
        'R1-824', 'R1-825', 'R1-897', 'R1-838', 'R1-1050', 'R2-162', 'R2-707']
    for use in delta['uses']:
        assert use['voice'] and use['conditions'] and use['english']
        assert all(anchor in by_id for anchor in use['anchors'])
    assert delta['uses'][-2]['english'] == ['a glimmer of awareness', 'the sword spirit had developed a glimmer of awareness']
    assert delta['uses'][-1]['english'] == ['your spiritual sense', 'With your spiritual sense, you can surely detect the difference up ahead.']
    checks.append('All seven use groups have valid anchors and specified English; semantic judgments are in counter-review.md')

    snapshot = ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    assert sha(snapshot) == delta['source_locks']['m2']
    snapshot_data = read(snapshot)
    assert snapshot_data['source_critical_sha256'] == delta['source_locks']['critical']
    assert snapshot_data['chinese_projection_sha256'] == delta['source_locks']['projection_in_m2']
    checks.append('B571 / D82B / snapshot F0CA binding unchanged; full projection not recomputed')

    run = subprocess.run([sys.executable, str(P / 'verify_local.py'), '--stdout'],
                         capture_output=True, text=True, encoding='utf-8')
    assert run.returncode == 0, run.stderr
    p_report = json.loads(run.stdout)
    assert p_report['result'] == 'pass'
    checks.append('Producer verifier rerun in --stdout read-only mode; 85 inherited handoff references / 54 unique inputs pass')

    for ref in locked_inputs:
        assert sha(ROOT / ref['path']) == ref['sha256']
    checks.append('All 61 direct locked references unchanged after checks')

    report = {
        'artifact_type': 'bounded-independent-counter-QA', 'counter_task_id': TASK,
        'date': '2026-10-07', 'result': 'pass', 'formal_acceptance': False,
        'checks': checks, 'input_reference_count': len(locked_inputs),
        'inputs': locked_inputs, 'identity_events': ids, 'operations': op_results,
        'old_name_loci': old_name_lines, 'source_paragraphs': matched, 'use_groups': 7,
        'producer_readonly_verifier': {k: p_report[k] for k in (
            'result', 'handoff_reference_checks_including_duplicates', 'unique_locked_inputs')},
        'limits': 'Hashes, actual identity events, anchors and bounded in-memory deltas only. No full-book reread, formal assembly, projection recomputation, literary A or PROJECT acceptance.',
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
