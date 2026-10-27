"""Bounded, read-only input audit. Outputs stay in this job; no formal assembly."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-0078-final-bounded-rework-producer-20261006-ai/job-01'
PREV = ROOT / 'build/cli-construction/m3-0078-second-rework-counter-20261006-af/job-01'
X = ROOT / 'build/cli-construction/m3-0078-second-bounded-rework-20261006-x/job-01'
O = ROOT / 'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01'
E = ROOT / 'build/cli-construction/m3-0078-complete-producer-20261006-e/job-01'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rel(path):
    return path.relative_to(ROOT).as_posix()

def write(name, value):
    target = JOB / name
    assert target.parent == JOB
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def identity(job):
    with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        first = json.loads(next(f))
    assert first['type'] == 'thread.started'
    return {'path': rel(job / 'stdout.jsonl'), 'event': first, 'lock_note': 'First event only; mutable host log is not hash-locked.'}

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output must not be rewritten'
    ph = read(P / 'handoff-locks.json')
    checks = []
    handoff_expected = 'B5637CB7881E0781C9D5A2318E9E390557CD4A50E83168F5BC9387BFD3A8F744'
    for group, records in [('P_handoff', [{'path': rel(P / 'handoff-locks.json'), 'sha256': handoff_expected}]), ('P_inputs', ph['inputs']), ('P_outputs', ph['outputs'])]:
        for record in records:
            actual = sha(ROOT / record['path'])
            checks.append({'group': group, 'path': record['path'], 'expected_sha256': record['sha256'], 'actual_sha256': actual, 'equal': actual == record['sha256']})
    assert all(c['equal'] for c in checks)
    assert len(ph['inputs']) == 22 and len(ph['outputs']) == 7
    ids = [identity(j) for j in (JOB, P, PREV)]
    assert [i['event']['thread_id'] for i in ids] == ['01a110c4-d496-7b83-838c-7b7c40733173', '01a110ba-0a73-7672-8614-ef7ffcbc0194', '01a110a3-c958-7332-9f76-d4c883b8adae']
    c, oldc = read(P / 'build/choices.json'), read(X / 'M3-N2N4-0078-second-rework-choices.json')
    item_changes = [a['item_id'] for a, b in zip(c['items'], oldc['items']) if a != b]
    assert len(c['items']) == len(oldc['items']) == 18 and item_changes == ['NOM-001646']
    assert all(a['producer_english_choice'] == b['producer_english_choice'] and a['six_literary_tests'] == b['six_literary_tests'] for a, b in zip(c['items'], oldc['items']))
    d, oldd = rows(P / 'build/use-delta.jsonl'), rows(X / 'M3-N2N4-0078-second-rework-use-delta.jsonl')
    assert len(d) == len(oldd) == 62
    changed = [i for i, (a, b) in enumerate(zip(d, oldd), 1) if a != b]
    english_changes = [i for i, (a, b) in enumerate(zip(d, oldd), 1) if a.get('english_phrase') != b.get('english_phrase') or a.get('english_composition') != b.get('english_composition')]
    assert changed == [3, 25, 37, 38, 39, 40, 41, 42, 43, 46, 47] and english_changes == [46]
    patch = read(P / 'build/final-diff.json')
    assert sha(ROOT / patch['base_path']) == patch['base_sha256']
    patched = list(oldd)
    diffs = []
    for r in patch['replacements']:
        i = r['base_line']
        fields = sorted(k for k in set(oldd[i-1]) | set(d[i-1]) if oldd[i-1].get(k) != d[i-1].get(k))
        assert fields == sorted(r['changed_fields']) and r['replacement'] == d[i-1]
        patched[i-1] = r['replacement']
        diffs.append({'line': i, 'changed_fields': fields})
    assert len(patch['replacements']) == len(changed) and patched == d
    encoded = ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in patched).encode('utf-8')
    assert encoded == (P / 'build/use-delta.jsonl').read_bytes()
    pars = {r['paragraph_id']: r for r in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
    anchors = []
    for i, row in enumerate(d, 1):
        if 'paragraph_id' not in row:
            continue
        p = pars[row['paragraph_id']]
        assert p['critical_sha256'] == row['source_critical_sha256']
        assert hashlib.sha256(p['zh_critical'].encode()).hexdigest().upper() == p['critical_sha256']
        for field in ('source_span', 'consumption_span'):
            if field in row:
                span = row[field]
                actual = p['zh_critical'][span['start']:span['end']]
                assert actual == span['surface']
                anchors.append({'line': i, 'paragraph_id': row['paragraph_id'], 'field': field, **span, 'matched': True})
    title_rows = [(i, row) for i, row in enumerate(d, 1) if row.get('finding_id') == 'R3']
    title_keys = [(r['paragraph_id'], r['source_span']['start'], r['source_span']['end']) for _, r in title_rows]
    assert len(title_keys) == len(set(title_keys)) == 41
    counts = collections.Counter(r['record_type'] for _, r in title_rows)
    assert counts == {'R3-new-title-use': 35, 'R3-retained-current-title-interface': 2, 'R3-unresolved-cross-package-hit': 4}
    assert all(d[i-1] == oldd[i-1] for i in range(33, 37))
    prev_titles = read(PREV / 'review-evidence.json')['R3_all_41_exact_title_assessments']
    assert set(title_keys) == {(r['paragraph_id'], r['source_span']['start'], r['source_span']['end']) for r in prev_titles}
    assert all(r['zh_critical'] == pars[r['paragraph_id']]['zh_critical'] and r['source_critical_sha256'] == pars[r['paragraph_id']]['critical_sha256'] for r in prev_titles)
    overlay = rows(O / 'M3-N2N4-0078-use-adaptation.jsonl')
    original = []
    for i in range(1, 5):
        original += rows(E / f'M3-N2N4-0078-usage-adaptation-part-{i:02}.jsonl')
    assert len(original) == 1990 and len(overlay) == 393
    for delta_line, overlay_line in [(44, 369), (45, 370)]:
        current, inherited = d[delta_line-1], overlay[overlay_line-1]
        assert all(current[k] == inherited[k] for k in ['paragraph_id', 'item_id', 'source_span', 'source_critical_sha256'])
        assert current['english_phrase'] == inherited['producer_english_phrase']
    name_rows = [r for r in original if r.get('paragraph_id') == 'SU-001476-P0018' and r.get('item_id') == 'NOM-001646']
    assert len(name_rows) == 1
    seven = [d[i-1]['paragraph_id'] for i in range(37, 44)]
    absent = []
    for pid in seven:
        counts_for_pid = {'paragraph_id': pid, 'old_1990_rows': sum(r.get('paragraph_id') == pid for r in original), 'old_393_rows': sum(r.get('paragraph_id') == pid for r in overlay)}
        assert counts_for_pid['old_1990_rows'] == counts_for_pid['old_393_rows'] == 0
        absent.append(counts_for_pid)
    scope_checks = []
    for path, key, expected_count in [(P / 'build/reading-scope.json', 'paragraphs', 64), (PREV / 'reading-scope.json', 'all_actual_read_paragraphs', 188)]:
        inventory = read(path)[key]
        assert len(inventory) == len({r['paragraph_id'] for r in inventory}) == expected_count
        assert all(pars[r['paragraph_id']]['critical_sha256'] == r['critical_sha256'] for r in inventory)
        scope_checks.append({'path': rel(path), 'paragraph_hashes_matched': expected_count, 'limit': 'Mechanical inventory comparison; not literary rereading.'})
    ps = read(P / 'build/reading-scope.json')
    assert len(set(ps['C_embedded_full_paragraphs_read']) & set(ps['additional_direct_manifest_paragraphs_read'])) == 7
    assert set(ps['C_embedded_full_paragraphs_read']) | set(ps['additional_direct_manifest_paragraphs_read']) == {r['paragraph_id'] for r in ps['paragraphs']}
    target_ids = set(seven + ps['additional_direct_manifest_paragraphs_read'] + ['SU-001476-P0002', 'SU-001476-P0019', 'SU-000773-P0049', 'SU-000783-P0002', 'SU-000136-P0034', 'SU-001475-P0019'])
    selected = [{k: pars[pid][k] for k in ['paragraph_id', 'source_line', 'zh_critical', 'critical_sha256']} for pid in sorted(target_ids)]
    materials = {'purpose': 'Exact bounded passages selected for this C; code extraction is not a literary judgment.', 'paragraphs': selected, 'old_overlay_rows': [{'line': i, 'record': overlay[i-1]} for i in [368, 369, 370]], 'current_eight_binding_rows': [{'line': i, 'record': d[i-1]} for i in list(range(37, 44)) + [46]]}
    write('review-materials.json', materials)
    report = {'counter_reviewer_task_id': ids[0]['event']['thread_id'], 'mechanical_only': True, 'direct_lock_checks': checks, 'identity_checks': ids, 'summary': {'P_inputs': 22, 'P_outputs': 7, 'P_handoff': 1, 'item_count': 18, 'changed_item_objects': item_changes, 'unchanged_basic_choices_and_six_test_sets': 18, 'delta_records': 62, 'changed_lines': changed, 'new_English_lines': english_changes, 'final_diff_replacements': 11, 'reconstructed_full_delta_byte_equal': True, 'source_spans_checked': sum(r['field'] == 'source_span' for r in anchors), 'consumption_spans_checked': sum(r['field'] == 'consumption_span' for r in anchors), 'title_counts': dict(counts), 'selected_body_paragraphs': len(selected), 'previous_C_41_title_keys_and_strings_matched': 41, 'old_title_links': [[44, 369], [45, 370]], 'separate_original_personal_name_rows': len(name_rows)}, 'delta_changes': diffs, 'span_checks': anchors, 'seven_old_mapping_absences': absent, 'scope_inventory_checks': scope_checks, 'limitations': ['No standard pipeline, formal package subject, assembly or acceptance was run.', 'Code verifies identity, hashes, spans, equality and counts only. Literary reasoning is in counter-review.md.', '1990/393 rows parsed solely for exact disputed anchor lookup; not reread as prose.']}
    write('verification.json', report)
    print(json.dumps(report['summary'], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
