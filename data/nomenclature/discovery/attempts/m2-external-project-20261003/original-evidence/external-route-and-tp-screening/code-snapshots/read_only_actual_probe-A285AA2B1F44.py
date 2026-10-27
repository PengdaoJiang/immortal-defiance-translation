"""Read actual inputs; write a diagnostic only in this job. Never run build/merge."""
from pathlib import Path
import csv, json, sys
JOB=Path(__file__).resolve().parent
PROJECT=Path('.')
sys.dont_write_bytecode=True
sys.path.insert(0,str(JOB/'candidate'))
from scripts import novel_pipeline as p

candidate_root=p.ROOT
for key,value in list(vars(p).items()):
    if isinstance(value,Path) and value.is_relative_to(candidate_root):
        setattr(p,key,PROJECT/value.relative_to(candidate_root))
p._pipeline_governance.ROOT=PROJECT
*_,corpus,critical=p._current_corpus_for_assembly()
alignment=p.validate_chinese_alignment(corpus,status_path=PROJECT/'data/alignment/zh-review.tsv')
old=p.validate_nomenclature(corpus,critical)
sources=[PROJECT/'data/nomenclature/items.tsv',PROJECT/'build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv']
inventories=[list(csv.DictReader(path.open(encoding='utf-8'),delimiter='\t')) for path in sources]
tp=json.loads((PROJECT/'build/translation-preparation/tp4-v2/materials-v2.json').read_text(encoding='utf-8'))
owners={row['item_id'] for rows in inventories for row in rows}
screening_path=JOB/'probe-only-empty-screening.json'
screening={'schema_version':2,'source_critical_sha256':critical,'input_locks':list(p.M2_EXTERNAL_INPUT_LOCKS),
    'tp_source_migration':None,'prior_snapshot':None,'dispositions':[],'notes':'只读负例，不是文学处置稿。'}
screening_path.write_text(json.dumps(screening,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=json.loads((PROJECT/'data/nomenclature/manifest.json').read_text(encoding='utf-8'))
manifest.update(schema_version=2,acceptance_profile=p.M2_EXTERNAL_PROFILE,source_critical_sha256=critical,
    inventory_frozen=False,chinese_research_complete=False,english_naming_complete=False,
    screening_evidence={'path':screening_path.relative_to(PROJECT).as_posix(),'sha256':p.sha256_bytes(screening_path.read_bytes())})
manifest_path=JOB/'probe-only-v2-manifest.json'
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
new=p.validate_nomenclature(corpus,critical,manifest_path=manifest_path,_chinese_only=True)
assert not old['chinese_research_complete'] and not new['chinese_research_complete']
summary={'diagnostic_only':True,'formal_acceptance':False,'critical_sha256':critical,
    'observed_input_rows':{'formal':len(inventories[0]),'repair':len(inventories[1]),'tp':len(tp['entries']),
        'unique_item_ids':len(owners),'unique_item_and_tp_inputs':len(owners)+len(tp['entries'])},
    'M1':{key:alignment.get(key) for key in ('valid','scope_total','final_scope_count','complete_for_translation','batch_total')},
    'M1_error_count':len(alignment['errors']),'M1_first_errors':alignment['errors'][:5],
    'v1_actual_M2':{'valid':old['valid'],'chinese_research_complete':old['chinese_research_complete'],'error_count':len(old['errors']),'first_errors':old['errors'][:4]},
    'v2_unsubmitted_M2':{'valid':new['valid'],'chinese_research_complete':new['chinese_research_complete'],'error_count':len(new['errors']),
        'screening_errors':new['external_screening']['errors'],'required_external_research_complete':new['required_external_research_complete']},
    'M0_new_compatibility_present':(PROJECT/'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json').exists(),
    'no_source_or_governance_write':True}
(JOB/'actual-probe.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
