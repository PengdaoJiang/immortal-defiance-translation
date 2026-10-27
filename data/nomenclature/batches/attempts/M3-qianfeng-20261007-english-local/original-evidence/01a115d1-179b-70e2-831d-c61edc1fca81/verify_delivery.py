"""Read-only local-delivery QA; --freeze locks this job only. No assembler."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert JOB == ROOT / 'build/cli-construction/m3-qianfeng-english-producer-20261007-bv/job-01'
OUTPUTS = ['producer.md', 'old-new-payload.json', 'sources.md', 'source-evidence.json',
           'input-manifest.json', 'handoff.md', 'verify_delivery.py', 'limited-qa.json']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read(path):
    return path.read_text(encoding='utf-8-sig')


def load(path):
    return json.loads(read(path))


def check_references(refs):
    for ref in refs:
        path = (ROOT / ref['path']).resolve()
        assert path.is_relative_to(ROOT), path
        assert digest(path) == ref['sha256'], ref['path']


def verify():
    manifest = load(JOB / 'input-manifest.json')
    payload = load(JOB / 'old-new-payload.json')
    evidence = load(JOB / 'source-evidence.json')
    first = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    identity = json.loads(first)
    assert identity['type'] == 'thread.started'
    assert identity == manifest['identity']['record']
    assert hashlib.sha256(first).hexdigest().upper() == manifest['identity']['first_line_sha256_without_line_ending']
    assert identity['thread_id'] == manifest['producer_task_id'] == payload['producer_task_id']
    assert identity['thread_id'] == '01a115d1-179b-70e2-831d-c61edc1fca81'
    check_references(manifest['dispatch_locks'])
    check_references(manifest['inputs'])
    check_references(manifest['upstream_byte_checks'])
    known = {x['path']: x['sha256'] for x in manifest['inputs']}
    for handoff in manifest['dispatch_locks'][:4]:
        record = load(ROOT / handoff['path'])
        task = record.get('producer_task_id', record.get('task_id'))
        assert task != identity['thread_id']
        for kind in ['inputs', 'outputs']:
            refs = [a for a in record.get(kind, []) if isinstance(a, dict) and 'path' in a and 'sha256' in a]
            check_references(refs)
    dep = payload['dependencies']
    for key in ['chinese_adjudication', 'chinese_payload', 'chinese_selected', 'english_bundle_adjudication']:
        check_references([dep[key]])
    current = dep['formal_current']
    snapshot = load(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert digest(ROOT / 'build/zh-critical.txt') == current['critical_sha256']
    assert digest(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json') == current['m2_snapshot_sha256']
    assert snapshot['chinese_projection_sha256'] == current['chinese_projection_sha256']
    # No projection recomputation, lifecycle operation, standard subject or receipt.
    assert payload['scope_id'] == 'NOM-000463' and payload['stage'] == 'M3'
    assert 'subject_sha256' not in payload
    changes = payload['changes']
    assert len(changes) == 9
    assert [c['change_id'] for c in changes] == [f'D{i:02d}' for i in range(1, 10)]
    spans = {}
    effective = {}
    for change in changes:
        path = change['path']
        assert known[path] == change['input_sha256'] == digest(ROOT / path)
        text = read(ROOT / path)
        assert text.count(change['old']) == 1, change['change_id']
        start = text.index(change['old'])
        assert text[:start].count('\n') + 1 == change['locator']['line_1_based']
        end = start + len(change['old'])
        for a, b in spans.get(path, []):
            assert end <= a or start >= b, 'overlapping deltas'
        spans.setdefault(path, []).append((start, end))
        assert change['old'] != change['new']
        # Ephemeral comparison only: never persist an assembled manuscript.
        before = effective.setdefault(path, text)
        assert before.count(change['old']) == 1
        effective[path] = before.replace(change['old'], change['new'], 1)
    assert payload['primary_name']['old'] == 'Qianfeng'
    assert payload['primary_name']['new'] == 'Qian Feng'
    assert '**Qian Feng**' in changes[0]['new']
    assert '**Qianfeng**' not in changes[0]['new']
    assert "Qian Feng's chest" in changes[2]['new']
    assert "Qianfeng；不译足球" not in ''.join(effective.values())
    assert "英语可Qianfeng" not in ''.join(effective.values())
    assert '457P20“王林乾风撕扯”更似方位词误形，排除乾风本人称名' in effective[
        'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/producer.md']
    uses = payload['added_local_uses']
    assert uses['old_exists'] is False and uses['old'] is None
    assert len(uses['new']) == 14
    assert len({u['use_key'] for u in uses['new']}) == 14
    for use in uses['new']:
        assert use['english'] and use['speaker_or_viewpoint'] and use['conditions']
        assert not re.search(r'\[name\]|\{name\}|<name>|TODO|TBD', use['english'], re.I)
    paragraphs = {p['paragraph_id']: p for p in (
        json.loads(s) for s in read(ROOT / 'build/manifests/paragraphs.jsonl').splitlines())}
    critical_lines = set(read(ROOT / 'build/zh-critical.txt').splitlines())
    evidence_ids = set()
    for p in evidence['paragraphs']:
        pid = p['paragraph_id']
        original = paragraphs[pid]
        assert pid not in evidence_ids
        evidence_ids.add(pid)
        assert p['zh_critical'] == original['zh_critical']
        assert p['source_line'] == original['source_line']
        assert p['critical_sha256'] == original['critical_sha256']
        assert hashlib.sha256(p['zh_critical'].encode('utf-8')).hexdigest().upper() == p['critical_sha256']
        assert p['zh_critical'] in critical_lines
    expected_window = []
    expected_search = []
    for pid, p in paragraphs.items():
        unit = int(p['source_unit_id'][3:])
        if any(a <= p['ordinal'] <= b for a, b in evidence['continuous_windows'].get(str(unit), [])):
            expected_window.append(pid)
        if 340 <= unit <= 460 and re.search(evidence['bounded_search']['regex'], p['zh_critical']):
            expected_search.append(pid)
    assert expected_window == evidence['continuous_paragraph_ids']
    assert expected_search == evidence['bounded_search']['returned_and_read_ids']
    assert evidence_ids == set(expected_window + expected_search)
    assert len(expected_window) == 100 and len(expected_search) == 39 and len(evidence_ids) == 124
    for use in uses['new']:
        assert set(use['anchors']).issubset(evidence_ids), use['use_key']
    heading = evidence['heading']
    assert heading == load(ROOT / 'build/cli-construction/m3-four-local-closures-20261007-bq/job-02/source-evidence.json')['heading']
    assert hashlib.sha256(heading['text'].encode('utf-8')).hexdigest().upper() == heading['sha256']
    assert '前锋' in paragraphs['SU-000450-P0018']['zh_critical']
    check_references([evidence['critical'], evidence['paragraph_manifest']])
    producer = read(JOB / 'producer.md')
    payload_hash = digest(JOB / 'old-new-payload.json')
    found = re.findall(r'^proposal_payload_sha256: ([A-F0-9]{64})$', producer, re.M)
    assert found == [payload_hash]
    assert not re.search(r'^subject_sha256:', producer, re.M)
    assert identity['thread_id'] in producer and identity['thread_id'] in read(JOB / 'handoff.md')
    if (JOB / 'handoff-locks.json').exists():
        handoff = load(JOB / 'handoff-locks.json')
        assert handoff['identity'] == manifest['identity']
        assert handoff['producer_task_id'] == identity['thread_id']
        assert handoff['proposal_payload']['sha256'] == payload_hash
        check_references(handoff['outputs'])
        check_references([handoff['input_manifest']])
    return {
        'producer_task_id': identity['thread_id'],
        'scope_id': 'NOM-000463',
        'result': 'pass',
        'dispatch_locks_checked': len(manifest['dispatch_locks']),
        'direct_input_files_checked': len(manifest['inputs']),
        'upstream_unique_byte_checks': len(manifest['upstream_byte_checks']),
        'exact_nonoverlapping_old_new_changes': len(changes),
        'local_uses_or_component_rules': len(uses['new']),
        'continuous_paragraphs': len(expected_window),
        'bounded_search_returns_read': len(expected_search),
        'unique_new_read_paragraphs': len(evidence_ids),
        'heading_count': 1,
        'proposal_payload_sha256': payload_hash,
        'formal_subject_computed': False,
        'formal_receipts_written': False,
        'literary_acceptance': 'not asserted; independent C/A required',
        'limits': 'Only local handoff bytes, source anchors, old-value assertions and duplicate consistency; no 3318-item QA, no assembly, no renewed upstream full reading.'
    }


def exclusive_json(name, value):
    target = (JOB / name).resolve()
    assert target.parent == JOB
    assert name in ['limited-qa.json', 'handoff-locks.json']
    with target.open('x', encoding='utf-8', newline='\n') as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.freeze:
        assert not (JOB / 'handoff-locks.json').exists(), 'already frozen: no rewriting'
        assert not (JOB / 'limited-qa.json').exists(), 'refuse to replace prior QA'
    report = verify()
    if args.freeze:
        stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
        exclusive_json('limited-qa.json', dict(report, checked_at=stamp))
        manifest = load(JOB / 'input-manifest.json')
        def ref(name):
            p = JOB / name
            assert p.stat().st_size > 0
            return {'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p)}
        handoff = {
            'producer_task_id': report['producer_task_id'],
            'scope_id': 'NOM-000463',
            'stage': 'M3',
            'status': 'completed English producer proposal frozen for independent bilingual C and eligible A; not accepted, not installed',
            'identity': manifest['identity'],
            'frozen_at': stamp,
            'input_manifest': ref('input-manifest.json'),
            'dispatch_locks': manifest['dispatch_locks'],
            'proposal_payload': ref('old-new-payload.json'),
            'outputs': [ref(n) for n in OUTPUTS],
            'formal_receipt_written': False,
            'formal_subject_signed': False,
            'consumption': 'producer.md + the unique old-new-payload.json; nine scoped old/new overlays and fourteen actual uses/component boundaries only',
            'self_hash': 'external; not recursively embedded'
        }
        exclusive_json('handoff-locks.json', handoff)
        verify()
        report['handoff_sha256'] = digest(JOB / 'handoff-locks.json')
    elif (JOB / 'handoff-locks.json').exists():
        report['handoff_sha256'] = digest(JOB / 'handoff-locks.json')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
