"""Build only this C job's records, or freeze once. Never changes inputs."""
from datetime import datetime, timezone
import json
import sys
import verify_review as v

JOB, ROOT, P = v.JOB, v.ROOT, v.P
OUTPUTS = ['review.md', 'reading-scope.md', 'decisions.json', 'identity.json',
           'input-locks.json', 'source-evidence.json', 'qa.json',
           'verify_review.py', 'assemble_review_records.py']


def record(path, label):
    raw = path.read_bytes()
    return {'path': label, 'sha256': v.sha(raw), 'bytes': len(raw)}


def write(name, obj):
    assert name in OUTPUTS or name == 'handoff-locks.json'
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: stop all writes'
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if name == 'handoff-locks.json':
        with (JOB / name).open('xb') as handle:
            handle.write(raw)
    else:
        (JOB / name).write_bytes(raw)


def prepare():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    assert v.sha((P / 'handoff-locks.json').read_bytes()) == v.P_LOCK
    ph = v.js(P / 'handoff-locks.json')
    pi = v.js(P / 'input-locks.json')
    with (JOB / 'stdout.jsonl').open('rb') as handle:
        first = handle.readline()
    event = json.loads(first)
    assert event == {'type': 'thread.started', 'thread_id': '01a1294f-1342-7af3-9578-bf8add61350f'}
    cid = event['thread_id']
    write('identity.json', {'source': 'this job stdout.jsonl first thread.started; host file read-only',
                            'event': event, 'first_event_bytes': len(first),
                            'first_event_bytes_sha256': v.sha(first),
                            'mutable_stdout_whole_file_not_locked': True})
    prefix = P.relative_to(ROOT).as_posix() + '/'
    inputs = [record(P / 'handoff-locks.json', prefix + 'handoff-locks.json')]
    for entry in ph['outputs']:
        v.check_entry(P, entry)
        inputs.append({**entry, 'path': prefix + entry['path']})
    for entry in pi['inputs']:
        v.check_entry(ROOT, entry)
        inputs.append(entry)
    assert len({x['path'] for x in inputs}) == len(inputs)
    write('input-locks.json', {'counter_reviewer_task_id': cid, 'role': 'counter-reviewer',
                               'stage': 'M3', 'reviewed_producer_task_id': v.P_ID,
                               'reviewed_handoff_sha256': v.P_LOCK,
                               'scope': 'R1 NOM-000015 and Q1 NOM-000409, four local replacements only',
                               'source_binding': ph['source_binding'], 'inputs': inputs,
                               'reading_limit': 'Whole-file hashes bind inputs, not whole-file literary reading; see reading-scope.md.'})
    write('source-evidence.json', {'counter_reviewer_task_id': cid, 'reading_date': '2026-10-11',
                                   'source_path': 'build/manifests/paragraphs.jsonl',
                                   'source_sha256': ph['source_binding']['paragraphs_sha256'],
                                   'method': 'Independently displayed and read selected zh_critical records from the locked generated source; not copied from P evidence.',
                                   'scope': '49 complete local paragraphs; P 38 included, plus 11 context paragraphs',
                                   'paragraphs': v.source_paragraphs()})
    overlay = v.js(P / 'overlay.json')
    reasons = {
        'R1': 'Supports the explicit past/present distinction, present nine or conditional thirty-six arts, and qualified soldier/general comparison; retains existing Dao/arts wording and earlier speakers/times.',
        'Q1': 'Supports only 2033P51 to 2033P50; keeps 1994P51, Second/Third tension, the Three Impairments/Seven Ordeals hierarchy and gift limitation.'}
    replacements = []
    for entry in overlay['replacements']:
        replacements.append({'replacement_id': entry['id'], 'issue': entry['issue'],
                             'item_id': entry['item_id'], 'target_path': entry['target_path'],
                             'target_sha256': entry['target_sha256'], 'line_number': entry['line_number'],
                             'byte_offset': entry['byte_offset'],
                             'old_path': prefix + entry['old']['path'], 'old_sha256': entry['old']['sha256'],
                             'new_path': prefix + entry['new']['path'], 'new_sha256': entry['new']['sha256'],
                             'recommendation': 'support_exact_proposed_bytes_for_A',
                             'reason': reasons[entry['issue']], 'readable_reasoning': 'review.md'})
    write('decisions.json', {'counter_reviewer_task_id': cid, 'role': 'counter-reviewer', 'stage': 'M3',
                             'status': 'completed_C_recommendation_awaiting_eligible_A_not_accepted',
                             'reviewed_producer_task_id': v.P_ID, 'reviewed_handoff_sha256': v.P_LOCK,
                             'reviewed_overlay_sha256': v.sha((P / 'overlay.json').read_bytes()),
                             'replacements': replacements,
                             'resolution': overlay['precedence'],
                             'limits': ['Only these four frozen replacements; no full 206-package disposition.',
                                        'No replacement payload produced or installed by C.',
                                        'Preserve original P/C, full-use responsibilities, historical states and N2 limits.',
                                        'No official acceptance or receipt; future bytes require their own applicable chain.']})
    report = v.verify()
    write('qa.json', report)
    print(json.dumps({'result': report['result'], 'inputs': report['input_files_verified'],
                      'P_outputs': report['producer_outputs_verified'], 'P_inputs': report['producer_inputs_verified'],
                      'changes': len(report['changes']), 'direct_paragraphs': report['C_direct_paragraphs_verified']}, ensure_ascii=False))


def freeze():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    report = v.verify()
    assert report == v.js(JOB / 'qa.json'), 'QA stale; do not freeze'
    ph = v.js(P / 'handoff-locks.json')
    identity = v.js(JOB / 'identity.json')
    handoff = {'counter_reviewer_task_id': identity['event']['thread_id'],
               'role': 'counter-reviewer', 'stage': 'M3',
               'status': 'frozen_completed_independent_C_supporting_four_local_replacements_awaiting_eligible_A_not_accepted',
               'frozen_at_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
               'job_directory': str(JOB), 'identity_evidence': identity,
               'producer': {'task_id': v.P_ID,
                            **record(P / 'handoff-locks.json', (P / 'handoff-locks.json').relative_to(ROOT).as_posix()),
                            'overlay': record(P / 'overlay.json', (P / 'overlay.json').relative_to(ROOT).as_posix())},
               'scope': {'issues': ['R1', 'Q1'], 'item_ids': ['NOM-000015', 'NOM-000409'],
                         'replacement_count': 4, 'whole_206_package_review': False},
               'recommendation': 'Support these four exact proposed replacements; no further local P rework identified. Eligible distinct A must adjudicate.',
               'effective_C_representation': {'entry': 'review.md', 'precise_dispositions': 'decisions.json',
                                               'reading_scope': 'reading-scope.md', 'evidence': 'source-evidence.json',
                                               'resolution': 'Review CU effective composite plus DH four-line overlay only. All untouched CU/BL/BZ conditions and original responsibilities remain mandatory; old logs/locks remain unchanged.'},
               'upstream_CU': ph['direct_P'], 'upstream_DD': ph['direct_C'],
               'prior_local_adjudication': ph['local_adjudication'],
               'input_manifest': record(JOB / 'input-locks.json', 'input-locks.json'),
               'source_binding': ph['source_binding'],
               'source_binding_limit': 'Critical text, paragraph manifest and M2 snapshot freshly hashed; Chinese projection inherited, not independently recomputed.',
               'qa': {'path': 'qa.json', 'result': 'pass',
                      'scope': '42 input files; 17 P outputs/24 P inputs; relevant CU/DD locks; four byte changes; eleven-file literal scan; 206 index rows mechanically parsed; 49 direct source paragraphs including P 38.',
                      'literary_acceptance': False, 'installation': False},
               'outputs': [record(JOB / name, name) for name in OUTPUTS],
               'not_done': ['A or accepted signature', 'formal table/receipt/source edits', 'overlay installation',
                            'complete 206 rereview', 'U3 or cross-package adjudication', 'external revisit',
                            'future byte pre-signature', 'M4/TP5 or translation', 'publishing/pushing', 'helper dispatch'],
               'stop': 'Writing this handoff is the final artifact action; frozen C stops and awaits an eligible A.'}
    assert report['input_files_verified'] == 42 and report['producer_outputs_verified'] == 17
    write('handoff-locks.json', handoff)
    print(json.dumps({'frozen': True, 'handoff_sha256': v.sha((JOB / 'handoff-locks.json').read_bytes()),
                      'review_sha256': next(x['sha256'] for x in handoff['outputs'] if x['path'] == 'review.md'),
                      'counter_reviewer_task_id': identity['event']['thread_id']}, ensure_ascii=False))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ['prepare', 'freeze']
    (prepare if sys.argv[1] == 'prepare' else freeze)()
