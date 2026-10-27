import sys, json, time
from audit import ROOT, JOB, CAND, OUT, save
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as n

start=time.time()
_,_,_,_,corpus,critical=n._current_corpus_for_assembly()
report=n.validate_nomenclature(corpus,critical,nomenclature_dir=CAND/'nomenclature',research_sources_path=CAND/'research/sources.tsv',receipt_path=CAND/'task-receipts.tsv',_chinese_only=True)
save('standard-candidate-validation.json',report)
summary={k:report.get(k) for k in ['valid','errors','warnings','chinese_projection_sha256','item_count','chinese_research_complete']}
summary.update(critical_sha256=critical,subject_sha256=n.m2_nomenclature_snapshot_subject_sha256(report,critical),elapsed_seconds=round(time.time()-start,2))
summary['external_screening']={k:report['external_screening'].get(k) for k in ['valid','complete','input_total','disposed_inputs','external_required_inputs','external_satisfied_inputs','input_census_sha256','screening_sha256','prior_snapshot','errors']}
save('standard-candidate-summary.json',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2))
