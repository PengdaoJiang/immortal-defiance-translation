"""Local C evidence and byte checks. No source, upstream, or formal-table writes."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-four-local-closures-20261007-bq/job-04'
TASK = '01a115c1-c281-77f0-b0c8-53e1c6890b0e'
PRODUCER = '01a115aa-f918-7963-a4eb-db93fa79b096'
P_LOCK = '14736184CAC33D48E7BBB21CA08F3A635C8D6E05D4B55C4F6325E75F47EDAB12'
DELTA = '163DE3191E5AEB82B43B754D75FA4FC2DBC7AF9838C7FEA5FD671528B5523572'
RANGES = [(1440,12,21),(1440,40,49),(1630,15,25),(1217,1,46),
          (1218,1,51),(1237,40,48),(343,6,17),(841,35,42),(842,1,9)]
HOST = {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
OUTPUTS = ['identity-event.json','input-locks.json','source-recheck.jsonl',
           'counter-review.md','external-notes.md','handoff.md','verification.json','package_tools.py']


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def ref(path):
    data = path.read_bytes()
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':sha(data),'bytes':len(data)}


def write(name, value):
    target = (JOB / name).resolve()
    assert target.parent == JOB and name not in HOST
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; no more writes'
    assert not target.exists(), 'Preserve existing artifact'
    payload = value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    target.write_text(payload,encoding='utf-8',newline='\n')


def own_event():
    with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
        first = f.readline().strip()
    event = json.loads(first)
    assert event == {'type':'thread.started','thread_id':TASK}
    return {'counter_task_id':TASK,'event':event,
            'source':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),
            'selector':'first JSONL record, host-maintained read-only evidence',
            'event_utf8_sha256_without_line_ending':sha(first.encode('utf-8')),
            'owner_or_environment_identity_used':False}


def source_rows():
    rows = []
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            x=json.loads(line); u=int(x['source_unit_id'][3:]); n=x['ordinal']
            if any(u==a and b<=n<=c for a,b,c in RANGES):
                assert sha(x['zh_critical'].encode('utf-8'))==x['critical_sha256']
                rows.append({'anchor':x['paragraph_id'],'kind':'paragraph',
                             'zh_critical':x['zh_critical'],'critical_sha256':x['critical_sha256'],
                             'source_line':x['source_line'],'counter_task_id':TASK,
                             'reading':'independent C reread; same range as local P' if u in (1440,1630,1217,1218,1237)
                             else 'additional C bounded reread; not local P reading credit'})
    with (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8') as f:
        for line in f:
            x=json.loads(line)
            if x['source_unit_id']=='SU-001217':
                rows.append({'anchor':'SU-001217-HEADING','kind':'heading',
                             'zh_critical':x['heading_critical'],
                             'critical_sha256':sha(x['heading_critical'].encode('utf-8')),
                             'source_line':x['source_line_start'],'counter_task_id':TASK,
                             'reading':'independent C heading check'})
    critical_lines=set((ROOT/'build/zh-critical.txt').read_text(encoding='utf-8').splitlines())
    assert all(x['zh_critical'] in critical_lines for x in rows)
    assert len(rows)==167 and len({x['anchor'] for x in rows})==167
    return rows


def input_entries():
    assert ref(P/'handoff-locks.json')['sha256']==P_LOCK
    records = [dict(ref(P/'handoff-locks.json'), actual_C_scope='Full direct P lock; exact task-specified digest')]
    scopes = {
        'identity-event.json':'Exact first-thread identity evidence; no inherited ID used for C',
        'input-locks.json':'Full input/version inventory; relevant P/C/A reading scopes separately below',
        'source-excerpts.jsonl':'All 137 paragraph texts and heading independently reread from manifest; equality verified',
        'literary-delta.json':'Full: all 11 old/new changes, 9 usage bindings, 7 retained/history groups',
        'producer.md':'Full actual frozen P reasoning',
        'handoff.md':'Full delivery and scope',
        'verification.json':'Full mechanical result only; not literary authority',
        'package_tools.py':'Read-only check path and boundary; executed --check-only successfully',
    }
    for x in read(P/'handoff-locks.json')['outputs']:
        assert ref(ROOT/x['path'])==x
        records.append(dict(x,actual_C_scope=scopes[Path(x['path']).name]))
    for x in read(P/'input-locks.json')['inputs']:
        name=Path(x['path']).name
        scope='Hash/version dependency only; no full-file literary reread claimed'
        if name in ('AGENTS.md','schema.md','adjudication.md','counter-review.md'):
            scope='Full readable document; literary responsibility limited to this local assignment'
        elif name in ('handoff-locks.json','production-subject.json','review-subject.json'):
            scope='Identity, version inventory, consumption limits and mechanical references'
        elif name=='species-production.md':
            scope='Exact delta targets and retained lines; focused conflicting-phrase search; no whole-dossier rereview'
        elif name=='naming-decisions.md':
            scope='Lines 27,51,109 and relevant search hits; no 106-name rereview'
        elif name=='naming-decisions-final.md':
            scope='Lines 7,36,37,39,41,49,85 and focused conflicting-phrase search; no 25-form rereview'
        elif name=='item-review.md':
            scope='Only NOM-000415/001033/001883/002017/002720 rows'
        elif name=='form-review.md':
            scope='Only FORM-000021 row'
        elif name=='reading-notes.md':
            scope='Lines 31,35,37,41,43,63,69; old C reading remains attributed to old C'
        elif name=='handoff.md':
            scope='BH full; AY line34 and consumption summary only'
        elif name in ('use-map.jsonl','context-use-map.jsonl','supplement-use-map.jsonl'):
            scope='All local delta-listed exact navigation rows; no full navigation reread'
        elif name=='paragraphs.jsonl':
            scope='166 directly displayed/read paragraphs per source-recheck.jsonl; program scanned other rows only for selection'
        elif name=='source-units.jsonl':
            scope='SU-001217 heading only; source-unit ID is not printed chapter number'
        elif name=='zh-critical.txt':
            scope='B571 hash and selected-text reproduction; not whole-book new reading'
        records.append(dict(x,actual_C_scope=scope))
        records[-1].pop('actual_use_or_read_scope',None)
    return records


def prepare():
    write('identity-event.json',own_event())
    write('input-locks.json',{'counter_task_id':TASK,'role':'counter-reviewer','accepted':False,
          'producer_task_id':PRODUCER,'producer_handoff_sha256':P_LOCK,
          'reviewed_literary_delta_sha256':DELTA,'inputs':input_entries(),
          'source_versions':read(P/'input-locks.json')['source_versions'],
          'reading_ranges':RANGES,'new_C_paragraphs':166,'new_C_headings':1,
          'P_new_reading_attributed_to_P':'137 paragraphs plus heading, not old full reading',
          'current_entry':'Host-provided excerpt; continuation page/history not reopened',
          'external_access':'external-notes.md; 3 MW entries read, 2 Cambridge requests failed'})
    write('source-recheck.jsonl',''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in source_rows()))
    print(json.dumps({'prepared':True,'task_id':TASK,'paragraphs':166,'headings':1}))


def check():
    assert ref(P/'handoff-locks.json')['sha256']==P_LOCK
    assert ref(P/'literary-delta.json')['sha256']==DELTA
    assert read(JOB/'identity-event.json')==own_event()
    assert TASK!=PRODUCER
    inputs=read(JOB/'input-locks.json')
    for x in inputs['inputs']:
        actual=ref(ROOT/x['path'])
        assert actual['sha256']==x['sha256'] and actual['bytes']==x['bytes'], x['path']
    rows=source_rows()
    assert [json.loads(x) for x in (JOB/'source-recheck.jsonl').read_text(encoding='utf-8').splitlines()]==rows
    by_anchor={x['anchor']:x for x in rows}
    p_rows=[json.loads(x) for x in (P/'source-excerpts.jsonl').read_text(encoding='utf-8').splitlines()]
    for x in p_rows:
        assert all(by_anchor[x['anchor']][k]==x[k] for k in ('zh_critical','critical_sha256','source_line','kind'))
    delta=read(P/'literary-delta.json')
    assert len(delta['changes'])==11 and len(delta['usage_bindings'])==9
    for x in delta['changes']:
        t=x['target']; raw=(ROOT/t['path']).read_bytes(); s=raw.decode('utf-8-sig')
        assert sha(raw)==t['sha256']
        assert s.count(x['old_exact'])==1 and s.splitlines()[t['line']-1].count(x['old_exact'])==1
    retained=0
    for g in delta['retained_or_historical_locations']:
        for t in g['targets']:
            raw=(ROOT/t['path']).read_bytes()
            assert sha(raw)==t['sha256']
            assert t['anchor_text'] in raw.decode('utf-8-sig').splitlines()[t['line']-1]
            retained+=1
    doc=(JOB/'counter-review.md').read_text(encoding='utf-8')
    assert TASK in doc and PRODUCER in doc and DELTA in doc and P_LOCK in doc
    assert all(x['id'] in doc for x in delta['changes'])
    for name in ('counter-review.md','external-notes.md','handoff.md'):
        assert (JOB/name).stat().st_size>0
    if (JOB/'handoff-locks.json').exists():
        for x in read(JOB/'handoff-locks.json')['outputs']:
            assert ref(ROOT/x['path'])==x, x['path']
    return {'counter_task_id':TASK,'role':'counter-reviewer','accepted':False,
            'status':'local_mechanical_checks_passed','input_files_checked':len(inputs['inputs']),
            'P_handoff_matches_assignment':True,'P_literary_delta_matches':True,
            'own_first_thread_started_matches':True,'distinct_from_direct_P':True,
            'source_paragraphs':166,'source_headings':1,'P_paragraphs_reproduced':137,
            'exact_old_fragments_checked':11,'retained_or_navigation_locations_checked':retained,
            'usage_bindings_read_by_C_not_judged_by_code':9,
            'P_check_only_previously_executed':'Passed; reported 26 inputs and 74 upstream references',
            'literary_correctness_certified_by_code':False,
            'formal_M3_projection_or_receipt_validation':False,
            'limits':'Hashes/anchors/equality only. Literary recommendation in counter-review.md. No acceptance or installation.'}


def freeze():
    assert not (JOB/'handoff-locks.json').exists()
    qa=check()
    write('verification.json',qa)
    write('handoff-locks.json',{'counter_task_id':TASK,'role':'counter-reviewer',
          'context_policy':'isolated-context','status':'frozen_completed_local_counter_review',
          'accepted':False,'frozen_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
          'producer_task_id':PRODUCER,'producer_handoff':ref(P/'handoff-locks.json'),
          'reviewed_literary_delta':ref(P/'literary-delta.json'),
          'recommendation':'Recommend adoption of the exact local P delta; no local rework. 841/343 remain unresolved.',
          'outputs':[ref(JOB/name) for name in OUTPUTS],
          'reading_order':['counter-review.md','external-notes.md','source-recheck.jsonl','input-locks.json','verification.json','handoff.md'],
          'excluded_host_files':sorted(HOST),
          'limits':'Local C only; not A, not accepted, no source/table/receipt changes. No self-hash. Freeze is endpoint.'})
    print(json.dumps({'frozen':True,'handoff':ref(JOB/'handoff-locks.json'),'checks':qa},ensure_ascii=False,indent=2))


if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--check-only'
    if mode=='--prepare': prepare()
    elif mode=='--check-only': print(json.dumps(check(),ensure_ascii=False,indent=2))
    elif mode=='--freeze': freeze()
    else: raise SystemExit('Use --prepare, --check-only, or --freeze')
