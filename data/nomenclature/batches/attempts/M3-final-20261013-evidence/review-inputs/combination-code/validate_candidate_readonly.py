"""Run unmodified existing validators against matched candidate tables/sources.

This is not m3-assemble. All failures remain visible; expected receipt and
acceptance dependencies are labelled rather than forged or silently removed.
"""
import argparse,json,re,sys
from collections import Counter
from pathlib import Path
from prepare_use_association import sha,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--candidate',required=True);ap.add_argument('--candidate-lock',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    src=WORK/a.candidate;candidate=src/'candidate-root';out=WORK/a.output;assert not out.exists()
    locked=verify(src/'output-locks.json',a.candidate_lock)
    sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
    actual_code=sha(ROOT/'scripts/novel_pipeline.py');assert actual_code=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    config,diplomatic,lines,critical_records,corpus,critical_hash=np._current_corpus_for_assembly()
    print('Running matched candidate termbase and nomenclature validators; no writes or receipts',flush=True)
    terms=np.validate_termbase(config,corpus,diplomatic,lines,critical_records,termbase_dir=candidate/'termbase')
    names=np.validate_nomenclature(corpus,critical_hash,nomenclature_dir=candidate/'nomenclature',manifest_path=candidate/'nomenclature/manifest.json',research_sources_path=candidate/'research/sources.tsv',termbase_dir=candidate/'termbase',receipt_path=ROOT/'data/governance/task-receipts.tsv')
    verify(src/'output-locks.json',a.candidate_lock)
    expected=[];other=[]
    patterns=(r'receipt',r'accepted M3',r'accepted.*dossier',r'M3.*accepted',r'approval requires',r'approved name rendering requires exactly one approved name analysis')
    for message in names.get('errors',[]):
        (expected if any(re.search(p,message,re.I) for p in patterns) else other).append(message)
    out.mkdir()
    save(out/'termbase-full-report.json',terms);save(out/'nomenclature-full-report.json',names)
    report={'status':'read-only candidate preflight, not acceptance','mechanical_task_id':'/root/m3_final_combination_astra','pipeline_sha256':actual_code,'candidate_output_lock_sha256':a.candidate_lock,'candidate_nomenclature_termbase_sources_matched':True,'current_formal_receipts_read_without_fabrication':True,'termbase_valid':terms.get('valid'),'termbase_errors':terms.get('errors',[]),'nomenclature_valid':names.get('valid'),'nomenclature_error_count':len(names.get('errors',[])),'receipt_acceptance_or_final_NAME_status_dependencies':expected,'other_errors_not_suppressed':other,'warning_count':len(names.get('warnings',[])),'no_formal_or_candidate_tables_modified':True}
    save(out/'report.json',report);save(out/'input-lock.json',{'candidate':locked,'script_sha256':sha(Path(__file__))})
    save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.iterdir()) if p.is_file()]})
    print(json.dumps({'output':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'termbase_errors':len(terms.get('errors',[])),'nomenclature_errors':len(names.get('errors',[])),'expected_dependencies':len(expected),'other_errors':len(other)},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
