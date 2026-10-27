"""Read-only scoped QA; --freeze writes only this job's QA and final lock once."""
import argparse
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert JOB == ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-02'
P = ROOT / 'build/cli-construction/m3-qianfeng-english-producer-20261007-bv/job-01'
C = ROOT / 'build/cli-construction/m3-three-local-counters-20261007-bw/job-03'
TASK = '01a11600-c19f-7ff1-9af2-6d840d08d298'
OUTPUTS = ['producer.md', 'old-new-payload.json', 'input-manifest.json',
           'source-evidence.json', 'handoff.md', 'verify_delivery.py', 'limited-qa.json']


def read(path):
    return path.read_text(encoding='utf-8-sig')


def load(path):
    return json.loads(read(path))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def reference(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path)}


def check_ref(ref):
    path = (ROOT / ref['path']).resolve()
    assert path.is_relative_to(ROOT), path
    assert digest(path) == ref['sha256'], ref['path']


def identity(path):
    with path.open('rb') as handle:
        first = handle.readline().rstrip(b'\r\n')
    record = json.loads(first)
    assert record['type'] == 'thread.started'
    return record, hashlib.sha256(first).hexdigest().upper()


def verify():
    manifest = load(JOB / 'input-manifest.json')
    delta = load(JOB / 'old-new-payload.json')
    evidence = load(JOB / 'source-evidence.json')
    record, first_hash = identity(JOB / 'stdout.jsonl')
    assert record == manifest['identity']['record']
    assert first_hash == manifest['identity']['first_line_sha256_without_line_ending']
    assert record['thread_id'] == TASK == manifest['producer_task_id'] == delta['producer_task_id']
    prior_p, _ = identity(P / 'stdout.jsonl')
    prior_c, _ = identity(C / 'stdout.jsonl')
    assert prior_p['thread_id'] == '01a115d1-179b-70e2-831d-c61edc1fca81'
    assert prior_c['thread_id'] == '01a115e5-73f1-7573-89f5-ca537a74cc96'
    assert len({TASK, prior_p['thread_id'], prior_c['thread_id'],
                '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}) == 4
    for ref in manifest['inputs'] + manifest['dispatch_locks']:
        check_ref(ref)
    assert digest(P / 'handoff-locks.json') == 'A16A87C6ABA1A857C7D0CB5D0209AA631C40F7156C578BE338B4F835840D02C6'
    assert digest(C / 'handoff-locks.json') == '1089B92657320DF9E1739EAB5CEA228F6CC502144ED831100BAF18D72428DC73'
    assert digest(P / 'old-new-payload.json') == '9F2BAB5C15A594D1DB50C36B44181F06C325D3F6617313305FDE4B74F17A479C'
    upstream_outputs = 0
    for directory in (P, C):
        for ref in load(directory / 'handoff-locks.json')['outputs']:
            check_ref(ref)
            upstream_outputs += 1
    base = load(P / 'old-new-payload.json')
    current = base['dependencies']['formal_current']
    assert current == manifest['formal_current'] == delta['formal_current']
    assert digest(ROOT / 'build/zh-critical.txt') == current['critical_sha256']
    snapshot_path = ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    assert digest(snapshot_path) == current['m2_snapshot_sha256']
    assert load(snapshot_path)['chinese_projection_sha256'] == current['chinese_projection_sha256']
    assert 'subject_sha256' not in delta
    for key in ('base_payload', 'base_producer', 'direct_adjudication'):
        check_ref(delta[key])

    # Only in-memory overlays; no corpus, old manuscript or formal table is written.
    effective = copy.deepcopy(base)
    changes = delta['changes']
    assert [x['change_id'] for x in changes] == ['C01', 'C02', 'C02-MD']
    assert changes[0]['changed_fields'] == ['conditions']
    assert changes[1]['changed_fields'] == ['zh_expression', 'english', 'conditions']
    for change, index, key in zip(changes[:2], (1, 3), ('formal-self', 'emphatic-full-self')):
        assert change['path'] == (P / 'old-new-payload.json').relative_to(ROOT).as_posix()
        assert change['input_sha256'] == digest(P / 'old-new-payload.json')
        assert change['json_pointer'] == f'/added_local_uses/new/{index}'
        assert change['use_key'] == key == change['old']['use_key'] == change['new']['use_key']
        assert base['added_local_uses']['new'][index] == change['old']
        assert change['old'].keys() == change['new'].keys()
        assert {k for k in change['old'] if change['old'][k] != change['new'][k]} == set(change['changed_fields'])
        effective['added_local_uses']['new'][index] = copy.deepcopy(change['new'])
    assert effective['changes'] == base['changes'] and len(base['changes']) == 9
    assert len(effective['added_local_uses']['new']) == 14
    unaffected = [u for i, u in enumerate(base['added_local_uses']['new']) if i not in (1, 3)]
    assert len(unaffected) == 12
    assert unaffected == [u for i, u in enumerate(effective['added_local_uses']['new']) if i not in (1, 3)]
    assert delta['unchanged']['other_uses'] == [u['use_key'] for u in unaffected]
    restored = copy.deepcopy(effective)
    for i in (1, 3):
        restored['added_local_uses']['new'][i] = base['added_local_uses']['new'][i]
    assert restored == base
    formal, emphatic = changes[0]['new'], changes[1]['new']
    assert formal['anchors'] == ['SU-000352-P0026']
    assert formal['english'] == 'Qian Feng pays his respects, Ancestor.'
    assert '上对下' not in formal['conditions'] and '乾风向老者行参见礼的敬意' in formal['conditions']
    assert emphatic['anchors'] == ['SU-000356-P0021']
    assert emphatic['zh_expression'] == '在我乾风手中'
    assert emphatic['english'] == "in my hands—in Qian Feng's hands"
    for term in ('my', "Qian Feng's", '红蝶', '紫芯', '否定断言', '元神'):
        assert term in emphatic['conditions']
    old_text = read(P / 'producer.md')
    md = changes[2]
    assert md['path'] == (P / 'producer.md').relative_to(ROOT).as_posix()
    assert md['input_sha256'] == digest(P / 'producer.md')
    assert old_text.count(md['old']) == md['locator']['exact_occurrences'] == 1
    assert old_text[:old_text.index(md['old'])].count('\n') + 1 == md['locator']['line_1_based']
    new_text = old_text.replace(md['old'], md['new'], 1)
    assert len(new_text.splitlines()) == len(old_text.splitlines())
    assert new_text.replace(md['new'], md['old'], 1) == old_text
    assert emphatic['zh_expression'] in md['new'] and emphatic['english'] in md['new']
    assert '本人向老者行礼' in new_text
    assert f'proposal_payload_sha256: {digest(JOB / "old-new-payload.json")}' in read(JOB / 'producer.md')

    check_ref(evidence['critical'])
    check_ref(evidence['paragraph_manifest'])
    assert evidence['continuous_windows'] == {'352': [[23, 50]], '356': [[1, 22]]}
    selected = []
    with (ROOT / evidence['paragraph_manifest']['path']).open(encoding='utf-8-sig') as handle:
        for line in handle:
            p = json.loads(line)
            if (p['source_unit_id'] == 'SU-000352' and 23 <= p['ordinal'] <= 50 or
                    p['source_unit_id'] == 'SU-000356' and 1 <= p['ordinal'] <= 22):
                selected.append(p)
    assert len(selected) == len(evidence['paragraphs']) == 50
    critical_lines = set(read(ROOT / 'build/zh-critical.txt').splitlines())
    for actual, original in zip(evidence['paragraphs'], selected):
        assert actual == {k: original[k] for k in actual}
        assert actual['zh_critical'] in critical_lines
        assert hashlib.sha256(actual['zh_critical'].encode('utf-8')).hexdigest().upper() == actual['critical_sha256']
    source = {p['paragraph_id']: p['zh_critical'] for p in selected}
    for use in (formal, emphatic):
        assert use['zh_expression'] in source[use['anchors'][0]]
    assert '绝不会出现第二个紫芯' in source['SU-000356-P0021']
    lock_path = JOB / 'handoff-locks.json'
    if lock_path.exists():
        lock = load(lock_path)
        assert lock['producer_task_id'] == TASK
        assert [Path(x['path']).name for x in lock['outputs']] == OUTPUTS
        for ref in lock['outputs']:
            check_ref(ref)
    return {'status': 'pass', 'producer_task_id': TASK, 'scope_id': 'NOM-000463',
            'direct_inputs_checked': len(manifest['inputs']), 'upstream_output_hashes_checked': upstream_outputs,
            'runtime_first_records_checked': 3, 'source_paragraphs_checked': 50,
            'scoped_replacements': 3, 'changed_json_fields': 4,
            'unchanged_base_differences': 9, 'unchanged_other_uses': 12,
            'formal_versions_unchanged': current,
            'projection_check': 'snapshot-bound digest only; no recomputation or new subject',
            'limits': 'Mechanical locks/anchors/overlay checks only; not bilingual C, A, acceptance, installation, or project-wide M3 QA.'}


def write_new(name, data):
    path = JOB / name
    assert not path.exists(), 'Refusing to overwrite: ' + name
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.freeze:
        assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
    report = verify()
    if args.freeze:
        stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
        write_new('limited-qa.json', dict(report, checked_at=stamp))
        manifest = load(JOB / 'input-manifest.json')
        write_new('handoff-locks.json', {
            'producer_task_id': TASK, 'role': 'producer', 'stage': 'M3', 'scope_id': 'NOM-000463',
            'status': 'completed P; frozen for independent bilingual C and eligible A; not accepted; not installed',
            'frozen_at': stamp, 'identity': manifest['identity'],
            'input_manifest': reference(JOB / 'input-manifest.json'),
            'dispatch_locks': manifest['dispatch_locks'],
            'direct_adjudication': load(JOB / 'old-new-payload.json')['direct_adjudication'],
            'proposal_payload': reference(JOB / 'old-new-payload.json'),
            'outputs': [reference(JOB / name) for name in OUTPUTS],
            'formal_receipt_written': False, 'formal_subject_signed': False,
            'consumption': 'Direct bv P plus only this payload: C01/C02 and one duplicated producer row. Other nine differences and twelve uses inherited unchanged.',
            'self_hash': 'external; not recursively embedded'})
        report['handoff_sha256'] = digest(JOB / 'handoff-locks.json')
    print(json.dumps(report, ensure_ascii=False, indent=2))
