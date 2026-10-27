"""Bounded C packaging and read-only verification, never a corpus transformation."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import runpy

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01'
TASK = '01a129e3-2ce7-7082-b412-d27908597417'
PRODUCER = '01a129d6-3dfb-7d53-9d82-fbc0efb51cf4'
PINS = {
    P/'handoff-locks.json': 'D7E59392C5EED90FDFCF993AEE61750E4CC4952178E7D0552472F0B5FCC68413',
    P/'precise-deltas.json': '4B013086980C2D3E7368DE30471FE83CC0F1DAA9D620AF81FD30DFF5CB51E51B',
    P/'input-locks.json': '1EC29D47F37F9235B74E82D55E053D9242F835BA5359CCFDD7AE9FE4B9E4A12F',
    P/'output-locks.json': '3A220CD8CAF5CE3400083DAE5F6E5E78D69EFEDA1E29BDB22498BD3FE43323EF',
    ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md': '0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3',
}
WINDOWS = [(1477,45,60),(1478,1,60),(1627,20,29),(1628,1,46),(1629,1,50),(1630,1,10)]
OUTPUTS = ['review.md','use-review.md','operation-reviews.json','reading-scope.md',
           'source-readings.json','input-locks.json','qa.json','handoff.md','review_package.py']

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def rel(path):
    return path.relative_to(ROOT).as_posix()

def lock(path):
    b = path.read_bytes()
    return {'path':rel(path),'sha256':sha(b),'bytes':len(b)}

def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def first_event(directory):
    with (directory/'stdout.jsonl').open(encoding='utf-8') as handle:
        return json.loads(handle.readline())

def identity():
    event=first_event(JOB)
    assert event == {'type':'thread.started','thread_id':TASK}
    assert first_event(P) == {'type':'thread.started','thread_id':PRODUCER}
    assert TASK != PRODUCER
    return event

def write(name, data):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: no rewriting.'
    assert Path(name).name == name and name not in {
        'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def source_records():
    rows=[]
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            d=json.loads(line)
            if any(d['source_unit_id']==f'SU-{u:06}' and lo<=d['ordinal']<=hi for u,lo,hi in WINDOWS):
                rows.append({'paragraph_id':d['paragraph_id'],'critical_sha256':d['critical_sha256']})
    assert len(rows)==192 and len({d['paragraph_id'] for d in rows})==192
    return rows

def access_scope(path):
    if path.parent == P:
        if path.name in {'prepare_package.py','freeze_package.py','qa.json'}:
            return 'Only exact output-lock and byte verification; no claim of full substantive reading.'
        if path.name == 'source-windows.jsonl':
            return 'All 261 copied records mechanically compared; only the 192 anchors in source-readings.json were literarily read by C from current paragraph manifest.'
        if path.name in {'read_local.py','verify_package.py'}:
            return 'Complete code inspected and run in read-only mode; no producer files written.'
        return 'Complete direct locked P artifact read, including all fields where JSON.'
    s=rel(path)
    if s in {'AGENTS.md','data/governance/schema.md','data/editorial/m2-chinese-nomenclature-snapshot.json'}:
        return 'Read in full; current policy/version/governance only.'
    if s=='build/zh-critical.txt':
        return 'Whole-file hash verified; 192 literary paragraphs read via same-version generated manifest, not whole-book rereading.'
    if s=='build/manifests/paragraphs.jsonl':
        return 'Whole-file hash verified; six source windows displayed completely (192 paragraphs); other rows only mechanically scanned.'
    if 'm3-spirit-three-packages-adjudication' in s:
        return ('Complete adjudication read; unchanged seven spans and ten inheritances inherited without reopening P/C.'
                if path.name=='adjudication.md' else
                'Only outside_scope_interface_locations and not_a_residual displayed completely; all bytes verified.')
    if '/m3-abilities-formations-complete-producer-' in s:
        return 'Lines 365,397,700-704,801-809,823-829 read fully, including complete old carrier lines and neighbors.'
    if '/m3-resume-natural-producers-' in s:
        return ('Lines 1-15,69-95,145-159 read; full file searched for 1478/1628 and both old English phrases (no hits).'
                if path.name=='producer.md' else 'Only inherited P-input byte verification; full handoff reading not claimed.')
    if '/m3-ready-independent-counters-' in s:
        return ('Lines 7-10,39-44,49-55 read fully.' if path.name=='use-review.md'
                else 'Only inherited P-input byte verification; full reading not claimed.')
    if path.name=='adjudication.md':
        return ('Read in full for inherited boundaries; cultural A initially truncated in combined output, then fully redisplayed.'
                if 'M3-cultural-' in s else 'Read in full for inherited boundaries; not a new package adjudication.')
    scopes={
        'P-CU-producer.md':'Line 30 read fully.',
        'P-BL-producer.md':'Line 269 read fully.',
        'P-BZ-producer.md':'Lines 39-45 read fully.',
        'P-BZ-use-decisions.md':'Lines 174-183 read fully.',
        'P-BZ-n2-sources.md':'Lines 1-15 read fully; old visits and unread limits preserved, no new web access.',
        'C-DD-use-review.md':'Lines 35-42 read fully.',
        'C-DD-external-review.md':'Lines 17-27 read fully; no new web access or date refresh.',
    }
    return scopes[path.name]

def prepare():
    event=identity()
    for path, expected in PINS.items():
        assert sha(path.read_bytes())==expected, rel(path)
    items={}
    for manifest,key in [(P/'input-locks.json','inputs'),(P/'output-locks.json','outputs')]:
        for item in read(manifest)[key]:
            path=ROOT/item['path']
            observed=lock(path)
            assert observed['sha256']==item['sha256'] and observed['bytes']==item['bytes']
            items[rel(path)]=observed | {'actual_access_scope':access_scope(path)}
    for path in [P/'handoff-locks.json',P/'output-locks.json']:
        items[rel(path)]=lock(path)|{'actual_access_scope':access_scope(path)}
    write('input-locks.json',{
        'stage':'M3','role':'counter-reviewer','counter_reviewer_task_id':TASK,
        'producer_task_id':PRODUCER,'context_policy':'full-context',
        'identity_source':{'path':rel(JOB/'stdout.jsonl'),'first_event':event,'live_log_hashed':False},
        'producer_identity_source':{'path':rel(P/'stdout.jsonl'),'first_event':first_event(P)},
        'current_entry':'Host supplied current section only, no continuation page/history reread.',
        'inputs':list(items.values()),'direct_producer_output_count':13,'producer_input_count':23,
        'formal_receipt_or_future_subject':False})
    write('source-readings.json',{
        'counter_reviewer_task_id':TASK,'source':lock(ROOT/'build/zh-critical.txt'),
        'paragraph_manifest':lock(ROOT/'build/manifests/paragraphs.jsonl'),
        'windows':WINDOWS,'paragraphs':source_records(),'literary_read_count':192,
        'producer_other_diagnostic_paragraphs_not_claimed_read':69,
        'limits':'Hashes and anchors identify displayed text, not an automated certificate of literary understanding.'})
    payload=read(P/'precise-deltas.json'); previews=read(P/'effective-previews.json')
    reasons={
        'C1':'1478P3/P7 explicitly link a wisp of her original spirit (西子凤) to the strand of spiritual consciousness. formed from keeps transformation and ownership; wisp/strand are successive descriptions, not independent objects or units. Two attempts, tentative linkage/trajectory, later injury and survival remain binding.',
        'C2':'1628P7/P19-21 place entry into the old man\'s sea of consciousness before Wang Lin\'s consciousness condenses into his original spirit. 1629P36-37 confirms return to his own body. The full Chinese carrier chronology correction is supported; later seeming solidity, ownership changes, actual injury and bloodline-dependent memory access remain bounded.'}
    write('operation-reviews.json',{
        'stage':'M3','role':'counter-reviewer','status':'completed',
        'counter_reviewer_task_id':TASK,'producer_task_id':PRODUCER,
        'producer_payload':lock(P/'precise-deltas.json'),
        'formal_acceptance':False,'review_recommendation':'supports-exact-locked-P-with-its-existing-limits',
        'operations':[{
            'op_id':op['op_id'],'producer_operation':op,
            'producer_effective_line_preview':next(x for x in previews['previews'] if x['op_id']==op['op_id']),
            'producer_construction_preview':next(x for x in previews['construction_previews'] if x['op_id']==op['op_id']),
            'counter_opinion':'support-exact-new-span-and-existing-binding-limits',
            'reason':reasons[op['op_id']],
            'use_review_ids':([f'U{i:02}' for i in range(1,8)] if op['op_id']=='C1' else [f'U{i:02}' for i in range(8,19)])+['U19'],
            'rework_requested':False,'counter_proposed_replacement':None,
            'readable_reason':'review.md and use-review.md'
        } for op in payload['operations']],
        'inheritance':{'preserved_accepted_interfaces':payload['preserved_accepted_interfaces'],
            'EC_A':lock(ROOT/'build/cli-construction/m3-spirit-three-packages-adjudication-20261011-ec/job-01/adjudication.md'),
            'culture_A':lock(ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md'),
            'abilities_complete_A':lock(ROOT/'data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md'),
            'abilities_local_A':lock(ROOT/'data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md'),
            'disposition':'Inherit exact unchanged scope and original responsibility; no old receipt branching or new production.'},
        'exclusions':payload['exclusions'],
        'use_index_note':'P has 18 source-window rows; C U19 groups both grammar previews. Nineteen is the C review index count.',
        'no_official_installation':True,'no_global_substitution':True,'no_A_or_future_subject':True})
    print(json.dumps({'prepared':True,'input_files':len(items),'source_read_count':192,'operation_count':2}))

def verify():
    checks=[]
    def check(label,ok):
        checks.append({'check':label,'pass':bool(ok)})
        assert ok,label
    check('actual C/P first-event identities and independence',identity()['thread_id']==TASK)
    for path,expected in PINS.items():
        check('dispatch lock '+rel(path),sha(path.read_bytes())==expected)
    # Reuse inspected read-only P code. run_path does not import/write a pycache file.
    pqa=runpy.run_path(str(P/'verify_package.py'))['verify']()
    check('reused P finite verifier passed',pqa['passed'])
    inputs=read(JOB/'input-locks.json')
    check('C input identity and context',inputs['counter_reviewer_task_id']==TASK and inputs['context_policy']=='full-context')
    for item in inputs['inputs']:
        actual=lock(ROOT/item['path'])
        check('input '+item['path'],actual['sha256']==item['sha256'] and actual['bytes']==item['bytes'])
    poutputs=read(P/'output-locks.json')['outputs']
    check('all 13 P outputs explicitly in C inputs',len(poutputs)==13 and all(x['path'] in {i['path'] for i in inputs['inputs']} for x in poutputs))
    check('all 23 P input locks covered',len(read(P/'input-locks.json')['inputs'])==23 and inputs['producer_input_count']==23)
    ops=read(JOB/'operation-reviews.json'); payload=read(P/'precise-deltas.json'); pv=read(P/'effective-previews.json')
    check('two C operation opinions only',[o['op_id'] for o in ops['operations']]==['C1','C2'])
    check('C completed not accepted',ops['status']=='completed' and ops['formal_acceptance'] is False)
    for op in ops['operations']:
        key=op['op_id']
        check(key+' exact complete P operation copied',op['producer_operation']==next(x for x in payload['operations'] if x['op_id']==key))
        check(key+' exact full carrier preview',op['producer_effective_line_preview']==next(x for x in pv['previews'] if x['op_id']==key))
        check(key+' exact grammar preview',op['producer_construction_preview']==next(x for x in pv['construction_previews'] if x['op_id']==key))
        check(key+' no C replacement presented as adopted',op['counter_proposed_replacement'] is None and op['rework_requested'] is False)
    check('seven plus ten inherited, not new operations',ops['inheritance']['preserved_accepted_interfaces']==payload['preserved_accepted_interfaces'])
    check('AF704 exclusion exact',ops['exclusions']==payload['exclusions'])
    sr=read(JOB/'source-readings.json')
    check('192 exact C-read source anchors',sr['paragraphs']==source_records() and sr['literary_read_count']==192)
    check('six source windows exact',sr['windows']==[list(x) for x in WINDOWS])
    use=(JOB/'use-review.md').read_text(encoding='utf-8')
    for tag in [f'U{i:02}' for i in range(1,20)]+[f'X{i}' for i in range(1,7)]:
        check('one readable review row '+tag,use.count('| '+tag+' |')==1)
    for name in ['review.md','use-review.md','reading-scope.md','handoff.md']:
        check('C real identity in '+name,TASK in (JOB/name).read_text(encoding='utf-8'))
    frozen=(JOB/'handoff-locks.json').exists()
    if frozen:
        hand=read(JOB/'handoff-locks.json')
        check('C frozen and no acceptance',hand['frozen'] is True and hand['accepted'] is False and hand['counter_reviewer_task_id']==TASK)
        check('C output manifest bound',hand['output_locks_sha256']==sha((JOB/'output-locks.json').read_bytes()))
        check('C input manifest bound',hand['input_locks_sha256']==sha((JOB/'input-locks.json').read_bytes()))
        for item in read(JOB/'output-locks.json')['outputs']:
            actual=lock(ROOT/item['path'])
            check('frozen C output '+item['path'],actual==item)
    return {'stage':'M3','kind':'bounded-counter-review-mechanical-check',
        'counter_reviewer_task_id':TASK,'producer_task_id':PRODUCER,'checked_at_utc':utc(),
        'passed':True,'local_check_count':len(checks),'checks':checks,
        'producer_readonly_verification':{'passed':pqa['passed'],'check_count':pqa['check_count'],'kind':pqa['kind']},
        'literary_opinion':'See review.md, operation-reviews.json and use-review.md; never inferred from these checks.',
        'limits':'No formal receipts, future subject, installation, PROJECT/M3 acceptance, external visits, or full-package rereview.'}

def freeze():
    assert not (JOB/'handoff-locks.json').exists(),'Already frozen.'
    result=verify()
    write('qa.json',result)
    timestamp=utc()
    write('output-locks.json',{'counter_reviewer_task_id':TASK,'frozen_at_utc':timestamp,
        'outputs':[lock(JOB/name) for name in OUTPUTS],
        'excluded':'Host-maintained files, this non-self-referential manifest, and the outer handoff.'})
    manifest=lock(JOB/'output-locks.json')
    write('handoff-locks.json',{'stage':'M3','role':'counter-reviewer',
        'counter_reviewer_task_id':TASK,'producer_task_id':PRODUCER,'context_policy':'full-context',
        'identity_source':{'path':rel(JOB/'stdout.jsonl'),'first_event':identity()},
        'state':'counter-review-completed-frozen-awaiting-distinct-eligible-A',
        'frozen':True,'accepted':False,'frozen_at_utc':timestamp,
        'input_locks_sha256':sha((JOB/'input-locks.json').read_bytes()),
        'output_locks_path':manifest['path'],'output_locks_sha256':manifest['sha256'],
        'review_path':rel(JOB/'review.md'),'review_sha256':sha((JOB/'review.md').read_bytes()),
        'operation_reviews_path':rel(JOB/'operation-reviews.json'),
        'operation_reviews_sha256':sha((JOB/'operation-reviews.json').read_bytes()),
        'producer_handoff':lock(P/'handoff-locks.json'),'producer_payload':lock(P/'precise-deltas.json'),
        'review_recommendation':'Support both exact P spans and all existing binding limits; no rework or C-generated replacement.',
        'scope':'Only AF827/1478 and AF807/1628 full consciousness-original-spirit constructions and local carrier chronology.',
        'formal_receipt_or_future_subject':False,'official_installation':False,'M3_acceptance':False,
        'next':'A distinct eligible real task reads the complete effective locked P/C and records its own disposition; main task alone formally merges.',
        'stop_after_freeze':True})
    # Read-only final confirmation is part of this freeze transaction; nothing is rewritten.
    final=verify()
    print(json.dumps({'frozen':True,'accepted':False,'local_final_checks':final['local_check_count'],
        'producer_checks':final['producer_readonly_verification']['check_count'],
        'handoff':lock(JOB/'handoff-locks.json'),'output_locks':manifest},ensure_ascii=False,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','verify','freeze'])
    args=parser.parse_args()
    if args.mode=='prepare':
        prepare()
    elif args.mode=='freeze':
        freeze()
    else:
        result=verify()
        print(json.dumps({k:result[k] for k in ['passed','local_check_count','producer_readonly_verification','limits']},ensure_ascii=False,indent=2))
