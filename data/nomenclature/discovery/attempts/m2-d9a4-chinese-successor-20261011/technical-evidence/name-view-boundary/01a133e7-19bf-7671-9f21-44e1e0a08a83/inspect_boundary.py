"""Read only the assigned tables, locks and representative projection."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path('.')
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))

def main():
    candidate = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4/candidate-root'
    snapshot = p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    producer = p.load_json(ROOT / snapshot['dossier_path'])
    output = p.load_json(p._m2_locked_reference({k: producer['candidate_output_locks'][k] for k in ('path', 'sha256')}))
    history_path = ROOT / output['candidate_root'] / 'nomenclature/name-analysis.tsv'
    entry = next(x for x in output['files'] if x['path'] == 'nomenclature/name-analysis.tsv')
    old = rows(p.NOMENCLATURE_DIR / 'name-analysis.tsv')
    new = rows(candidate / 'nomenclature/name-analysis.tsv')
    historical = rows(history_path)
    old_map = {x['name_analysis_id']: x for x in old}
    differences = []
    for row in new:
        prev = old_map[row['name_analysis_id']]
        diff = {k: [prev[k], row[k]] for k in prev if prev[k] != row[k]}
        if diff:
            differences.append({'name_analysis_id': row['name_analysis_id'], 'item_id': row['item_id'], 'differences': diff})
    manifest = p.load_json(p.NOMENCLATURE_DIR / 'manifest.json')
    screening = p.load_json(p._m2_locked_reference(manifest['screening_evidence']))
    sources = {r['source_id']: r for r in rows(p.RESEARCH_SOURCES_PATH)}
    tables = {name: rows(p.NOMENCLATURE_DIR / (name + '.tsv')) for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    group = next(g for g in screening['dispositions'] if 'NOM-001632' in g['item_ids'])
    member = next(m for m in group['inherited_chain']['members'] if m['item_id'] == 'NOM-001632')
    old_projection = p._m2_external_inherited_member_projection(group, member, tables=tables, source_metadata=sources)
    new_projection = p._m2_external_inherited_member_projection(group, member, tables={**tables, 'name-analysis': new}, source_metadata=sources)
    preflight_path = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight/nomenclature-full-report.json'
    preflight = p.load_json(preflight_path)
    drift_errors = [e for e in preflight['errors'] if 'inherited claim/source/limit projection has drifted' in e]
    affected_groups = sorted({e.split('/')[0] for e in drift_errors})
    findings = {
        'pipeline_sha256': p.sha256_bytes(Path(p.__file__).read_bytes()),
        'name_history': {'path': history_path.relative_to(ROOT).as_posix(), 'expected_sha256': entry['sha256'], 'actual_sha256': p.sha256_bytes(history_path.read_bytes()), 'formal_sha256': p.sha256_bytes((p.NOMENCLATURE_DIR / 'name-analysis.tsv').read_bytes()), 'rows_equal': historical == old, 'binding': producer['candidate_output_locks']},
        'name_statuses': {'formal': dict(Counter(r['status'] for r in old)), 'candidate': dict(Counter(r['status'] for r in new))},
        'name_difference_count': len(differences),
        'changed_fields': dict(Counter(k for d in differences for k in d['differences'])),
        'representative': {'group_id': group['group_id'], 'member': member, 'formal_name': old_map['NAME-000886'], 'candidate_name': next(r for r in new if r['name_analysis_id'] == 'NAME-000886'), 'expected_projection_sha256': member['projection_sha256'], 'formal_projection_sha256': p.canonical_payload_sha256(old_projection), 'candidate_projection_sha256': p.canonical_payload_sha256(new_projection)},
        'preflight': {'error_count': len(preflight['errors']), 'direct_projection_drift_error_count': len(drift_errors), 'affected_groups': affected_groups, 'affected_group_item_count': len({i for g in screening['dispositions'] if g['group_id'] in affected_groups for i in g['item_ids']}), 'error_message_categories': dict(Counter(e.split(': ', 1)[-1] for e in preflight['errors']))},
    }
    Path('inspection.json').write_text(json.dumps(findings, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in findings.items() if k != 'representative'}, ensure_ascii=False, indent=2))
    print(json.dumps(findings['representative'], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
