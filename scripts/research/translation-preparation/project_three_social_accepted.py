"""Project one already-adjudicated proposal to build/, never to formal tables."""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

INPUT = ROOT / 'data/nomenclature/discovery/r1-20261004-three-social-idioms.assembly-input.json'
OUT = ROOT / 'build/cli-construction/root-m2-three-social-projection-20261004-b'
plan = p.load_json(INPUT)


def check(path, expected):
    assert p.sha256_bytes(path.read_bytes()) == expected, f'Input drift: {path}'


def tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


for role in ('producer', 'producer_readable', 'counter_reviewer', 'adjudicator'):
    ref = plan[role]
    check(ROOT / ref['path'], ref['sha256'])
check(ROOT / 'build/zh-critical.txt', plan['current_source_sha256'])
check(ROOT / 'build/manifests/paragraphs.jsonl', plan['current_paragraph_manifest_sha256'])
production = p.load_json(ROOT / plan['producer']['path'])
payload = production['payload']
assert p.canonical_payload_sha256(payload) == plan['payload_sha256']
assert len({plan[role]['task_id'] for role in ('producer', 'counter_reviewer', 'adjudicator')}) == 3
assert not payload['form_proposals']

wanted = {r['paragraph_id'] for r in production['input_manifest']['reading']['paragraph_projection']}
paragraphs = {}
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
    for line in stream:
        row = json.loads(line)
        if row['paragraph_id'] in wanted:
            paragraphs[row['paragraph_id']] = row
assert len(paragraphs) == 80
for old in production['input_manifest']['key_anchors']:
    new = paragraphs[old['paragraph_id']]
    change = plan['accepted_adjacent_m1_change']
    if old['paragraph_id'] == change['paragraph_id']:
        assert old['critical_sha256'] == change['from_sha256']
        assert new['critical_sha256'] == change['to_sha256']
        assert new['patch_ids'] == [change['patch_id']]
        assert old['zh_critical'].replace(change['from_text'], change['to_text']) == new['zh_critical']
        assert all(old[k] == new[k] for k in ('paragraph_id', 'source_unit_id', 'source_line', 'diplomatic_sha256'))
    else:
        assert all(old[k] == new[k] for k in old), f'Literary key anchor drift: {old["paragraph_id"]}'
changed_window = [old['paragraph_id'] for old in production['input_manifest']['reading']['paragraph_projection']
                  if old['critical_sha256'] != paragraphs[old['paragraph_id']]['critical_sha256']]
# The adjacent already-adjudicated name corrections do not alter the locked
# lexical anchors. Record the one changed neighbour, not a blanket unchanged claim.
assert changed_window == [plan['accepted_adjacent_m1_change']['paragraph_id']], changed_window

for folder in (ROOT / 'data/nomenclature', ROOT / 'build/staging/m2-repair-20260828-candidate/nomenclature'):
    existing_items = tsv(folder / 'items.tsv')
    assert not (set(plan['item_ids'].values()) & {r['item_id'] for r in existing_items})
    assert not (set(plan['claim_ids'].values()) & {r['claim_id'] for r in tsv(folder / 'chinese-origins.tsv')})
    assert not ({r['proposed_item_record_without_stable_id']['zh_form'] for r in payload['n1_proposals']}
                & {r['zh_form'] for r in existing_items})
sources = tsv(ROOT / 'data/research/sources.tsv')
assert not (set(plan['source_ids'].values()) & {r['source_id'] for r in sources})
for old in production['input_manifest']['source_rows']:
    matches = [r for r in sources if r['source_id'] == old['record']['source_id']]
    assert matches == [old['record']]

items = [{'item_id': plan['item_ids'][r['item_proposal_key']], **r['proposed_item_record_without_stable_id']}
         for r in payload['n1_proposals']]
source_rows = [{'source_id': plan['source_ids'][r['proposal_key']], **r['source_record_without_stable_id']}
               for r in payload['source_proposals']]
claims = []
for row in payload['claim_proposals']:
    claims.append(dict(claim_id=plan['claim_ids'][row['proposal_key']], item_id=plan['item_ids'][row['item_proposal_key']],
                       claim_type=row['claim_type'], lineage=row['lineage'], claim_text=row['claim_zh'],
                       source_id=row['source_id'] or plan['source_ids'][row['source_proposal_key']],
                       locator=row['locator'], evidence_excerpt_or_fact=row['claim_zh'] + ' ' + row['notes'],
                       accessed_at=row['accessed_at'], evidence_receipt_id='', status=row['status'], notes=row['notes']))
assert len(items) == 3 and len(claims) == 9 and len(source_rows) == 2

outputs = {}
for name, rows, schema_path in (
    ('items.tsv', items, ROOT / 'data/nomenclature/items.tsv'),
    ('chinese-origins.tsv', claims, ROOT / 'data/nomenclature/chinese-origins.tsv'),
    ('sources.tsv', source_rows, ROOT / 'data/research/sources.tsv'),
):
    with schema_path.open(encoding='utf-8-sig') as stream:
        fields = next(csv.reader(stream, delimiter='\t'))
    assert all(set(row) == set(fields) for row in rows)
    assert all(not any(c in value for c in '\t\r\n') for row in rows for value in row.values())
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=fields, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    outputs[name] = buffer.getvalue().encode('utf-8')
report = dict(status='mechanical-fragments-not-formal-acceptance', assembly_input_sha256=p.sha256_bytes(INPUT.read_bytes()),
              original_payload_sha256=plan['payload_sha256'], items=3, claims=9, new_sources=2, new_forms=0,
              locked_key_anchors_checked=len(production['input_manifest']['key_anchors']),
              unchanged_key_anchors=len(production['input_manifest']['key_anchors']) - 1,
              changed_adjacent_reading_anchors=changed_window,
              exact_output_hashes={key:p.sha256_bytes(value) for key,value in outputs.items()},
              remaining='Bind accepted N1 package subjects and real receipts; include three actual additions in final PROJECT; standard controlled merge remains mandatory.')
outputs['projection-result.json'] = (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
OUT.mkdir(parents=True, exist_ok=True)
for name, content in outputs.items():
    destination = OUT / name
    if destination.exists():
        assert destination.read_bytes() == content, f'Refusing changed output overwrite: {destination}'
    else:
        destination.write_bytes(content)
print(json.dumps(report, ensure_ascii=False, indent=2))
