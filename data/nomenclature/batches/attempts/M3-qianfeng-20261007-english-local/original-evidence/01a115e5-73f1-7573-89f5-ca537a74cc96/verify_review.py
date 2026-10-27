"""Local C delivery only. Default is read-only; explicit prepare/freeze write here.

No standard project subject, assembly, receipt or upstream mutation is performed.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert JOB == ROOT / 'build/cli-construction/m3-three-local-counters-20261007-bw/job-03'
PJOB = ROOT / 'build/cli-construction/m3-qianfeng-english-producer-20261007-bv/job-01'
CID = '01a115e5-73f1-7573-89f5-ca537a74cc96'
PID = '01a115d1-179b-70e2-831d-c61edc1fca81'
PLOCK = 'A16A87C6ABA1A857C7D0CB5D0209AA631C40F7156C578BE338B4F835840D02C6'
ZHALOCK = '19F1E964F792F50C389615A58B0E4F62FFE4C2F45975376F0E947F33AD66E1F5'
OUTPUTS = ['counter-review.md', 'sources-review.md', 'handoff.md',
           'input-manifest.json', 'source-evidence.json', 'verify_review.py', 'limited-qa.json']
EXTRA = {'352': [[15, 22]], '356': [[15, 18]], '450': [[52, 56]],
         '451': [[11, 12], [39, 44]]}
WINDOWS = {'352': [[15, 55], [67, 76]], '356': [[15, 22]], '405': [[35, 40]],
           '441': [[12, 20]], '446': [[27, 31]], '450': [[13, 20], [52, 59]],
           '451': [[1, 12], [32, 49]]}
IDENTITIES = [
    (JOB, CID), (PJOB, PID),
    (ROOT / 'build/cli-construction/m3-four-local-closures-20261007-bq/job-02',
     '01a115aa-f8fc-7da3-b716-e9c1d780667e'),
    (ROOT / 'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-01',
     '01a115c1-c27b-7cc0-95d8-f7c431b1d0e8'),
    (ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06',
     '01a1154b-0673-7170-8715-0d3e1aae2915'),
    (ROOT / 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02',
     '01a1157b-60bf-79d1-879b-1b2c591e74ea'),
    (ROOT / 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01',
     '01a1148f-9ada-70f2-a555-f2ba34d7971e'),
]


def read(p):
    return p.read_text(encoding='utf-8-sig')


def load(p):
    return json.loads(read(p))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def ref(p):
    return {'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p)}


def identity(directory, expected):
    p = directory / 'stdout.jsonl'
    first = p.read_bytes().splitlines()[0]
    record = json.loads(first)
    assert record == {'type': 'thread.started', 'thread_id': expected}
    return {'source': p.relative_to(ROOT).as_posix(), 'record': record,
            'first_line_sha256_without_line_ending': hashlib.sha256(first).hexdigest().upper()}


def check_refs(refs):
    for item in refs:
        p = (ROOT / item['path']).resolve()
        assert p.is_relative_to(ROOT)
        assert digest(p) == item['sha256'], item['path']


def exclusive_json(name, value):
    assert name in ['input-manifest.json', 'source-evidence.json', 'limited-qa.json', 'handoff-locks.json']
    assert not (JOB / 'handoff-locks.json').exists(), 'already frozen'
    p = (JOB / name).resolve()
    assert p.parent == JOB
    with p.open('x', encoding='utf-8', newline='\n') as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def paragraphs():
    return [json.loads(s) for s in read(ROOT / 'build/manifests/paragraphs.jsonl').splitlines()]


def in_windows(p, windows):
    return any(a <= p['ordinal'] <= b for a, b in windows.get(str(int(p['source_unit_id'][3:])), []))


def prepare():
    assert not any((JOB / n).exists() for n in ['input-manifest.json', 'source-evidence.json',
                                               'limited-qa.json', 'handoff-locks.json'])
    assert digest(PJOB / 'handoff-locks.json') == PLOCK
    ph = load(PJOB / 'handoff-locks.json')
    pm = load(PJOB / 'input-manifest.json')
    inputs = {}
    for item in [ref(PJOB / 'handoff-locks.json')] + ph['outputs'] + pm['inputs'] + pm['dispatch_locks']:
        if item['path'] in inputs:
            assert inputs[item['path']] == item
        inputs[item['path']] = item
    check_refs(list(inputs.values()))
    ids = [identity(d, expected) for d, expected in IDENTITIES]
    assert len({x['record']['thread_id'] for x in ids}) == len(ids)
    pe = load(PJOB / 'source-evidence.json')
    ps = paragraphs()
    original_ids = {p['paragraph_id'] for p in pe['paragraphs']}
    supplemental = [p['paragraph_id'] for p in ps if in_windows(p, EXTRA)]
    selected = original_ids | set(supplemental)
    chosen = [{k: p[k] for k in ['paragraph_id', 'source_line', 'source_unit_id',
                                 'ordinal', 'zh_critical', 'critical_sha256']}
              for p in ps if p['paragraph_id'] in selected]
    assert len(chosen) == 148 and len(supplemental) == 25
    assert len(set(supplemental) - original_ids) == 24
    evidence = {
        'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
        'counter_reviewer_task_id': CID,
        'critical': pe['critical'], 'paragraph_manifest': pe['paragraph_manifest'],
        'producer_evidence': ref(PJOB / 'source-evidence.json'),
        'producer_paragraphs_fully_new_read_by_C': sorted(original_ids),
        'supplemental_windows': EXTRA, 'supplemental_displayed_ids': supplemental,
        'supplemental_net_new_ids': sorted(set(supplemental) - original_ids),
        'merged_continuous_windows': WINDOWS,
        'continuous_paragraph_ids': [p['paragraph_id'] for p in ps if in_windows(p, WINDOWS)],
        'producer_bounded_search': pe['bounded_search'],
        'bounded_search_reading': 'All 39 producer-returned paragraphs read by C; no new whole-book recall claimed.',
        'heading': pe['heading'], 'paragraphs': chosen,
        'limits': '148 distinct paragraphs and one heading actually read; upstream whole-book reading remains upstream responsibility.'
    }
    manifest = {
        'counter_reviewer_task_id': CID, 'producer_task_id': PID,
        'role': 'counter-reviewer', 'stage': 'M3', 'scope_id': 'NOM-000463',
        'identity': ids[0], 'identity_checks': ids,
        'review_of': ref(PJOB / 'producer.md'), 'reviewed_payload': ref(PJOB / 'old-new-payload.json'),
        'direct_handoff': ref(PJOB / 'handoff-locks.json'),
        'inputs': list(inputs.values()),
        'upstream_byte_checks_inherited_from_P_verifier': pm['upstream_byte_checks'],
        'formal_current': load(PJOB / 'old-new-payload.json')['dependencies']['formal_current'],
        'reading_scope': {
            'full_read': ['AGENTS.md', 'data/governance/schema.md',
                          'bv/job-01 producer, old-new-payload all 9 deltas and 14 rules, sources, handoff, verification code and input-dependency descriptions',
                          'bq/job-02 producer and selected interpretation; br/job-01 counter-review; Chinese local A',
                          'ah/ay sources; bh sources-review; persons-complete A'],
            'targeted_read': ['bq Chinese payload naming/interpretation old/new, preservation and attachment scope; prior N02 anchor/evidence arrays not all rereviewed',
                              'ah/ay NOM-000463, relevant 450/441 passages and effective consumption order',
                              'bh R1, NOM-000463 item, local co-reference and source limits'],
            'source_evidence': 'All P 124 paragraphs and one heading + 25 supplemental displays (24 net new): 148 distinct paragraphs.',
            'inherited': 'Chinese P101/C109 and ah/ay whole-book reading, bh complete-bundle review retain original task/version/limits; other 198 names, 25 forms, R2, unrelated source cases not reviewed.',
            'external_new_visits': 0,
            'external_inherited': 'LOC and Unihan/UAX38 actual 2026-10-07 ah/bh visits as recorded; no new fetch, no author audio or paper dictionary reading.',
            'hash_only': 'Transitive reference hashes, original N02 arrays outside targeted fields and P manifest byte-check arrays do not certify literary reading.'
        },
        'status': 'completed local C input record; no formal receipt or new subject'
    }
    exclusive_json('input-manifest.json', manifest)
    exclusive_json('source-evidence.json', evidence)
    print(json.dumps({'prepared': True, 'input_refs': len(inputs), 'paragraphs': len(chosen),
                      'net_supplemental': 24}, ensure_ascii=False))


def verify():
    m = load(JOB / 'input-manifest.json')
    e = load(JOB / 'source-evidence.json')
    assert m['identity'] == identity(JOB, CID)
    assert m['identity_checks'] == [identity(d, expected) for d, expected in IDENTITIES]
    assert m['producer_task_id'] == PID != CID
    check_refs(m['inputs'])
    check_refs(m['upstream_byte_checks_inherited_from_P_verifier'])
    assert digest(PJOB / 'handoff-locks.json') == PLOCK
    zha = ROOT / 'data/nomenclature/batches/attempts/M3-qianfeng-20261007-chinese-local/adjudication.md'
    assert digest(zha) == ZHALOCK
    # This exact upstream script was read in full before use; no --freeze is passed.
    proc = subprocess.run([sys.executable, '-B', str(PJOB / 'verify_delivery.py')],
                          cwd=str(JOB), capture_output=True, text=True, encoding='utf-8', check=True)
    pq = json.loads(proc.stdout)
    assert pq['result'] == 'pass' and pq['handoff_sha256'] == PLOCK
    check_refs([e['critical'], e['paragraph_manifest'], e['producer_evidence']])
    ps = paragraphs()
    by_id = {p['paragraph_id']: p for p in ps}
    critical_lines = set(read(ROOT / 'build/zh-critical.txt').splitlines())
    ids = []
    for p in e['paragraphs']:
        assert p == {k: by_id[p['paragraph_id']][k] for k in p}
        assert hashlib.sha256(p['zh_critical'].encode('utf-8')).hexdigest().upper() == p['critical_sha256']
        assert p['zh_critical'] in critical_lines
        ids.append(p['paragraph_id'])
    assert len(ids) == len(set(ids)) == 148
    pe = load(PJOB / 'source-evidence.json')
    old_ids = {p['paragraph_id'] for p in pe['paragraphs']}
    supplemental = [p['paragraph_id'] for p in ps if in_windows(p, EXTRA)]
    continuous = [p['paragraph_id'] for p in ps if in_windows(p, WINDOWS)]
    assert len(old_ids) == 124 and len(supplemental) == 25 and len(continuous) == 125
    assert e['producer_paragraphs_fully_new_read_by_C'] == sorted(old_ids)
    assert e['supplemental_displayed_ids'] == supplemental
    assert e['supplemental_net_new_ids'] == sorted(set(supplemental) - old_ids)
    assert len(e['supplemental_net_new_ids']) == 24
    assert e['continuous_paragraph_ids'] == continuous
    assert set(ids) == old_ids | set(supplemental)
    pattern = pe['bounded_search']['regex']
    returned = [p['paragraph_id'] for p in ps if 340 <= int(p['source_unit_id'][3:]) <= 460
                and re.search(pattern, p['zh_critical'])]
    assert returned == e['producer_bounded_search']['returned_and_read_ids']
    assert len(returned) == 39 and set(ids) == set(continuous) | set(returned)
    assert e['heading'] == pe['heading']
    assert e['heading']['text'] in critical_lines
    payload = load(PJOB / 'old-new-payload.json')
    uses = {u['use_key']: u for u in payload['added_local_uses']['new']}
    assert len(uses) == 14
    assert '上对下敬语' in uses['formal-self']['conditions']
    assert uses['emphatic-full-self']['english'] == 'I, Qian Feng'
    assert uses['emphatic-full-self']['zh_expression'] == '我乾风'
    assert '在我乾风手中' in by_id['SU-000356-P0021']['zh_critical']
    assert '在前锋的胸口' in by_id['SU-000450-P0018']['zh_critical']
    review = read(JOB / 'counter-review.md')
    assert CID in review and PID in review and PLOCK in review
    assert 'C01' in review and 'C02' in review
    assert all(k in review for k in uses)
    assert all(f'D{i:02d}' in review for i in range(1, 10))
    assert 'subject_sha256:' not in review
    if (JOB / 'handoff-locks.json').exists():
        h = load(JOB / 'handoff-locks.json')
        assert h['identity'] == m['identity']
        assert h['counter_reviewer_task_id'] == CID
        assert h['reviewed_payload'] == ref(PJOB / 'old-new-payload.json')
        check_refs(h['outputs'])
        check_refs([h['input_manifest'], h['review_of'], h['direct_handoff']])
    return {
        'mechanical_result': 'pass', 'counter_reviewer_task_id': CID, 'producer_task_id': PID,
        'stage': 'M3', 'scope_id': 'NOM-000463', 'input_refs_checked': len(m['inputs']),
        'runtime_first_records_checked': len(IDENTITIES), 'producer_read_only_QA': pq,
        'C_unique_read_paragraphs': len(ids), 'C_continuous_paragraphs': len(continuous),
        'P_bounded_returns_read_by_C': len(returned), 'C_supplemental_displays': 25,
        'C_net_new_supplemental_paragraphs': 24, 'C_heading_count': 1,
        'findings_locations_confirmed': ['C01: formal-self.conditions', 'C02: emphatic-full-self and producer 356P21 row'],
        'literary_recommendation': 'local rework before whole-payload adoption; see counter-review.md; not computed by QA',
        'formal_subject_computed': False, 'formal_receipts_written': False, 'assembly_run': False,
        'external_new_visits': 0,
        'limits': 'Local locks, identities, source anchors, old-value/coverage linkage only. No 3318-object QA, no full-bundle rereview, no formal acceptance.'
    }


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--prepare', action='store_true')
    group.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
        return
    if args.freeze:
        assert not (JOB / 'handoff-locks.json').exists(), 'already frozen'
        assert not (JOB / 'limited-qa.json').exists(), 'QA exists: no overwrite'
    report = verify()
    if args.freeze:
        stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
        exclusive_json('limited-qa.json', dict(report, checked_at=stamp))
        m = load(JOB / 'input-manifest.json')
        handoff = {
            'counter_reviewer_task_id': CID, 'producer_task_id': PID,
            'role': 'counter-reviewer', 'stage': 'M3', 'scope_id': 'NOM-000463',
            'status': 'completed C; recommends local rework; frozen; not A/accepted/installed',
            'identity': m['identity'], 'frozen_at': stamp,
            'review_of': ref(PJOB / 'producer.md'),
            'reviewed_payload': ref(PJOB / 'old-new-payload.json'),
            'direct_handoff': ref(PJOB / 'handoff-locks.json'),
            'input_manifest': ref(JOB / 'input-manifest.json'),
            'outputs': [ref(JOB / n) for n in OUTPUTS],
            'formal_receipt_written': False, 'formal_subject_signed': False,
            'consumption': 'Full counter-review with C01/C02; favorable opinions do not mean entire payload is adopted; repair examples are C suggestions, not successor P.',
            'self_hash': 'external; not recursively embedded'
        }
        exclusive_json('handoff-locks.json', handoff)
        check_refs(handoff['outputs'])
        report['handoff_sha256'] = digest(JOB / 'handoff-locks.json')
    elif (JOB / 'handoff-locks.json').exists():
        report['handoff_sha256'] = digest(JOB / 'handoff-locks.json')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
