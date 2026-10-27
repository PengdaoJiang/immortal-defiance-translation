"""Finish this job's C metadata and lock extant bytes, never original P handoff or formal receipts."""
from audit import *
import datetime

TASK='01a115c3-0f74-7f70-af99-79e0ecbfbb49'
if sys.argv[1]=='prepare':
    p=JOB/'input-locks.json'; obj=json.loads(p.read_text(encoding='utf-8'))
    deps={
     'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/producer.md':'全文；宋天实际完整表示与黄龙接口责任',
     'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md':'全文；确认已有文学裁定的实际措辞与限度',
     'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/counter-review.md':'仅检索并读N2/黄龙/宋天相关段；未冒全文',
     'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/use-delta.jsonl':'D0018/D0019/D0021黄龙完整span；其余未新读',
     'data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-representation-local/counter-review.md':'仅检索并读问鼎、天尊涅等实际接口；未冒全文',
     'data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-representation-local/adjudication.md':'全文；当前仅局部衔接裁定，未将全包冒作接受'
    }
    known={x['path'] for x in obj['inputs']}
    for rel,extent in deps.items():
        if rel not in known: obj['inputs'].append({'path':rel,'sha256':sha(ROOT/rel),'expected_sha256':None,'match':None,'reading_extent':extent,'role':'C concrete cross-package dependency'})
    for x in obj['inputs']:
        if x['path'].endswith('n/job-03/item-decisions.jsonl'):x['C_reading_extent']='554/1452完整对应记录；另有限对照514/616/817/1091/1471/1656/2370/2415姓名英值与姓界字段；原输入全件哈希继承，未新读280全包'
        if x['path']=='docs/workflow/nomenclature-research.md':x['C_reading_extent']='检索现行规则并读83–123的N2/N3/N4段；未读continuation页或其历史'
    obj['producer_tasks']={'direct':'01a1154b-065c-7313-91c7-d8c2073b81ee','inherited':'01a1148f-9ada-7e61-858b-cb220212e74a'}
    obj['continuation_entry']='Host-provided current section consumed; repository continuation page not reread.'
    obj['limit']='Current observation locks exact existing bytes; no original P handoff, failed-status repair, formal subject or future receipt manufactured.'
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    scope={
      'counter_reviewer_task_id':TASK,'stage':'M3','complete_as_counter_review':True,
      'new_full_manuscript_reading':[
        {'path':(AH/'producer.md').relative_to(ROOT).as_posix(),'lines':'1–442','producer_task_id':'01a1148f-9ada-7e61-858b-cb220212e74a'},
        {'path':(AY/'producer.md').relative_to(ROOT).as_posix(),'lines':'1–376','producer_task_id':'01a1154b-065c-7313-91c7-d8c2073b81ee'},
        {'path':(AH/'sources.md').relative_to(ROOT).as_posix(),'lines':'full'},
        {'path':(AY/'sources.md').relative_to(ROOT).as_posix(),'lines':'full'}
      ],
      'literary_assessment':'All 343 effective main choices, all 49 registered forms and every actual shared/exception semantic judgment recorded in the two completed P manuscripts; 17 traceable shared C groups plus item/form exceptions.',
      'inherited_raw_source_reading':'AH nine completed groups 172 items and AY eight completed groups 171 items, their actual full-use reading declarations, exclusions, supplemental queries and completed truncation repairs remain theirs. C has not reread all raw recall paragraphs or independently re-screened all 247 groups/601 Chinese attachments/167 name analyses.',
      'new_continuous_source_log':'source-read-log.json',
      'truncation_accounting':'Initial combined web/source display hid early part of 1946:38–51 and 1968:24–28; both were explicitly redisplayed in full. Both sources.md were separately displayed in full after initial combined truncation. All 49 forms were redisplayed compactly with full notes after initial combined truncation. No truncated chunk used as completion evidence.',
      'additional_exact_query':'仙子小妹妹|仙子妹妹|仙子小妹：7 complete paragraphs displayed, no fixed-size text clipping',
      'additional_query_paragraphs':['SU-000384-P0011','SU-000385-P0024','SU-000388-P0014','SU-000418-P0064','SU-000419-P0002','SU-000434-P0021','SU-000969-P0033'],
      'targeted_Chinese_input_reading':['NOM-000086','NOM-000259','NOM-000940','NOM-001272','NOM-002857'],
      'additional_0080_interface_fields':['NOM-000514','NOM-000616','NOM-000817','NOM-001091','NOM-001471','NOM-001656','NOM-002370','NOM-002415'],
      'external_source_review':'sources-review.md; both original sources documents read fully; only concretely needed GE/UH/JCS/CNS/MOE and Brill index new evidence, Brill PDF403 and LoC timeout preserved',
      'pending_reading':[],
      'unresolved_after_completed_review':['C01: same Tianzun series has conflicting English heads across packages','C02: exact Huanglong/Huang Long naming spans overlap 0080'],
      'bounded_expression_clarifications':['FORM-000038','FORM-000084','FORM-000275'],
      'not_claimed':['new whole-book reading','all exclusions independently reread','new Chinese correction installed','literary acceptance','formal receipt','future subject approval']
    }
    (JOB/'reading-scope.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Prepared actual C reading and input dependency records.')
elif sys.argv[1]=='freeze':
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen; do not overwrite.'
    locks=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/x['path'])==x['sha256'] for x in locks['inputs'])
    names=['counter-review.md','sources-review.md','item-review.tsv','form-review.tsv','input-locks.json','reading-scope.json','source-read-log.json','verification.json','producer-row-inventory.json','audit.py','review-index.py','verify-c.py','finish.py']
    outputs=[{'path':(JOB/name).relative_to(ROOT).as_posix(),'sha256':sha(JOB/name),'bytes':(JOB/name).stat().st_size} for name in names]
    out={'counter_reviewer_task_id':TASK,'identity_source':'own stdout.jsonl first thread.started','role':'counter-reviewer','stage':'M3','status':'completed','context_policy':'isolated-context','scope':{'items':343,'forms':49,'shared_C_groups':17},'opinion':'C01 and C02 need exact local coordination/rework before installation; preserve the completed combined P and supported unchanged choices. Not adjudicated or accepted.','input_manifest':{'path':(JOB/'input-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-locks.json')},'input_artifacts':locks['inputs'],'output_artifacts':outputs,'missing_original_P_handoff':'AY did not produce an existing handoff-locks.json. This C lock observes dispatch-pinned extant bytes and does not backfill that fact or change P failed status.','authority_limit':'No A, accepted, receipt, future subject, root/source mutation, spawn, translation or publication. Stop after this actual-byte handoff.'}
    (JOB/'handoff-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'handoff_sha256':sha(JOB/'handoff-locks.json'),'output_artifacts':len(outputs),'input_artifacts':len(locks['inputs'])},ensure_ascii=False))
elif sys.argv[1]=='check':
    out=json.loads((JOB/'handoff-locks.json').read_text(encoding='utf-8'))
    failures=[x['path'] for x in out['input_artifacts']+out['output_artifacts'] if sha(ROOT/x['path'])!=x['sha256']]
    print(json.dumps({'locked_bytes_match':not failures,'mismatches':failures,'handoff_sha256':sha(JOB/'handoff-locks.json'),'counter_review_sha256':sha(JOB/'counter-review.md')},ensure_ascii=False))
    assert not failures
