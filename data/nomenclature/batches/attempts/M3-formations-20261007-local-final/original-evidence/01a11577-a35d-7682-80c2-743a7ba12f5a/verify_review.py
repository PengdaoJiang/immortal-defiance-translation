"""Bounded C checks; read upstream, write only this job before its freeze.

No formal projection, corpus transformation, standard QA or literary decision.
"""
import copy
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01'
TASK = '01a11577-a35d-7682-80c2-743a7ba12f5a'
EXPECTED = {
    'handoff-locks.json': '807AD30A4920FAD0BF267DF412B85BA2DCCE4E6AA5F0AEC99B4BF061A89957C3',
    'producer.md': '95DF7A7E9E9D05B0F41B78FEA3CE0FF482A35845412A24959A6AFAB4B0E6C85F',
    'precise-delta.json': '9E8EC71A6C5930027C4B6C62F6A38C1785DDCF230DAF470DFB6022DAED265210',
    'local-use-decisions.tsv': '37901FDF8B2490830AB5E81AD1DB691239EDC10B1659E8ED9BB7CEADCB663A32',
}

def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()

def obj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def lines(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines()]

def table(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))

def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

def main():
    write = '--write' in sys.argv
    if write:
        assert not (JOB / 'handoff-locks.json').exists(), 'frozen: writes forbidden'
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        event = json.loads(next(f))
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    with (P / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        p_event = json.loads(next(f))
    assert p_event == {'type': 'thread.started', 'thread_id': '01a1155d-5458-7db1-9081-d65bcd34e85f'}
    checked = {}

    def lock(path, expected=None, size=None):
        raw = path.read_bytes()
        actual = digest(raw)
        assert expected is None or actual == expected, str(path)
        assert size is None or len(raw) == size, str(path)
        checked[path.relative_to(ROOT).as_posix()] = {
            'path': path.relative_to(ROOT).as_posix(), 'sha256': actual, 'bytes': len(raw)}

    for name, expected in EXPECTED.items():
        lock(P / name, expected)
    handoff = obj(P / 'handoff-locks.json')
    for entry in handoff['output_files']:
        lock(P / entry['path'], entry['sha256'], entry['bytes'])
    for entry in obj(P / 'input-locks.json')['files']:
        lock(ROOT / entry['path'], entry['sha256'], entry['bytes'])

    delta = obj(P / 'precise-delta.json')
    base = ROOT / delta['base']['directory']
    original = {}
    for name in {op['file'] for op in delta['operations']}:
        path = base / name
        original[name] = (table(path) if path.suffix == '.tsv' else
                          lines(path) if path.suffix == '.jsonl' else path.read_bytes().decode('utf-8-sig'))
    effective = copy.deepcopy(original)
    operations = {op['id']: op for op in delta['operations']}
    assert len(operations) == len(delta['operations']) == 21
    changed = set()
    matches = {}
    for op in delta['operations']:
        values = operations[op['values_from']] if op['kind'] == 'rows-from-operation' else op
        before, after = values['old'], values['new']
        target = effective[op['file']]
        if op['kind'] == 'text':
            count = target.count(before)
            assert count == op['count'], op['id']
            effective[op['file']] = target.replace(before, after)
        else:
            indices = [i for i, row in enumerate(target) if all(row.get(k) == v for k, v in op['selector'].items())]
            count = len(indices)
            assert count == op['count'], op['id']
            for i in indices:
                key = (op['file'], i, op['field'])
                assert key not in changed, ('overlapping field operation', op['id'])
                assert target[i][op['field']] == before, op['id']
                target[i][op['field']] = after
                changed.add(key)
        matches[op['id']] = count
    for name in ['formation-renderings.tsv', 'surface-uses.jsonl']:
        assert len(original[name]) == len(effective[name])
        for i, (old, new) in enumerate(zip(original[name], effective[name])):
            assert old.keys() == new.keys()
            assert {k for k in old if old[k] != new[k]} == {
                k for file, index, k in changed if file == name and index == i}
    assert len(effective['formation-renderings.tsv']) == 78
    assert len(table(base / 'formation-forms.tsv')) == 13
    assert all(a['main_english'] == b['main_english'] for a, b in zip(
        original['formation-renderings.tsv'], effective['formation-renderings.tsv']))
    assert all(a['english'] == b['english'] for a, b in zip(
        original['surface-uses.jsonl'], effective['surface-uses.jsonl']))
    assert [r for r in effective['surface-uses.jsonl'] if r['form_id'] is not None] == [
        r for r in original['surface-uses.jsonl'] if r['form_id'] is not None]
    hash_views = {name: digest(encoded(value)) for name, value in effective.items()}
    assert hash_views == obj(P / 'qa-report.json')['effective_view_sha256']

    p_evidence = {r['anchor']: r for r in lines(P / 'source-evidence.jsonl')}
    assert len(p_evidence) == 105
    c_evidence = {r['anchor']: r for r in lines(
        ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/context-evidence.jsonl')}
    assert all(r == c_evidence[a] for a, r in p_evidence.items())
    source = {}
    supplemental = []
    for raw in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        r = json.loads(raw)
        a = r['paragraph_id']
        c, n = int(a[3:9]), int(a[-4:])
        selected = ((c == 602 and n >= 23) or (c == 1273 and 40 <= n <= 52)
                    or (c == 1274 and (1 <= n <= 20 or 38 <= n <= 52))
                    or (c == 1639 and '生死真假因果阵' in r['zh_critical']))
        if a in p_evidence or selected:
            source[a] = r['zh_critical']
        if selected and a not in p_evidence:
            supplemental.append({'anchor': a, 'text': r['zh_critical']})
    assert all(r['text'] == source[a] for a, r in p_evidence.items())
    assert len(supplemental) == 55 and len(source) == 160
    local = table(P / 'local-use-decisions.tsv')
    assert len(local) == len({r['decision_id'] for r in local}) == 15
    opinions = table(JOB / 'local-rule-review.tsv')
    assert len(opinions) == 15
    for rule, opinion in zip(local, opinions):
        assert all(rule[k] == opinion[k] for k in ['decision_id', 'finding', 'anchor'])
        assert rule['english'] == opinion['producer_english']
        assert opinion['counter_disposition'] == 'recommend-adopt' and opinion['counter_reason']
    spans = []
    for r in local:
        text = source[r['anchor']]
        assert text.count(r['zh_span']) == 1, r['decision_id']
        begin = text.index(r['zh_span'])
        spans.append((r['decision_id'], r['anchor'], begin, begin + len(r['zh_span'])))
    overlap = []
    for i, a in enumerate(spans):
        for b in spans[i+1:]:
            if a[1] == b[1] and max(a[2], b[2]) < min(a[3], b[3]):
                overlap.append([a[0], b[0]])
    assert overlap == [['D1-noun', 'D1-command']]
    assert '完整喝令优先' in next(r['binding_context'] for r in local if r['decision_id'] == 'D1-command')
    surface = effective['surface-uses.jsonl']
    p08 = [r for r in surface if r['anchor'] == 'SU-001508-P0008']
    assert len(p08) == 1 and p08[0]['item_id'] == 'NOM-000075'
    assert p08[0]['positions_zero_based'] == [61] and p08[0]['producer_disposition'].startswith('lexical-use:')
    changed_disposition = [r for old, r in zip(original['surface-uses.jsonl'], surface)
                           if old['producer_disposition'] != r['producer_disposition']]
    assert len(changed_disposition) == 1 and changed_disposition[0]['ref'] == 'L1345'
    assert sum('非射神车封印' in r['producer_disposition'] for r in surface) == 7
    report = {
        'task_id': TASK, 'status': 'bounded deterministic checks passed; C judgment in counter-review.md; not accepted',
        'direct_locked_files': len(checked), 'fixed_P_identity': p_event, 'C_identity': event,
        'operation_matches': matches, 'overlapping_field_operations': 0,
        'row_field_cells_changed': len(changed), 'main_items': 78, 'forms': 13,
        'surface_rows': len(surface), 'main_names_surface_english_forms_unlisted_fields_unchanged': True,
        'only_one_seal_disposition_changed_other_seven_preserved': True,
        'effective_view_hashes_equal_P': hash_views,
        'local_rules': 15, 'C_opinions_quote_exact_P_English': 15,
        'unique_Chinese_span_matches': 15, 'span_overlaps': overlap,
        'overlap_rule': 'D1-command consumes the whole command before D1-noun; neither creates 611 membership',
        'P_source_paragraphs_equal_ax_C_and_B571': 105, 'C_supplemental_paragraphs': 55,
        'displayed_source_unique_total': 160,
        'supplemental_chapter_counts': dict(Counter(r['anchor'][3:9] for r in supplemental)),
        'limits': 'Hashes/counts only; no 9194-anchor reread, no standard M3 QA, no C1 ruling, no formal subject/receipt or future projection approval.'}
    inputs = {'task_id': TASK, 'role': 'counter-reviewer', 'producer_manifest': {
        'path': (P / 'handoff-locks.json').relative_to(ROOT).as_posix(),
        'sha256': EXPECTED['handoff-locks.json']}, 'files': list(checked.values()),
        'scope': 'Hash-locked dependencies, not a claim of full literary rereading. Exact new/inherited scope is in counter-review.md.'}
    identity = {'task_id': TASK, 'event': event, 'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
                'event_index_zero_based': 0, 'dynamic_file_not_frozen': True}
    if write:
        for name, value in [('qa-report.json', report), ('input-locks.json', inputs), ('identity.json', identity)]:
            (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
        (JOB / 'supplemental-source.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in supplemental), encoding='utf-8', newline='\n')
    else:
        assert obj(JOB / 'qa-report.json') == report
        assert obj(JOB / 'input-locks.json') == inputs
        assert obj(JOB / 'identity.json') == identity
        assert lines(JOB / 'supplemental-source.jsonl') == supplemental
        if (JOB / 'handoff-locks.json').exists():
            for entry in obj(JOB / 'handoff-locks.json')['output_files']:
                raw = (JOB / entry['path']).read_bytes()
                assert digest(raw) == entry['sha256'] and len(raw) == entry['bytes'], entry['path']
    print(json.dumps({k: report[k] for k in ['status', 'direct_locked_files', 'operation_matches',
          'row_field_cells_changed', 'local_rules', 'span_overlaps', 'displayed_source_unique_total']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
