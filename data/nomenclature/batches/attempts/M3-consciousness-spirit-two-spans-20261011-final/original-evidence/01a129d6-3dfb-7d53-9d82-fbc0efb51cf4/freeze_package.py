"""Freeze only after this real P has inspected and confirmed the exact payload."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import sys

sys.dont_write_bytecode = True
from verify_package import verify, TASK

ROOT=Path('.')
JOB=Path(__file__).resolve().parent

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def write(name,obj):
    with (JOB/name).open('x',encoding='utf-8',newline='\n') as f:
        f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--confirm-producer',required=True)
    parser.add_argument('--payload-sha256',required=True)
    args=parser.parse_args()
    assert args.confirm_producer==TASK
    assert not (JOB/'handoff-locks.json').exists() and not (JOB/'output-locks.json').exists()
    digest=sha((JOB/'precise-deltas.json').read_bytes())
    assert args.payload_sha256==digest
    verify()
    names=['producer.md','use-decisions.md','precise-deltas.json','effective-previews.json',
        'reading-scope.md','input-locks.json','source-windows.jsonl','qa.json','handoff.md',
        'read_local.py','prepare_package.py','verify_package.py','freeze_package.py']
    outputs=[]
    for name in names:
        p=JOB/name;b=p.read_bytes()
        assert b
        outputs.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(b),bytes=len(b)))
    stamp=datetime.now(timezone.utc).isoformat(timespec='seconds')
    write('output-locks.json',dict(producer_task_id=TASK,frozen_at_utc=stamp,outputs=outputs,
        excluded='Host-maintained files, this non-self-referential manifest, and its outer handoff.'))
    hand=dict(stage='M3',role='producer',producer_task_id=TASK,context_policy='full-context',
        identity_source=dict(path=(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),event='first thread.started.thread_id'),
        state='producer-completed-frozen-awaiting-new-independent-C-A',frozen=True,accepted=False,
        frozen_at_utc=stamp,payload_path=(JOB/'precise-deltas.json').relative_to(ROOT).as_posix(),payload_sha256=digest,
        input_locks_sha256=sha((JOB/'input-locks.json').read_bytes()),
        output_locks_sha256=sha((JOB/'output-locks.json').read_bytes()),
        producer_confirmation='I, the real producer identified above, confirm the two exact old/new operations, local chronology correction, complete previews and binding use limits. The mechanical scripts do not choose meanings.',
        scope='Only AF827/1478 and AF807/1628 consciousness-original-spirit constructions; two exact spans.',
        formal_receipt_or_subject=False,official_installation=False,PROJECT_or_M3_acceptance=False,
        next='New independent bilingual C, then a distinct eligible A reading the full effective locked P/C. Main task alone handles formal merge.',
        stop_after_freeze=True)
    write('handoff-locks.json',hand)
    verify()
    print(json.dumps({'frozen':True,'producer_task_id':TASK,'accepted':False,
        'producer_sha256':sha((JOB/'producer.md').read_bytes()),'payload_sha256':digest,
        'handoff_locks_sha256':sha((JOB/'handoff-locks.json').read_bytes())},indent=2))

if __name__=='__main__':
    main()
