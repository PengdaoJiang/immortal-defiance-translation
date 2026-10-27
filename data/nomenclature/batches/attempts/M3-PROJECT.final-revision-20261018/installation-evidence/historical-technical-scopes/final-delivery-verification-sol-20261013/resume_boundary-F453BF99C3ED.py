"""Continue only unfinished independent replay; never substitute a guard.

The two completed real guard reports are retained as past observations, not
reused acceptance proofs. New remaining guard calls execute the public guard.
All outputs and fixtures are local to this independent reproduction directory.
"""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from verify_boundary import ROOT, JOB, CANDIDATE, load_candidate, run_guard, save, load_tables, summary

sys.dont_write_bytecode = True


def main():
    for label in ('original-formal-guard','patched-formal-guard'):
        result=json.loads((JOB/(label+'-summary.json')).read_text(encoding='utf-8'))
        assert result['valid'] and result['error_count']==0
        assert result['chinese_projection_sha256']=='9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC'
        assert (JOB/(label+'-read-set.json')).exists()
    p=load_candidate('continued-path-routing.json')
    results=[]
    expected_projection=p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)['chinese_projection_sha256']
    if not (JOB/'patched-candidate-full-summary.json').exists():
        *_,corpus,critical=p._current_corpus_for_assembly()
        report=p.validate_nomenclature(corpus,critical,nomenclature_dir=CANDIDATE/'nomenclature',manifest_path=CANDIDATE/'nomenclature/manifest.json',
            termbase_dir=CANDIDATE/'termbase',research_sources_path=CANDIDATE/'research/sources.tsv')
        save('patched-candidate-full-summary.json',summary(report))
        before=p.load_json(ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight/nomenclature-full-report.json')
        removed=list((Counter(before['errors'])-Counter(report['errors'])).elements())
        added=list((Counter(report['errors'])-Counter(before['errors'])).elements())
        save('candidate-error-delta.json',{'before_count':len(before['errors']),'after_count':len(report['errors']),'removed_count':len(removed),'added_count':len(added),
            'removed_categories':dict(Counter(e.split(': ',1)[-1] for e in removed)),'added':added,'removed':removed})
        assert report['external_screening']['errors']==[]
    report_summary=p.load_json(JOB/'patched-candidate-full-summary.json')
    delta=p.load_json(JOB/'candidate-error-delta.json')
    assert report_summary['chinese_projection_sha256']==expected_projection and not report_summary['valid']
    assert delta['before_count']==5645 and delta['after_count']==5056 and delta['removed_count']==589 and delta['added_count']==0
    assert report_summary['error_categories']['approved name analysis requires a valid recommended_strategy']==394
    assert report_summary['error_categories']['verified English precedent requires a qualified English-language professional source']==273
    results.append({'test':'real full candidate validation preserves Chinese projection, removes exactly589 and adds0, retains unfinished M3/NAME/source errors','result':'pass'})
    print('PASS real full candidate: 5645 -> 5056, removed589 added0; M3 remains invalid',flush=True)
    installed=JOB/'fixtures/installed/nomenclature'
    if not (JOB/'installed-NAME-real-guard-summary.json').exists():
        installed.mkdir(parents=True,exist_ok=True)
        for name in p.NOMENCLATURE_TABLE_SCHEMAS:
            shutil.copyfile(ROOT/'data/nomenclature'/(name+'.tsv'),installed/(name+'.tsv'))
        shutil.copyfile(ROOT/'data/nomenclature/manifest.json',installed/'manifest.json')
        shutil.copyfile(CANDIDATE/'nomenclature/name-analysis.tsv',installed/'name-analysis.tsv')
        p.NOMENCLATURE_DIR=installed
        p.NOMENCLATURE_MANIFEST_PATH=installed/'manifest.json'
        installed_report=run_guard(p,'installed-NAME-real-guard')
        assert installed_report['valid'] and installed_report['chinese_projection_sha256']==expected_projection
    installed_summary=p.load_json(JOB/'installed-NAME-real-guard-summary.json')
    assert installed_summary['valid'] and installed_summary['error_count']==0 and installed_summary['chinese_projection_sha256']==expected_projection
    p.NOMENCLATURE_DIR=installed
    p.NOMENCLATURE_MANIFEST_PATH=installed/'manifest.json'
    deps=p.load_json(JOB/'installed-NAME-real-guard-read-set.json')['dependencies']
    assert any(str(installed/'name-analysis.tsv').lower()==row['path'].lower() for row in deps)
    results.append({'test':'actual installed NAME public guard and actual installed input read path','result':'pass'})
    if not (JOB/'installed-notes-rejection.json').exists():
        data=(installed/'name-analysis.tsv').read_bytes()
        values=p._read_exact_tsv_rows(installed/'name-analysis.tsv',p.NOMENCLATURE_TABLE_SCHEMAS['name-analysis'],label='independent installed fixture')
        index=next(i for i,row in enumerate(values) if row['name_analysis_id']=='NAME-000886')
        values[index]['notes']+='fixture-drift'
        try:
            (installed/'name-analysis.tsv').write_text(p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS['name-analysis'],values),encoding='utf-8')
            try:
                p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
            except p.PipelineError as exc:
                assert 'independently accepted current M1 and M2' in str(exc)
                save('installed-notes-rejection.json',{'result':'rejected by the real public guard','error':str(exc),'not_an_acceptance_proof':True})
            else:
                raise AssertionError('real installed notes drift wrongly passed')
        finally:
            (installed/'name-analysis.tsv').write_bytes(data)
    results.append({'test':'actual installed public guard rejects NAME notes drift','result':'pass'})
    save('continued-tests-results.json',{'canonical_task_id':'/root/m3_final_delivery_verification_sol','tests':results,'failed':0,
        'two_earlier_completed_guards_are_past_observations_not_reuse_proofs':True,'acceptance_claim':False})
    print('PASS unfinished candidate/installation/notes segment; original and patched formal guards not rerun',flush=True)


if __name__=='__main__':
    main()
