"""Read only current selection links; never expand literary evidence artifacts."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
CANDIDATE = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))

def main():
    formal_path = ROOT / 'data/research/sources.tsv'
    source_path = CANDIDATE / 'research/sources.tsv'
    origins_path = CANDIDATE / 'nomenclature/chinese-origins.tsv'
    disposition_path = CANDIDATE / 'nomenclature/input-dispositions.json'
    report_path = CANDIDATE / 'validation.json'
    formal, sources = rows(formal_path), rows(source_path)
    document = json.loads(disposition_path.read_text(encoding='utf-8'))
    groups = document['dispositions']
    selected_ids = {key for group in groups if group['mode'] in {'reuse', 'new-research'}
                    for key in group['required_claim_ids']}
    # Only selected claims enter current source selection. Other rows contribute
    # ID/status reference facts for unused-source diagnosis, never their prose.
    selected = {}
    all_refs = defaultdict(list)
    for row in rows(origins_path):
        all_refs[row['source_id']].append({k: row[k] for k in ('claim_id', 'item_id', 'status')})
        if row['claim_id'] in selected_ids:
            selected[row['claim_id']] = {k: row[k] for k in ('claim_id', 'item_id', 'source_id', 'status')}
    nom_sources = {row['source_id'] for row in selected.values()}
    tp_sources, member_sources = set(), set()
    selected_refs = defaultdict(list)
    mismatches = []
    for group in groups:
        for key in group['required_claim_ids']:
            if key in selected:
                selected_refs[selected[key]['source_id']].append({'group_id': group['group_id'], 'claim_id': key})
        for member in group.get('inherited_chain', {}).get('members', []):
            member_sources.update(member['source_ids'])
            external = member['external_claims']
            tp_sources.update(c['source_id'] for c in external)
            expected = {selected[c]['source_id'] for c in member['claim_ids'] if c in selected}
            expected.update(c['source_id'] for c in external)
            if set(member['source_ids']) != expected:
                mismatches.append({'group_id': group['group_id'], 'item_id': member['item_id'],
                                   'declared': member['source_ids'], 'expected': sorted(expected)})
            for c in external:
                selected_refs[c['source_id']].append({'group_id': group['group_id'], 'input_ids': member['input_ids'], 'tp_external_claim': True})
    available = nom_sources | member_sources
    appended = sources[len(formal):]
    unused = [r['source_id'] for r in appended if r['source_id'] not in available]
    validation = json.loads(report_path.read_text(encoding='utf-8'))
    screen = validation.get('external_screening', {})
    inherited_ids = set(screen.get('inherited_group_ids', []))
    declared_inherited = {g['group_id'] for g in groups if 'inherited_chain' in g}
    missing_registered = sorted(available - {r['source_id'] for r in sources})
    result = {
        'kind': 'read-only structural source-selection audit; not validation or installation',
        'input_hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): digest(p) for p in
                         (formal_path, source_path, origins_path, disposition_path, report_path)},
        'saved_report': {'top_level_keys': list(validation), 'valid': validation.get('valid'),
                         'errors_count': len(validation.get('errors', [])),
                         'screening': {k: screen.get(k) for k in ('valid', 'complete', 'input_total', 'disposed_inputs', 'screening_sha256')},
                         'inherited_group_count': len(screen.get('inherited_group_ids', []))},
        'saved_screening_hash_matches_current_dispositions': screen.get('screening_sha256') == digest(disposition_path),
        'saved_validated_inherited_ids_match_current': inherited_ids == declared_inherited,
        'formal_count': len(formal), 'candidate_count': len(sources), 'appended_count': len(appended),
        'formal_prefix_exact': sources[:len(formal)] == formal,
        'duplicate_source_ids': [key for key, count in Counter(r['source_id'] for r in sources).items() if count != 1],
        'group_count': len(groups), 'selected_claim_count': len(selected_ids),
        'missing_selected_claim_ids': sorted(selected_ids - selected.keys()),
        'nom_source_count': len(nom_sources), 'tp_source_count': len(tp_sources),
        'tp_only_source_count': len(tp_sources - nom_sources),
        'tp_only_source_ids': sorted(tp_sources - nom_sources),
        'member_source_mismatches': mismatches,
        'selected_sources_missing_from_registry': missing_registered,
        'appended_selected_count': sum(r['source_id'] in available for r in appended),
        'unselected_additions': [{'source_id': key, 'existing_origin_id_status_references': all_refs[key],
                                 'selected_claim_or_tp_references': selected_refs[key]} for key in unused],
        'xinghuo_current_references': selected_refs['SRC-CPC-12371-XINGHUO-LIAOYUAN'],
    }
    output = JOB / 'current-source-audit.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'tp_only_source_ids', 'unselected_additions'}}, ensure_ascii=False, indent=2))
    print('Unselected appended IDs:', ', '.join(unused))

if __name__ == '__main__':
    main()
