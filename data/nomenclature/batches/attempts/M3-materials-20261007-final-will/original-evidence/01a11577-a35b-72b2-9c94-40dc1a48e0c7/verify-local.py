"""Finite identity, input-lock, source-anchor and one-pointer verification.

No installation, full graph output, source transformation or literary acceptance.
Default is read-only. --write-report writes only this job's unfrozen qa.json.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def differences(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        assert a.keys() == b.keys(), path
        return [p for key in a for p in differences(a[key], b[key], path + '/' + key)]
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), path
        return [p for i in range(len(a)) for p in differences(a[i], b[i], path + '/' + str(i))]
    return [] if a == b else [path]


def main():
    assert sys.argv[1:] in ([], ['--write-report'])
    if '--write-report' in sys.argv:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no report writes'
    locks = read(JOB / 'input-locks.json')
    for entry in locks['inputs']:
        data = (ROOT / entry['path']).read_bytes()
        assert sha(data) == entry['sha256'], entry['path']
        assert len(data) == entry['bytes'], entry['path']

    identity = read(JOB / 'identity-evidence.json')
    first = (ROOT / identity['host_path']).read_bytes().splitlines()[0]
    event = json.loads(first)
    assert event == identity['event'] and event['type'] == 'thread.started'
    assert sha(first) == identity['event_utf8_no_newline_sha256']
    tid = event['thread_id']
    assert tid == locks['task_id'] == identity['task_id']
    prior_ids = []
    for entry in locks['inputs']:
        if entry['path'].endswith('handoff-locks.json') and any(s in entry['path'] for s in ['-ax/', '-bd/']):
            handoff = read(ROOT / entry['path'])
            old_event = json.loads((ROOT / handoff['identity_event']['host_path']).read_bytes().splitlines()[0])
            assert old_event == handoff['identity_event']['event']
            prior_ids.append(old_event['thread_id'])
    assert len(set(prior_ids + [tid, '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'])) == 4

    delta = read(JOB / 'precise-delta.json')
    assert delta['task_id'] == tid
    target = ROOT / delta['target_file']['path']
    assert sha(target.read_bytes()) == delta['target_file']['sha256']
    before = read(target)
    assert len(delta['replacements']) == 1
    replacement = delta['replacements'][0]
    pointer = '/relations/2/english/8/text'
    assert replacement['json_pointer'] == pointer and replacement['op'] == 'replace'
    assert before['relations'][2]['issue'] == 'R3'
    chosen = before['relations'][2]['english'][8]
    assert chosen['text'] == replacement['old']
    assert chosen['anchors'] == replacement['anchors']
    assert target.read_text(encoding='utf-8').count(replacement['old']) == 1
    for field in ['old', 'new']:
        assert sha(replacement[field].encode('utf-8')) == replacement[field + '_utf8_sha256']
    after = copy.deepcopy(before)
    after['relations'][2]['english'][8]['text'] = replacement['new']
    changed = differences(before, after)
    assert changed == [pointer], changed
    assert len(before['effective_replacements']) == 10
    assert len(before['history_retirements']) == 4
    assert sum(len(group['english']) for group in before['relations']) == 37
    neighbor = delta['unchanged_neighbor_check']
    assert neighbor['json_pointer'] == '/relations/2/english/9/text'
    assert before['relations'][2]['english'][9] == after['relations'][2]['english'][9]
    assert after['relations'][2]['english'][9]['text'] == neighbor['expected']

    scope = read(JOB / 'source-read-scope.json')
    assert scope['task_id'] == tid
    expected = {x['anchor']: x['text_utf8_sha256'] for x in scope['paragraphs']}
    assert set(expected) == {f'SU-001309-P{i:04}' for i in range(19, 29)}
    seen = set()
    for line in (ROOT / scope['source_path']).open(encoding='utf-8'):
        paragraph = json.loads(line)
        anchor = paragraph['paragraph_id']
        if anchor in expected:
            assert anchor not in seen
            assert sha(paragraph['zh_critical'].encode('utf-8')) == expected[anchor]
            seen.add(anchor)
    assert seen == set(expected)
    assert set(replacement['anchors'] + [neighbor['anchor']]) <= seen
    binding = locks['source_binding']
    assert binding == delta['source_binding'] == before['source_binding']
    snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == binding['chinese_projection_sha256']
    assert snapshot['source_critical_sha256'] == binding['zh_critical_sha256']

    report = {
        'task_id': tid, 'result': 'pass', 'input_files_checked': len(locks['inputs']),
        'direct_P_C_first_events_checked': prior_ids,
        'only_changed_json_pointer_in_memory': changed,
        'source_paragraphs_verified': len(seen), 'other_english_relations_unchanged': 36,
        'effective_replacements_unchanged': 10, 'history_retirements_unchanged': 4,
        'R3_09_anchors_and_voice_unchanged': True, 'R3_10_all_fields_unchanged': True,
        'original_choices_usage_N2_file_hashes_unchanged': True,
        'new_text_utf8_sha256': replacement['new_utf8_sha256'],
        'payload_file_sha256': sha((JOB / 'precise-delta.json').read_bytes()),
        'scope': 'In-memory one-field comparison and listed file/anchor locks only. No full package assembly or standard pipeline run; no literary acceptance or future subject approval.'
    }
    if '--write-report' in sys.argv:
        (JOB / 'qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
