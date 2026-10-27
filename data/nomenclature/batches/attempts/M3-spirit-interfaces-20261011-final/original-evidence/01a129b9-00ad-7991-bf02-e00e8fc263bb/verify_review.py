"""Finite, read-only upstream checks for this C; writes only this job with --write.

No source transformation, official-table assembly, receipt generation or literary
decision is performed by this program. Standard final-table QA remains downstream.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02'
CID = '01a129b9-00ad-7991-bf02-e00e8fc263bb'
PID = '01a129a3-ce10-7cb3-948a-9fa53f9308f3'
EXPECTED = {
    'handoff-locks.json':'3CDCD27A3B8BEDC83252539A268270FF0BB9C96679EB3CBA198BEE997D12573B',
    'producer.md':'56E921281C930EF600960450FCD71FA2E2C5597FBF5D27823054E8DFC70A1443',
    'precise-deltas.json':'2575BC22A9DADA5E0867787AE029AA49F00964F754F25EF7F174D052285375B0',
}

def digest(data): return hashlib.sha256(data).hexdigest().upper()
def sha(path): return digest(path.read_bytes())
def obj(path): return json.loads(path.read_text(encoding='utf-8'))
def write_json(name, data):
    (JOB/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',encoding='utf-8',newline='\n')

def verify():
    checks = []
    def check(name, condition, details=None):
        checks.append({'check':name,'pass':bool(condition),'details':details})
        if not condition: raise AssertionError(name + ': ' + str(details))

    first = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    check('C identity from own first thread.started', first == {'type':'thread.started','thread_id':CID})
    pfirst = json.loads((P/'stdout.jsonl').open(encoding='utf-8').readline())
    check('P identity and distinct P/C', pfirst == {'type':'thread.started','thread_id':PID} and PID != CID)
    for name, expected in EXPECTED.items(): check('dispatch:'+name, sha(P/name)==expected)
    h = obj(P/'handoff-locks.json')
    check('P immediate input manifest binding',sha(P/'input-locks.json')==h['inputs_manifest_sha256'])
    check('P payload binding',sha(P/'precise-deltas.json')==h['payload_sha256'])
    for row in h['outputs']:
        path=ROOT/row['path']
        check('P frozen output:'+row['path'],sha(path)==row['sha256'] and path.stat().st_size==row['bytes'])
    inputs=obj(P/'input-locks.json')['inputs']
    for row in inputs:
        path=ROOT/row['path']
        if row['key']=='agents':
            check('historical P AGENTS recovered without altering old lock',sha(JOB/'agents-at-producer.md')==row['sha256'])
            check('current authorized AGENTS separately locked',sha(path)=='BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80', 'Known dispatch/role-allocation change only; see agents-change.diff and review.md')
        else:
            check('P dependency:'+row['key'],sha(path)==row['sha256'] and path.stat().st_size==row['bytes'])
        if row.get('dispatch_or_A_expected_sha256'):
            check('declared upstream lock:'+row['key'], row['sha256']==row['dispatch_or_A_expected_sha256'])

    payload=obj(P/'precise-deltas.json')
    ops=payload['operations']; inherited=payload['same_byte_or_structural_inheritance']
    check('exact operation set', [x['op_id'] for x in ops]==['S1','S2','F1','H1','H2','R1','R2'])
    check('exact inheritance set',[x['id'] for x in inherited]==['I'+str(i) for i in range(1,11)])
    groups=collections.defaultdict(list)
    for row in ops:
        path=ROOT/row['source_path']; data=path.read_bytes(); lines=data.decode('utf-8').splitlines()
        line=lines[row['line_1based']-1]
        a,b=row['span_start_utf8_byte_0based'],row['span_end_utf8_byte_0based']
        check('exact span:'+row['op_id'],sha(path)==row['source_sha256'] and line==row['source_line_exact'] and digest(line.encode())==row['source_line_sha256_utf8_no_eol'] and data[a:b]==row['old'].encode() and line.count(row['old'])==1 and row['old']!=row['new'])
        groups[row['source_path']].append(row)
    simulations=[]
    for path, rows in groups.items():
        original=(ROOT/path).read_bytes(); result=original; ordered=sorted(rows,key=lambda x:x['span_start_utf8_byte_0based'])
        check('non-overlap:'+path, all(a['span_end_utf8_byte_0based']<=b['span_start_utf8_byte_0based'] for a,b in zip(ordered,ordered[1:])))
        for row in reversed(ordered):
            a,b=row['span_start_utf8_byte_0based'],row['span_end_utf8_byte_0based']
            result=result[:a]+row['new'].encode()+result[b:]
        # Position-aware inverse proves the rest of each carrier was untouched.
        restored=result; shift=0; positioned=[]
        for row in ordered:
            a=row['span_start_utf8_byte_0based']+shift
            positioned.append((a,a+len(row['new'].encode()),row['old'].encode()))
            shift+=len(row['new'].encode())-len(row['old'].encode())
        for a,b,old in reversed(positioned): restored=restored[:a]+old+restored[b:]
        check('inverse span composition:'+path,restored==original)
        simulations.append({'source_path':path,'op_ids':[x['op_id'] for x in ordered],'simulated_sha256':digest(result),'materialized':False})
    for row in inherited:
        path=ROOT/row['source_path']; line=path.read_text(encoding='utf-8').splitlines()[row['line_1based']-1]
        check('same-byte inheritance:'+row['id'],sha(path)==row['source_sha256'] and row['inherited_span'] in line and row['operation'] is None)

    claimed=[json.loads(line) for line in (P/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    wanted={x['paragraph_id']:x for x in claimed}; actual=[]
    check('source evidence unique 642 paragraphs',len(claimed)==len(wanted)==642)
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row=json.loads(line)
        if row['paragraph_id'] in wanted:
            check('source:'+row['paragraph_id'],row==wanted[row['paragraph_id']] and digest(row['zh_critical'].encode())==row['critical_sha256'])
            actual.append(row)
    check('source evidence complete',len(actual)==len(wanted))
    for row in ops:
        for win in row['zh_anchor_windows'].split(';'):
            chapter, span=win.split(':'); a,b=map(int,span.split('-'))
            check('operation window:'+row['op_id']+':'+win,all(f'SU-{int(chapter):06d}-P{n:04d}' in wanted for n in range(a,b+1)))

    cu=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md'
    check('CU effective root producer locked by cultural A',sha(cu)=='C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623')
    cinputs=next(x for x in inputs if x['key']=='CU_inputs')
    cu_manifest=json.dumps(obj(ROOT/cinputs['path']),ensure_ascii=False)
    for key in ['BZ_P','BZ_uses','BZ_sources']:
        inherited_input=next(x for x in inputs if x['key']==key)
        check('BZ hash retained in CU input:'+key,inherited_input['sha256'] in cu_manifest)
    # When C deliverables exist, they must cover the exact P operations, not extras.
    if (JOB/'operation-dispositions.json').exists():
        opinions=obj(JOB/'operation-dispositions.json')
        check('C covers exact seven operations', [x['op_id'] for x in opinions['operations']]==[x['op_id'] for x in ops])
        for opinion, original in zip(opinions['operations'],ops):
            check('C exact reviewed operation:'+original['op_id'], opinion['reviewed_operation']==original)
        check('C exact ten unchanged records',[x['reviewed_record'] for x in opinions['inheritance']]==inherited)
    if (JOB/'input-locks.json').exists():
        for row in obj(JOB/'input-locks.json')['inputs']:
            path=ROOT/row['path']
            check('C input lock:'+row['key'],sha(path)==row['sha256'] and path.stat().st_size==row['bytes'])
    if (JOB/'source-windows.jsonl').exists():
        c_windows=[json.loads(line) for line in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
        check('C source copy equals current manifest selection',c_windows==actual)
    return {'status':'passed-limited-mechanical-checks','counter_reviewer_task_id':CID,'producer_task_id':PID,'check_count':len(checks),'P_frozen_outputs_checked':len(h['outputs']),'P_dependencies_checked':len(inputs),'operations':len(ops),'inheritance_records':len(inherited),'source_paragraphs':len(actual),'checks':checks,'in_memory_compositions':simulations,'limitations':'Hash/anchor/identity-source and span verification only. No literary acceptance; no official table, pipeline rebuild, receipt, or future source version certified.'},actual

if __name__=='__main__':
    args=argparse.ArgumentParser(); args.add_argument('--write',action='store_true'); opts=args.parse_args()
    qa, actual=verify()
    if opts.write:
        assert not (JOB/'handoff-locks.json').exists(), 'Frozen outputs must not be rewritten'
        write_json('qa.json',qa)
        (JOB/'source-windows.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in actual),encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in qa.items() if k not in ['checks','in_memory_compositions']},ensure_ascii=False))
