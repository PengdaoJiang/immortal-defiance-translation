"""Read-only checks of this proposed handoff; never installs or edits any input."""
import csv
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def main():
    manifest = read_json(JOB / 'input-locks.json')
    inputs = manifest['inputs'] + manifest['protected_interface_authorities']
    for item in inputs:
        raw = (ROOT / item['path']).read_bytes()
        check(sha(raw) == item['sha256'], 'input drift: ' + item['path'])
        check(len(raw) == item['bytes'], 'input size: ' + item['path'])
    for path, digest in manifest['expected_task_locks'].items():
        check(sha((ROOT / path).read_bytes()) == digest, 'task lock: ' + path)
    evidence = manifest['identity_evidence']
    with (ROOT / evidence['path']).open('rb') as stream:
        first = stream.readline()
    check(sha(first) == evidence['first_line_sha256'], 'identity event bytes')
    check(json.loads(first) == evidence['event'], 'identity event')
    check(evidence['event']['type'] == 'thread.started', 'identity type')
    task_id = evidence['event']['thread_id']

    cn = read_json(JOB / 'chinese-successor.json')
    en = read_json(JOB / 'english-span-successor.json')
    check(cn['生产任务'] == en['producer_task_id'] == task_id, 'producer identity')
    cultural = en['authority']['cultural']
    check(len({cultural['P'], cultural['C'], cultural['A'], task_id}) == 4,
          'new P distinct from inherited cultural chain')
    check(task_id != en['authority']['techniques']['A'], 'distinct from delegated A')

    table_cache = {}
    for x in cn['条目说明候选'] + cn['来源挂接候选']:
        loc = x['原稿位置']
        path = ROOT / loc['path']
        raw = path.read_bytes()
        line = raw.decode('utf-8-sig').splitlines()[loc['line_1based'] - 1]
        check(sha(raw) == loc['file_sha256'], 'Chinese file lock')
        check(sha(line.encode('utf-8')) == loc['row_sha256'], 'Chinese row lock')
        if str(path) not in table_cache:
            with path.open(encoding='utf-8-sig', newline='') as stream:
                table_cache[str(path)] = list(csv.DictReader(stream, delimiter='\t'))
        rows = table_cache[str(path)]
        if '字段' in x:
            row = next(y for y in rows if y['item_id'] == x['对象'])
            check(row[x['字段']] == x['完整旧值'], 'old notes exact')
            check({k: v for k, v in row.items() if k != x['字段']} == x['原条其余字段'],
                  'item fields preserved')
            check(x['完整新值'] != x['完整旧值'], 'notes changed')
        else:
            old = x['原记录']
            row = next(y for y in rows if y['claim_id'] == old['claim_id'])
            check(row == old, 'origin provenance preserved')
            check(set(x['文学字段完整候选']) == {'claim_text', 'locator', 'evidence_excerpt_or_fact'},
                  'no source lifecycle/receipt overwrite')
            for field, change in x['文学字段完整候选'].items():
                check(change['旧值'] == row[field], 'origin old field exact')

    inventory_path = ROOT / 'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/shared-root-spans.tsv'
    with inventory_path.open(encoding='utf-8-sig', newline='') as stream:
        inventory = list(csv.DictReader(stream, delimiter='\t'))
    check(len(inventory) == len(en['operations']) == 26, 'inventory coverage')
    for number, (old, op) in enumerate(zip(inventory, en['operations']), 2):
        check(op['source_inventory_row_1based'] == number, 'inventory row identity')
        check((op['input_path'], op['input_sha256'], op['line_1based'], op['original_span']) ==
              (old['path'], old['input_sha256'], int(old['line_1based']), old['exact_span']),
              'inventory binding')
        raw = (ROOT / op['input_path']).read_bytes()
        line = raw.decode('utf-8-sig').splitlines()[op['line_1based'] - 1]
        check(sha(raw) == op['input_sha256'], 'span input lock')
        check(line.count(op['original_span']) == op['expected_occurrences'], 'unique original span')
        start = op['original_span_start_byte_0based']
        check(raw[start:start + op['original_span_length_bytes']] == op['original_span'].encode('utf-8'),
              'exact byte slice')
        check(sha(line.encode('utf-8')) == op['original_line_sha256'], 'original line hash')
        for field in ['original_span', 'old_span', 'new_span']:
            check(sha(op[field].encode('utf-8')) == op[field + '_sha256'], field + ' hash')

    upstream = {x['operation_id']: x for x in en['upstream_same_line_overlays']}
    operations = {x['operation_id']: x for x in en['operations']}
    delta = read_json(ROOT / 'data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json')
    actual = {x['operation_id']: x for x in delta['operations']}
    for key, x in upstream.items():
        check((x['old_span'], x['new_span']) == (actual[key]['old'], actual[key]['new']),
              'inherited delta ' + key)
        check(sha((ROOT / x['authority']).read_bytes()) == x['authority_sha256'], 'inherited A lock')
        check(sha((ROOT / x['payload']).read_bytes()) == x['payload_sha256'], 'inherited payload lock')
    for preview in en['combination_previews']:
        raw = (ROOT / preview['input_path']).read_text(encoding='utf-8-sig').splitlines()[preview['line_1based'] - 1]
        check(raw == preview['original_line'], 'preview original')
        for key in preview['upstream_same_line_operations']:
            x = upstream[key]
            check(raw.count(x['old_span']) == 1, 'upstream unique span')
            raw = raw.replace(x['old_span'], x['new_span'], 1)
        check(raw == preview['effective_before'], 'effective preview before')
        for key in preview['successor_operations']:
            x = operations[key]
            check(x['effective_line_before_new_successor'] == preview['effective_before'], 'operation base')
            check(raw.count(x['old_span']) == 1, 'effective unique span')
            raw = raw.replace(x['old_span'], x['new_span'], 1)
        check(raw == preview['combined_preview'], 'combined preview')
    check(sum(x['old_span'] != x['new_span'] for x in en['operations']) == 6, 'six changed spans')
    check(sum(x['action'] == 'inherit-confirmed-Origin-without-byte-change' for x in en['operations']) == 6,
          'six same-byte Origin interfaces')
    check(sum(x['action'] == 'retain-superseded-history-no-consumption' for x in en['operations']) == 13,
          'thirteen historical spans')
    check(en['operations'][-1]['old_span'] == en['operations'][-1]['new_span'] == 'Original Divine Way Art',
          'Original name exception')

    source = read_json(JOB / 'source-checks.json')
    actual_paragraphs = {}
    for line in (ROOT / source['paragraph_manifest']).open(encoding='utf-8'):
        p = json.loads(line)
        actual_paragraphs[p['paragraph_id']] = p
    requested = set()
    for unit, windows in source['windows'].items():
        for start, end in windows:
            requested.update(f'SU-{int(unit):06d}-P{i:04d}' for i in range(start, end + 1))
    check(requested == {p['paragraph_id'] for p in source['paragraphs']}, 'source window coverage')
    for p in source['paragraphs']:
        check(sha(actual_paragraphs[p['paragraph_id']]['zh_critical'].encode('utf-8')) == p['sha256'],
              'source paragraph lock')

    subject_path = JOB / 'subject-payload.json'
    if subject_path.exists():
        subject = read_json(subject_path)
        for x in subject['payloads']:
            check(sha((JOB / x['path']).read_bytes()) == x['sha256'], 'subject payload')
        producer_path = JOB / 'producer.md'
        if producer_path.exists():
            declaration = 'subject_sha256: ' + sha(subject_path.read_bytes())
            check(producer_path.read_text(encoding='utf-8').count(declaration) == 1, 'producer subject')
    handoff_path = JOB / 'handoff-locks.json'
    handoff_verified = False
    if handoff_path.exists():
        handoff = read_json(handoff_path)
        for x in handoff['outputs']:
            check(sha((JOB / x['path']).read_bytes()) == x['sha256'], 'handoff output ' + x['path'])
        handoff_verified = True
    return {
        'status': 'pass', 'producer_task_id': task_id, 'inputs_verified': len(inputs),
        'task_expected_locks_verified': len(manifest['expected_task_locks']),
        'Chinese_notes_candidates': len(cn['条目说明候选']),
        'Chinese_attachment_successors': len(cn['来源挂接候选']),
        'span_inventory_rows': len(inventory), 'changed_spans': 6, 'same_byte_Origin_interfaces': 6,
        'history_only_spans': 13, 'excluded_name_spans': 1,
        'composed_lines': len(en['combination_previews']), 'inherited_same_line_deltas': len(upstream),
        'source_paragraphs_verified': len(source['paragraphs']),
        'handoff_verified': handoff_verified,
        'writes_performed_by_verifier': False,
        'limit': 'Byte, identity, anchor and composition checks only; no literary acceptance or formal PROJECT QA.'
    }


if __name__ == '__main__':
    print(json.dumps(main(), ensure_ascii=False, indent=2))
