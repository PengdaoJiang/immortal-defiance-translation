"""Read-only standard source validation and local counter-artifact linkage checks.
Writes only this job's QA report; no M2/M3 assembly, receipt or acceptance.
"""
from pathlib import Path
import sys,json,hashlib,re,csv
sys.dont_write_bytecode=True
J=Path(__file__).resolve().parent
R=Path(r'.')
sys.path.insert(0,str(R))
from scripts import novel_pipeline as p
C='01a11568-c37d-7b10-8e17-54ee3a918880'
OLD=R/'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01'
OVER=R/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def doc(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def rows(path):return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def identity(path):return next(x['thread_id'] for x in rows(path/'stdout.jsonl') if x.get('type')=='thread.started')
checks={};details={}
cfg=p.load_config()
_,_,_,stats=p.read_and_validate_baseline(cfg)
details['standard_baseline']=stats
checks['standard_read_and_validate_baseline']=True
p.validate_baseline_manifest(cfg)
checks['standard_validate_baseline_manifest']=True
approved=p.validate_patch_ledger(p.load_json(R/'data/editorial/patches.json'),cfg)
checks['standard_validate_patch_ledger']=True
details['approved_patch_count']=len(approved)
ids={'counter':identity(J),'producer':identity(OVER),'inherited_producer':identity(OLD)}
checks['actual_counter_thread_identity']=ids['counter']==C
checks['producer_identities_as_dispatched']=ids['producer']=='01a1154b-062a-76e2-a579-8b55c69f7f61' and ids['inherited_producer']=='01a11487-b58d-7141-8072-09e21240baa6'
checks['canonical_distinct_real_ids']=len(set(ids.values()))==3 and all(p.is_canonical_codex_task_id(x) for x in ids.values())
initial=doc(J/'input-verification.json')['checks']
final_locks=[dict(x,final_actual=sha(R/x['path']),final_match=sha(R/x['path'])==x['sha256']) for x in initial]
checks['initial_direct_input_locks_still_match']=all(x['final_match'] for x in final_locks)
critical=sha(R/'build/zh-critical.txt');snapshot=doc(R/'data/editorial/m2-chinese-nomenclature-snapshot.json')
checks['critical_B571']=critical=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
checks['snapshot_D82B']=sha(R/'data/editorial/m2-chinese-nomenclature-snapshot.json')=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
checks['snapshot_critical_and_F0CA_binding']=snapshot['source_critical_sha256']==critical and snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
data=doc(OLD/'inputs.json')
itemids={x['item_id'] for x in data['items']}; formids={x['form_id'] for x in data['forms']}
itext=(J/'item-review.md').read_text(encoding='utf-8');ftext=(J/'form-review.md').read_text(encoding='utf-8')
si=re.findall(r'^\| (NOM-\d{6}) ',itext,re.M);sf=re.findall(r'^\| (FORM-\d{6}) ',ftext,re.M)
checks['counter_items_exact_171_no_duplicates']=len(si)==171 and set(si)==itemids
checks['counter_forms_exact_46_no_duplicates']=len(sf)==46 and set(sf)==formids
source={}
for filename in ('paragraphs','paratext'):
    for x in rows(R/f'build/manifests/{filename}.jsonl'):source[x['paragraph_id']]=x['zh_critical']
for x in rows(R/'build/manifests/source-units.jsonl'):source[x['source_unit_id']+'#heading']=x['heading_critical']
windows=rows(J/'source-windows.jsonl')
checks['all_551_window_texts_match_critical_manifest']=len(windows)==551 and all(source.get(x['anchor'])==x['text'] for x in windows)
checks['all_item_form_anchors_resolve']=all(x['context_anchor'] in source for k in ('items','forms') for x in data[k])
reading=doc(J/'source-reading.json');readids=set(reading['unique_paragraph_anchors_in_recorded_display']);allread=set(reading['unique_source_anchors_in_recorded_display'])
checks['recorded_source_paragraphs_resolve']=all(a in source for a in readids)
checks['all_window_anchors_in_display_record']=all(x['anchor'] in allread for x in windows)
details['window_nonparagraph_anchors']=[x['anchor'] for x in windows if not re.fullmatch(r'SU-\d{6}-P\d{4}',x['anchor'])]
details['counts']={'items':len(si),'forms':len(sf),'windows':len(windows),'recorded_display_paragraphs':len(readids)}
details['tool_failure_handling']='Two requested source ranges exceeded actual final paragraph (1891P44,637P60); missing paragraphs were not invented. Later requested segments were displayed separately. A missing verify.py lookup was corrected to read verify_handoff.py; producer code was not executed. One failed local apply_patch made no edit and was corrected.'
report={'counter_task_id':C,'role':'counter-reviewer','context_policy':'isolated-context','identities':ids,'checks':checks,'all_limited_checks_pass':all(checks.values()),'details':details,'input_lock_recheck':final_locks,'standard_pipeline_sha256':sha(R/'scripts/novel_pipeline.py'),'source_critical_sha256':critical,'m2_snapshot_sha256':sha(R/'data/editorial/m2-chinese-nomenclature-snapshot.json'),'projection_sha256':snapshot['chinese_projection_sha256'],'not_certified':['literary judgment by code','formal M3 subject','adjudication','accepted receipt','full M2/M3 assembly or PROJECT acceptance','future source proposals']}
(J/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'checks':checks,'counts':details['counts'],'window_nonparagraph_anchors':details['window_nonparagraph_anchors']},ensure_ascii=False))
raise SystemExit(0 if all(checks.values()) else 1)
