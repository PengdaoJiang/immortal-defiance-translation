"""Finite mechanical self-check; no literary decision and no official writes."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
TASK = '01a129d6-3dfb-7d53-9d82-fbc0efb51cf4'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(name):
    return json.loads((JOB/name).read_text(encoding='utf-8'))

def verify():
    checks=[]
    def check(label, ok):
        checks.append({'check':label,'pass':bool(ok)})
        if not ok:
            raise AssertionError(label)
    first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    check('actual first thread.started identity', first=={'type':'thread.started','thread_id':TASK})
    inputs=read('input-locks.json')
    check('input identity', inputs['producer_task_id']==TASK and inputs['identity_source']['first_event']==first)
    for item in inputs['inputs']:
        b=(ROOT/item['path']).read_bytes()
        check('input '+item['path'], len(b)==item['bytes'] and sha(b)==item['sha256'])
    payload=read('precise-deltas.json'); preview=read('effective-previews.json')
    check('two bounded producer operations',payload['producer_task_id']==TASK and [x['op_id'] for x in payload['operations']]==['C1','C2'] and payload['formal_acceptance'] is False)
    check('payload explicitly bound in producer', ('payload_sha256: '+sha((JOB/'precise-deltas.json').read_bytes())) in (JOB/'producer.md').read_text(encoding='utf-8'))
    af=(ROOT/payload['operations'][0]['source_path']).read_bytes()
    intervals=[]
    for op in payload['operations']:
        lo=op['span_start_utf8_byte_0based']; hi=op['span_end_utf8_byte_0based']
        check(op['op_id']+' carrier hash',sha(af)==op['source_sha256'])
        check(op['op_id']+' unique exact bytes',af[lo:hi]==op['old'].encode() and af.count(op['old'].encode())==1)
        line=af.decode().splitlines()[op['line_1based']-1]
        check(op['op_id']+' complete old line',line==op['source_line_exact'] and sha(line.encode())==op['source_line_sha256_utf8_no_eol'])
        elo=op['old_english_span_start_utf8_byte_0based']; ehi=op['old_english_span_end_utf8_byte_0based']
        check(op['op_id']+' English slots',af[elo:ehi]==op['old_english'].encode() and op['old_english'] in op['old'] and op['new_english'] in op['new'])
        found=next(x for x in preview['previews'] if x['op_id']==op['op_id'])
        check(op['op_id']+' preview composed only by exact delta',found['effective_line_preview']==line.replace(op['old'],op['new'],1))
        gram=next(x for x in preview['construction_previews'] if x['op_id']==op['op_id'])
        check(op['op_id']+' selected phrase in preview',gram['exact_new_phrase']==op['new_english'])
        intervals.append((lo,hi,op))
    intervals.sort()
    check('nonoverlap',intervals[0][1]<=intervals[1][0])
    after=af
    for lo,hi,op in reversed(intervals):
        after=after[:lo]+op['new'].encode()+after[hi:]
    restored=after
    for op in payload['operations']:
        check(op['op_id']+' unique proposed reverse span',restored.count(op['new'].encode())==1)
        restored=restored.replace(op['new'].encode(),op['old'].encode(),1)
    check('reversible in-memory composition',restored==af)
    check('AF704 excluded unchanged',after.decode().splitlines()[703]==af.decode().splitlines()[703] and 'primal spiritual power' in af.decode().splitlines()[703])
    a=payload['operations'][1]
    check('C2 only English plus local chronology',a['old'].replace('1628神识凝作元神进入他识海','1628王林神识先入老者识海，再凝聚化作元神',1).replace(a['old_english'],a['new_english'],1)==a['new'])
    windows={}
    for line in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines():
        d=json.loads(line)
        check('unique source anchor '+d['paragraph_id'],d['paragraph_id'] not in windows)
        windows[d['paragraph_id']]=d
    check('declared copied source count',len(windows)==261==inputs['copied_source_paragraphs'])
    seen=set()
    critical=(ROOT/'build/zh-critical.txt').read_bytes()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            d=json.loads(line); pid=d['paragraph_id']
            if pid in windows:
                b=d['zh_critical'].encode()
                check('exact generated source record '+pid,d==windows[pid] and sha(b)==d['critical_sha256'] and b in critical)
                seen.add(pid)
    check('all source windows resolved',seen==set(windows))
    for op in payload['operations']:
        check(op['op_id']+' complete explicit anchors',set(op['zh_anchor_ids'])<=seen)
    check('preserved seven plus ten interfaces',payload['preserved_accepted_interfaces']==['S1','S2','F1','H1','H2','R1','R2']+['I'+str(i) for i in range(1,11)])
    snapshot=json.loads((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_text(encoding='utf-8'))
    check('inherited projection binding only',snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')
    # This is not PROJECT QA and intentionally does not recompute a future projection.
    if (JOB/'handoff-locks.json').exists():
        hand=read('handoff-locks.json'); out=read('output-locks.json')
        check('final producer confirmation',hand['producer_task_id']==TASK and hand['frozen'] is True and hand['accepted'] is False)
        check('output manifest hash',hand['output_locks_sha256']==sha((JOB/'output-locks.json').read_bytes()))
        for item in out['outputs']:
            b=(ROOT/item['path']).read_bytes()
            check('frozen output '+item['path'],sha(b)==item['sha256'] and len(b)==item['bytes'])
    return dict(producer_task_id=TASK,kind='finite-producer-mechanical-self-check',
        checked_at_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),passed=True,
        check_count=len(checks),checks=checks,
        limits='Identity source, exact locked bytes, anchors and bounded composition only. No literary acceptance, independent verification, official installation, future subject, or PROJECT QA.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.write:
        assert not (JOB/'handoff-locks.json').exists(),'Frozen: no output rewriting.'
    result=verify()
    if args.write:
        (JOB/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:result[k] for k in ['kind','passed','check_count','limits']},ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
