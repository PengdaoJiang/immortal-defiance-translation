"""Read-only bounded QA; --freeze writes only this job's report and final lock once."""
import argparse
import copy
from datetime import datetime, timezone
import json
import sys

sys.dont_write_bytecode = True
from build_delivery import (JOB, ROOT, P, C, TASK, OLD_TASK, P_LOCK, C_LOCK,
                            OLD1, NEW1, OLD2, NEW2, WINDOWS, BANNER,
                            expected_carriers, read, rel, sha)

FILES = ['producer.md', 'producer-successor.md', 'exact-deltas.json', 'usage-map.json',
         'rework-deltas.json', 'source-reading.json', 'input-manifest.json',
         'identity-evidence.json', 'handoff.md', 'build_delivery.py', 'verify.py', 'qa-report.json']
PAYLOAD = ['producer.md', 'producer-successor.md', 'exact-deltas.json', 'usage-map.json', 'rework-deltas.json']


def check():
    manifest = read(JOB / 'input-manifest.json')
    for row in manifest['inputs']:
        assert sha((ROOT / row['path']).read_bytes()) == row['sha256'], row['path']
    assert sha((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    assert sha((C / 'handoff-locks.json').read_bytes()) == C_LOCK
    cl = read(C / 'handoff-locks.json')
    assert cl['reviewed_handoff_sha256'] == P_LOCK
    assert len({TASK, OLD_TASK, cl['counter_task_id']}) == 3
    for upstream in [P, C]:
        lock = read(upstream / 'handoff-locks.json')
        for row in lock['outputs']:
            assert sha((ROOT / row['path']).read_bytes()) == row['sha256']
    identity = read(JOB / 'identity-evidence.json')
    event_line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    assert json.loads(event_line) == identity['event'] == {'type': 'thread.started', 'thread_id': TASK}
    assert sha(event_line) == identity['line_sha256_without_line_ending']

    for name, payload in expected_carriers().items():
        assert (JOB / name).read_bytes() == payload, name
    oldd, newd = read(P / 'exact-deltas.json'), read(JOB / 'exact-deltas.json')
    oldu, newu = read(P / 'usage-map.json'), read(JOB / 'usage-map.json')
    desired_d = copy.deepcopy(oldd)
    desired_d['producer_task_id'] = TASK
    for field in ['after', 'after_line']:
        assert desired_d['deltas'][0][field].count(OLD2) == 1
        desired_d['deltas'][0][field] = desired_d['deltas'][0][field].replace(OLD2, NEW2, 1)
    assert newd == desired_d
    assert len(newd['deltas']) == 6 and newd['deltas'][1:] == oldd['deltas'][1:]
    desired_u = copy.deepcopy(oldu)
    desired_u['producer_task_id'] = TASK
    for index, anchor, before, after in [(6, 'SU-001183-P0043', OLD1, NEW1), (21, 'SU-001253-P0001', OLD2, NEW2)]:
        row = desired_u['source_uses'][index]
        assert row['anchor'] == anchor and row['english_fragment'] == before
        row['english_fragment'] = after
    assert newu == desired_u and len(newu['source_uses']) == 23
    assert newu['local_contexts'] == oldu['local_contexts'] and len(newu['local_contexts']) == 7
    assert newu['source_uses'][22] == oldu['source_uses'][22]
    assert newu['source_uses'][20]['english_fragment'] == "Summon the Counterwalkers' art of reckoning heaven and earth!"
    assert newu['choices'] == oldu['choices']
    assert all(OLD1 not in r['english_fragment'] and OLD2 not in r['english_fragment'] for r in newu['source_uses'])
    for delta in newd['deltas']:
        target = ROOT / delta['input_path']
        assert sha(target.read_bytes()) == delta['input_sha256']
        original_line = target.read_text(encoding='utf-8').splitlines()[delta['line'] - 1]
        assert original_line == delta['before_line']
        assert original_line.count(delta['before']) == 1
        assert original_line.replace(delta['before'], delta['after'], 1) == delta['after_line']

    changes = read(JOB / 'rework-deltas.json')
    assert changes['D1_full_before_record'] == oldd['deltas'][0]
    assert changes['D1_full_after_record'] == newd['deltas'][0]
    for label, index in [('U07', 6), ('U22', 21)]:
        assert changes[label + '_before'] == oldu['source_uses'][index]
        assert changes[label + '_after'] == newu['source_uses'][index]
    assert changes['producer_body_before_line'] in (P / 'producer.md').read_text(encoding='utf-8')
    assert changes['producer_body_after_line'] == changes['producer_body_before_line'].replace(OLD2, NEW2, 1)
    assert changes['producer_body_after_line'] in (JOB / 'producer-successor.md').read_text(encoding='utf-8')
    assert (JOB / 'producer-successor.md').read_bytes().startswith(BANNER.encode())
    assert len(changes['operations']) == 4
    assert sum(x['replacement_count'] for x in changes['operations']) == 5
    for operation in changes['operations']:
        blob = (ROOT / operation['input_path']).read_bytes()
        before = operation['before_utf8'].encode()
        after = operation['after_utf8'].encode()
        assert sha(blob) == operation['input_sha256']
        assert sha(before) == operation['before_sha256'] and sha(after) == operation['after_sha256']
        assert blob.count(before) == operation['replacement_count'] == len(operation['original_byte_offsets_zero_based'])
        for offset in operation['original_byte_offsets_zero_based']:
            assert blob[offset:offset + len(before)] == before
    for name in ['producer.md', 'handoff.md']:
        body = (JOB / name).read_text(encoding='utf-8')
        assert NEW1 in body and NEW2 in body and TASK in body

    evidence = read(JOB / 'source-reading.json')
    wanted = {f'SU-{s:06d}-P{n:04d}' for s, lo, hi in WINDOWS for n in range(lo, hi + 1)}
    assert {x['anchor'] for x in evidence['paragraphs']} == wanted
    assert len(evidence['paragraphs']) == evidence['paragraph_count'] == 35
    lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    manifest_paragraphs = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if row['paragraph_id'] in wanted:
                manifest_paragraphs[row['paragraph_id']] = row
    cq_paragraphs = {x['anchor']: x for x in read(C / 'source-reading.json')['paragraphs']}
    for row in evidence['paragraphs']:
        assert row == cq_paragraphs[row['anchor']]
        paragraph = manifest_paragraphs[row['anchor']]
        assert row['text'] == lines[row['generated_critical_line'] - 1] == paragraph['zh_critical']
        assert row['critical_sha256'] == sha(row['text'].encode()) == paragraph['critical_sha256']
        assert row['baseline_source_line'] == paragraph['source_line']

    if (JOB / 'handoff-locks.json').exists():
        lock = read(JOB / 'handoff-locks.json')
        assert lock['frozen'] and lock['role'] == 'producer' and not lock['accepted']
        assert lock['producer_task_id'] == TASK
        assert lock['canonical_input_manifest']['sha256'] == sha((JOB / 'input-manifest.json').read_bytes())
        assert {x['path'] for x in lock['outputs']} == {rel(JOB / name) for name in FILES}
        for row in lock['outputs']:
            blob = (ROOT / row['path']).read_bytes()
            assert sha(blob) == row['sha256'] and len(blob) == row['bytes'], row['path']
        assert lock['inputs'] == manifest['inputs']
    return {
        'producer_task_id': TASK, 'stage': 'M3', 'mechanical_result': 'pass',
        'input_files_checked': len(manifest['inputs']), 'upstream_output_locks_checked': 23,
        'local_source_paragraphs_checked': 35, 'inherited_delta_count': 6,
        'inherited_literal_uses': 23, 'unchanged_literal_uses': 21, 'unchanged_context_groups': 7,
        'changed_english_choices': 2, 'inherited_carrier_replacements': 5,
        'checks': ['First thread.started identity, distinct from upstream P/C',
                   'Dispatched P/C handoff hashes and all locked outputs',
                   'All recorded inputs unchanged; original six target rows uniquely match',
                   'Binary successor carriers equal exactly the declared substitutions plus provenance metadata/banner',
                   'D1 after/after_line synchronized; D2-D6 and all other fields preserved',
                   'U07/U22 synchronized; other 21 use rows and seven groups unchanged',
                   'Complete invocation, names, interfaces and 1267 calculation retained',
                   'Precise before/after records, original zero-based byte offsets and fragment hashes',
                   '35 stable anchors / generated lines / baseline provenance lines / source hashes match'],
        'limits': 'Read-only mechanical QA is not bilingual counter-review, adjudication, formal subject QA or M3 acceptance. No full-project pipeline run or upstream write.',
        'new_C_required': True, 'formal_subject_signed': False, 'formal_receipt_written': False,
    }


def freeze(report):
    assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen.'
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    report['checked_at'] = now
    (JOB / 'qa-report.json').write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode())
    outputs = []
    for name in FILES:
        blob = (JOB / name).read_bytes()
        outputs.append({'path': rel(JOB / name), 'sha256': sha(blob), 'bytes': len(blob)})
    manifest = read(JOB / 'input-manifest.json')
    lock = {'artifact_type': 'bounded-two-fragment-rework-producer-handoff',
            'producer_task_id': TASK, 'role': 'producer', 'stage': 'M3', 'status': 'completed',
            'frozen': True, 'accepted': False, 'frozen_at': now,
            'scope_ids': ['NOM-003004', 'NOM-003003', 'NOM-002469'],
            'scope': 'Only R1 at SU-001183-P0043 and R2 at SU-001253-P0001; inherited six deltas / 23 uses / seven groups retained, not newly adjudicated.',
            'identity_evidence': read(JOB / 'identity-evidence.json'),
            'upstream_handoffs': manifest['upstream_handoffs'],
            'canonical_input_manifest': {'path': rel(JOB / 'input-manifest.json'), 'sha256': sha((JOB / 'input-manifest.json').read_bytes())},
            'source_binding': manifest['source_binding'], 'inputs': manifest['inputs'],
            'outputs': outputs, 'payload_files': PAYLOAD,
            'changed_fragments': [{'issue_id': 'R1', 'anchor': 'SU-001183-P0043', 'before': OLD1, 'after': NEW1},
                                  {'issue_id': 'R2', 'anchor': 'SU-001253-P0001', 'before': OLD2, 'after': NEW2}],
            'new_external_access': False, 'formal_subject_signed': False, 'formal_receipt_written': False,
            'required_next': 'Main dispatches new real independent bilingual C of these frozen new bytes, then eligible independent A consumes exact P/C and inherited chain. Main alone installs and writes receipts. Stop at M3.',
            'self_hash': 'Reported only after this lock exists; no self-hash or future-byte signature embedded.'}
    (JOB / 'handoff-locks.json').write_bytes((json.dumps(lock, ensure_ascii=False, indent=2) + '\n').encode())
    print(json.dumps({'frozen': True, 'accepted': False, 'handoff_sha256': sha((JOB / 'handoff-locks.json').read_bytes()), 'outputs': len(outputs)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    result = check()
    if args.freeze:
        freeze(result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
