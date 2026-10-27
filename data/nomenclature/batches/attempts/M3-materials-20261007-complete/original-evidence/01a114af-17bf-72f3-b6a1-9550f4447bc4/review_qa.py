"""Finite package checks. No literary judgment is generated. All writes stay in this job."""
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01'
C_ID = '01a114af-17bf-72f3-b6a1-9550f4447bc4'
P_ID = '01a11480-8322-7002-baa8-c97771439947'
EXPECTED_P_LOCK = '38AF803A37C10FFA89A342E5C05DE79AB535C5F913DDCC3C6E845C4DF1B442ED'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def save(name, obj):
    path = JOB / name
    assert path.parent == JOB
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def first_event(directory):
    with (directory / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        raw = f.readline().rstrip('\r\n')
    event = json.loads(raw)
    assert event['type'] == 'thread.started'
    return {'relative_host_path': str((directory / 'stdout.jsonl').relative_to(ROOT)).replace('\\', '/'),
            'record_position': 1, 'event': event,
            'event_utf8_no_newline_sha256': hashlib.sha256(raw.encode('utf-8')).hexdigest().upper(),
            'whole_host_file_locked': False}

FILES = ['candidate-paragraphs.jsonl', 'supplement-paragraphs.jsonl', 'sparse-context.jsonl',
         'additional-shortforms.jsonl', 'component-variants.jsonl', 'fluid-context.jsonl',
         'possessive-variants.jsonl']
# These ranges record actual complete displays read by C, not search hits inferred to be read.
SOURCE_RANGES = '''19:17-28 52:1-27 481:1-18 2003:1-8 2052:1-7
811:8-61 1158:26-51 1159:54-60 1119:40-56 1120:1-18 1145:9-26
1247:1-37 1248:1-25 1309:19-28 128:1-22 130:1-10 130:22-41
1361:38-49 1362:1-13 1962:18-26 19:9-12 20:1-3
1758:31-52 953:1-35 954:1-43 1119:1-20 1118:40-50'''.split()

def prepare():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen package: no writes permitted'
    assert sha(P / 'handoff-locks.json') == EXPECTED_P_LOCK
    h = read(P / 'handoff-locks.json')
    input_checks = []
    for kind, base in [('inputs', ROOT), ('outputs', P)]:
        for entry in h[kind]:
            actual = sha(base / entry['path'])
            input_checks.append({'kind': kind, 'path': str((base / entry['path']).relative_to(ROOT)).replace('\\', '/'),
                                 'expected': entry['sha256'], 'actual': actual, 'match': actual == entry['sha256']})
    assert all(c['match'] for c in input_checks)
    pe, ce = first_event(P), first_event(JOB)
    assert pe['event']['thread_id'] == P_ID and ce['event']['thread_id'] == C_ID and P_ID != C_ID
    paras = {x['paragraph_id']: x['zh_critical'] for x in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
    paras.update({x['source_unit_id'] + '#heading': x['heading_critical'] for x in rows(ROOT / 'build/manifests/source-units.jsonl')})
    paras.update({x['paragraph_id']: x['zh_critical'] for x in rows(ROOT / 'build/manifests/paratext.jsonl')})
    file_rows = {name: rows(P / name) for name in FILES}
    mismatch = [{'file': name, 'anchor': x['anchor']} for name, rs in file_rows.items() for x in rs if paras.get(x['anchor']) != x['text']]
    assert not mismatch, mismatch
    with (P / 'item-use-index.tsv').open(encoding='utf-8-sig', newline='') as f:
        index = list(csv.DictReader(f, delimiter='\t'))
    low = {x['item_id'] for x in index if int(x['literal_candidate_paragraph_count_NOT_net_uses']) <= 3}
    named_read = {'NOM-001525', 'NOM-000281', 'NOM-000453'}
    primary = [x for x in file_rows[FILES[0]] if any((low | named_read).intersection(hit['item_ids']) for hit in x['hits'])]
    actual = {}
    def mark(anchor, reason):
        assert anchor in paras, anchor
        actual.setdefault(anchor, []).append(reason)
    for name in FILES[1:]:
        for x in file_rows[name]:
            mark(x['anchor'], name + ':all_rows')
    for x in primary:
        mark(x['anchor'], 'primary_full_read:all_low_frequency_or_1525_281_453')
    for spec in SOURCE_RANGES:
        unit, span = spec.split(':')
        start, end = map(int, span.split('-'))
        for n in range(start, end + 1):
            mark(f'SU-{int(unit):06d}-P{n:04d}', 'source_display:' + spec)
    all_p = {x['anchor'] for rs in file_rows.values() for x in rs}
    own_p = set(actual) & all_p
    expected_ids = {x['item_id'] for x in read(P / 'inputs.json')['items']}
    with (JOB / 'item-opinions.tsv').open(encoding='utf-8-sig', newline='') as f:
        opinions = list(csv.DictReader(f, delimiter='\t'))
    assert len(opinions) == 146 and {x['item_id'] for x in opinions} == expected_ids
    assert all(x['意见'] and x['理由与限度'] for x in opinions)
    scope = {
        'task_id': C_ID, 'statement': 'Manual actual-read scope, encoded after reading; not machine literary judgment or new acceptance gate.',
        'effective_representation': 'All choices146 + all usage-map + all9forms + all active alternatives/constructions; history provisional choices excluded.',
        'current_chinese': 'All146 item notes and selected required_claim_ids in P inputs; not all historical origins or excluded claims.',
        'supplement_files_read_in_full': [{'path': n, 'rows': len(file_rows[n]), 'sha256': sha(P / n)} for n in FILES[1:]],
        'primary_direct_read': {'low_frequency_items': len(low), 'low_frequency_primary_rows': 101,
                                'additional_all_literal_use_items': sorted(named_read)},
        'source_ranges_actually_displayed_and_read': SOURCE_RANGES,
        'newly_read_distinct_original_anchors': len(actual),
        'newly_read_within_p_seven_file_anchors': len(own_p),
        'newly_read_outside_p_seven_file_anchors': len(set(actual) - all_p),
        'p_seven_file_unique_anchors_not_reread_by_c': len(all_p - set(actual)),
        'inherited_scope': 'Remaining primary source context inherits P locked reading with C review of its full effective English representation and limits; no claim C reread all2973.',
        'anchors': [{'anchor': a, 'display_reasons': reasons, 'zh_critical_utf8_sha256': hashlib.sha256(paras[a].encode('utf-8')).hexdigest().upper()} for a, reasons in sorted(actual.items())]
    }
    save('readback-scope.json', scope)
    qa = {'status': 'mechanical_checks_pass_not_literary_acceptance', 'producer_identity': pe, 'counter_identity': ce,
          'producer_manifest_sha256': EXPECTED_P_LOCK, 'producer_declared_file_checks': input_checks,
          'source_text_comparisons': {'rows': sum(map(len, file_rows.values())), 'unique_anchors': len(all_p),
                                      'heading_rows': sum(x['anchor'].endswith('#heading') for rs in file_rows.values() for x in rs), 'mismatches': mismatch},
          'item_opinions_rows': len(opinions), 'scope_item_ids_equal': True, 'form_ids': h['subject']['form_ids'],
          'C_new_read_anchors': len(actual), 'future_projection_reviewed': False,
          'did_not_run': 'unchanged full M2/full M3 transaction or modified validator', 'no_formal_acceptance': True}
    save('qa.json', qa)
    print(json.dumps({k: v for k, v in scope.items() if k not in ['anchors', 'supplement_files_read_in_full']}, ensure_ascii=False, indent=2))

def freeze():
    assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
    qa = read(JOB / 'qa.json')
    for x in qa['producer_declared_file_checks']:
        assert sha(ROOT / x['path']) == x['expected'], x['path']
    p_names = ['handoff-locks.json', 'handoff.md', 'input-locks.json', 'inputs.json', 'choices.md', 'usage-map.md',
               'item-use-index.tsv', 'n2-sources.md', 'qa.md', 'materials-draft.md'] + FILES
    root_names = ['AGENTS.md', 'docs/workflow/nomenclature-research.md', 'data/nomenclature/schema.md',
                  'data/governance/schema.md', 'data/cli-construction/m3-materials-complete-producer-20261007.txt',
                  'data/nomenclature/items.tsv', 'data/nomenclature/forms.tsv',
                  'data/editorial/m2-chinese-nomenclature-snapshot.json', 'build/manifests/paragraphs.jsonl',
                  'build/manifests/source-units.jsonl', 'build/manifests/paratext.jsonl', 'build/zh-critical.txt',
                  'data/nomenclature/discovery/r1-20261004-bounded-exclusions.adjudication.md',
                  'data/nomenclature/discovery/r1-20261004-bounded-exclusions.counter-review.md',
                  'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.successor.md',
                  'build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md',
                  'data/nomenclature/discovery/r1-20261004-five-local-gaps.adjudication.md',
                  'data/nomenclature/discovery/r1-20261004-religious-remaining.adjudication.md',
                  'data/nomenclature/discovery/r1-20261004-religious-remaining.counter-review.md',
                  'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/handoff-locks.json',
                  'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/representation.md',
                  'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/item-choices.jsonl']
    paths = [P / n for n in p_names] + [ROOT / n for n in root_names]
    for path in paths:
        assert path.is_file(), path
    outputs = ['counter-review.md', 'item-opinions.tsv', 'n2-review.md', 'readback-scope.json',
               'qa.json', 'mechanical-audit.json', 'audit.py', 'review_qa.py']
    body = {
        'task_id': C_ID, 'role': 'independent_bilingual_counter_review',
        'identity_event': first_event(JOB), 'producer_identity_event': first_event(P),
        'status': 'frozen_complete_internal_counter_review_not_accepted',
        'recommendation': 'local_rework_required_before_adoption',
        'frozen_at_utc': datetime.now(timezone.utc).isoformat(),
        'subject': {'producer_task_id': P_ID, 'producer_manifest_sha256': EXPECTED_P_LOCK,
                    'actual_representation': ['choices.md', 'usage-map.md', 'n2-sources.md'],
                    'item_ids': read(P / 'handoff-locks.json')['subject']['item_ids'],
                    'form_ids': qa['form_ids'], 'excluded_item': 'NOM-001094',
                    'formal_governance_subject_id': None, 'formal_acceptance_claimed': False},
        'source_binding': read(P / 'handoff-locks.json')['source_binding'],
        'inputs': [{'path': str(p.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(p)} for p in paths],
        'input_read_limits': 'counter-review.md and readback-scope.json specify actual substantive scope. Whole-file hash is integrity only; historical chains read only relevant sections. P52 input /19 output checks in qa.json do not assert reading old-M3 conclusions.',
        'external_snapshot_inputs': [
            {'path': 'gia-fa89.pdf', 'sha256': sha(JOB / 'gia-fa89.pdf'),
             'url': 'https://www.gia.edu/dam/jcr:941ba01c-f6e9-4f3c-87a2-1e5a8fceee98/FA89.pdf',
             'access_date': '2026-10-07', 'read_scope': 'print168 / PDF43 only; downloaded full68-page file is not full reading'},
            {'path': 'gia-p168.png', 'sha256': sha(JOB / 'gia-p168.png'), 'derived_from': 'gia-fa89.pdf',
             'read_scope': 'print168 visual verification'}],
        'external_web_access': 'n2-review.md gives URLs, access date and exact limits; no invented webpage content hashes.',
        'outputs': [{'path': n, 'sha256': sha(JOB / n)} for n in outputs],
        'adjudicator_task_id': None, 'counter_review_does_not_sign_adjudication': True,
        'future_projection_presigned': False, 'required_next_step': 'P local successor response/rework, applicable independent actual-representation check, distinct eligible A; existing full M3 contract unchanged.',
        'host_files_not_locked_or_modified': ['prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'],
        'stop': 'Freeze is complete; no subsequent mutation of this package.'}
    save('handoff-locks.json', body)
    print(json.dumps({'handoff_locks_sha256': sha(JOB / 'handoff-locks.json'), 'outputs': len(outputs), 'inputs': len(paths)}, ensure_ascii=False))

def check():
    h = read(JOB / 'handoff-locks.json')
    for kind, base in [('inputs', ROOT), ('outputs', JOB), ('external_snapshot_inputs', JOB)]:
        for entry in h[kind]:
            assert sha(base / entry['path']) == entry['sha256'], entry['path']
    assert first_event(JOB)['event']['thread_id'] == C_ID
    print('Frozen package hashes verified. Internal C only; local rework remains.')

if __name__ == '__main__':
    {'prepare': prepare, 'freeze': freeze, 'check': check}[sys.argv[1]]()
