"""Read-only verification of the fixed F2 snapshot and locked P; output in this job."""
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P_DIR = ROOT / 'build/cli-construction/legacy-assets-F2-screen-20261004-a/job-01'
SCOPE = json.loads((ROOT / 'data/cli-construction/legacy-assets-20261004.scope.json').read_text(encoding='utf-8-sig'))
P = json.loads((P_DIR / 'edits.json').read_text(encoding='utf-8-sig'))
SNAPSHOT = ROOT / SCOPE['snapshot_root']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def expand(value):
    prefix, suffixes = value.split(':')
    result = []
    for part in suffixes.split(','):
        ends = [int(x) for x in part.split('-')]
        result.extend(f'{prefix}-{n:06}' for n in range(ends[0], ends[-1] + 1))
    assert len(result) == len(set(result)), value
    return result

def read_table(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))

locks = []
for name, expected in [('proposal.md', '9B9D9E8EFF17CEE51ADF1D453E43A1557DC3B32E82ACBBDDCFA47A293F4E0B6E'),
                       ('edits.json', '941F18EB955CFA6C9AAF010C39909431D22B982C1CEEB281162DF4687C0A9CB8')]:
    assert sha(P_DIR / name) == expected
    locks.append({'path': (P_DIR / name).relative_to(ROOT).as_posix(), 'sha256': expected})
assets = [a for g in SCOPE['groups'] if g['id'] == 'F' for a in g['assets']
          if Path(a['path']).name in {'english-precedents.tsv', 'rendering-candidates.tsv'}]
for asset in assets:
    path = SNAPSHOT / asset['path']
    assert sha(path) == asset['sha256']
    assert path.stat().st_size == asset['bytes']
    assert len(read_table(path)) == asset['rows']
    locks.append({**asset, 'snapshot_path': path.relative_to(ROOT).as_posix(),
                  'current_path_sha256': sha(ROOT / asset['path'])})
E = read_table(SNAPSHOT / 'data/nomenclature/english-precedents.tsv')
R = read_table(SNAPSHOT / 'data/nomenclature/rendering-candidates.tsv')
ei = {r['precedent_id']: r for r in E}
ri = {r['rendering_id']: r for r in R}
for inv in P['scope']['text_inventory']:
    rows = E if 'english-precedents' in inv['path'] else R
    assert len(rows) == inv['record_count']
    for key, value in inv['columns'].items():
        assert sum(bool(r[key]) for r in rows) == value['nonempty'], key
        assert len({r[key] for r in rows}) == value['distinct_values'], key
by_item = defaultdict(list)
by_candidate = defaultdict(list)
for row in R:
    by_item[row['item_id']].append(row)
    by_candidate[row['item_id'], row['english_form']].append(row)
invariant = P['rendering_candidates']['invariant_field_projection']['columns']
for item, rows in by_item.items():
    assert sum(r['status'] == 'shortlisted' for r in rows) == 1, item
    assert sum(bool(r['review_receipt_id']) for r in rows) == 1, item
    for column in invariant:
        assert len({r[column] for r in rows}) == 1, (item, column)
assert dict(Counter(str(len(rows)) for rows in by_item.values())) == P['rendering_candidates']['variant_count_distribution']
assert len({r['review_receipt_id'] for r in R if r['review_receipt_id']}) == 77
checks = []
for group in P['english_precedents']['dispositions']:
    def match(row):
        return all(bool(row[k]) if v == 'nonempty' else row[k] == v for k, v in group['old_selector'].items())
    selected = [r['precedent_id'] for r in E if match(r)]
    assert set(selected) == set(expand(group['record_ids'])), group['id']
    assert len(selected) == group['count'], group['id']
    checks.append({'group': group['id'], 'count': len(selected), 'exact_members_checked': True})
risks = []
covered = []
for idx, group in enumerate(P['english_precedents']['risk_rewrites']['templates'], 1):
    ids = expand(group['source_record_ids'])
    assert len(ids) == group['count']
    matching = [r['precedent_id'] for r in E if r['status'] == 'excluded' and not r['source_id'] and r['risks'] == group['old_value']]
    assert set(matching) == set(ids), idx
    for pid in ids:
        row = ei[pid]
        candidates = by_candidate[row['item_id'], row['english_form']]
        assert len(candidates) == 1, pid
        risks.append({'template_number': idx, 'precedent_id': pid, 'item_id': row['item_id'],
                      'rendering_id': candidates[0]['rendering_id'], 'old_value': row['risks'],
                      'producer_new_value': group['new_value'], 'source_row': row, 'candidate_row': candidates[0]})
    covered.extend(ids)
assert len(covered) == len(set(covered)) == 1169
assert sum(r['producer_new_value'] is not None for r in risks) == 288
assert set(covered) == {r['precedent_id'] for r in E if r['status'] == 'excluded' and not r['source_id']}
assert set(expand(P['english_precedents']['dispositions'][1]['item_ids'])) == {ei[pid]['item_id'] for pid in covered}
for label, groups in [
    ('false_association_templates', P['rendering_candidates']['false_association_templates']),
    ('derivative_boilerplate', [P['rendering_candidates']['derivative_boilerplate']]),
    ('note_templates', P['rendering_candidates']['note_templates']),
]:
    for idx, group in enumerate(groups, 1):
        members = expand(group['record_ids'])
        exact = [r['rendering_id'] for r in R if r[group['column']] == group['old_value']]
        assert set(members) == set(exact), (label, idx)
        assert len(members) == group['count']
        checks.append({'group': f'{label}.{idx}', 'count': len(members), 'exact_members_checked': True})
sentinels = [r for r in E if r['english_form'] == 'bounded professional negative control']
assert len(sentinels) == 50
assert all(r['source_id'] and r['locator'] and r['status'] == 'verified' for r in sentinels)
audit = {
    'purpose': 'Mechanical corroboration only; literary review is counter-review.md. No external source certification.',
    'producer_task_id': '01a10450-bd42-7e61-b100-923f2da80c5f',
    'counter_reviewer_task_id': '01a10479-afd8-7ff0-abbb-f0087ffd1938',
    'locks': locks,
    'initial_pipeline_sha256': '8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951',
    'pipeline_sha256': sha(ROOT / 'scripts/novel_pipeline.py'),
    'counts': {'paths': 4, 'distinct_contents': 2, 'precedents': len(E), 'renderings': len(R),
               'unique_table_records': len(E) + len(R), 'items': len(by_item),
               'verified_with_source': sum(r['status'] == 'verified' and bool(r['source_id']) for r in E),
               'excluded_without_source': len(covered), 'risk_templates': len(P['english_precedents']['risk_rewrites']['templates']),
               'nonempty_producer_risk_rows': 288, 'empty_producer_risk_rows': 881,
               'sentinels': len(sentinels), 'rendering_field_invariance_checks': len(by_item) * len(invariant)},
    'group_checks': checks,
    'risk_bindings': [
        {key: row[key] for key in ('template_number', 'precedent_id', 'item_id', 'rendering_id')}
        for row in sorted(risks, key=lambda r: r['precedent_id'])
    ],
    'sentinel_rows': sentinels,
    'writes_to_input_or_mainline': 0,
}
(JOB / 'audit-evidence.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'counts': audit['counts'], 'group_checks': checks, 'pipeline_sha256': audit['pipeline_sha256'],
                  'all_four_current_files_match_snapshots': all(a['current_path_sha256'] == a['sha256'] for a in locks if 'snapshot_path' in a)}, ensure_ascii=False, indent=2))
