"""Read-only integrity checks for the 106-row Chinese P; no acceptance or merge."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
DEFAULT_ROOT = JOB.parents[3]
FIELDS = [
    'structure_type', 'surname_zh', 'given_name_zh', 'literal_elements',
    'allusion_or_resonance', 'relationship_scope', 'disclosure_constraint', 'notes',
]
PREFIX = 'build/cli-construction/resume-m2-fullpool-linkage-astra-20261004-k/job-01/'
CANDIDATE = 'build/cli-construction/root-m2-combined-20261004-m/'


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def read_tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def require(condition, description):
    if not condition:
        raise ValueError(description)


def render(rows):
    handle = io.StringIO(newline='')
    writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
    writer.writerow(['name_analysis_id', 'item_id', 'zh_form', *FIELDS])
    for row in rows:
        writer.writerow([row['name_analysis_id'], row['item_id'], row['zh_form'],
                         *(row['after'][field] for field in FIELDS)])
    return handle.getvalue()


def verify(root):
    payload = read_json(JOB / 'name-fields-before-after.json')
    added = read_json(JOB / 'added-windows.json')
    evidence = read_json(JOB / 'evidence-index.json')
    require(payload['status'] == 'unaccepted-producer-candidate', 'P status')
    require(payload['fields'] == FIELDS, 'only eight Chinese fields')
    for path, expected in payload['input_locks'].items():
        require(digest((root / path).read_bytes()) == expected, 'input hash: ' + path)
    require(evidence['input_locks'] == payload['input_locks'], 'evidence input locks')
    scope = read_tsv(root / PREFIX / 'name-review-scope.tsv')
    current = read_tsv(root / CANDIDATE / 'nomenclature/name-analysis.tsv')
    items = {r['item_id']: r for r in read_tsv(root / CANDIDATE / 'nomenclature/items.tsv')}
    current_index = {r['name_analysis_id']: r for r in current}
    rows = payload['rows']
    require(len(rows) == len(scope) == 106, '106 rows')
    require(len({r['name_analysis_id'] for r in rows}) == 106, 'unique NAME IDs')
    require(len({r['item_id'] for r in rows}) == 106, 'unique item IDs')
    for row, original in zip(rows, scope):
        name = row['name_analysis_id']
        require(name == original['name_analysis_id'], 'scope order: ' + name)
        require(row['item_id'] == original['item_id'], 'item ID: ' + name)
        require(row['zh_form'] == original['zh_form'] == items[row['item_id']]['zh_form'],
                'Chinese surface: ' + name)
        require(row['source_tsv_line'] == int(original['line']), 'line: ' + name)
        require(current[row['source_tsv_line'] - 2]['name_analysis_id'] == name,
                'physical TSV row: ' + name)
        require(set(row['before']) == set(row['after']) == set(FIELDS), 'field set: ' + name)
        require(row['before'] == {f: original[f] for f in FIELDS}, 'scope before: ' + name)
        require(row['before'] == {f: current_index[name][f] for f in FIELDS},
                'current before: ' + name)
        changed = [f for f in FIELDS if row['before'][f] != row['after'][f]]
        retained = [f for f in FIELDS if row['before'][f] == row['after'][f]]
        require(row['changed_fields'] == changed and row['retained_fields'] == retained,
                'changed/retained partition: ' + name)
        require(row['judgment'] and row['remaining_uncertainty'], 'readable judgment: ' + name)
        require(all(isinstance(row['after'][f], str) for f in FIELDS), 'field value types')
    expected_tsv = render(rows)
    require((JOB / 'name-fields-after.tsv').read_bytes() == expected_tsv.encode('utf-8'),
            'reproducible Chinese-only after projection bytes')

    windows = read_json(root / PREFIX / 'name-local-windows.json')
    require(windows['source_critical_sha256'] == payload['input_locks']['build/zh-critical.txt']
            == added['source_critical_sha256'], 'D758 source version')
    original_anchors = {}
    for group in windows['rows']:
        for paragraph in group['window']:
            original_anchors[paragraph['paragraph_id']] = paragraph
    extras = {r['paragraph_id']: r for r in added['paragraphs']}
    require(len(extras) == len(added['paragraphs']), 'unique supplemental paragraphs')
    require(not (extras.keys() & original_anchors.keys()), 'no duplicated original paragraphs')
    read_ids = {anchor for row in rows for anchor in row['read_anchors']}
    require(read_ids == original_anchors.keys() | extras.keys(), 'exact reading coverage')
    required_paragraphs = {x for x in read_ids if '#heading' not in x}
    actual = {}
    with (root / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as handle:
        for line in handle:
            row = json.loads(line)
            if row['paragraph_id'] in required_paragraphs:
                actual[row['paragraph_id']] = row
    require(set(actual) == required_paragraphs, 'all paragraph anchors exist')
    headings = {}
    with (root / 'build/manifests/source-units.jsonl').open(encoding='utf-8-sig') as handle:
        for line in handle:
            row = json.loads(line)
            anchor = row['source_unit_id'] + '#heading'
            if anchor in read_ids:
                headings[anchor] = row
    for anchor, paragraph in {**original_anchors, **extras}.items():
        require(digest(paragraph['zh_critical'].encode('utf-8')) == paragraph['critical_sha256'],
                'text hash: ' + anchor)
        if '#heading' in anchor:
            require(headings[anchor]['heading_critical'] == paragraph['zh_critical'], 'heading text')
            require(headings[anchor]['source_line_start'] == paragraph['source_line'], 'heading line')
        else:
            for key in ['paragraph_id', 'source_unit_id', 'source_line', 'zh_critical', 'critical_sha256']:
                require(paragraph[key] == actual[anchor][key], 'paragraph ' + key + ': ' + anchor)
    for row in rows:
        initial = next(g for g in windows['rows'] if g['name_analysis_id'] == row['name_analysis_id'])
        require({r['paragraph_id'] for r in initial['window']} <= set(row['read_anchors']),
                'full initial window read: ' + row['name_analysis_id'])
        require(len(row['read_anchors']) == len(set(row['read_anchors'])), 'duplicate row anchor')
    for anchor, paragraph in extras.items():
        require(paragraph['used_by'] == [r['name_analysis_id'] for r in rows if anchor in r['read_anchors']],
                'supplemental linkage: ' + anchor)

    dispositions = read_json(root / CANDIDATE / 'nomenclature/input-dispositions.json')
    group_index = {g['group_id']: g for g in dispositions['dispositions']}
    for row in rows:
        require(len(row['current_group_ids']) == 1, 'expected selected group')
        group = group_index[row['current_group_ids'][0]]
        require(row['item_id'] in group['item_ids'], 'selected group owner')
        require(row['required_claim_ids'] == group['required_claim_ids'], 'current selected claims')
    selected_claims = {x for row in rows for x in row['required_claim_ids']}
    index_claims = {r['claim_id']: r for r in evidence['claims']}
    require(selected_claims == index_claims.keys(), 'no historical/unselected claim imports')
    claim_rows = {r['claim_id']: r for r in read_tsv(root / CANDIDATE / 'nomenclature/chinese-origins.tsv')
                  if r['claim_id'] in selected_claims}
    for key, row in index_claims.items():
        require(row == {f: claim_rows[key][f] for f in row}, 'claim reference metadata: ' + key)
    selected_sources = {r['source_id'] for r in index_claims.values()}
    index_sources = {r['source_id']: r for r in evidence['sources']}
    require(selected_sources == index_sources.keys(), 'selected source coverage')
    source_rows = {r['source_id']: r for r in read_tsv(root / CANDIDATE / 'research/sources.tsv')
                   if r['source_id'] in selected_sources}
    for key, row in index_sources.items():
        require(row == {f: source_rows[key][f] for f in row}, 'source reference metadata: ' + key)
    for row, indexed in zip(rows, evidence['items']):
        require(indexed == {k: row[k] for k in indexed}, 'evidence per-item map')
    require(len(evidence['items']) == 106, '106 evidence mappings')
    producer = (JOB / 'producer.md').read_text(encoding='utf-8')
    for row in rows:
        require(producer.count('| ' + row['name_analysis_id'] + '<br>') == 1,
                'readable P table coverage: ' + row['name_analysis_id'])
    summary = {
        'status': 'integrity-checks-passed-not-literary-acceptance',
        'producer_task_id': payload['producer_task_id'],
        'scope_rows': len(rows),
        'changed_rows': sum(bool(r['changed_fields']) for r in rows),
        'retained_rows': sum(not r['changed_fields'] for r in rows),
        'changed_fields': sum(len(r['changed_fields']) for r in rows),
        'compared_field_pairs': len(rows) * len(FIELDS),
        'read_unique_anchors': len(read_ids),
        'original_unique_anchors': len(original_anchors),
        'added_paragraphs': len(extras),
        'selected_groups': len({x for row in rows for x in row['current_group_ids']}),
        'selected_claims': len(selected_claims),
        'selected_sources': len(selected_sources),
        'before_structure_counts': dict(Counter(r['before']['structure_type'] for r in rows)),
        'after_structure_counts': dict(Counter(r['after']['structure_type'] for r in rows)),
        'after_projection_sha256': digest(expected_tsv.encode('utf-8')),
        'input_lock_count': len(payload['input_locks']),
        'limitations': 'Only identity, bytes, anchors, scope, source selection and deterministic projection were checked. No receipt, formal table, source or gate is written. This is not the project pipeline or literary C/A.',
    }
    return summary, expected_tsv


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    parser.add_argument('--render-after', action='store_true', help='validate, then print the Chinese-only TSV')
    args = parser.parse_args()
    summary, tsv = verify(args.root)
    print(tsv if args.render_after else json.dumps(summary, ensure_ascii=False, indent=2),
          end='' if args.render_after else '\n')
