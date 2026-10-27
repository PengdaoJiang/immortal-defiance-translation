"""One real merged-code M2 guard, read-only root inputs, no acceptance reuse."""
import hashlib
from pathlib import Path
from verify_boundary import ROOT, JOB, load_candidate, run_guard, save


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    assert sha(JOB/'candidate/scripts/novel_pipeline.py')=='FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C'
    assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    protected=[ROOT/'scripts/novel_pipeline.py',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json',ROOT/'data/governance/task-receipts.tsv']
    before={str(path):sha(path) for path in protected}
    p=load_candidate('merged-real-guard-path-routing.json')
    report=run_guard(p,'merged-current-formal-real-guard')
    assert report['valid'] and not report['errors']
    assert report['chinese_projection_sha256']=='9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC'
    assert report['accepted_m3_batches']==0 and not report['english_naming_complete']
    assert {str(path):sha(path) for path in protected}==before
    save('merged-guard-checks.json',{'canonical_task_id':'/root/m3_final_delivery_verification_sol','actual_public_guard_executed':True,
        'candidate_code_sha256':sha(JOB/'candidate/scripts/novel_pipeline.py'),'protected_input_hashes_unchanged':before,
        'not_installed_and_no_M3_acceptance':True})
    print('PASS actual merged M2 guard; formal code/snapshot/registry unchanged; M3 unaccepted',flush=True)


if __name__=='__main__':
    main()
