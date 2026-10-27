"""Mechanical checks of this bounded literary handoff; no literary acceptance."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent

def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def jl(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines()]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def table(name):
    return list(csv.DictReader((JOB/name).open(encoding='utf-8-sig'), delimiter='\t'))

def main():
    fixed = {
        'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
        'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl': '31DE4F3324EB534FB247B7DAB32F3F09AE9C8490D48DE76B6123B56AAB186131',
        'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/handoff-locks.json': '9C4649C5B98FC885D9B3721FCD313F25915CA0D2CA821736EEE26B359389F537',
    }
    for rel, expected in fixed.items():
        assert sha(ROOT/rel) == expected, rel
    snapshot = js(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    event = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event == {'type': 'thread.started', 'thread_id': '01a11487-b554-7472-adff-ac8376b8e09c'}
    inputs = js(JOB/'inputs.json')
    items = table('formation-renderings.tsv')
    forms = table('formation-forms.tsv')
    assert len(items) == len({r['item_id'] for r in items}) == 78
    assert {r['item_id'] for r in items} == {r['item_id'] for r in inputs['items']}
    assert all(r['kind'] == 'formation' and r['research_status'] != 'deprecated' for r in inputs['items'])
    assert len(forms) == len({r['form_id'] for r in forms}) == 13
    assert {r['form_id'] for r in forms} == {r['form_id'] for r in inputs['forms']}
    for row in items + forms:
        assert None not in row and all(v and v.strip() for v in row.values()), row
    for row in items:
        assert row['zh_form'] == next(r['zh_form'] for r in inputs['items'] if r['item_id'] == row['item_id'])
    for row in forms:
        orig = next(r for r in inputs['forms'] if r['form_id'] == row['form_id'])
        assert (row['item_id'], row['zh_form']) == (orig['item_id'], orig['zh_form'])

    originals = {r['paragraph_id']: r['zh_critical'] for rel in ['build/manifests/paragraphs.jsonl', 'build/manifests/paratext.jsonl'] for r in jl(ROOT/rel)}
    units = jl(ROOT/'build/manifests/source-units.jsonl')
    originals.update({r['source_unit_id']+'#heading': r['heading_critical'] for r in units})
    sizes = {'located.jsonl': 2836, 'shorts.jsonl': 3355, 'supplement.jsonl': 2941, 'seal-gaps.jsonl': 62}
    seen = set()
    by_ref = {}
    for (filename, count), prefix in zip(sizes.items(), ['L','S','N','G']):
        rows = jl(JOB/filename)
        assert len(rows) == count
        for n, row in enumerate(rows, 1):
            assert row['anchor'] not in seen
            assert row['text'] == originals[row['anchor']], row['anchor']
            seen.add(row['anchor'])
            by_ref[prefix+str(n)] = row
    trace = jl(JOB/'use-trace.jsonl')
    assert len(trace) == len(seen) == 9194
    assert {r['ref'] for r in trace} == set(by_ref)
    assert all(by_ref[r['ref']]['anchor'] == r['anchor'] for r in trace)
    surface = jl(JOB/'surface-uses.jsonl')
    assert {r['item_id'] for r in surface} == {r['item_id'] for r in items}
    assert {r['form_id'] for r in surface if r['form_id']} == {r['form_id'] for r in forms}
    for row in surface:
        src = by_ref[row['ref']]
        assert src['anchor'] == row['anchor']
        assert all(src['text'][i:i+len(row['surface'])] == row['surface'] for i in row['positions_zero_based'])
    report = dict(status='mechanical checks passed; not literary acceptance',
                  task_id=event['thread_id'], item_count=78, form_count=13,
                  six_tests_nonempty_all_items=True, all_scope_ids_match_bounded_inputs=True,
                  anchor_counts=sizes, distinct_full_text_anchors=9194,
                  full_texts_equal_fixed_generated_source=True, title_anchors=sum('#heading' in a for a in seen),
                  literal_item_form_paragraph_entries=len(surface),
                  fixed_input_sha256=fixed, chinese_projection_binding=snapshot['chinese_projection_sha256'],
                  limits='Code checks identity, scope, text, indices and hashes only. Reading, co-reference, naming and six-test quality are P judgments awaiting independent C/A.')
    if not (JOB/'handoff-locks.json').exists():
        (JOB/'qa-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
