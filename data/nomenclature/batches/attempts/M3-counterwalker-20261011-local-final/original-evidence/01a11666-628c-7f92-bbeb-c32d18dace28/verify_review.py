"""Finite validation of locked evidence and C coverage. Never mutates upstream files."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
TASK = '01a11666-628c-7f92-bbeb-c32d18dace28'
PTASK = '01a11647-9138-7592-b036-506a981d0130'
PHASH = '65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE'
PAYLOAD = ['counter-review.md', 'delta-review.json', 'use-review.json']
FILES = PAYLOAD + ['handoff.md', 'source-reading.json', 'input-manifest.json',
                   'identity-evidence.json', 'prepare_review.py', 'verify_review.py', 'qa-report.json']

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def sha(p):
    return digest(p.read_bytes())

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def write(name, obj):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; no writes'
    path = (JOB / name).resolve()
    assert path.parent == JOB
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def validate():
    assert sha(P / 'handoff-locks.json') == PHASH
    ph = read(P / 'handoff-locks.json')
    assert ph['frozen'] and ph['producer_task_id'] == PTASK
    assert sha(P / 'producer.md') == '915C502C9E8E70225132C2631DBB4068226D4EBA23A38AF65082933E5EDA1FF0'
    assert sha(P / 'exact-deltas.json') == 'DA8DEDE82A88FAAA16F11BFA675F3EFA6B7E8D6839B12DB16D8EEC54E2AE3D7E'
    identity = read(JOB / 'identity-evidence.json')
    line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    pline = (P / 'stdout.jsonl').read_bytes().splitlines()[0]
    assert json.loads(line) == identity['event'] == {'type': 'thread.started', 'thread_id': TASK}
    assert json.loads(pline) == identity['producer_event'] == {'type': 'thread.started', 'thread_id': PTASK}
    assert digest(line) == identity['line_sha256_without_line_ending']
    assert digest(pline) == identity['producer_first_line_sha256_without_line_ending']
    assert TASK != PTASK
    manifest = read(JOB / 'input-manifest.json')
    for x in manifest['inputs']:
        assert sha(ROOT / x['path']) == x['sha256'], ('changed input', x['path'])
    for x in ph['inputs'] + ph['outputs']:
        assert sha(ROOT / x['path']) == x['sha256'], ('producer lock', x['path'])
    cg = read(ROOT / 'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/handoff-locks.json')
    assert cg['frozen'] and cg['status'] == 'completed'
    assert cg['reviewed_handoff_sha256'] == 'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3'
    snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['source_critical_sha256'] == ph['source_binding']['critical']
    assert snapshot['chinese_projection_sha256'] == ph['source_binding']['chinese_projection_inherited']
    e = read(JOB / 'source-reading.json')
    original = read(P / 'source-evidence.json')
    selected = {x['anchor']: x for x in e['paragraphs']}
    assert len(selected) == len(e['paragraphs']) == 242
    paras = [json.loads(l) for l in (ROOT / 'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    byid = {x['paragraph_id']: x for x in paras}
    cl = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    prev = 0
    for a, x in selected.items():
        p = byid[a]
        assert p['zh_critical'] == x['text'] == cl[x['generated_critical_line'] - 1]
        assert x['generated_critical_line'] > prev
        prev = x['generated_critical_line']
        assert p['source_line'] == x['baseline_source_line']
        assert p['critical_sha256'] == x['critical_sha256'] == digest(x['text'].encode('utf-8'))
    for x in original['paragraphs']:
        assert selected[x['anchor']]['text'] == x['text']
        assert selected[x['anchor']]['critical_sha256'] == x['critical_sha256']
    hits = [x['paragraph_id'] for x in paras if '逆行者' in x['zh_critical']]
    occurrences = sum(x['zh_critical'].count('逆行者') for x in paras)
    assert hits == e['literal_hit_anchors'] == original['literal_hit_anchors'] and len(hits) == 23
    assert occurrences == e['literal_occurrences'] == 24
    pu = read(P / 'usage-map.json')
    cu = read(JOB / 'use-review.json')
    assert cu['reviewed_usage_map_sha256'] == sha(P / 'usage-map.json')
    assert len(cu['source_uses']) == 23 and len(cu['local_contexts']) == 7
    assert [x['anchor'] for x in cu['source_uses']] == hits
    for c, p in zip(cu['source_uses'], pu['source_uses']):
        assert c['reviewed_producer_row'] == p
        assert c['reviewed_english_fragment'] == p['english_fragment']
        assert p['zh'] == selected[p['anchor']]['text']
        assert p['source_sha256'] == selected[p['anchor']]['critical_sha256']
        assert c['reasoning']
    for c, p in zip(cu['local_contexts'], pu['local_contexts']):
        assert c['reviewed_producer_context'] == p
        assert set(p['anchors']) <= set(selected)
        assert c['reasoning']
    assert [x['use_id'] for x in cu['source_uses'] if x['issues']] == ['U07', 'U22']
    pd = read(P / 'exact-deltas.json')['deltas']
    cd = read(JOB / 'delta-review.json')
    assert cd['reviewed_exact_deltas_sha256'] == sha(P / 'exact-deltas.json')
    assert len(cd['deltas']) == 6
    checks = []
    for c, p in zip(cd['deltas'], pd):
        assert c['reviewed_exact_producer_delta'] == p
        f = ROOT / p['input_path']
        b = f.read_bytes()
        s = b.decode('utf-8-sig')
        assert digest(b) == p['input_sha256']
        assert s.splitlines()[p['line'] - 1] == p['before_line']
        assert s.count(p['before']) == 1
        assert p['before_line'].replace(p['before'], p['after'], 1) == p['after_line']
        at = s.index(p['before'])
        after = s[:at] + p['after'] + s[at + len(p['before']):]
        assert after[:at] == s[:at]
        assert after[at + len(p['after']):] == s[at + len(p['before']):]
        assert f.read_bytes() == b
        assert set(p['anchors']) <= set(selected)
        checks.append({'delta_id': p['delta_id'], 'exact_before_unique': True,
                       'only_declared_span_changed_in_memory': True, 'input_unchanged': True,
                       'counter_disposition': c['counter_disposition']})
    assert [x['delta_id'] for x in cd['deltas'] if x['issues']] == ['D1']
    review = (JOB / 'counter-review.md').read_text(encoding='utf-8')
    for token in [TASK, PTASK, PHASH, 'R1', 'R2', '242', 'Counterwalking Art']:
        assert token in review
    if (JOB / 'handoff-locks.json').exists():
        lock = read(JOB / 'handoff-locks.json')
        assert lock['counter_task_id'] == TASK and lock['frozen']
        for x in lock['outputs']:
            assert sha(ROOT / x['path']) == x['sha256'], ('frozen output changed', x['path'])
    return {'checked_at': datetime.now(timezone.utc).isoformat(),
            'status': 'finite-read-only-checks-passed', 'counter_task_id': TASK,
            'producer_handoff_sha256': PHASH, 'input_files_verified_unchanged': len(manifest['inputs']),
            'producer_declared_inputs_verified': len(ph['inputs']),
            'producer_outputs_verified': len(ph['outputs']),
            'distinct_real_first_thread_started_events_verified': True,
            'source_paragraphs_verified': 242, 'producer_paragraphs_verified': 167,
            'added_read_paragraphs': 75, 'literal_paragraphs': 23, 'literal_occurrences': 24,
            'context_groups': 7, 'source_line_note': 'baseline source_line is not generated physical line; separate ordered matching used',
            'deltas': checks, 'cg_reviewed_bz_binding_verified': True,
            'formal_pipeline_run': False, 'formal_subject_signed': False,
            'formal_receipt_written': False, 'accepted': False,
            'limitations': 'Checks only identity, hashes, anchors, bytes and review coverage; no automated literary verdict; no whole-book negative review.'}

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--freeze', action='store_true')
    args = ap.parse_args()
    if args.freeze:
        assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
    report = validate()
    if args.check:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    write('qa-report.json', report)
    inputs = read(JOB / 'input-manifest.json')['inputs']
    outputs = [{'path': (JOB / n).relative_to(ROOT).as_posix(), 'sha256': sha(JOB / n),
                'bytes': (JOB / n).stat().st_size} for n in FILES]
    ph = read(P / 'handoff-locks.json')
    lock = {
        'artifact_type': 'bounded-independent-bilingual-counter-handoff',
        'counter_task_id': TASK, 'role': 'counter-reviewer', 'stage': 'M3',
        'status': 'completed', 'recommendation': 'limited-rework-of-two-english-use-fragments',
        'frozen': True, 'accepted': False, 'frozen_at': datetime.now(timezone.utc).isoformat(),
        'scope_ids': ['NOM-003004', 'NOM-003003', 'NOM-002469'],
        'scope_limit': '2469 already-adjudicated person root is inherited interface, not a fresh whole-person-package review',
        'reviewed_producer_task_id': PTASK,
        'reviewed_handoff_path': (P / 'handoff-locks.json').relative_to(ROOT).as_posix(),
        'reviewed_handoff_sha256': PHASH,
        'reviewed_producer_sha256': sha(P / 'producer.md'),
        'reviewed_exact_deltas_sha256': sha(P / 'exact-deltas.json'),
        'reviewed_usage_map_sha256': sha(P / 'usage-map.json'),
        'identity_evidence': read(JOB / 'identity-evidence.json'),
        'source_binding': ph['source_binding'],
        'canonical_input_manifest': {'path': (JOB / 'input-manifest.json').relative_to(ROOT).as_posix(),
                                     'sha256': sha(JOB / 'input-manifest.json')},
        'inputs': [{'path': x['path'], 'sha256': x['sha256']} for x in inputs],
        'outputs': outputs, 'payload_files': PAYLOAD,
        'supported_designs': ['Counterwalker bead', 'Counterwalking Art', 'the Counterwalker art',
                              "Summon the Counterwalkers' art of reckoning heaven and earth!"],
        'delta_dispositions': {'D1': 'support-name-and-routes-revise-example-R2',
                               'D2': 'support-with-stated-scope', 'D3': 'support-with-stated-scope',
                               'D4': 'support-with-stated-scope', 'D5': 'support-with-stated-scope',
                               'D6': 'support-with-stated-scope'},
        'issues': [
            {'issue_id': 'R1', 'anchor': 'SU-001183-P0043', 'carrier': 'usage-map.source_uses U07',
             'reason': 'Type recognition rendered as identity of previously used beads.'},
            {'issue_id': 'R2', 'anchor': 'SU-001253-P0001',
             'carriers': ['exact-deltas D1 after/after_line', 'usage-map.source_uses U22', 'producer.md same example'],
             'reason': 'calculate a chance of survival shifts the search for a viable future toward numerical probability.'}],
        'formal_subject_signed': False, 'formal_receipt_written': False,
        'external_access_by_this_C': False,
        'required_next': 'Eligible real distinct A explicitly disposes locked P/C findings; any reworded English requires actual successor P and independent review. Main alone installs and writes receipts.',
        'self_hash': 'Not embedded; reported only after actual lock bytes exist. No future-byte signature.'}
    write('handoff-locks.json', lock)
    # Post-freeze operations below are read-only; no further files are changed.
    for x in outputs:
        assert sha(ROOT / x['path']) == x['sha256']
    print(json.dumps({'status': 'frozen-counter-review-not-accepted', 'counter_task_id': TASK,
                      'handoff_sha256': sha(JOB / 'handoff-locks.json'),
                      'counter_review_sha256': sha(JOB / 'counter-review.md'),
                      'inputs': len(inputs), 'outputs': len(outputs), 'issues': ['R1', 'R2']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
