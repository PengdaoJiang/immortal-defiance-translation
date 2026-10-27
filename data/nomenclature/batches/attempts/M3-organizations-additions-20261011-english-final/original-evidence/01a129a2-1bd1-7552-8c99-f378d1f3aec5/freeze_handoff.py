"""Freeze this C's completed local review once; never overwrite an existing lock."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json

JOB=Path(__file__).resolve().parent
if (JOB/'handoff-locks.json').exists():
    raise SystemExit('Already frozen; no overwrite allowed.')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

names=['review.md','source-review.md','item-opinions.tsv','delta-review.json',
       'use-dispositions.tsv','override-dispositions.tsv','supplement-heading-dispositions.tsv',
       'read-evidence.jsonl','source-packets.jsonl','additional-source-windows.jsonl',
       'input-locks.json','qa.json','output-qa.json','heading-checks.json',
       'audit_review.py','build_review_indexes.py','freeze_handoff.py']
manifest={
 'counter_reviewer_task_id':'01a129a2-1bd1-7552-8c99-f378d1f3aec5',
 'identity_source':'This job stdout.jsonl first thread.started.thread_id; stable event copied in input-locks.json',
 'role':'counter-reviewer','stage':'M3','status':'frozen-completed-C-requires-local-successor',
 'created_at':datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),
 'review_of':{
  'producer_task_id':'01a1297d-1162-70e3-b7ba-21fb1825e04c',
  'path':'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01',
  'handoff_sha256':'A847902E2FF6E40E3630542FF108BBE2312C4B319A979C0AEBA73A260A4B698B',
  'producer_sha256':'8B993CFA449DB08D30B51377B721692DBF111D9CBBC29B9DF6E0DC576979B299'},
 'input_manifest':{'path':'input-locks.json','sha256':sha(JOB/'input-locks.json')},
 'scope':{'adopted_Chinese_objects':37,'bounded_Chinese_interfaces':7,'separate_White_Tiger_uses':2,
          'not_46_new_objects':True,'choice_rows':46,'use_map_rows':1239,'override_rows':102,
          'supplement_rows':5,'heading_rows':5,'directly_read_unique_paragraphs':692,
          'inherited_map_rows':800,'inherited_rows_not_additive_to_read_count':True},
 'C_recommendation':{'overall':'requires-local-successor','required_findings':['F01','F02','F04'],
                     'optional_advice':['F03'],'required_rework_spans':5,'optional_advice_spans':2,
                     'main_names_supported':46,'rows_supported_with_all_current_limits':43,
                     'rows_with_local_use_rework':3,'suggested_new_wording_accepted':False},
 'outputs':[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in names],
 'limits':['No formal source, tables, prior frozen drafts, receipts or host files written.',
           'Existing valid P/C/A and external visits inherited at exact versions and limits; not a new whole-book review.',
           '87 input/anchor/identity checks and 7 output-index checks do not constitute literary acceptance.',
           'No new webpage access; reused valid 2026-10-07 external evidence with original attribution.',
           'No delegated helpers, M4/TP5, pilot, full translation, publication or installation.'],
 'next_required':'Main task submits this locked C and original locked P to an eligible real A distinct from P and C. A decides dispositions; C suggestions are not accepted replacement payloads.',
 'future_adjudicator_task_id':None,'accepted':False,'formal_merge_performed':False}
(JOB/'handoff-locks.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'handoff_sha256':sha(JOB/'handoff-locks.json'),'review_sha256':sha(JOB/'review.md'),
                  'files':len(names),'status':manifest['status']},ensure_ascii=False))
