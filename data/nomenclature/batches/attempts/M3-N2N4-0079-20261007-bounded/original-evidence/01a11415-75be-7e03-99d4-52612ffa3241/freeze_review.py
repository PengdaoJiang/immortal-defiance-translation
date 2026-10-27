"""Freeze this local review once. Does not write receipts or any external file."""
import sys
sys.dont_write_bytecode=True
from read_review import ROOT, JOB, D, W, R, js, sha, js_first_identity
from datetime import datetime, timezone, timedelta
import json

target=JOB/'handoff-locks.json'
if target.exists():raise SystemExit('Already frozen; refusing overwrite')
reviewer=js_first_identity()
assert reviewer=='01a11415-75be-7e03-99d4-52612ffa3241'
producer='01a113fc-91f1-79c1-8d46-cfd0b047fc48'
assert reviewer!=producer
verification=js(JOB/'input-verification.json')
for x in verification['checks']:
    assert sha(ROOT/x['path'])==x['expected'],x['path']
scope=js(JOB/'reading-scope.json')
span=js(JOB/'span-checks.json')
assert span['all_match'] and span['checked_route_count']==457
assert scope['full_paragraph_count']==483 and scope['full_heading_count']==5
def lock(path,purpose):
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size,'purpose':purpose}
reviewed=[lock(D/'producer.md','Complete new P responsibility and scope'),lock(D/'decisions.md','Complete new P authoritative literary differences and conditions'),lock(W/'producer.md','Unfinished w actual prose base, subordinated to explicit d replacements'),lock(W/'item-choices.jsonl','Actual 94-choice base; 35 changed/local items read, 59 bounded inheritance'),lock(W/'derived-use-routing.jsonl','Actual w route base, reviewed selectors listed in reading-scope; not a claim of reading all rows')]
own_files={
    'counter-review.md':'C literary judgment, per issue and local condition',
    'case-review.md':'Exact cases, changed units, C-only suggestion and consumption boundaries',
    'source-limits.md':'Inherited precise URLs/access date/actual visibility and applicability limits',
    'reading-notes.md':'Completed natural reading batches, decisions and then-unread positions',
    'reading-scope.md':'Readable deduplicated actual full paragraph/title index and bounded inheritance',
    'reading-scope.json':'Machine-readable index of the same completed reading, not production routing',
    'input-verification.json':'21 declared dependency/output hash checks, not reading claims',
    'span-checks.json':'457 source positions and limited count checks, not literary acceptance or formal QA',
    'read_review.py':'Read-only display/hash audit utility; do not run verify to alter frozen output',
    'index_review.py':'Reproducibility of the local reading index/span audit, never nomenclature assembly',
    'freeze_review.py':'Once-only local lock manifest writer with overwrite refusal',
}
manifest={
    'schema_version':1,
    'artifact_kind':'bounded independent bilingual literary counter-review; unassembled local submission',
    'package_id':'M3-N2N4-0079',
    'reviewer_task_id':reviewer,
    'producer_task_id':producer,
    'identity_basis':'Own host-maintained stdout.jsonl thread.started.thread_id; no owner or inherited environment ID',
    'frozen_at':datetime.now(timezone(timedelta(hours=8))).isoformat(),
    'status':'frozen C submission for root adjudication; not accepted and no formal subject/receipt',
    'review_recommendation':'rework-required, strictly one local English likelihood phrase; remainder bounded support or retained conditions',
    'source_version':{'reviewed_critical_sha256':'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00','path':'build/cli-construction/root-m3-read-source-20261007-a/build/zh-critical.txt','current_root_context':'Host reports M1 B571 installed and M2 bounded version-binding in progress; not reread or signed by this C; exact three-character English rebind remains a condition'},
    'precedence':'Locked d explicit literary replacements and limits override conflicting w actual prose/choice/route fields. Unrun late w program edits are not P output. No base is rewritten.',
    'scope':{'active_items':94,'current_forms':14,'old_C_inherited_items':59,'old_rework_items':32,'bounded_supported_old_rework_items':31,'old_rework_items_with_one_local_rework':1,'original_three_local_condition_items':['NOM-000177','NOM-000193','NOM-001009'],'full_new_paragraphs':483,'full_new_headings':5,'checked_route_spans':457,'full_9666_reread':False,'full_d_97_exclusion_pool_reread':False},
    'required_rework':[{'case_id':'C01','item_id':'NOM-001055','selector':'U04-GRADE-40','anchor':'SU-001036-P0016','base_root_span':[59,61],'expanded_D758_span':[49,61],'paragraph_sha256':'9D23951980A53B0A50874CA240374C5121CDBA527026C4909812D09FF0794FB3','source_unit':'甚至很有可能是圆满次空涅','reviewed_d_English':'might even be at the peak of secondary Void-Nie grade','reason':'The full Chinese unit and P own constraint require marked likelihood as well as even/possibility; actual English weakens 很有可能. Preserve estimated status, do not assert fact.','C_suggestion_not_P_choice':'might very well even be at the peak of secondary Void-Nie grade','limit':'One phrasing at one anchor; no new grade, source research, or 77-use restart'}],
    'retained_conditions':[
        {'anchor':'SU-000169-P0097','item_id':'NOM-000177','condition':'controlled 身→神 version/anchor/hash rebind; observer and not-yet-infant-transformation limit retained','conditional_English':'Late Spirit Transformation Stage'},
        {'anchor':'SU-000289-P0026','item_id':'NOM-000193','condition':'controlled 身→神 version/anchor/hash rebind; hypothetical loss of black bead remains conditional','conditional_English':'Middle Spirit Transformation Stage'},
        {'anchor':'SU-000298-P0025','item_id':'NOM-000096','condition':'controlled 便→变 version/anchor/hash rebind; character confidence remains attributed','conditional_English':'Primordial-Infant Transformation Stage'},
        {'anchor':'SU-002007-P0026','audit_candidate_item_id':'NOM-001009','semantic_target_item_ids':[],'bounded_supported_English':'an aura of utter extinction','condition':'Integrated felt image only; ontology of 空灵 not resolved and no realm identification approved'},
        {'anchor':'SU-000383-P0077','item_id':None,'condition':'Spelling and breakthrough direction unresolved; complete naming unit withheld; seek a breakthrough covers 想要突破 only','outside_94_denominator':True}
    ],
    'inherited_59':scope['inherited_59'],
    'reviewed_P_literary_outputs':reviewed,
    'direct_input_locks':[{'path':x['path'],'sha256':x['expected'],'verified_unchanged_at_freeze':True} for x in verification['checks']],
    'C_outputs':[lock(JOB/name,purpose) for name,purpose in own_files.items()],
    'not_done':['No production names/forms/rows or full-table assembly','No formal subject, receipt, gate, or acceptance-state mutation','No independent judgment on B571/M2 current-version binding','No new external browsing or existing novel English editions/derived glossaries/platform catalogues','No helper dispatch, messaging, services or persistent coordination','No M4/TP5, pilot/full translation, publication, upload or push'],
    'handoff':'Root reads locked d+w P and this C, explicitly adjudicates support/local rework/conditions. Any English revision stays under real P responsibility and reviewable locks; future assembled representation still needs P confirmation and applicable C/A/QA. C suggestion is not adopted P English.',
    'self_hash_policy':'Manifest excludes itself. Host-managed prompt/request/stdout/stderr/result were not written and are not frozen. Transient Python bytecode is not literary output.'
}
target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'manifest_sha256':sha(target),'frozen_C_outputs':len(own_files),'reviewer_task_id':reviewer,'recommendation':manifest['review_recommendation']},ensure_ascii=False))
