"""Mechanically project the completed readable C into the existing M1 contract.

No literary verdict is inferred here. Every recommendation is explicitly
authorized by counter-review.md; task identities remain for host binding.
"""
import csv
import hashlib
import importlib.util
import io
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PJOB = ROOT/'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
PKG = PJOB/'package'
TAG = 'r1-source-merge-30-20261003'
SUPPORT = f'data/alignment/carryover/{TAG}'

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def jb(value):
    return (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8')

def write(path, data):
    path.relative_to(JOB)
    assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)

def main():
    assert not (JOB/'frozen-files.json').exists()
    checks=read(JOB/'audit-verified/checks.json')
    assert checks['batch_count']==182 and checks['scope_count']==2093 and checks['guard_tests_returncode']==0
    assert checks['M1_formal_acceptance'] is False
    original=read(JOB/'original-subject-check.json')
    assert original['all_original_scope_subjects_checked']==2093
    # Before issuing this C, the exact frozen P input is rechecked once more.
    for r in read(PJOB/'frozen-files.json')['files']:
        data=(PJOB/r['path']).read_bytes()
        assert len(data)==r['bytes'] and sha(data)==r['sha256']
    iso=JOB/'audit-verified/isolated'
    sys.path.insert(0,str(iso/'scripts'))
    spec=importlib.util.spec_from_file_location('counter_contract',iso/'scripts/novel_pipeline.py')
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
    readable=(JOB/'counter-review.md').read_bytes()
    readable_path=f'{SUPPORT}/counter-review.md'
    write(JOB/'delivery'/readable_path,readable)
    readable_sha=sha(readable)
    index=read(PKG/'batch-index.json')
    with (PKG/'candidate-producer-receipts.unbound.tsv').open(encoding='utf-8',newline='') as f:
        reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames;Ps=list(reader)
    assert len(Ps)==len(index)==182
    created=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    entries=[];receipts=[];seen=[];statuses=Counter()
    for i,(e,ptemplate) in enumerate(zip(index,Ps,strict=True)):
        P=read(PKG/'delivery'/e['producer_path'])
        assert ptemplate['scope_id']==e['batch_id']==P['batch_id']
        assert ptemplate['receipt_id']==f'RCP-20261003-{4000+i}'
        assert ptemplate['output_sha256']==e['producer_sha256']==sha((PKG/'delivery'/e['producer_path']).read_bytes())
        C={'schema_version':1,'dossier_type':'m1-alignment-batch-counter-review','stage':'M1',
           'batch_id':P['batch_id'],'producer_receipt_id':ptemplate['receipt_id'],
           'producer_output_sha256':e['producer_sha256'],'subject_sha256':P['subject_sha256'],
           'scope_reviews':[{'scope_id':r['scope_id'],'scope_subject_sha256':r['scope_subject_sha256'],
                             'recommendation':r['review_status']} for r in P['scope_records']],
           'readable_review':{'path':readable_path,'sha256':readable_sha,
               'responsibility':'final 30 implementation and all182 responsibility inheritance; no new full-book discovery'},
           'identity_binding':'host only: this invocation thread.started; no invented or inherited task ID',
           'producer_receipt_binding':'reserved exact P ID; host must bind final producer and issue before formal assembly',
           'formal_acceptance':False}
        assert not (p.M1_ALIGNMENT_REVIEW_REQUIRED_KEYS-set(C))
        assert [r['scope_id'] for r in C['scope_reviews']]==e['scope_ids']
        assert len({r['scope_id'] for r in C['scope_reviews']})==len(e['scope_ids'])
        for a,b in zip(C['scope_reviews'],P['scope_records'],strict=True):
            assert not (p.M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS-set(a))
            assert a['recommendation'] in ['approved','unresolvable']
            assert a['scope_subject_sha256']==b['scope_subject_sha256']
            seen.append(a['scope_id']);statuses[a['recommendation']]+=1
        rel=f'data/alignment/batches/{P["batch_id"]}.{TAG}.counter-review.json'
        data=jb(C);write(JOB/'delivery'/rel,data)
        receipt={'receipt_id':f'RCP-20261003-{5000+i}','task_id':'','role':'counter-reviewer','stage':'M1',
                 'scope_id':P['batch_id'],'input_sha256':e['producer_sha256'],'output_path':rel,
                 'output_sha256':sha(data),'review_of_receipt_id':ptemplate['receipt_id'],
                 'context_policy':'full-context','status':'completed','created_at':created,
                 'notes':'Unbound actual C output; host identity binding required; readable locked review and assembly conditions in artifact.'}
        assert list(receipt)==header
        receipts.append(receipt)
        entries.append({'batch_id':P['batch_id'],'scope_ids':e['scope_ids'],
                        'counter_review_path':rel,'counter_review_sha256':sha(data),
                        'counter_review_receipt_id_reserved':receipt['receipt_id'],
                        'producer_receipt_id_reserved':ptemplate['receipt_id'],
                        'producer_output_sha256':e['producer_sha256'],'subject_sha256':P['subject_sha256']})
    assert len(seen)==len(set(seen))==2093
    assert statuses==Counter(approved=2036,unresolvable=57)
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=header,delimiter='\t',lineterminator='\n')
    writer.writeheader();writer.writerows(receipts)
    receipt_bytes=stream.getvalue().encode('utf-8')
    write(JOB/'candidate-counter-receipts.unbound.tsv',receipt_bytes)
    write(JOB/'delivery'/f'{SUPPORT}/counter-receipts.unbound.tsv',receipt_bytes)
    addition=read(JOB/'audit-verified/volume-plan-addition.json')
    observation=read(JOB/'audit-verified/pipeline-version-observation.json')
    m2impact=read(PKG/'m2-source-impact.json')
    old_errors=set(read(ROOT/'build/reports/nomenclature-qa.json')['errors'])
    final_errors=set(read(PKG/'m2-stale-diagnostic.json')['errors'])
    errors29=set(read(ROOT/'build/staging/m1-source-merge-20261003-a/build/reports/nomenclature-qa.json')['errors'])
    assert len(final_errors-errors29)==3 and not errors29-final_errors
    assert sorted(final_errors-errors29)==sorted(m2impact['added_vs29'])
    doc={'schema_version':1,'stage':'M1','role':'counter-reviewer','task_id':None,
         'identity_binding':'host binds only this invocation thread.started; templates not directly issuable',
         'state':'completed-C-awaiting-real-A-and-formal-assembly','formal_acceptance':False,
         'producer_task_id':'01a101dc-83b5-7a00-baff-6673b965334a',
         'producer_job':PJOB.relative_to(ROOT).as_posix(),
         'producer_frozen_list_sha256':sha((PJOB/'frozen-files.json').read_bytes()),
         'producer_batch_index_sha256':sha((PKG/'batch-index.json').read_bytes()),
         'readable_review':{'path':readable_path,'sha256':readable_sha},
         'counter_review_count':182,'scope_count':2093,'recommendation_counts':dict(statuses),
         'assembly_conditions':[{'kind':'mechanical-file-set-addition','details':addition},
             {'kind':'specified-pipeline-required','expected_sha256':observation['specified_sha256'],
              'main_observed_sha256':observation['main_observed_sha256'],
              'observation_does_not_invalidate_frozen_producer':True}],
         'M2_diagnostic_delta_verified_only':{'errors_old':len(old_errors),'errors29':len(errors29),'errors_final':len(final_errors),
             'added_vs29':sorted(final_errors-errors29),'removed_vs29':[],'M2_passed':False},
         'counter_receipts':{'path':f'{SUPPORT}/counter-receipts.unbound.tsv','sha256':sha(receipt_bytes),
                            'range':'RCP-20261003-5000..5181','task_id_unbound':True},'batches':entries}
    write(JOB/'delivery-index.json',jb(doc))
    write(JOB/'delivery'/f'{SUPPORT}/counter-review-index.json',jb(doc))
    # Freeze only completed delivery and reproducible audit evidence. Failed
    # unsubmitted scratch attempts and copied corpora are not deliverables.
    selected=[JOB/'counter-review.md',JOB/'emit_counter.py',JOB/'audit_final.py',
              JOB/'original-subject-check.json',JOB/'candidate-counter-receipts.unbound.tsv',JOB/'delivery-index.json']
    selected.extend(q for q in (JOB/'delivery').rglob('*') if q.is_file())
    selected.extend(q for q in (JOB/'audit-verified').glob('*') if q.is_file())
    files=[{'path':q.relative_to(JOB).as_posix(),'bytes':q.stat().st_size,'sha256':sha(q.read_bytes())} for q in sorted(set(selected))]
    freeze={'schema_version':1,'state':'frozen-completed-C-awaiting-A','frozen_at':created,'task_id':None,
            'identity_binding':'host records actual identity from this invocation thread.started only','formal_acceptance':False,
            'counter_review_count':182,'scope_count':2093,'producer_task_id':doc['producer_task_id'],
            'producer_frozen_list_sha256':doc['producer_frozen_list_sha256'],'files':files}
    write(JOB/'frozen-files.json',jb(freeze))
    print(json.dumps({'counter_review_files':len(entries),'scope_count':len(seen),'recommendations':dict(statuses),
                      'frozen_file_count':len(files),'formal_acceptance':False},ensure_ascii=False))

if __name__=='__main__':
    main()
