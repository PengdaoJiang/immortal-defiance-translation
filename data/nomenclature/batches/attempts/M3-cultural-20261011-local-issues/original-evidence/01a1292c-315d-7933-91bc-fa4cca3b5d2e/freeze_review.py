"""Final helper action: verify existing bytes, write frozen handoff, then stop."""
import json
from review_tools import JOB,ROOT,DIRS,sha,js
from verify_review import verify,ME

if __name__=='__main__':
    target=JOB/'handoff-locks.json'
    assert not target.exists(),'Already frozen'
    verify()
    qa=js(JOB/'qa.json')
    # Existing actual output bytes only; no host result/stdout/request locks as output.
    outputs=qa['verified_outputs_before_qa_report']+[{'path':'qa.json','sha256':sha(JOB/'qa.json'),'bytes':(JOB/'qa.json').stat().st_size}]
    for r in outputs:assert sha(JOB/r['path'])==r['sha256']
    p=js(DIRS['CU']/'handoff-locks.json')
    data={
      'counter_reviewer_task_id':ME,'role':'counter-reviewer','stage':'M3','date':'2026-10-11',
      'status':'frozen_complete_independent_C_submission_with_local_findings_awaiting_A_not_accepted',
      'identity_evidence':{'source':'this job stdout.jsonl first thread.started only','event':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline()),'no_owner_or_environment_substitution':True},
      'job_directory':str(JOB),
      'producer':{'task_id':p['producer_task_id'],'path':(DIRS['CU']/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(DIRS['CU']/'handoff-locks.json'),'effective_representation':p['effective_representation']},
      'old_C':{'task_id':'01a1169e-ffe6-77e3-954b-a7ee374feb7e','directory':DIRS['DA'].relative_to(ROOT).as_posix(),'item_judgments_sha256':sha(DIRS['DA']/'item-judgments.md'),'stdout_sha256':sha(DIRS['DA']/'stdout.jsonl'),'status_preserved':'paused incomplete draft, no full C/handoff; absent item-decisions/use-review not treated as evidence','current_C_responsibility':'all ten locked literary P files and all DA judgments read; inherited valid judgments explicitly reconsidered; complete current C assembled with full use/form/external opinions and targeted new source reads'},
      'scope':p['scope'],'source_binding':p['source_binding'],
      'input_manifest':{'path':'input-locks.json','sha256':sha(JOB/'input-locks.json'),'bytes':(JOB/'input-locks.json').stat().st_size,'inputs_rechecked':qa['current_input_locks_rechecked']},
      'effective_C_representation':{'entry':'review.md','mandatory_literary':['review.md','item-review.md','forms-review.md','use-review.md','external-review.md','reading-scope.md'],'navigation_only':['item-decisions.tsv'],'evidence':['reading-evidence.json','inherited-evidence-audit.json','input-lock-checks.json','input-locks.json','qa.json'],'resolution':'C opinions evaluate CU current four + BL/BZ old six with CU explicit choices first, BZ final choices second and all unmodified limits retained. Current C owns its full combination, while inherited DA text keeps original author. Nothing is accepted by this handoff.'},
      'C_recommendation':{'supported_items_with_original_conditions':204,'local_interpretation_rework':['NOM-000015 SU-001921-P0022 retrospective/P0023 present nine or thirty-six conditional; no root rejection'],'wording_supported_locator_correction':['NOM-000409 CU46/BL293 and index: SU-002033-P0051 should be P0050; preserve current Second Impairment'],'supported_registered_forms':12,'cross_package_constraint':'U3 Ancient Demon across the same confirmed spell chain; original spirit/Origin interfaces bounded by U4/U1; no other package full C or accepted claim'},
      'QA_limit':'Identity, hashes, 206/12 membership, anchors, locators and links only. 55 prior CU checks: 54 same plus known host request.json lifecycle drift. No formal PROJECT acceptance or independent Chinese projection recomputation.',
      'read_scope_limit':{'DA_exact_complete_paragraphs_displayed':1609,'current_exact_complete_paragraphs_displayed':495,'newly_displayed_missing_neighbors':25,'warning':'Display evidence is not mental-reading evidence or an acceptance threshold; substantive inherited/new literary responsibility is in the readable C artifacts. Five new web body/excerpt accesses; Toh19 new visit only shell. Old dates and limits preserved.'},
      'outputs':outputs,
      'not_done':['A signature','accepted disposition','formal registry/receipt/source writes','old draft edits','future P/subject/PROJECT byte pre-sign','M4/TP5 or translation','publishing or pushing','additional helpers'],
      'stop':'This frozen handoff is the helper final work action; no further artifact mutation.'}
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'handoff':str(target),'sha256':sha(target),'outputs':len(outputs),'C':ME,'status':data['status']},ensure_ascii=False))
