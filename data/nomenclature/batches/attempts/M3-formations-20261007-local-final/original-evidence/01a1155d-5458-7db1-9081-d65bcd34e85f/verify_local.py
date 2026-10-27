"""Finite, job-local checks; no corpus generation or formal projection/acceptance."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
TASK = '01a1155d-5458-7db1-9081-d65bcd34e85f'


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8-sig').splitlines()]


def table(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def run():
    inputs = read_json(JOB / 'input-locks.json')
    for row in inputs['files']:
        raw = (ROOT / row['path']).read_bytes()
        assert sha(raw) == row['sha256'] and len(raw) == row['bytes'], row['path']
    delta = read_json(JOB / 'precise-delta.json')
    base = ROOT / delta['base']['directory']
    assert sha((base / delta['base']['manifest']).read_bytes()) == delta['base']['sha256']
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        identity = json.loads(next(stream))
    assert identity == {'type': 'thread.started', 'thread_id': TASK}
    assert delta['task_id'] == inputs['task_id'] == TASK

    names = ['formation-handoff.md', 'formation-decisions.md', 'formation-renderings.tsv', 'surface-uses.jsonl']
    effective = {}
    for name in names:
        effective[name] = (table(base / name) if name.endswith('.tsv') else
                           jsonl(base / name) if name.endswith('.jsonl') else
                           (base / name).read_bytes().decode('utf-8-sig'))
    operations = {op['id']: op for op in delta['operations']}
    assert len(operations) == len(delta['operations']) == 21
    assert set(op['finding'] for op in operations.values()) == {'R1', 'R2', 'D1', 'D2'}
    matches = {}
    changed_fields = set()
    for op in delta['operations']:
        view = effective[op['file']]
        values = operations[op['values_from']] if op['kind'] == 'rows-from-operation' else op
        old, new = values['old'], values['new']
        if op['kind'] == 'text':
            assert view.count(old) == op['count'], op['id']
            effective[op['file']] = view.replace(old, new)
            matches[op['id']] = op['count']
        else:
            found = [(i, r) for i, r in enumerate(view)
                     if all(r.get(k) == v for k, v in op['selector'].items())]
            assert len(found) == op['count'], (op['id'], len(found))
            for i, row in found:
                assert row[op['field']] == old, (op['id'], i, row[op['field']])
                changed_fields.add((op['file'], i, op['field']))
                row[op['field']] = new
            matches[op['id']] = len(found)

    originals = {'formation-renderings.tsv': table(base / 'formation-renderings.tsv'),
                 'surface-uses.jsonl': jsonl(base / 'surface-uses.jsonl')}
    for name, old_rows in originals.items():
        assert len(old_rows) == len(effective[name])
        for i, (old_row, new_row) in enumerate(zip(old_rows, effective[name])):
            assert old_row.keys() == new_row.keys()
            for key in old_row:
                if (name, i, key) not in changed_fields:
                    assert old_row[key] == new_row[key], (name, i, key)
    renderings = effective['formation-renderings.tsv']
    surface = effective['surface-uses.jsonl']
    forms = table(base / 'formation-forms.tsv')
    assert len(renderings) == 78 and len(forms) == 13 and len(surface) == 3175
    assert all(a['main_english'] == b['main_english'] for a, b in zip(originals['formation-renderings.tsv'], renderings))
    assert all(a['english'] == b['english'] for a, b in zip(originals['surface-uses.jsonl'], surface))
    assert sum(a['producer_disposition'] != b['producer_disposition']
               for a, b in zip(originals['surface-uses.jsonl'], surface)) == 1
    assert sum('非射神车封印' in r['producer_disposition'] for r in surface) == 7
    local = table(JOB / 'local-use-decisions.tsv')
    evidence = jsonl(JOB / 'source-evidence.jsonl')
    assert len(local) == 15 and len(evidence) == 105
    by_anchor = {r['anchor']: r for r in evidence}
    assert len(by_anchor) == 105
    cbase = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-01'
    c_rows = {r['anchor']: r for r in jsonl(cbase / 'context-evidence.jsonl')}
    for anchor, row in by_anchor.items():
        assert row == c_rows[anchor], anchor
    checked = 0
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as stream:
        for line in stream:
            row = json.loads(line)
            if row['paragraph_id'] in by_anchor:
                assert row['zh_critical'] == by_anchor[row['paragraph_id']]['text']
                checked += 1
    assert checked == 105
    for row in local:
        assert by_anchor[row['anchor']]['text'].count(row['zh_span']) == 1, row['decision_id']
        assert row['english'] and row['binding_context'] and row['finding'] in {'R1', 'R2', 'D1', 'D2'}
    p08 = [r for r in surface if r['anchor'] == 'SU-001508-P0008']
    assert len(p08) == 1 and p08[0]['item_id'] == 'NOM-000075'
    assert p08[0]['positions_zero_based'] == [61] and p08[0]['producer_disposition'].startswith('lexical-use:')
    assert next(r for r in renderings if r['item_id'] == 'NOM-001256')['main_english'] == 'Formation of Life and Death, Truth and Falsehood, Cause and Effect'
    report = {
        'task_id': TASK,
        'status': 'finite checks passed; not literary acceptance or standard M3 QA',
        'input_hash_checks': len(inputs['files']), 'operation_matches': matches,
        'item_count': 78, 'form_count': 13, 'surface_record_count': 3175,
        'main_english_and_form_choices_unchanged': True,
        'all_unlisted_fields_unchanged': True,
        'surface_english_unchanged': True, 'other_seven_seal_dispositions_unchanged': True,
        'effective_view_sha256': {name: sha(canonical(value)) for name, value in effective.items()},
        'effective_view_hash_encoding': 'UTF-8 JSON ensure_ascii=False sort_keys=True separators=(comma,colon); memory views only, not formal subject hash',
        'local_decision_count': len(local), 'source_paragraph_count': checked,
        'source_chapter_counts': dict(Counter(r['anchor'][3:9] for r in evidence)),
        'source_equals_direct_C_and_B571': True,
        'not_claimed': 'No 9194-paragraph rereading, new source visit, C1 closure, formal subject/receipt, full graph assembly or standard-pipeline acceptance.'
    }
    # Final frozen bundle is checkable without rewriting any of its files.
    frozen = JOB / 'handoff-locks.json'
    if frozen.exists():
        for row in read_json(frozen)['output_files']:
            assert sha((JOB / row['path']).read_bytes()) == row['sha256'], row['path']
        assert read_json(JOB / 'qa-report.json') == report
    else:
        (JOB / 'qa-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'status': report['status'], 'operations': len(matches),
                      'locked_inputs': len(inputs['files']), 'source_paragraphs': checked,
                      'main_items': 78, 'forms': 13}, ensure_ascii=False))


if __name__ == '__main__':
    run()
