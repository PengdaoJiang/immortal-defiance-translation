"""Actual interface bindings only; never calls the real-project M2 guard."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
sys.path.insert(0, str(OUT / 'candidate/scripts'))
import novel_pipeline as p

p.ROOT = ROOT  # Workspace path routing only, no validator/guard replacement.
FINAL = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
inputs = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path):
    key = path.relative_to(ROOT).as_posix()
    inputs[key] = {'path': key, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def rows(path):
    with include(path).open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        return list(reader.fieldnames), list(reader)


def main():
    protected = [ROOT / 'scripts/novel_pipeline.py', ROOT / 'data/governance/task-receipts.tsv',
                 ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json', ROOT / 'data/nomenclature/manifest.json']
    before = {path.relative_to(ROOT).as_posix(): sha(path) for path in protected}
    assert before['data/governance/task-receipts.tsv'] == 'C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2'
    header, formal_rows = rows(ROOT / 'data/governance/task-receipts.tsv')
    _, final_rows = rows(FINAL / 'candidate-root/receipts.tsv')
    assert len(formal_rows) == 3488 and len(final_rows) == 54
    registry = OUT / 'actual-installed-history-plus54-check-fixture.tsv'
    with registry.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=header, delimiter='\t', lineterminator='\n')
        writer.writeheader(); writer.writerows(formal_rows + final_rows)
    receipt_check_path = OUT.parent / 'final-installation-delta/incoming-140-check-fixture.tsv'
    receipts = p.validate_task_receipts(receipt_check_path)
    assert receipts['valid'] and receipts['errors'] == []
    include(receipt_check_path)
    tables = {name: rows(FINAL / 'candidate-root/nomenclature' / (name + '.tsv'))[1] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    terms = {name: rows(FINAL / 'candidate-root/termbase' / (name + '.tsv'))[1] for name in p.TERMBASE_TABLE_SCHEMAS}
    owners = {r['item_id']: r for r in tables['items']}
    sources = {r['source_id']: r for r in rows(FINAL / 'candidate-root/research/sources.tsv')[1]}
    approved = {r['item_id']: r for r in tables['rendering-candidates'] if r['status'] == 'approved'}
    packages = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    result = []
    for package in packages:
        producer = load(ROOT / package['producer']['output_path'])
        current_c = load(ROOT / package['counter_reviewer']['output_path'])
        current_a = load(ROOT / package['adjudicator']['output_path'])
        cs = {r['item_id']: (index, r) for index, r in enumerate(current_c['item_reviews'])}
        acts = {r['item_id']: r for r in current_a['item_adjudications']}
        inherited = None
        for index, record in enumerate(producer['item_records']):
            iid = record['item_id']
            declaration = (record.get('n4_system_review') or {}).get('promotion_representation')
            n2 = record.get('n2_correspondence')
            orthographic = [r for r in tables['english-precedents'] if r['item_id'] == iid and r['status'] == 'verified'
                and r['evidence_type'] == 'analytical-equivalent' and isinstance(n2, dict)
                and r['source_id'] in n2.get('source_ids', []) and p._is_chinese_orthographic_reference(sources.get(r['source_id']))]
            structured = bool(orthographic and n2.get('disposition') == 'proper-name-pinyin-route'
                and (not isinstance(n2.get('justification'), str) or not n2['justification'].strip()))
            if declaration is None and not structured:
                continue
            if inherited is None:
                inherited = p._m3_locked_inherited_item_context(producer, package['producer'], receipts, registry)
                include(ROOT / producer['final_binding_and_inheritance']['actual_prior_P']['path'])
            if declaration is not None:
                author = p._m3_inherited_item_carrier_author(inherited, record,
                    ('n4_system_review', 'promotion_representation'), declaration.get('producer_task_id'))
                errors = p._validate_m3_promotion_representation(declaration, item=owners[iid], approved_renderings=[approved[iid]],
                    termbase_tables=terms, producer_task_id=author, label=iid, nomenclature_tables=tables,
                    item_record=record, producer_attachments=producer.get('attachments', []))
                assert not errors, (iid, errors)
                result.append({'item_id': iid, 'kind': 'unchanged-prior-N4', 'author': author, 'errors': errors})
            if structured:
                authors = {app['producer_task_id'] for app in n2['source_applications']}
                assert len(authors) == 1
                author = p._m3_inherited_item_carrier_author(inherited, record, ('n2_correspondence',), next(iter(authors)))
                errors = p._validate_m3_pinyin_source_applications(n2, item=owners[iid], approved_renderings=[approved[iid]],
                    precedents=[r for r in tables['english-precedents'] if r['item_id'] == iid], source_metadata=sources,
                    expected_author=author, orthographic_source_ids={r['source_id'] for r in orthographic}, label=iid)
                assert not errors, (iid, errors)
                result.append({'item_id': iid, 'kind': 'unchanged-structured-orthography', 'author': author, 'errors': errors})
            ci, c = cs[iid]; a = acts[iid]
            assert c['recommendation'] == a['disposition'] == 'accepted' and c['reason'].strip() and a['reason'].strip()
            assert c['item_subject_sha256'] == a['item_subject_sha256'] == record['item_subject_sha256']
            assert a['selected_rendering_id'] == record['selected_rendering_id'] == approved[iid]['rendering_id']
            assert c['current_P_pointer'] == a['current_P_pointer'] == '/item_records/' + str(index)
            assert a['current_C_pointer'] == '/item_reviews/' + str(ci)
        if inherited is not None:
            for key in ('producer', 'counter_reviewer', 'adjudicator'):
                receipt = package[key]
                assert sha(ROOT / receipt['output_path']) == receipt['output_sha256']
            assert p.validate_receipt_chain(receipts, producer_receipt_id=package['producer']['receipt_id'],
                review_receipt_id=package['counter_reviewer']['receipt_id'], adjudication_receipt_id=package['adjudicator']['receipt_id'],
                stage='M3', scope_id=package['batch_id'], dossier_path=package['producer']['output_path'], subject_sha256=package['subject_sha256']) == []
    assert sum(r['kind'] == 'unchanged-prior-N4' for r in result) == 47
    assert sum(r['kind'] == 'unchanged-structured-orthography' for r in result) == 273
    assert before == {path.relative_to(ROOT).as_posix(): sha(path) for path in protected}
    for path in protected:
        include(path)
    (OUT / 'actual-interface-results.json').write_text(json.dumps({'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'candidate_pipeline_sha256': sha(OUT / 'candidate/scripts/novel_pipeline.py'), 'promotion_count': 47, 'pinyin_count': 273,
        'interface_errors': 0, 'actual_P_C_A_fields_and_hashes_checked': True, 'results': result,
        'no_real_project_guard_or_full_candidate_QA': True, 'private_bindings_are_not_acceptance': True,
        'protected_before_after_equal': before}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    (OUT / 'actual-interface-input-locks.json').write_text(json.dumps({'files': [inputs[key] for key in sorted(inputs)]}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print('Actual 47 N4 + 273 structured N2 bindings: zero interface errors; no real-project guard.', flush=True)


if __name__ == '__main__':
    main()
