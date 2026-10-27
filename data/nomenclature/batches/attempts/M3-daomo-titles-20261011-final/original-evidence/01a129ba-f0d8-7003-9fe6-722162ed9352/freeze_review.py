"""Final local handoff; refuses to change a previously frozen C."""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
NAMES=[
    'counter-review.md','field-review.json','combination-review.json','use-review.jsonl','use-review.tsv',
    'reading-scope.md','source-reading-register.json','supplemental-source-windows.jsonl','recall-review.json',
    'input-locks.json','qa-report.json','handoff.md','build_review.py','verify_review.py','freeze_review.py',
]
def sha(b):return hashlib.sha256(b).hexdigest().upper()

def main():
    dest=JOB/'handoff-locks.json'
    assert not dest.exists(),'C is frozen; no modification permitted'
    qa=json.loads((JOB/'qa-report.json').read_text('utf-8'))
    assert qa['result']=='pass' and qa['failures']==[]
    # Recheck unchanged inputs immediately before locking. No report overwrite.
    subprocess.run([sys.executable,'-B',str(JOB/'verify_review.py')],check=True,capture_output=True,text=True,encoding='utf-8')
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event=={'type':'thread.started','thread_id':'01a129ba-f0d8-7003-9fe6-722162ed9352'}
    output=[]
    for name in NAMES:
        p=JOB/name;b=p.read_bytes();assert b
        output.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)})
    handoff={
        'counter_task_id':event['thread_id'],'role':'counter-reviewer','stage':'M3','context_policy':'isolated-context',
        'status':'frozen-counter-review-completed','accepted':False,
        'scope':['NOM-001370','NOM-001386'],'interface':'IF10 only',
        'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'selector':'first thread.started.thread_id'},
        'producer_task_id':'01a129ab-2e6b-7341-8a82-d662ff7a9061',
        'producer_handoff_sha256':'F76C74A7B60AC4504DDB3388DB1926B40D6C906FC28CEF4EAA075D8163431CBB',
        'input_sha256':'6D49504683C6601D6E2292B7B2067174D920DEA890B14BB12EC3C286D02F9C2F',
        'reviewed_subject_sha256':'56015C7D128AFC086C03D658738F18949377D5DB440B87CEDFB6AE28F7D7A797',
        'input_manifest_sha256':sha((JOB/'input-locks.json').read_bytes()),
        'review_output_sha256':sha((JOB/'counter-review.md').read_bytes()),
        'current_source_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'source_dependencies_installed':False,
        'recommendation':'Support exact P under inherited and stated limits; no required literary rework found. Four unresolved forms stay unresolved; two source dependencies stay uninstalled.',
        'counts':qa['counts'],'finite_qa_check_count':qa['check_count'],
        'entry':'counter-review.md','handoff':'handoff.md','outputs':output,
        'frozen_at':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'next':'Main task dispatches an eligible A distinct from this P/C; A reads complete effective locked P/C and records explicit dispositions. No automatic acceptance or existing receipt branching.',
        'freeze_rule':'All listed bytes frozen. No source/table/receipt/upstream/host mutation. No future bytes signed. Stop after this handoff; M3 only.',
    }
    dest.write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    for x in output:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    print(json.dumps({'status':handoff['status'],'counter_task_id':event['thread_id'],
        'handoff_sha256':sha(dest.read_bytes()),'review_sha256':handoff['review_output_sha256'],
        'output_count':len(output),'qa':'pass'},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
