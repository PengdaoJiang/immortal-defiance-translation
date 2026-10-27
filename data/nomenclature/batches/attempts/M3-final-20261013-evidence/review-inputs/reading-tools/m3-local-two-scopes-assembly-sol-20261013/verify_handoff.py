"""Read-only, bounded byte/pointer/preservation QA of the places handoff."""
from pathlib import Path
import copy
import hashlib
import json
import sys

JOB = Path(__file__).resolve().parent
ROOT = Path('.')


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(name):
    return json.loads((JOB / name).read_text('utf-8'))


def rows(name):
    return [json.loads(x) for x in (JOB / name).read_text('utf-8').splitlines()]


def at(value, pointer):
    for part in pointer.removeprefix('/').split('/'):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def setat(value, pointer, new):
    parts = pointer.removeprefix('/').split('/')
    parent = at(value, '/' + '/'.join(parts[:-1])) if len(parts) > 1 else value
    parent[int(parts[-1]) if isinstance(parent, list) else parts[-1]] = copy.deepcopy(new)


def parse_content(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return [json.loads(x) for x in text.splitlines()]


def verify_ref(item):
    data = (ROOT / item['path']).read_bytes()
    assert sha(data) == item['sha256'], item['path']
    assert len(data) == item['bytes'], item['path']


input_lock = read('input-locks.json')
for value in input_lock['files']:
    verify_ref(value)
ops = rows('exact-operation-and-copy-map.jsonl')
assert [x['operation_1_based'] for x in ops] == list(range(1, 31))
packets = rows('current-record-packets.jsonl')
assert len(packets) == 12
seen = []
embedded_count = 0
for packet in packets:
    old = packet['full_locked_record']
    proposed = packet['proposed_current_record']
    assert json.loads(packet['locked_record_line_utf8']) == old
    assert sha(packet['locked_record_line_utf8'].encode('utf-8')) == packet['record_line_sha256']
    back = copy.deepcopy(proposed)
    embedded_old = parse_content(old['content_utf8_exact']) if 'current_content_utf8' in proposed else None
    embedded_back = parse_content(proposed['current_content_utf8']) if embedded_old is not None else None
    for number in reversed(packet['operation_numbers']):
        item = ops[number - 1]['locked_P_operation']
        seen.append(number)
        if 'embedded_json_pointer' in item:
            embedded_count += 1
            assert at(embedded_back, item['embedded_json_pointer']) == item['after']
            setat(embedded_back, item['embedded_json_pointer'], item['before'])
        else:
            assert at(back, item['pointer']) == item['after']
            setat(back, item['pointer'], item['before'])
    if embedded_back is not None:
        assert embedded_back == embedded_old
        for name in ['current_content_utf8', 'current_effective_overlays', 'current_interface_identity']:
            back.pop(name, None)
    assert back == old, ('Unexpected change outside exact 30 operations', packet['carrier']['path'], packet['record_1_based'])
assert sorted(seen) == list(range(1, 31))

root = rows('full-table-selected-records.jsonl')
assert len(root) == 7
assert len({x['source_key_sha256'] for x in root}) == 7
for record in root:
    counterpart = next(x for x in packets if x['full_locked_record'].get('association', {}).get('source_key_sha256') == record['source_key_sha256'])
    assert counterpart['full_locked_record']['current_projection'] == record['full_current_record']
    assert counterpart['proposed_current_record']['current_projection'] == record['proposed_current_record']
    assert counterpart['full_locked_record']['association'] == record['full_association_record']

representations = rows('representation-packets.jsonl')
assert len(representations) == 3
materials = next(x for x in representations if x['package'] == 'MATERIALS')
effective = materials['full_effective_AX_BG_payload']
assert sum(len(x['english']) for x in effective['relations']) == 37
back = copy.deepcopy(effective)
edit = materials['unique_BG_replacement']
assert at(back, edit['json_pointer']) == edit['new']
setat(back, edit['json_pointer'], edit['old'])
assert back == materials['full_locked_AX_payload']
neighbor = materials['unchanged_neighbor']
assert at(effective, neighbor['json_pointer']) == neighbor['expected']
measures = next(x for x in representations if x['package'] == 'MEASURES')
bb = json.loads((ROOT / 'build/cli-construction/m3-two-local-closures-20261007-bb/job-01/precise-delta.json').read_text('utf-8'))
back = copy.deepcopy(measures['BB_amended_delta'])
for edit in reversed(bb['json_field_overrides']):
    assert at(back, edit['pointer']) == edit['new']
    setat(back, edit['pointer'], edit['old'])
assert back == measures['full_base_delta']
back_lines = measures['BB_amended_prose_utf8'].splitlines(keepends=True)
for edit in bb['prose_line_overrides']:
    idx = edit['selector']['line_1'] - 1
    line = back_lines[idx].rstrip('\r\n')
    assert line == edit['new']
    back_lines[idx] = edit['old'] + back_lines[idx][len(line):]
assert ''.join(back_lines) == measures['full_base_prose_utf8']

wanglin = next(x for x in representations if x['package'] == 'WANGLIN')
delta_source = next(x for x in wanglin['sources'] if 'full_locked_payload' in x)
wg = wanglin['full_BG_delta']
back = copy.deepcopy(delta_source['complete_BG_amended_payload'])
edit = wg['edits'][0]
assert at(back, edit['selector']['pointer']) == edit['new']
setat(back, edit['selector']['pointer'], edit['old'])
assert back == delta_source['full_locked_payload']
assert sum(len(x['uses']) for x in delta_source['full_locked_payload']['deltas']) == 51
prose_source = next(x for x in wanglin['sources'] if 'full_locked_prose_utf8' in x)
back_lines = prose_source['complete_BG_amended_prose_utf8'].splitlines(keepends=True)
edit = wg['edits'][1]
idx = edit['selector']['line_1_based'] - 1
line = back_lines[idx].rstrip('\r\n')
assert line == edit['new']
back_lines[idx] = edit['old'] + back_lines[idx][len(line):]
assert ''.join(back_lines) == prose_source['full_locked_prose_utf8']
assert wanglin['proper_representation_full_unchanged_condition_record']['source']['path'].endswith('__representation.md')
misplaced = next(x for x in packets if 'WANGLIN.final-' in x['carrier']['path'] and x['record_1_based'] == 1)
assert 'extra MEASURES' in misplaced['proposed_current_record']['current_interface_identity']['current_use']
assert len(misplaced['operation_numbers']) == 5

prose_packets = rows('materials-usage-prose-current-packets.jsonl')
assert [x['record_1_based'] for x in prose_packets] == [4, 5]
for packet in prose_packets:
    before = packet['full_locked_record']
    current = packet['proposed_current_record']
    assert before['content_utf8_exact'] == current['content_utf8_exact']
    lines = current['current_content_utf8'].splitlines(keepends=True)
    assert len(current['current_effective_overlays']) == 3
    for overlay in reversed(current['current_effective_overlays']):
        idx = overlay['current_content_line_1_based'] - 1
        line = lines[idx].rstrip('\r\n')
        edit = overlay['full_locked_edit']
        assert line.count(edit['new']) == 1
        assert edit['old'] not in line
        lines[idx] = lines[idx].replace(edit['new'], edit['old'], 1)
    assert ''.join(lines) == before['content_utf8_exact']

bindings = read('current-source-bindings-and-limits.json')['full_P_binding_records']
unresolved = next(x for x in bindings if x['decision']['anchor'] == 'SU-001969-P0003')['current_slot_after']
assert unresolved['english'] is None and unresolved['full_phrase_english'] is None
assert unresolved['partial_english'] == 'a hundred-zhang form'
assert unresolved['clean_sentence_use'] is False
assert unresolved['known_components']['modifier'] is None
assert unresolved['known_components']['numeral_precision_unresolved'] is True
assert unresolved['source_patch_ids'] == []
for record in packets:
    if record['record_1_based'] == 948:
        assert record['proposed_current_record']['current_projection']['payload']['projection'] is None
owner = read('0078-owner-chain-interface.json')
assert len(owner['ten_exact_current_interfaces']) == 10
for interface in owner['ten_exact_current_interfaces']:
    assert interface['current_candidate_entity_row'] == interface['full_locked_BE_entity_operation']['new']
    assert interface['full_current_0078_item_record']['n4_system_review']['canonical_owner_id'] == interface['entity_id']

forwarding = rows('necessary-payload-path-map.jsonl')
assert len(forwarding) == 46
for item in forwarding:
    data = (ROOT / item['payload_path']).read_bytes()
    assert sha(data) == item['sha256'] and len(data) == item['bytes']
    assert data == (ROOT / item['original_path']).read_bytes()
assert sum(1 for x in forwarding if x['manifest_group'] == '0078-owner-chain') == 23

if (JOB / 'output-locks.json').exists():
    for item in read('output-locks.json')['files']:
        verify_ref(item)

result = {'mechanical_task_id': input_lock['mechanical_task_id'],
          'result': 'passed finite mechanical preservation QA; no literary acceptance',
          'locked_input_paths_verified': len(input_lock['files']),
          '30_exact_operations_reverted_without_other_changes': True,
          'embedded_operation_count': embedded_count, 'complete_current_records': 12,
          'selected_root_source_keys': 7, 'materials_relations': 37,
          'materials_current_full_usage_prose_copies': 2, 'materials_prose_exact_overlays': 6,
          'wanglin_complete_use_delta_entries': 51, 'owner_current_interfaces': 10,
          'exact_manifest_payloads': 46, 'four_new_P_bindings_and_fifth_unresolved_preserved': True,
          'no_final_merge_subject_receipt_or_acceptance': True}
if '--report' in sys.argv:
    assert not (JOB / 'output-locks.json').exists(), 'Frozen handoff: reporting writes prohibited'
    (JOB / 'verification-report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', 'utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
