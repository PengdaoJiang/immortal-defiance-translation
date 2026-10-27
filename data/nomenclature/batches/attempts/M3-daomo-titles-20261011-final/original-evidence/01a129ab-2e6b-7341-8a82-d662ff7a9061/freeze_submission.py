"""Freeze this completed producer package once, after finite verification."""
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

JOB=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('.')
def sha(b):return hashlib.sha256(b).hexdigest().upper()

def main():
    target=JOB/'handoff-locks.json'
    assert not target.exists(),'Already frozen; no overwrites.'
    subprocess.run([sys.executable,str(JOB/'verify_submission.py'),'--write-report'],cwd=JOB,check=True)
    host={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
    outputs=[]
    for p in sorted(JOB.iterdir()):
        if not p.is_file() or p.name in host or p.name.endswith('.tmp'):continue
        outputs.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size})
    handoff={'producer_task_id':'01a129ab-2e6b-7341-8a82-d662ff7a9061','role':'producer','stage':'M3',
        'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'selector':'first thread.started.thread_id'},
        'status':'frozen completed producer; awaiting independent bilingual C and eligible A','accepted':False,
        'frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'scope':['NOM-001370','NOM-001386'],'interface':'IF10 only',
        'subject_sha256':sha((JOB/'precise-delta.json').read_bytes()),
        'current_source_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'paragraphs_sha256':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'outputs':outputs,'entry':'producer.md','handoff':'handoff.md',
        'policy_version_event':'See input-locks.json and reading-scope.md; AGENTS changed during the job, literary/source inputs did not.',
        'limits':['Three exact successor fields; eighteen combinations; 260 span dispositions including 39 exclusions and four inherited unresolved source forms.',
                  'Two inherited source patches remain uninstalled; do not label B571 as the candidate corrected source.',
                  'No new parent organization choice; no DN package acceptance; no IF01–07 or DP/DT work.',
                  'Only current job written; no source/table/receipt/upstream-lock mutation. No translation, publication or push.'],
        'next_action':'Main task dispatches distinct independent bilingual C on these frozen bytes, then eligible A; no automatic acceptance or old receipt branching.',
        'freeze_rule':'Do not alter these files after handoff. All build/evidence/report writers refuse to overwrite once this manifest exists.'}
    target.write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    for b in outputs:assert sha((ROOT/b['path']).read_bytes())==b['sha256']
    print(json.dumps({'frozen':True,'outputs':len(outputs),'handoff_sha256':sha(target.read_bytes()),'subject_sha256':handoff['subject_sha256']},ensure_ascii=False))

if __name__=='__main__':main()
