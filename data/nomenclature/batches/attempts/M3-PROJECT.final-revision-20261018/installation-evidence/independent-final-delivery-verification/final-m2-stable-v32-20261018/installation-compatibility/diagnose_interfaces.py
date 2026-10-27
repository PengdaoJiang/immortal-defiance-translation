"""Enumerate actual affected interfaces, without guard or full pipeline replay."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as p

FINAL = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def table(path):
    with path.open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def main():
    packages = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    tables = {name: table(FINAL / 'candidate-root/nomenclature' / (name + '.tsv')) for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    terms = {name: table(FINAL / 'candidate-root/termbase' / (name + '.tsv')) for name in p.TERMBASE_TABLE_SCHEMAS}
    owners = {r['item_id']: r for r in tables['items']}
    sources = {r['source_id']: r for r in table(FINAL / 'candidate-root/research/sources.tsv')}
    rend = {r['item_id']: r for r in tables['rendering-candidates'] if r['status'] == 'approved'}
    precedents = {r['precedent_id']: r for r in tables['english-precedents']}
    promotions, pinyin = [], []
    contexts = {}
    for package in packages:
        producer = load(ROOT / package['producer']['output_path'])
        counter = load(ROOT / package['counter_reviewer']['output_path'])
        adjudication = load(ROOT / package['adjudicator']['output_path'])
        cs = {r['item_id']: r for r in counter['item_reviews']}
        acts = {r['item_id']: r for r in adjudication['item_adjudications']}
        prior_ref = producer['final_binding_and_inheritance']['actual_prior_P']
        prior = load(ROOT / prior_ref['path'])
        old = {r['item_id']: r for r in prior['item_records']}
        for index, record in enumerate(producer['item_records']):
            iid = record['item_id']
            declaration = (record.get('n4_system_review') or {}).get('promotion_representation')
            n2 = record.get('n2_correspondence')
            if declaration is not None:
                errors = p._validate_m3_promotion_representation(declaration, item=owners[iid], approved_renderings=[rend[iid]],
                    termbase_tables=terms, producer_task_id=package['producer']['task_id'], label=iid,
                    nomenclature_tables=tables, item_record=record, producer_attachments=producer.get('attachments', []))
                old_record = old[iid]
                old_declaration = (old_record.get('n4_system_review') or {}).get('promotion_representation')
                promotions.append({'batch': package['batch_id'], 'item_id': iid, 'index': index, 'errors': errors,
                    'declared_author': declaration.get('producer_task_id'), 'current_P': package['producer']['task_id'],
                    'prior_P': prior_ref, 'prior_P_root_author': prior.get('producer_task_id'),
                    'declaration_equals_prior': declaration == old_declaration,
                    'conditional_carrier_equals_prior': (record.get('actual_uses') or {}).get('conditional_carrier') == (old_record.get('actual_uses') or {}).get('conditional_carrier'),
                    'C': {key: cs[iid].get(key) for key in ('item_subject_sha256', 'recommendation', 'current_P_pointer', 'reason')},
                    'A': {key: acts[iid].get(key) for key in ('item_subject_sha256', 'selected_rendering_id', 'disposition', 'current_P_pointer', 'current_C_pointer', 'counter_opinion_disposition', 'reason')}})
            if isinstance(n2, dict) and n2.get('disposition') == 'proper-name-pinyin-route':
                orthographic = [r for r in tables['english-precedents'] if r['item_id'] == iid and r['status'] == 'verified'
                    and r['evidence_type'] == 'analytical-equivalent' and r['source_id'] in n2.get('source_ids', [])
                    and p._is_chinese_orthographic_reference(sources.get(r['source_id']))]
                if orthographic and (not isinstance(n2.get('justification'), str) or not n2['justification'].strip()):
                    apps = n2.get('source_applications')
                    pinyin.append({'batch': package['batch_id'], 'item_id': iid, 'index': index, 'selected_rendering_id': record['selected_rendering_id'],
                        'selected_english': rend[iid]['english_form'], 'source_ids': n2.get('source_ids'), 'applications': apps,
                        'orthographic_ENPR': [{k: r[k] for k in ('precedent_id', 'item_id', 'english_form', 'source_id', 'evidence_type', 'status')} for r in orthographic],
                        'apps_equal_prior': apps == (old[iid].get('n2_correspondence') or {}).get('source_applications'),
                        'C': {key: cs[iid].get(key) for key in ('item_subject_sha256', 'recommendation', 'current_P_pointer', 'reason')},
                        'A': {key: acts[iid].get(key) for key in ('item_subject_sha256', 'selected_rendering_id', 'disposition', 'current_P_pointer', 'current_C_pointer', 'counter_opinion_disposition', 'reason')}})
        contexts[package['batch_id']] = {'producer_task_id': producer.get('producer_task_id'),
            'confirmation': {key: producer[key] for key in ('current_producer_confirmation', 'actual_producer_confirmation', 'producer_confirmation') if key in producer},
            'inheritance_flag': producer['final_binding_and_inheritance'].get('unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited')}
    summary = {'promotion_count': len(promotions), 'promotion_errors': sum(len(r['errors']) for r in promotions),
        'promotion_error_shapes': dict(Counter(error.split('.', 1)[1] for row in promotions for error in row['errors'])),
        'promotion_per_batch': dict(Counter(r['batch'] for r in promotions)), 'all_promotions_equal_locked_prior': all(r['declaration_equals_prior'] for r in promotions),
        'pinyin_structured_without_string_count': len(pinyin), 'pinyin_per_batch': dict(Counter(r['batch'] for r in pinyin)),
        'application_key_shapes': [list(keys) for keys in sorted({tuple(sorted(app)) for row in pinyin for app in (row['applications'] or []) if isinstance(app, dict)})],
        'all_pinyin_apps_equal_prior': all(r['apps_equal_prior'] for r in pinyin),
        'all_C_accepted': all(r['C']['recommendation'] == 'accepted' for r in promotions + pinyin),
        'all_A_accepted': all(r['A']['disposition'] == 'accepted' for r in promotions + pinyin),
        'not_a_full_candidate_report': True, 'no_guard': True}
    data = {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'summary': summary, 'promotions': promotions, 'pinyin': pinyin, 'current_P_contexts': contexts}
    (OUT / 'interface-census.json').write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
