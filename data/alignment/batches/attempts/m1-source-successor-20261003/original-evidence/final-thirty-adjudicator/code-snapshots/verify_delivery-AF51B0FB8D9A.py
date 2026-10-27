"""Validate this A projection without assembling or issuing any receipts."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT/'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
C = ROOT/'build/cli-construction/resume-m1-final-thirty-counter-20261003-a/job-01'
PKG = P/'package'

def load(path):
    return json.loads(path.read_bytes())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    idx = load(JOB/'delivery-index.json')
    upstream = {b['batch_id']:b for b in load(PKG/'batch-index.json')}
    counter = {b['batch_id']:b for b in load(C/'delivery-index.json')['batches']}
    records = {r['scope_id']:r for r in load(PKG/'scope-payload-projection.json')}
    template_path = JOB/'delivery'/idx['adjudicator_receipts']['path']
    with template_path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream,delimiter='\t')
        assert reader.fieldnames == ['receipt_id','task_id','role','stage','scope_id','input_sha256','output_path','output_sha256','review_of_receipt_id','context_policy','status','created_at','notes']
        templates = list(reader)
    assert len(templates) == len(idx['batches']) == 182
    template_by_scope = {t['scope_id']:t for t in templates}
    assert len(template_by_scope) == 182
    with (ROOT/'data/governance/task-receipts.tsv').open(encoding='utf-8-sig',newline='') as stream:
        issued_ids = {r['receipt_id'] for r in csv.DictReader(stream,delimiter='\t')}
    seen, batch_ids, counts = [], [], Counter()
    for i, row in enumerate(idx['batches']):
        bid = row['batch_id']
        path = JOB/'delivery'/row['output_path']
        doc, up, cp = load(path), upstream[bid], counter[bid]
        pd = load(PKG/'delivery'/up['producer_path'])
        cd = load(C/'delivery'/cp['counter_review_path'])
        template = template_by_scope[bid]
        assert sha(path) == row['output_sha256'] == template['output_sha256']
        assert path.name == f'{bid}.r1-source-merge-30-20261003.adjudication.json'
        assert doc['schema_version'] == 1 and doc['stage'] == 'M1'
        assert doc['dossier_type'] == 'm1-alignment-batch-adjudication' and doc['batch_id'] == bid
        assert doc['disposition'] == 'accepted' and doc['formal_acceptance'] is False
        assert doc['producer_receipt_id'] == cd['producer_receipt_id'] == f'RCP-20261003-{4000+i}'
        assert doc['review_receipt_id'] == template['review_of_receipt_id'] == f'RCP-20261003-{5000+i}'
        assert template['receipt_id'] == row['receipt_id_reserved'] == f'RCP-20261003-{6000+i}'
        assert template['receipt_id'] not in issued_ids
        assert doc['review_output_sha256'] == sha(C/'delivery'/cp['counter_review_path']) == template['input_sha256']
        assert doc['producer_output_sha256'] == sha(PKG/'delivery'/up['producer_path']) == cd['producer_output_sha256']
        assert doc['subject_sha256'] == pd['subject_sha256'] == cd['subject_sha256']
        assert [s['scope_id'] for s in doc['scope_adjudications']] == up['scope_ids']
        assert len(doc['scope_adjudications']) == row['scope_count']
        ps = {s['scope_id']:s for s in pd['scope_records']}
        cs = {s['scope_id']:s for s in cd['scope_reviews']}
        for decision in doc['scope_adjudications']:
            sid = decision['scope_id']
            assert decision['scope_subject_sha256'] == ps[sid]['scope_subject_sha256'] == cs[sid]['scope_subject_sha256']
            assert decision['disposition'] == records[sid]['review_status'] == cs[sid]['recommendation']
            counts[decision['disposition']] += 1
            seen.append(sid)
        readable = doc['readable_adjudication']
        assert sha(JOB/'delivery'/readable['path']) == readable['sha256'] == sha(JOB/'adjudication.md')
        assert template['task_id'] == '' and template['role'] == 'adjudicator' and template['stage'] == 'M1'
        assert template['status'] == 'accepted' and template['context_policy'] == 'full-context'
        assert template['output_path'] == row['output_path']
        batch_ids.append(bid)
    assert len(batch_ids) == len(set(batch_ids)) == 182
    assert set(batch_ids) == set(upstream) == set(counter)
    assert len(seen) == len(set(seen)) == 2093 and set(seen) == set(records)
    assert counts == {'approved':2036,'unresolvable':57} == idx['scope_dispositions']
    assert len(list((JOB/'delivery/data/alignment/batches').glob('*.json'))) == 182
    assert sha(template_path) == idx['adjudicator_receipts']['sha256']
    supplement = JOB/'delivery'/idx['assembly_addendum']['path']
    assert sha(supplement) == idx['assembly_addendum']['sha256']
    addendum = load(supplement)
    for item in addendum['append_ready_bytes']:
        assert sha(ROOT/item['source']) == item['after']['sha256']
    assert sha(ROOT/addendum['required_code']['source']) == addendum['required_code']['sha256']
    assert b'\n' in (JOB/'adjudication.md').read_bytes()
    report = {'state':'passed-A-delivery-contract-validation', 'A_count':182, 'scope_count':2093,
              'scope_dispositions':dict(counts), 'all_P_C_A_subjects_and_output_bindings_match':True,
              'all_scope_ids_unique_and_complete':True, 'all_A_JSON_lock_same_readable_bytes':True,
              'A_receipt_templates_unbound':True, 'A_reserved_ids_unused':True,
              'assembly_addendum_exact_source_bytes_verified':True, 'no_assembler_or_registry_mutation':True,
              'formal_acceptance':False, 'readable_sha256':sha(JOB/'adjudication.md'),
              'delivery_index_sha256':sha(JOB/'delivery-index.json')}
    frozen = JOB/'frozen-files.json'
    if not frozen.exists():
        (JOB/'delivery-validation.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    else:
        assert report == load(JOB/'delivery-validation.json')
        for row in load(frozen)['files']:
            path = JOB/row['path']
            assert path.stat().st_size == row['bytes'] and sha(path) == row['sha256']
    print(json.dumps(report,ensure_ascii=False))

if __name__ == '__main__':
    main()
