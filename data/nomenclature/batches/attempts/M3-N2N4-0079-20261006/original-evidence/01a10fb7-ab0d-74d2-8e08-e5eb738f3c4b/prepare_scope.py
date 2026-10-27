import csv, hashlib, json
from datetime import date
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read_tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

items_path = ROOT / 'data/nomenclature/items.tsv'
all_items = read_tsv(items_path)
selected = [r for r in all_items if r.get('research_status') != 'deprecated' and r.get('kind') == 'realm']
if len(selected) != 94:
    raise SystemExit(f'expected 94 exact-filter rows, found {len(selected)}')
item_ids = {r['item_id'] for r in selected}
headers = list(all_items[0])
with (JOB / 'selected-realm-items.tsv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=headers, delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(selected)

forms_path = ROOT / 'data/nomenclature/forms.tsv'
all_forms = read_tsv(forms_path)
forms = [r for r in all_forms if r.get('item_id') in item_ids]
with (JOB / 'selected-realm-forms.tsv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(all_forms[0]), delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(forms)

manifest_path = ROOT / 'data/nomenclature/manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
screen = manifest['screening_evidence']
screen_path = ROOT / screen['path']
if sha(screen_path) != screen['sha256'].upper():
    raise SystemExit('manifest screening_evidence hash mismatch')
dispositions = json.loads(screen_path.read_text(encoding='utf-8'))['dispositions']
links = {i: [] for i in item_ids}
for d in dispositions:
    selected_members = set(d.get('item_ids', [])) & item_ids
    for item_id in sorted(selected_members):
        inherited = d.get('inherited_chain') or {}
        members = [m for m in inherited.get('members', []) if m.get('item_id') == item_id]
        links[item_id].append({
            'group_id': d.get('group_id'), 'mode': d.get('mode'),
            'input_ids': [x for x in d.get('input_ids', []) if x == f'item:{item_id}'],
            'required_claim_ids': d.get('required_claim_ids', []),
            'rationale': d.get('rationale'), 'limits': d.get('limits'),
            'selected_member_records': members,
        })

with (JOB / 'm2-selected-item-links.jsonl').open('w', encoding='utf-8', newline='') as f:
    for r in selected:
        obj = {'item_id': r['item_id'], 'zh_form': r['zh_form'], 'context_anchor': r['context_anchor'], 'groups': links[r['item_id']]}
        f.write(json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n')

scope = {
    'batch': 'M3-N2N4-0079', 'recorded_date': date.today().isoformat(),
    'thread_id_from_thread.started': '01a10fb7-ab0d-74d2-8e08-e5eb738f3c4b',
    'filter': "data/nomenclature/items.tsv rows where research_status != 'deprecated' and kind == 'realm'",
    'selected_count': len(selected), 'selected_item_ids': [r['item_id'] for r in selected],
    'selected_forms_count': len(forms),
    'inputs': [
        {'path':'data/nomenclature/items.tsv','sha256':sha(items_path)},
        {'path':'data/nomenclature/forms.tsv','sha256':sha(forms_path)},
        {'path':'data/nomenclature/manifest.json','sha256':sha(manifest_path)},
        {'path':screen['path'],'sha256':sha(screen_path),'manifest_expected_sha256':screen['sha256'].upper()},
    ],
    'm2_disposition_rows_with_batch_items': sum(bool(set(d.get('item_ids', [])) & item_ids) for d in dispositions),
    'items_missing_m2_disposition': sorted(i for i, v in links.items() if not v),
    'note': 'Derived exact-scope artifacts only; disposition payloads are narrowed to each selected item and its own inherited member record.'
}
(JOB / 'scope.json').write_text(json.dumps(scope, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k:scope[k] for k in ['batch','selected_count','selected_forms_count','m2_disposition_rows_with_batch_items','items_missing_m2_disposition','inputs']},ensure_ascii=False,indent=2))
