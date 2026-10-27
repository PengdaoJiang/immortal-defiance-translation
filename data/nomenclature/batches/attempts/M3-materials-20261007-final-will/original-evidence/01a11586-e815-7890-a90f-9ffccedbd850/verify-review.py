"""Finite local checks for the R3-09 counter-review; no upstream writes."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
BG = ROOT / 'build/cli-construction/m3-bounded-closeout-20261007-bg/job-02'
AX = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-06'
BD = ROOT / 'build/cli-construction/m3-ready-literary-closures-20261007-bd/job-02'
SELF = '01a11586-e815-7890-a90f-9ffccedbd850'
P = '01a11577-a35b-72b2-9c94-40dc1a48e0c7'
PRIOR_A = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
POINTER = '/relations/2/english/8/text'


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rel(path):
    return path.relative_to(ROOT).as_posix()


def identity(directory, expected):
    with (directory / 'stdout.jsonl').open('rb') as stream:
        raw = stream.readline().rstrip(b'\r\n')
    event = json.loads(raw.decode('utf-8-sig'))
    assert event['type'] == 'thread.started' and event['thread_id'] == expected
    return {'task_id': expected, 'host_path': rel(directory / 'stdout.jsonl'),
            'record_position': 1, 'event': event,
            'event_utf8_no_newline_sha256': sha(raw),
            'whole_host_file_locked': False, 'owner_or_environment_id_used': False}


def differences(a, b, path=''):
    if type(a) is not type(b):
        return [path]
    if isinstance(a, dict):
        assert a.keys() == b.keys()
        return [p for k in a for p in differences(a[k], b[k], path + '/' + k)]
    if isinstance(a, list):
        assert len(a) == len(b)
        return [p for i, pair in enumerate(zip(a, b))
                for p in differences(*pair, path + '/' + str(i))]
    return [] if a == b else [path]


def main(write):
    if write:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job: no writes'
    locks = {}

    def check(path, expected, size=None):
        data = path.read_bytes()
        assert sha(data) == expected, str(path)
        assert size is None or len(data) == size, str(path)
        row = {'path': rel(path), 'sha256': expected, 'bytes': len(data)}
        assert row['path'] not in locks or locks[row['path']] == row
        locks[row['path']] = row

    check(BG / 'handoff-locks.json', 'AC90F01A0018A15F3770126A05A831276A0D6394A943A48F1046E536D446D7DD')
    handoff = read(BG / 'handoff-locks.json')
    assert handoff['task_id'] == P
    for row in handoff['outputs']:
        check(BG / row['path'], row['sha256'], row['bytes'])
    for row in read(BG / 'input-locks.json')['inputs']:
        check(ROOT / row['path'], row['sha256'], row['bytes'])
    assert len(locks) == 24
    assert locks[rel(BG / 'producer.md')]['sha256'] == '62313E0F5A57CF6A89B4EB08DA51EF72C14FB816F506C962D628505DA144B38C'
    assert locks[rel(BG / 'precise-delta.json')]['sha256'] == '3D65717A0DD6EB55B6F91D942D9DDCB924846A05E35CB914BABE77FE24411E9F'
    identities = [identity(JOB, SELF), identity(BG, P),
                  identity(AX, '01a11549-735b-72d0-94ef-76cb75a54baa'),
                  identity(BD, '01a11560-6498-7403-a37a-5575b89a66c0')]
    assert len({x['task_id'] for x in identities} | {PRIOR_A}) == 5
    delta = read(BG / 'precise-delta.json')
    assert delta['task_id'] == P and len(delta['replacements']) == 1
    replacement = delta['replacements'][0]
    assert replacement['id'] == 'R3-09' and replacement['op'] == 'replace'
    assert replacement['json_pointer'] == POINTER
    assert delta['target_file']['path'] == rel(AX / 'precise-delta.json')
    assert locks[delta['target_file']['path']]['sha256'] == delta['target_file']['sha256']
    original = read(AX / 'precise-delta.json')
    r3 = original['relations'][2]
    assert r3['issue'] == 'R3'
    assert replacement['old'] == r3['english'][8]['text']
    assert replacement['anchors'] == r3['english'][8]['anchors']
    assert replacement['anchors'] == ['SU-001309-P0024', 'SU-001309-P0025']
    for which in ['old', 'new']:
        assert sha(replacement[which].encode('utf-8')) == replacement[which + '_utf8_sha256']
    assert replacement['new_utf8_sha256'] == 'B1EE13682B73C84325B7186CFD584A4077F97CFF576A3442A05CC25437C8AE09'
    assert sum(e['text'] == replacement['old'] for r in original['relations'] for e in r['english']) == 1
    neighbor = delta['unchanged_neighbor_check']
    assert neighbor['json_pointer'] == '/relations/2/english/9/text'
    assert neighbor['expected'] == r3['english'][9]['text'] == 'he nevertheless believed he had a way to absorb it'
    assert [neighbor['anchor']] == r3['english'][9]['anchors'] == ['SU-001309-P0026']
    composed = copy.deepcopy(original)
    composed['relations'][2]['english'][8]['text'] = replacement['new']
    changed = differences(original, composed)
    assert changed == [POINTER]
    assert composed['relations'][2]['english'][9] == r3['english'][9]
    assert {k: v for k, v in composed['relations'][2]['english'][8].items() if k != 'text'} == {k: v for k, v in r3['english'][8].items() if k != 'text'}
    assert sum(len(r['english']) for r in original['relations']) == 37
    assert len(original['effective_replacements']) == 10 and len(original['history_retirements']) == 4
    binding = delta['source_binding']
    assert binding == handoff['source_binding'] == original['source_binding']
    assert locks['build/zh-critical.txt']['sha256'] == binding['zh_critical_sha256']
    assert locks['build/manifests/paragraphs.jsonl']['sha256'] == binding['paragraphs_sha256']
    snapshot_path = 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    assert locks[snapshot_path]['sha256'] == binding['m2_snapshot_sha256']
    snapshot = read(ROOT / snapshot_path)
    assert snapshot['chinese_projection_sha256'] == binding['chinese_projection_sha256']
    assert snapshot['source_critical_sha256'] == binding['zh_critical_sha256']
    wanted = [f'SU-001309-P{i:04d}' for i in range(19, 29)]
    rows = []
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            if not any(anchor in line for anchor in wanted):
                continue
            record = json.loads(line)
            if record['paragraph_id'] in wanted:
                text_hash = sha(record['zh_critical'].encode('utf-8'))
                assert text_hash == record['critical_sha256']
                rows.append({'anchor': record['paragraph_id'], 'text_utf8_sha256': text_hash})
    assert [r['anchor'] for r in rows] == wanted
    assert rows == read(BG / 'source-read-scope.json')['paragraphs']
    source_scope = {'task_id': SELF, 'source_path': 'build/manifests/paragraphs.jsonl',
                    'source_sha256': binding['paragraphs_sha256'], 'paragraphs': rows,
                    'actual_complete_paragraphs_read': 10,
                    'reading_basis': 'Ten complete generated Chinese paragraphs displayed and read independently by this C before this audit.',
                    'judgment': 'Recommend adoption: will obstructs; Wang Lin attempts; qi is the object; this attempt fails. R3-10 it refers to qi, believed remains subjective, and the method is not asserted executed.',
                    'remaining_literary_reading': 'none within assigned scope',
                    'inherited_not_reopened': 'Other 36 English relations, 10 explanations, 4 history retirements, 146 names and 9 forms retain the locked upstream chain.',
                    'progress': 'Literary reading and judgment complete; finite QA and handoff freeze only.'}
    manifest = {'task_id': SELF, 'role': 'counter-reviewer', 'stage': 'M3',
                'direct_producer_task_id': P, 'source_binding': binding,
                'inputs': list(locks.values()),
                'scope_note': 'Hashes do not imply literary rereading. See counter-review.md for actual new reading and inherited scope. Host current entry was supplied; continuation history was not reread.'}
    report = {'task_id': SELF, 'result': 'pass', 'checked_input_files': len(locks),
              'direct_P_handoff_and_outputs': 8, 'direct_P_locked_inputs': 16,
              'verified_identity_events': identities,
              'source_paragraphs': 10, 'changed_pointers': changed,
              'sole_old_value_match': True, 'old_and_new_utf8_hashes_match': True,
              'R3_09_other_fields_unchanged': True, 'R3_10_all_fields_unchanged': True,
              'other_36_english_unchanged': True, 'ten_explanations_and_four_history_retirements_unchanged': True,
              'original_names_forms_n2_file_hashes_unchanged': True,
              'F0CA_check': 'Snapshot field only; no full projection recomputation.',
              'limits': 'Finite identity/hash/anchor/selector/field-preservation checks. No formal subject, receipt, pipeline, acceptance or upstream write.'}
    if write:
        for name, value in [('identity-evidence.json', identities[0]), ('input-locks.json', manifest),
                            ('source-read-scope.json', source_scope), ('qa.json', report)]:
            (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'result': 'pass', 'inputs': len(locks), 'source_paragraphs': 10,
                      'changed_pointers': changed, 'reports_written': write}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write-report', action='store_true')
    main(parser.parse_args().write_report)
