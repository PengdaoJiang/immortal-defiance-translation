"""Read-only finite verification of this C handoff; never installs or writes files."""
import copy
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
TASK = '01a11617-30eb-7152-8085-185f3fded77f'
P = ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-02'
BV = ROOT / 'build/cli-construction/m3-qianfeng-english-producer-20261007-bv/job-01'
BW = ROOT / 'build/cli-construction/m3-three-local-counters-20261007-bw/job-03'
OUTPUTS = ['counter-review.md', 'handoff.md', 'input-manifest.json',
           'source-evidence.json', 'verify_review.py', 'limited-qa.json']


def read(path):
    return path.read_text(encoding='utf-8-sig')


def load(path):
    return json.loads(read(path))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def check_ref(ref):
    path = (ROOT / ref['path']).resolve()
    assert path.is_relative_to(ROOT), ref['path']
    assert sha(path) == ref['sha256'], ref['path']


def verify():
    assert JOB == ROOT / 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-03'
    manifest = load(JOB / 'input-manifest.json')
    assert manifest['counter_reviewer_task_id'] == TASK
    refs = manifest['inputs']
    assert len(refs) == len({r['path'] for r in refs}) == 32
    for ref in refs:
        check_ref(ref)
    for key in ('direct_handoff', 'review_of', 'reviewed_payload'):
        check_ref(manifest[key])
    assert sha(P / 'handoff-locks.json') == 'BD7D8E91B02FF52D2C3632290E5E3472B20706B405BF62DE5A43E60849F9EDE4'
    assert sha(P / 'old-new-payload.json') == '9B75ABED8D49009B46E23A9D18B5957B6B5A30191D1CAA3E23B02D4632ECA303'
    assert sha(BV / 'handoff-locks.json') == 'A16A87C6ABA1A857C7D0CB5D0209AA631C40F7156C578BE338B4F835840D02C6'
    assert sha(BW / 'handoff-locks.json') == '1089B92657320DF9E1739EAB5CEA228F6CC502144ED831100BAF18D72428DC73'
    expected_ids = [TASK, '01a11600-c19f-7ff1-9af2-6d840d08d298',
                    '01a115d1-179b-70e2-831d-c61edc1fca81',
                    '01a115e5-73f1-7573-89f5-ca537a74cc96']
    assert len(set(expected_ids)) == 4
    assert manifest['identity'] == manifest['runtime_identities'][0]
    for identity, expected in zip(manifest['runtime_identities'], expected_ids, strict=True):
        path = ROOT / identity['source']
        with path.open('rb') as f:
            first = f.readline().rstrip(b'\r\n')
        record = json.loads(first)
        assert record == identity['record']
        assert record['type'] == 'thread.started' and record['thread_id'] == expected
        assert hashlib.sha256(first).hexdigest().upper() == identity['first_line_sha256_without_line_ending']
    for directory, identity in zip((P, BV, BW), manifest['runtime_identities'][1:], strict=True):
        lock = load(directory / 'handoff-locks.json')
        assert lock['identity'] == identity
        for ref in lock['outputs']:
            check_ref(ref)

    delta = load(P / 'old-new-payload.json')
    base = load(BV / 'old-new-payload.json')
    assert delta['producer_task_id'] == manifest['producer_task_id'] == expected_ids[1]
    current = manifest['formal_current']
    assert current == delta['formal_current'] == base['dependencies']['formal_current']
    assert sha(ROOT / 'build/zh-critical.txt') == current['critical_sha256']
    snapshot_path = ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    assert sha(snapshot_path) == current['m2_snapshot_sha256']
    assert load(snapshot_path)['chinese_projection_sha256'] == current['chinese_projection_sha256']
    for key in ('base_payload', 'base_producer', 'direct_adjudication'):
        check_ref(delta[key])
    changes = delta['changes']
    assert [c['change_id'] for c in changes] == ['C01', 'C02', 'C02-MD']
    effective = copy.deepcopy(base)
    for change, index, fields in zip(changes[:2], (1, 3),
                                   ({'conditions'}, {'zh_expression', 'english', 'conditions'}), strict=True):
        assert change['path'] == (BV / 'old-new-payload.json').relative_to(ROOT).as_posix()
        assert change['input_sha256'] == sha(BV / 'old-new-payload.json')
        assert change['json_pointer'] == f'/added_local_uses/new/{index}'
        assert change['old'] == base['added_local_uses']['new'][index]
        assert change['old'].keys() == change['new'].keys()
        assert {k for k in change['old'] if change['old'][k] != change['new'][k]} == fields
        assert set(change['changed_fields']) == fields
        effective['added_local_uses']['new'][index] = copy.deepcopy(change['new'])
    unaffected = [u for i, u in enumerate(base['added_local_uses']['new']) if i not in (1, 3)]
    assert len(unaffected) == 12
    assert delta['unchanged']['other_uses'] == [u['use_key'] for u in unaffected]
    assert effective['changes'] == base['changes'] and len(base['changes']) == 9
    assert unaffected == [u for i, u in enumerate(effective['added_local_uses']['new']) if i not in (1, 3)]
    restored = copy.deepcopy(effective)
    for i in (1, 3):
        restored['added_local_uses']['new'][i] = base['added_local_uses']['new'][i]
    assert restored == base
    md = changes[2]
    assert md['path'] == (BV / 'producer.md').relative_to(ROOT).as_posix()
    assert md['input_sha256'] == sha(BV / 'producer.md')
    old_text = read(BV / 'producer.md')
    assert old_text.count(md['old']) == md['locator']['exact_occurrences'] == 1
    assert old_text[:old_text.index(md['old'])].count('\n') + 1 == md['locator']['line_1_based'] == 36
    assert changes[1]['new']['english'] in md['new']
    assert changes[1]['new']['zh_expression'] in md['new']

    evidence = load(JOB / 'source-evidence.json')
    assert evidence['counter_reviewer_task_id'] == TASK
    assert evidence['continuous_windows'] == {'352': [[23, 50]], '356': [[1, 22]]}
    assert manifest['read_scope']['source_windows'] == evidence['continuous_windows']
    check_ref(evidence['critical'])
    check_ref(evidence['paragraph_manifest'])
    originals = []
    with (ROOT / evidence['paragraph_manifest']['path']).open(encoding='utf-8-sig') as f:
        for line in f:
            p = json.loads(line)
            if (p['source_unit_id'] == 'SU-000352' and 23 <= p['ordinal'] <= 50 or
                    p['source_unit_id'] == 'SU-000356' and 1 <= p['ordinal'] <= 22):
                originals.append(p)
    assert len(originals) == len(evidence['paragraphs']) == manifest['read_scope']['source_paragraph_count'] == 50
    critical_lines = set(read(ROOT / 'build/zh-critical.txt').splitlines())
    for actual, original in zip(evidence['paragraphs'], originals, strict=True):
        assert actual == {k: original[k] for k in actual}
        assert actual['zh_critical'] in critical_lines
        assert hashlib.sha256(actual['zh_critical'].encode('utf-8')).hexdigest().upper() == actual['critical_sha256']
    assert evidence['paragraphs'] == load(P / 'source-evidence.json')['paragraphs']
    by_id = {p['paragraph_id']: p['zh_critical'] for p in originals}
    for change in changes[:2]:
        use = change['new']
        assert use['zh_expression'] in by_id[use['anchors'][0]]

    output_hashes = 0
    lock_path = JOB / 'handoff-locks.json'
    if lock_path.exists():
        lock = load(lock_path)
        assert lock['counter_reviewer_task_id'] == TASK
        assert lock['role'] == 'counter-reviewer'
        assert lock['identity'] == manifest['identity']
        assert [Path(r['path']).name for r in lock['outputs']] == OUTPUTS
        for ref in lock['outputs']:
            assert (ROOT / ref['path']).resolve().parent == JOB
            check_ref(ref)
            output_hashes += 1
        for key in ('input_manifest', 'review_of', 'reviewed_payload', 'direct_handoff', 'prior_adjudication'):
            check_ref(lock[key])
    return {'status': 'pass', 'counter_reviewer_task_id': TASK,
            'producer_task_id': expected_ids[1], 'stage': 'M3', 'scope_id': 'NOM-000463',
            'input_files_checked': len(refs), 'runtime_first_records_checked': 4,
            'source_paragraphs_checked': 50, 'scoped_replacements': 3,
            'changed_json_fields': 4, 'unchanged_base_differences': 9, 'unchanged_other_uses': 12,
            'frozen_output_hashes_checked': output_hashes,
            'formal_versions_unchanged': current,
            'projection_check': 'snapshot-bound digest only; no recomputation or new subject',
            'limits': 'Mechanical identity/lock/anchor/scope verification only; no literary judgment, A, acceptance, installation or project-wide QA.'}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
