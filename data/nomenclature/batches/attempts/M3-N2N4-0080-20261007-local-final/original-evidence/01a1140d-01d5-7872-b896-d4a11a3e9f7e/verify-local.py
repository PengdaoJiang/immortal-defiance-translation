"""Read-only checks of this locked local overlay; no full assembly or literary QA."""
from pathlib import Path
import copy
import hashlib
import json

job = Path(__file__).resolve().parent
root = Path('.')
load = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
rows = lambda p: [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest().upper()
delta = load(job / 'precise-delta.json')
inputs = load(job / 'input-locks.json')
for entry in inputs['inputs']:
    assert sha(root / entry['path']) == entry['sha256'], entry['path']
base = root / delta['base_directory']
before = {x['delta_id']: x for x in rows(base / 'use-delta.jsonl')}
after = copy.deepcopy(before)
assert len(before) == 487
assert len(delta['use_delta_replacements']) == 8
for change in delta['use_delta_replacements']:
    key = change['selector']['delta_id']
    assert before[key] == change['before']
    assert change['after']['delta_id'] == key
    after[key] = change['after']
assert {k for k in after if after[k]['english'] != before[k]['english']} == {'D0337', 'D0424'}
assert {k for k in after if after[k]['span_0_based'] != before[k]['span_0_based']} == {'D0424'}
for key, value in delta['explicit_unchanged'].items():
    assert after[key] == value == before[key]
source = root / 'build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl'
scope = load(job / 'reading-scope.json')
wanted = {p['anchor'] for b in scope['batches'] for p in b['paragraphs']}
paragraphs = {p['paragraph_id']: p for p in rows(source) if p['paragraph_id'] in wanted}
assert len(wanted) == len(paragraphs) == scope['complete_body_paragraphs_read'] == 47
for batch in scope['batches']:
    for p in batch['paragraphs']:
        actual = paragraphs[p['anchor']]
        assert actual['critical_sha256'] == p['critical_sha256']
        assert hashlib.sha256(actual['zh_critical'].encode()).hexdigest().upper() == p['critical_sha256']
changed_keys = {c['selector']['delta_id'] for c in delta['use_delta_replacements']}
for key in changed_keys:
    value = after[key]
    paragraph = paragraphs[value['anchor']]
    start, end = value['span_0_based']
    assert paragraph['zh_critical'][start:end] == value['surface']
    assert paragraph['critical_sha256'] == value['paragraph_sha256']
    for other_key, other in after.items():
        if key != other_key and value['anchor'] == other['anchor']:
            assert max(start, other['span_0_based'][0]) >= min(end, other['span_0_based'][1])
items_before = {x['item_id']: x for x in rows(base / 'item-decisions.jsonl')}
items = copy.deepcopy(items_before)
assert len(items) == 280
for change in delta['item_override_replacements']:
    matches = [v for v in items[change['item_id']][change['field']]
               if v['delta_id'] == change['member_selector']['delta_id']]
    assert len(matches) == 1 and matches[0] == change['before']
    matches[0].clear()
    matches[0].update(change['after'])
for change in delta['item_field_replacements']:
    parent = items[change['item_id']]
    for key in change['field_path'][:-1]:
        parent = parent[key]
    key = change['field_path'][-1]
    assert parent[key] == change['before']
    parent[key] = change['after']
matched_overrides = 0
for item_id, item in items.items():
    assert item['producer_selected_english'] == items_before[item_id]['producer_selected_english']
    for override in item.get('local_use_overrides', []):
        if override.get('delta_id') in changed_keys:
            matched_overrides += 1
            selected = after[override['delta_id']]
            for key, value in override.items():
                assert selected[key] == value, (item_id, override['delta_id'], key)
coverage = rows(base / 'coverage-map.jsonl')
assert len(coverage) == 553
for expected in delta['coverage']['assert_original_records']:
    assert coverage.count(expected) == 1
nested = [0, 0]
for row in coverage:
    for i, table in enumerate([before, after]):
        selected = table[row['selected_delta_id']]
        assert selected['anchor'] == row['anchor']
        assert selected['span_0_based'][0] <= row['span_0_based'][0]
        assert selected['span_0_based'][1] >= row['span_0_based'][1]
        nested[i] += row['span_0_based'] != selected['span_0_based']
assert nested == [66, 67]
for change in delta['text_replacements']:
    assert (base / change['file']).read_text(encoding='utf-8-sig').count(change['before']) == change['expected_occurrences']
for boundary in delta['punctuation']:
    selected = after[boundary['delta_id']]
    start, end = boundary['boundary_span_0_based']
    assert selected['span_0_based'] == boundary['lexical_span_0_based']
    assert selected['span_0_based'][1] == start
    assert paragraphs[selected['anchor']]['zh_critical'][start:end] == boundary['boundary_surface']
    assert selected['english'].endswith(boundary['english_terminal'])
with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
    identity = json.loads(stream.readline())
assert identity['type'] == 'thread.started'
assert identity['thread_id'] == delta['producer_task_id']
print(json.dumps({'status': 'local checks passed; not literary acceptance or formal package QA',
                  'direct_input_hashes_verified': len(inputs['inputs']), 'body_paragraphs_read': 47,
                  'use_records_replaced': 8, 'english_changes': 2, 'expanded_spans': 1,
                  'item_override_replacements': 3, 'item_explanation_sync_fields': 2,
                  'affected_override_links_checked': matched_overrides,
                  'base_names_unchanged': 280, 'selected_records': 487,
                  'coverage_observations_unchanged': 553, 'nested_observations_before_after': nested,
                  'text_replacements_checked': 2, 'punctuation_boundaries_checked': 2,
                  'overlap_conflicts': 0, 'input_files_written': 0}, ensure_ascii=False, indent=2))
