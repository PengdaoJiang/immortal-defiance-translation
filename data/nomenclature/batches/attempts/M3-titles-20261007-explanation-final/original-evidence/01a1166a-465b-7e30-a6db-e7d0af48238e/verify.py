"""Read-only finite QA of a five-field literary overlay; emits JSON on stdout.

This neither calls prior producers' scripts nor changes any input/candidate.
It is not the repository's M3 acceptance validator.
"""
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def locate(data, pointer):
    parts = pointer.lstrip('/').split('/')
    for part in parts[:-1]:
        data = data[int(part)] if isinstance(data, list) else data[part]
    key = int(parts[-1]) if isinstance(data, list) else parts[-1]
    return data, key


def differences(before, after, pointer=''):
    if type(before) is not type(after):
        return [pointer]
    if isinstance(before, dict):
        if before.keys() != after.keys():
            return [pointer]
        return [item for k in before for item in differences(before[k], after[k], pointer + '/' + k)]
    if isinstance(before, list):
        if len(before) != len(after):
            return [pointer]
        return [item for i, (a, b) in enumerate(zip(before, after))
                for item in differences(a, b, pointer + '/' + str(i))]
    return [] if before == after else [pointer]


def token_spans(text, token):
    result, offset = [], 0
    while (start := text.find(token, offset)) >= 0:
        result.append([start, start + len(token)])
        offset = start + len(token)
    return result


def run():
    checks = []

    def check(name, condition):
        checks.append({'check': name, 'passed': bool(condition)})

    locks = read_json(JOB / 'input-locks.json')
    overlay = read_json(JOB / 'precise-delta.json')
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        event = json.loads(stream.readline())
    check('identity equals actual first thread.started',
          event.get('type') == 'thread.started' and event == locks['identity_event']
          and event['thread_id'] == overlay['producer_task_id'] == locks['producer_task_id'])
    check('new producer distinct from old P and C',
          event['thread_id'] not in {overlay['parent_producer']['task_id'], overlay['parent_review']['task_id']})
    for entry in locks['inputs']:
        data = (ROOT / entry['path']).read_bytes()
        check('unchanged input bytes: ' + entry['path'],
              digest(data) == entry['sha256'] and len(data) == entry['bytes'])
    source_bytes = (ROOT / 'build/zh-critical.txt').read_bytes()
    snapshot_bytes = (ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes()
    snapshot = json.loads(snapshot_bytes)
    binding = locks['current_binding']
    check('B571 current source', digest(source_bytes) == binding['zh_critical_sha256'])
    check('D82B current M2 snapshot', digest(snapshot_bytes) == binding['m2_snapshot_sha256'])
    check('F0CA existing snapshot field only', snapshot['chinese_projection_sha256'] == binding['chinese_projection_sha256'])
    check('snapshot source binding', snapshot['source_critical_sha256'] == binding['zh_critical_sha256'])
    check('overlay preserves source bindings', overlay['current_binding'] == binding)

    expected = ['/form_completions/0/reason', '/exact_use_priorities/16/reason',
                '/exact_use_priorities/17/reason', '/exact_use_priorities/18/reason', '/operations/21/new']
    parent = overlay['parent_producer']['payload']
    base_bytes = (ROOT / parent['path']).read_bytes()
    check('parent payload hash', digest(base_bytes) == parent['sha256'])
    original = json.loads(base_bytes)
    combined = copy.deepcopy(original)
    operations = overlay['operations']
    check('only the five authorized pointers', [x['json_pointer'] for x in operations] == expected)
    finding_path = overlay['parent_review']['findings']['path']
    findings = read_json(ROOT / finding_path)
    old_by_pointer = {c['json_pointer']: c for f in findings['findings'] for c in f['corrections']}
    for op in operations:
        pointer = op['json_pointer']
        container, key = locate(combined, pointer)
        check('old matches actual BX field: ' + pointer, container[key] == op['old'])
        check('target hash/path: ' + pointer,
              op['path'] == parent['path'] and op['expected_file_sha256'] == parent['sha256'])
        check('old matches locked C finding: ' + pointer,
              op['old'] == old_by_pointer[pointer]['reviewed_value'])
        check('real new string: ' + pointer, isinstance(op['new'], str) and op['new'] != op['old'])
        if container[key] == op['old']:
            container[key] = op['new']
    actual_diff = differences(original, combined)
    check('in-memory combination differs in exactly five fields', set(actual_diff) == set(expected) and len(actual_diff) == 5)
    for key in original:
        if key not in {'operations', 'form_completions', 'exact_use_priorities'}:
            check('unchanged whole top-level field: ' + key, original[key] == combined[key])
    for section, indices, mutable_key in (
            ('operations', {21}, 'new'), ('form_completions', {0}, 'reason'),
            ('exact_use_priorities', {16, 17, 18}, 'reason')):
        for i in indices:
            check('all neighboring fields unchanged: %s[%s]' % (section, i),
                  {k: v for k, v in original[section][i].items() if k != mutable_key}
                  == {k: v for k, v in combined[section][i].items() if k != mutable_key})
    e5 = operations[4]
    check('F02 changes the single explanatory phrase only',
          e5['new'] == e5['old'].replace('不机械升回Grand', '不机械补成Great Heavenly Venerable')
          and e5['old'].count('不机械升回Grand') == 1)
    check('F02 main and short forms remain selected',
          e5['new'].split('|')[:3] == e5['old'].split('|')[:3]
          and '`the Jigu Great Heavenly Venerable`' in e5['new']
          and '`Dao Venerable of Jigu`' in e5['new'])
    provenance = overlay['downstream_line_provenance']
    original_line = (ROOT / provenance['origin_file']['path']).read_text(encoding='utf-8-sig').splitlines()[337]
    check('AY line 338, exact old text and line hash',
          original_line == provenance['original_AY_line'] == original['operations'][21]['old']
          and digest(original_line.encode('utf-8')) == provenance['selector']['line_sha256']
          and provenance['selector']['line_1_based'] == 338)
    check('F02 nested successor is explicit',
          provenance['BX_proposed_line_before_this_overlay'] == e5['old']
          and provenance['after_this_overlay'] == e5['new'])
    for i in range(4):
        check('F01 retains opening scope: E%02d' % (i + 1),
              operations[i]['new'].startswith('保仙罡地理限定与集合，不补Venerables；'))

    evidence = [json.loads(line) for line in (JOB / 'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    evidence_map = {x['anchor']: x for x in evidence}
    check('49 unique actually read paragraphs', len(evidence) == len(evidence_map) == 49)
    source_lines = set(source_bytes.decode('utf-8-sig').splitlines())
    authoritative = {}
    exact_nine = []
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if row['paragraph_id'] in evidence_map:
                authoritative[row['paragraph_id']] = row
            if '仙罡九阳' in row['zh_critical']:
                exact_nine.append(row['paragraph_id'])
    for anchor, row in evidence_map.items():
        text = row['zh_critical']
        check('source text and hash: ' + anchor,
              anchor in authoritative and text == authoritative[anchor]['zh_critical']
              and digest(text.encode('utf-8')) == row['paragraph_sha256'] == authoritative[anchor]['critical_sha256']
              and text in source_lines and row['source_file_sha256'] == binding['zh_critical_sha256'])
        check('literal span metadata: ' + anchor,
              row['full_place_name_spans_0_based'] == token_spans(text, '仙罡大陆')
              and row['nine_suns_spans_0_based'] == token_spans(text, '仙罡九阳')
              and row['jigu_great_title_spans_0_based'] == token_spans(text, '极古大天尊')
              and row['jigu_dao_title_spans_0_based'] == token_spans(text, '极古道尊'))
    check('all three exact 仙罡九阳 anchors accounted for',
          exact_nine == ['SU-001652-P0042', 'SU-001763-P0049', 'SU-001999-P0020'])
    for i in (16, 17, 18):
        use = original['exact_use_priorities'][i]
        row = evidence_map[use['anchor']]
        start, end = use['span_0_based']
        check('unchanged selected use and source span: ' + use['anchor'],
              use['new'] == 'the Nine Suns of the Immortal Astral Continent'
              and row['zh_critical'][start:end] == use['surface'] == '仙罡九阳'
              and row['paragraph_sha256'] == use['source_sha256'])
    r39, r40, r42 = [evidence_map['SU-001652-P00' + str(i)] for i in (39, 40, 42)]
    check('1652 full-place-name locations',
          len(r39['full_place_name_spans_0_based']) == 3
          and len(r40['full_place_name_spans_0_based']) == 1
          and len(r42['full_place_name_spans_0_based']) == 2
          and all(s[0] >= r42['nine_suns_spans_0_based'][0][1] for s in r42['full_place_name_spans_0_based']))
    check('1763/1999 anchor paragraphs contain no full place name',
          not evidence_map['SU-001763-P0049']['full_place_name_spans_0_based']
          and not evidence_map['SU-001999-P0020']['full_place_name_spans_0_based'])
    check('2075 exact Dao title span', evidence_map['SU-002075-P0012']['jigu_dao_title_spans_0_based'] == [[21, 25]])
    for f in findings['findings']:
        for row in f.get('evidence', []):
            actual = evidence_map[row['anchor']]
            check('inherited C evidence matches current source: ' + row['anchor'],
                  row['zh_critical'] == actual['zh_critical'] and row['paragraph_sha256'] == actual['paragraph_sha256'])
    failures = [c['check'] for c in checks if not c['passed']]
    return {
        'producer_task_id': overlay['producer_task_id'], 'stage': 'M3',
        'checked_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'mode': 'read-only input checks; five-field combination held in memory only',
        'check_count': len(checks), 'failure_count': len(failures), 'failures': failures,
        'observed_changed_json_pointers': actual_diff,
        'actually_read_paragraph_count': len(evidence), 'locked_input_files': len(locks['inputs']),
        'scope_limit': 'Not independent literary C/A, complete 54-operation validation, formal subject or PROJECT QA; F0CA checked as existing snapshot binding only.',
        'checks': checks,
    }


if __name__ == '__main__':
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result['failure_count'] else 0)
