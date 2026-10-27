"""Apply the explicitly supported C governance-only delta in this job's copy."""
import shutil, sys
from audit import *
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as n
base=read(OUT/'standard-candidate-validation.json')
delta=read(OUT/'actual-table-differences.json')['name-analysis']['changes']
assert len(delta)==106
dest=OUT/'governance-projection-check'
(dest/'nomenclature').mkdir(parents=True,exist_ok=True)
for src in (CAND/'nomenclature').iterdir():
    if src.is_file(): shutil.copyfile(src,dest/'nomenclature'/src.name)
rs=rows(dest/'nomenclature/name-analysis.tsv');by={r['name_analysis_id']:r for r in rs}
changes=[]
for d in delta:
    assert len(d['changes'])==1 and d['changes'][0]['pointer']=='/review_receipt_id'
    r=by[d['id']];before=r['review_receipt_id'];assert before==d['changes'][0]['after']
    changes.append({'name_analysis_id':d['id'],'item_id':r['item_id'],'field':'review_receipt_id','official_before':d['changes'][0]['before'],'locked_p_before':before,'after':'RCP-20261007-4002'})
    r['review_receipt_id']='RCP-20261007-4002'
with (dest/'nomenclature/name-analysis.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rs[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rs)
after_diff=tdiff(CAND/'nomenclature/name-analysis.tsv',dest/'nomenclature/name-analysis.tsv')
assert len(after_diff['changes'])==106 and not after_diff['added'] and not after_diff['removed']
assert all(len(r['changes'])==1 and r['changes'][0]['pointer']=='/review_receipt_id' for r in after_diff['changes'])
save('name106-review-receipt-delta.json',{'schema_version':1,'status':'C-supported-governance-delta-awaiting-third-A-and-root-merge','task_id':'01a11436-4252-73e0-b918-187e69fc8ac5','table':'data/nomenclature/name-analysis.tsv','locked_p_table_sha256':sha(CAND/'nomenclature/name-analysis.tsv'),'official_before_table_sha256':sha(ROOT/'data/nomenclature/name-analysis.tsv'),'candidate_after_table_sha256':sha(dest/'nomenclature/name-analysis.tsv'),'scope_note':'仅接续本次有限版本反审责任；原106姓名实质P/C/A不改署，完整旧中文内容及限制逐字段不变。','changes':changes})
_,_,_,_,corpus,critical=n._current_corpus_for_assembly()
report=n.validate_nomenclature(corpus,critical,nomenclature_dir=dest/'nomenclature',research_sources_path=CAND/'research/sources.tsv',receipt_path=CAND/'task-receipts.tsv',_chinese_only=True)
save('standard-governance-projection-validation.json',report)
subject=n.m2_nomenclature_snapshot_subject_sha256(report,critical)
assert subject==n.m2_nomenclature_snapshot_subject_sha256(base,critical)=='4A1F772882D4D5C5844B26DF26FD3839AB34AD23051476BD87528C8D11EB297B'
assert report['chinese_projection_sha256']==base['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
summary={'subject_before_after':subject,'projection_before_after':report['chinese_projection_sha256'],'screening_before_after':report['external_screening']['screening_sha256'],'subject_unchanged':True,'governance_only_fields':106,'valid':report['valid'],'error_count':len(report['errors']),'warning_count':len(report['warnings']),'receipt_registry_basis':'锁P原registry；本检查只证明治理字段不改subject，未预填C或A收据，非接受QA。'}
save('governance-projection-summary.json',summary)
print(json.dumps(summary,ensure_ascii=False))
