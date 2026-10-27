"""Correct complete corpus anchors for the existing structural screening check."""
import json
import sys
from pathlib import Path
from prepare_use_association import sha, js, tsv, save, rel, verify
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
CANDIDATE=WORK/'canglong-2146-m2-narrow-v1'
OUT=WORK/'canglong-2146-screening-check-v2'


def main():
    assert not OUT.exists()
    lock=verify(CANDIDATE/'output-locks.json','80BC5B11A6269AD7306BF3EF310BD8CB1C8F05A2AEBF81AA84252A04425E7399')
    sys.path.insert(0,str(ROOT/'scripts'))
    import novel_pipeline as np
    before={str(p):sha(p) for p in (ROOT/'scripts/novel_pipeline.py',np.TASK_RECEIPTS_PATH,np.M2_NOMENCLATURE_SNAPSHOT_PATH)}
    nom=CANDIDATE/'candidate-root/nomenclature'
    tables={n:tsv(nom/(n+'.tsv')) for n in np.NOMENCLATURE_TABLE_SCHEMAS}
    owners={r['item_id']:r for r in tables['items']}
    _,_,_,_,corpus,critical=np._current_corpus_for_assembly()
    anchors={p.paragraph_id:p.zh_critical for p in [*corpus.paratext_paragraphs,*corpus.paragraphs]}
    anchors.update({f'{v.volume_id}#heading':v.heading_critical for v in corpus.volumes})
    anchors.update({f'{u.source_unit_id}#heading':u.heading_critical for u in corpus.units})
    result=np.validate_m2_external_screening(js(nom/'manifest.json'),critical,
        item_owners=owners,tables=tables,context_anchors=anchors,
        research_sources_path=CANDIDATE/'candidate-root/research/sources.tsv',
        receipts=np.validate_task_receipts(CANDIDATE/'candidate-root/task-receipts.tsv'))
    report={'mechanical_task_id':'/root/m3_final_combination_astra','function':'validate_m2_external_screening',
        'candidate_lock':{'path':rel(CANDIDATE/'output-locks.json'),'sha256':lock['sha256']},
        'valid':result['valid'],'complete':result['complete'],'input_total':result['input_total'],
        'disposed_inputs':result['disposed_inputs'],'required_item_count':len(result['required_item_ids']),
        'covered_item_count':len(result['covered_item_ids']),'group_count':len(result['groups']),
        'inherited_item_count':len(result['inherited_item_ids']),
        'inherited_group_count':len(result['inherited_group_ids']),
        'screening_sha256':result['screening_sha256'],'prior_snapshot':result['prior_snapshot'],
        'errors':result['errors'],'enumerated_formal_base_checks':before,
        'v1_diagnostic_correction':'The prior diagnostic supplied paragraph anchors only, omitting existing source-unit/volume headings and paratext; its NEG-FIRST-N01 failure was an incomplete diagnostic call, not a discovered literary/candidate defect. v2 uses the exact current corpus/heading anchor construction from validate_nomenclature.',
        'limits':'Actual full structural screening/locked inherited-chain check only. No full validate_nomenclature, PROJECT acceptance, M3 public guard, transaction dry-run, reopened state or final snapshot claimed. Draft predecessor still BFBA and must bind the actual root-created stale predecessor before final PROJECT subject.'}
    assert all(sha(Path(p))==h for p,h in before.items())
    verify(CANDIDATE/'output-locks.json',lock['sha256'])
    save(OUT/'report.json',report)
    save(OUT/'input-locks.json',{'candidate_lock':lock,'script_sha256':sha(Path(__file__))})
    files_lock(OUT)
    print(json.dumps({'valid':report['valid'],'complete':report['complete'],'errors':report['errors'],
                     'groups':report['group_count'],'output_lock_sha256':sha(OUT/'output-locks.json')},ensure_ascii=False),flush=True)


if __name__=='__main__': main()
