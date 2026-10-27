"""Freeze only this job's existing adjudication artifacts; never sign future payloads."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def file_lock(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}

def main():
    target=JOB/'handoff-locks.json'
    assert not target.exists(),'already frozen'
    qa=get(JOB/'qa-report.json');index=get(JOB/'acceptance-index.json');inputs=get(JOB/'input-locks.json')
    assert qa['result']=='pass' and qa['check_count']==1709 and not qa['failures']
    assert qa['reused_locked_C_verifier']['result']['check_count']==2233
    assert qa['reused_locked_C_verifier']['result']['result']=='pass'
    for x in inputs['locks']:assert file_lock(ROOT/x['path'])==x,'input changed: '+x['path']
    for x in get(JOB/'identity.json')['events']:
        with (ROOT/x['path']).open('rb') as f:b=f.readline().rstrip(b'\r\n')
        assert sha(b)==x['first_event_sha256'] and json.loads(b)==x['event']
    names=['adjudication.md','acceptance-index.json','field-adjudication.json','combination-adjudication.json',
           'use-adjudication.jsonl','use-adjudication.tsv','reading-scope.md','source-reading-register.json',
           'recall-adjudication.json','identity.json','registry-scope-observation.json','input-locks.json',
           'qa-report.json','handoff.md','read_locked.py','assemble_adjudication.py','verify_adjudication.py','freeze_adjudication.py']
    host={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    assert not host.intersection(names)
    assert all((JOB/n).is_file() and (JOB/n).stat().st_size>0 for n in names)
    manifest={
      'adjudicator_task_id':index['adjudicator_task_id'],'producer_task_id':index['producer_task_id'],'counter_task_id':index['counter_task_id'],
      'role':'adjudicator','stage':'M3','context_policy':'full-context','status':'frozen-delegated-final-adjudication',
      'adjudication_status':'accepted','acceptance_scope':'Exact P payload adopted with the explicitly retained exclusions, unresolved forms, and uninstalled source dependencies; no formal registry or PROJECT acceptance.',
      'scope':['NOM-001370','NOM-001386'],'interface':'IF10 only',
      'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'selector':'first thread.started.thread_id'},
      'producer_handoff_sha256':'F76C74A7B60AC4504DDB3388DB1926B40D6C906FC28CEF4EAA075D8163431CBB',
      'producer_output_sha256':'6D49504683C6601D6E2292B7B2067174D920DEA890B14BB12EC3C286D02F9C2F',
      'counter_handoff_sha256':'7E7081EC096C1C2A6E90527DB95BF6A5B7CE01AD1A4BBCEE6E8C55A129B3324A',
      'input_sha256':index['input_sha256'],'reviewed_subject_sha256':index['reviewed_subject_sha256'],
      'adjudication_output_sha256':sha((JOB/'adjudication.md').read_bytes()),
      'input_manifest_sha256':sha((JOB/'input-locks.json').read_bytes()),
      'current_source_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
      'current_M2_sha256':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
      'inherited_chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
      'projection_recomputed':False,'source_dependencies_installed':False,'future_source_sha256':None,
      'formal_receipt_written':False,'formal_project_acceptance':False,'new_english_authored_by_A':False,
      'counts':qa['counts'],'finite_A_QA_checks':qa['check_count'],'reused_C_readonly_QA_checks':2233,
      'entry':'adjudication.md','precise_index':'acceptance-index.json','handoff':'handoff.md',
      'outputs':[file_lock(JOB/n) for n in names],
      'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
      'next_action':'Main task checks scope, exact bytes, versions and interfaces, then archives under the real A identity and performs controlled formal merging. Preserve all prior valid adjudications and receipt topology; do not repeat whole-package literary adjudication or branch old C.',
      'limits':['Only IF10 two offices, three fields, eighteen combinations, 260 dispositions.',
                '39 exclusions and four inherited unresolved forms are explicit dispositions, not full English renderings.',
                'Two exact Chinese successor dependencies remain uninstalled; source rebinding uses actual future bytes.',
                'No other IF, 211/343 whole-package acceptance, DN new37, EA other carriers or 2021 repair.',
                'No new external visit, English novel/catalog use, source/table/receipt/pipeline/host file mutation, helper dispatch, publication or translation.'],
      'freeze_rule':'All listed existing bytes are frozen. Do not overwrite. No future subject, receipt, source or PROJECT bytes are signed. Stop at this M3 handoff.'
    }
    with target.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    loaded=get(target)
    assert all(file_lock(ROOT/x['path'])==x for x in loaded['outputs'])
    print(json.dumps({'task_id':manifest['adjudicator_task_id'],'handoff_sha256':sha(target.read_bytes()),
          'adjudication_sha256':manifest['adjudication_output_sha256'],'files_frozen':len(names),
          'status':manifest['status'],'disposition':manifest['adjudication_status'],'counts':manifest['counts']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
