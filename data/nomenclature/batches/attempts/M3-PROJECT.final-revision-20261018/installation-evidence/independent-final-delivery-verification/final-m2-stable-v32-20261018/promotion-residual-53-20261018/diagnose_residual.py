"""Replay only the actual canonical-promotion block; no QA or guard."""
import ast
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
FINAL = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
DIAGNOSTIC = ROOT / 'build/native-construction/root-m3-final-install-20261018/retry-full-failure-diagnostics.json'
inputs = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path):
    relative = path.relative_to(ROOT).as_posix()
    inputs[relative] = {'path': relative, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def rows(path):
    with include(path).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def main():
    code = include(ROOT / 'scripts/novel_pipeline.py')
    assert sha(code) == '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'
    module = ast.parse(code.read_text(encoding='utf-8'))
    fn = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == 'validate_nomenclature')
    start = next(index for index, node in enumerate(fn.body) if isinstance(node, ast.AnnAssign)
                 and isinstance(node.target, ast.Name) and node.target.id == 'canonical_promotions')
    block = fn.body[start:start + 2]
    assert isinstance(block[1], ast.If) and ast.unparse(block[1].test) == 'required_seed_forms is None'
    report = next(row['report'] for row in load(DIAGNOSTIC)['reports'] if row['name'] == 'candidate_report')
    assert report['active_item_count'] == report['approved_renderings'] == 3355
    assert report['accepted_m3_batches'] == 18 and len(report['errors']) == 1
    accepted = report['accepted_promotion_representations']
    tables = {name: rows(FINAL / 'candidate-root/nomenclature' / (name + '.tsv'))
              for name in ('items', 'forms', 'rendering-candidates')}
    seeds = {name: rows(FINAL / 'candidate-root/termbase' / (name + '.tsv'))
             for name in ('entities', 'terms', 'aliases', 'term-variants')}
    active = [row for row in tables['items'] if row['research_status'] != 'deprecated']
    renderings = {row['item_id']: row for row in tables['rendering-candidates'] if row['status'] == 'approved'}
    environment = {'required_seed_forms': None, 'loaded_seed_tables': seeds, 'active_items': active,
        'approved_rendering_forms': {iid: row['english_form'].strip() for iid, row in renderings.items()},
        'accepted_promotion_representations': accepted}
    exec(compile(ast.Module(body=block, type_ignores=[]), str(code), 'exec'), environment)
    promoted = environment['canonical_promotions']
    assert sum(promoted.values()) == report['canonical_promotions'] == 3302
    residual = {iid for iid, value in promoted.items() if not value}
    assert len(residual) == 53 and not residual.intersection(accepted)
    bindings = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    current_records = {}
    details = []
    for package in bindings:
        producer = load(ROOT / package['producer']['output_path'])
        affected = [(index, record) for index, record in enumerate(producer['item_records']) if record['item_id'] in residual]
        if not affected:
            continue
        counter = load(ROOT / package['counter_reviewer']['output_path'])
        adjudication = load(ROOT / package['adjudicator']['output_path'])
        c_rows = {record['item_id']: (index, record) for index, record in enumerate(counter['item_reviews'])}
        a_rows = {record['item_id']: (index, record) for index, record in enumerate(adjudication['item_adjudications'])}
        prior_ref = producer['final_binding_and_inheritance']['actual_prior_P']
        prior = load(ROOT / prior_ref['path'])
        assert sha(ROOT / prior_ref['path']) == prior_ref['sha256']
        old = {record['item_id']: (index, record) for index, record in enumerate(prior['item_records'])}
        for index, record in affected:
            iid = record['item_id']
            current_records[iid] = {'package': package, 'P_pointer': '/item_records/' + str(index),
                'P': record, 'C_pointer': '/item_reviews/' + str(c_rows[iid][0]), 'C': c_rows[iid][1],
                'A_pointer': '/item_adjudications/' + str(a_rows[iid][0]), 'A': a_rows[iid][1],
                'prior_P': prior_ref, 'prior_P_pointer': '/item_records/' + str(old[iid][0]), 'prior_P_record': old[iid][1],
                'P_confirmations': {key: producer[key] for key in ('current_producer_confirmation', 'actual_producer_confirmation', 'producer_confirmation') if key in producer},
                'P_inheritance': producer['final_binding_and_inheritance']}
    by_item = {row['item_id']: row for row in active}
    for iid in sorted(residual):
        item = by_item[iid]
        owner_id = item['canonical_owner_id']
        family = 'entities' if owner_id.startswith('ENT-') else 'terms'
        id_field, zh_field = ('entity_id', 'zh_canonical') if family == 'entities' else ('term_id', 'zh')
        owner = next((row for row in seeds[family] if row[id_field] == owner_id), None)
        alias = [row for row in seeds['aliases'] if row['entity_id'] == owner_id and row['zh_alias'] == item['zh_form']]
        variant = [row for row in seeds['term-variants'] if row['term_id'] == owner_id and row['zh_variant'] == item['zh_form']]
        selected = renderings[iid]
        current = current_records[iid]
        reasons = []
        if owner is None:
            reasons.append('canonical-owner-missing')
        elif item['zh_form'] != owner[zh_field] and not (alias or variant):
            reasons.append('item-surface-not-primary-or-exact-alias-or-term-variant')
        else:
            if owner['status'] != 'approved': reasons.append('owner-not-approved')
            if owner['en_preferred'] != selected['english_form'].strip(): reasons.append('owner-English-not-selected')
            if alias and alias[0]['en_alias'] != selected['english_form'].strip(): reasons.append('alias-English-not-selected')
        if iid not in accepted:
            reasons.append('no-explicit-promotion-representation-returned')
        data = {'item_id': iid, 'batch_id': current['package']['batch_id'], 'item': item, 'selected': selected,
            'owner': owner, 'matching_aliases': alias, 'matching_term_variants': variant,
            'forms': [row for row in tables['forms'] if row['item_id'] == iid],
            'matching_all_owner_aliases': [row for row in seeds['aliases'] if row['entity_id'] == owner_id],
            'matching_all_owner_variants': [row for row in seeds['term-variants'] if row['term_id'] == owner_id],
            'failure_reasons': reasons, 'record_keys': sorted(current['P']), 'effective_records': current}
        details.append(data)
    with (OUT / 'residual-53.jsonl').open('w', encoding='utf-8', newline='\n') as handle:
        for row in details:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n')
    summary = {'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'code_sha256': sha(code), 'actual_report_errors': report['errors'], 'actual_promoted': report['canonical_promotions'],
        'local_block_promoted': sum(promoted.values()), 'residual_count': len(residual), 'accepted_representation_count': len(accepted),
        'all_residual_missing_explicit_N4': all(not (row['effective_records']['P'].get('n4_system_review') or {}).get('promotion_representation') for row in details),
        'by_package': dict(Counter(row['batch_id'] for row in details)),
        'by_failure': dict(Counter(reason for row in details for reason in row['failure_reasons'])),
        'local_block_lines': [block[0].lineno, block[1].end_lineno],
        'no_full_QA_guard_or_assemble_called': True}
    (OUT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    (OUT / 'diagnostic-input-locks.json').write_text(json.dumps({'files': [inputs[key] for key in sorted(inputs)]}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    for row in details:
        print(json.dumps({'id': row['item_id'], 'zh': row['item']['zh_form'], 'owner': row['item']['canonical_owner_id'],
            'owner_zh': (row['owner'] or {}).get('zh_canonical', (row['owner'] or {}).get('zh')), 'English': row['selected']['english_form'],
            'owner_English': (row['owner'] or {}).get('en_preferred'), 'forms': [(r['form_id'], r['zh_form'], r['relation_type']) for r in row['forms']],
            'reasons': row['failure_reasons']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
