"""One bounded, guarded activation using the existing rollback-capable writer."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CANDIDATE = JOB/'candidate'
REVIEW = ROOT/'build/cli-construction/resume-m2-route-takeover-short-counter-20261004-a/job-01'
PYTHON = '[historical staging]/nlp-py313/Scripts/python.exe'
PREFIX = 'data/governance/incidents/m2-external-route-20261004'
PROOF = 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
EXPECTED_FREEZE = '327328B47DAFE42D1A3A13C4382B04C6CC8362E87F94DA71CF9650C6B08594ED'

def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest().upper()

def sha(path):
    return sha_bytes(path.read_bytes())

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def encoded(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')

def run(command, label, expected):
    done=subprocess.run([PYTHON,'-B','-X','utf8',*command],cwd=ROOT,capture_output=True,encoding='utf-8')
    (JOB/(label+'.stdout.log')).write_text(done.stdout,encoding='utf-8')
    (JOB/(label+'.stderr.log')).write_text(done.stderr,encoding='utf-8')
    if done.returncode not in expected:
        raise RuntimeError(f'{label}: exit {done.returncode}; inspect logs')
    return done.returncode

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    if (JOB/'adoption-result.json').exists():
        raise RuntimeError('Already adopted; never rerun this transaction')
    assert sha(JOB/'freeze.json')==EXPECTED_FREEZE
    freeze=load(JOB/'freeze.json')
    request=load(REVIEW/'request.json')
    assert request['status']=='completed' and request['exit_code']==0
    review_binding=load(REVIEW/'review-binding.json')
    assert review_binding['task_id']==request['task_id']!=freeze['producer_task_id']
    assert review_binding['subject_sha256']==freeze['technical_subject_sha256']
    assert review_binding['disposition']=='verified-technical-only'
    assert review_binding['readable_evidence']=={'path':PREFIX+'.counter-review.md','sha256':sha(REVIEW/'technical-review.md')}
    assert review_binding['producer_output_sha256']==sha(CANDIDATE/(PREFIX+'.producer.json'))
    payloads={}
    for ref in freeze['files']:
        source=CANDIDATE/ref['path']
        assert sha(source)==ref['sha256'],ref['path']
        target=ROOT/ref['path']
        before=JOB/'before'/ref['path']
        if before.exists():
            assert target.exists() and target.read_bytes()==before.read_bytes(),f'Concurrent drift: {ref["path"]}'
        else:
            assert not target.exists(),f'Unexpected existing target: {ref["path"]}'
        payloads[target]=source.read_bytes()
    payloads[ROOT/(PREFIX+'.counter-review.md')]=(REVIEW/'technical-review.md').read_bytes()
    payloads[ROOT/(PREFIX+'.counter-review.json')]=(REVIEW/'review-binding.json').read_bytes()
    proof=json.loads(payloads[ROOT/PROOF])
    proof['technical_evidence'].append({'task_id':request['task_id'],'artifact':{
        'path':PREFIX+'.counter-review.json','sha256':sha(REVIEW/'review-binding.json')}})
    payloads[ROOT/PROOF]=encoded(proof)
    protected=['仙逆.txt','data/editorial/patches.json','data/editorial/gate.json',
        'data/governance/task-receipts.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json',
        'data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/n0-inventory-coverage.tsv',
        'data/research/sources.tsv','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl']
    protected_locks={name:sha(ROOT/name) for name in protected}
    summary={'producer_task_id':freeze['producer_task_id'],'counter_task_id':request['task_id'],
        'payloads':[{'path':path.relative_to(ROOT).as_posix(),'sha256':sha_bytes(raw)} for path,raw in payloads.items()],
        'protected':protected_locks,'literary_acceptance_changed':False}
    (JOB/'adoption-plan.json').write_bytes(encoded(summary))
    if not args.apply:
        print(json.dumps({'ready':True,'write_count':len(payloads),'formal_writes':False}))
        return
    sys.path.insert(0,str(ROOT/'scripts'))
    import novel_pipeline as pipeline
    results={}
    def verify():
        # The standard QA command invokes run_build itself; do not rebuild the
        # full corpus twice merely to obtain two labels for the same check.
        results['build_entry']='standard nomenclature-qa invokes run_build'
        results['nomenclature_qa_exit']=run(['scripts/novel_pipeline.py','nomenclature-qa'],'formal-nomenclature-qa',{2})
        report=load(ROOT/'build/reports/nomenclature-qa.json')
        milestones=load(ROOT/'build/reports/milestones.json')
        rows={row['milestone_id']:row for row in milestones['milestones']}
        assert rows['M0']['state']=='accepted',rows['M0']
        assert rows['M1']['state']=='accepted',rows['M1']
        assert rows['M2']['state']!='accepted' and rows['M3']['state']=='blocked'
        assert rows['M2']['machine_profile']=='zh-nomenclature-external-screening-final-v2'
        assert 'all_input_dispositions_complete' in rows['M2']['machine_checks']
        assert 'whole_corpus_inventory_complete' not in rows['M2']['machine_checks']
        assert report['acceptance_profile']=='zh-external-screening-v2'
        assert not report['valid'] and not report['chinese_research_complete']
        assert report['external_screening']['input_total']==3744
        assert report['external_screening']['disposed_inputs']==0
        for name,digest in protected_locks.items():
            assert sha(ROOT/name)==digest,f'Protected content changed: {name}'
        results.update(states={key:rows[key]['state'] for key in ('M0','M1','M2','M3')},
            input_total=report['external_screening']['input_total'],m2_error_count=len(report['errors']),
            historical_n0_complete=report['inventory_coverage']['complete'])
        results['targeted_tests_exit']=run(['-m','unittest','discover','-s','tests','-p','test_m2_external*.py','-v'],'formal-targeted-tests',{0})
    try:
        pipeline._atomic_replace_file_set(payloads,verify=verify)
    except Exception:
        run(['scripts/novel_pipeline.py','build'],'rollback-rebuild',{0,2})
        raise
    (JOB/'adoption-result.json').write_bytes(encoded({**summary,'verification':results,'adopted':True}))
    print(json.dumps(results,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
