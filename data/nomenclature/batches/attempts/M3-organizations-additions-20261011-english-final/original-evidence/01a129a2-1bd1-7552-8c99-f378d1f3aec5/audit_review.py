"""Read-only input audit and job-local review indexing; no formal installation."""
from pathlib import Path
import csv
import hashlib
import json
from collections import Counter

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
P_ID = '01a1297d-1162-70e3-b7ba-21fb1825e04c'
C_ID = '01a129a2-1bd1-7552-8c99-f378d1f3aec5'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def write_json(name, obj):
    (JOB / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def identity(p):
    with p.open(encoding='utf-8') as f:
        event = json.loads(next(f))
    assert event['type'] == 'thread.started'
    return event

def main():
    if (JOB/'handoff-locks.json').exists():
        raise SystemExit('Frozen job: reproduce in a new authorized directory; do not overwrite this handoff.')
    failures = []
    checks = []
    def check(label, ok, detail=''):
        checks.append({'check': label, 'pass': bool(ok), 'detail': detail})
        if not ok:
            failures.append(label)

    ce, pe = identity(JOB/'stdout.jsonl'), identity(P/'stdout.jsonl')
    check('real_distinct_thread_ids', ce['thread_id'] == C_ID and pe['thread_id'] == P_ID and C_ID != P_ID)
    check('dispatched_P_handoff', sha(P/'handoff-locks.json') == 'A847902E2FF6E40E3630542FF108BBE2312C4B319A979C0AEBA73A260A4B698B')
    check('dispatched_P_producer', sha(P/'producer.md') == '8B993CFA449DB08D30B51377B721692DBF111D9CBBC29B9DF6E0DC576979B299')
    locks = json.loads((P/'handoff-locks.json').read_text(encoding='utf-8'))
    manifest = json.loads((P/'input-locks.json').read_text(encoding='utf-8'))
    locked_files = []
    for base, entries in [(P, locks['outputs']), (ROOT, manifest['inputs'])]:
        for entry in entries:
            p = base/entry['path']
            actual = sha(p)
            check('locked_bytes:'+str(p.relative_to(ROOT)), actual == entry['sha256'])
            locked_files.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': actual,
                                 'bytes': p.stat().st_size})
    governance=ROOT/'data/governance/schema.md'
    locked_files.append({'path':governance.relative_to(ROOT).as_posix(),'sha256':sha(governance),
                         'bytes':governance.stat().st_size,'consumed_scope':'Complete receipt contract read; no receipt written.'})

    use = rows(P/'use-map.tsv')
    choices = rows(P/'choices.tsv')
    overrides = rows(P/'use-overrides.tsv')
    supplements = rows(P/'supplemental-uses.tsv')
    read_ids = {json.loads(l)['anchor'] for l in (P/'read-evidence.jsonl').read_text(encoding='utf-8').splitlines()}
    extra = [json.loads(l) for l in (JOB/'additional-source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    extra_ids = {q['paragraph_id'] for q in extra}
    wanted = read_ids | extra_ids | {x['anchor'] for x in use} | {x['anchor'] for x in supplements}
    paragraphs = {}
    for line in (AY/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        q = json.loads(line)
        if q['paragraph_id'] in wanted:
            paragraphs[q['paragraph_id']] = q
    # Reproduce the exact local source displays; this is navigation, not literary judgment.
    by_anchor={}
    for x in use:
        by_anchor.setdefault(x['anchor'],[]).append(x)
    with (JOB/'source-packets.jsonl').open('w',encoding='utf-8') as f:
        for a in sorted(read_ids):
            packet=dict(paragraphs[a]);packet['uses']=by_anchor.get(a,[])
            f.write(json.dumps(packet,ensure_ascii=False)+'\n')
    extra_expected=[q for a,q in sorted(paragraphs.items())
        if (a.startswith('SU-000666') and q['ordinal']>=40)
        or (a.startswith('SU-000667') and 43<=q['ordinal']<=62)]
    assert extra==extra_expected, 'Additional source display changed'
    check('all_requested_paragraphs_exist', set(paragraphs) == wanted)
    bad_hash = []
    for a, q in paragraphs.items():
        if hashlib.sha256(q['zh_critical'].encode('utf-8')).hexdigest().upper() != q['critical_sha256']:
            bad_hash.append(a)
    check('critical_paragraph_bytes', not bad_hash, bad_hash)
    bad_span = []
    for n, x in enumerate(use, 2):
        q = paragraphs[x['anchor']]
        if q['zh_critical'][int(x['start']):int(x['end'])] != x['surface'] or q['critical_sha256'] != x['paragraph_sha256']:
            bad_span.append(n)
    check('all_1239_spans_and_hashes', not bad_span, bad_span)
    check('all_new_or_bounded_uses_displayed', all(x['anchor'] in read_ids for x in use if x['disposition'].startswith(('proposed-', 'bounded-'))))
    check('new_english_identity', all(x['new_english_producer_task_id'] == P_ID for x in use))
    check('46_choice_identities', len(choices)==46 and len({x['local_key'] for x in choices})==46 and all(x['producer_task_id']==P_ID for x in choices))
    check('37_7_2_scope', Counter(x['scope_type'] for x in choices) == Counter({'adopted-Chinese-object':37,'bounded-Chinese-interface-no-new-object':7,'additional-bounded-use':2}))
    check('102_override_anchors_displayed', len(overrides)==102 and all(x['anchor'] in read_ids for x in overrides))
    check('5_supplemental_literals', len(supplements)==5 and all(x['surface'] in paragraphs[x['anchor']]['zh_critical'] and x['paragraph_sha256']==paragraphs[x['anchor']]['critical_sha256'] for x in supplements))
    original = {x['anchor']: x for x in rows(AY/'use-map.tsv')}
    inherited = rows(P/'inherited-use-map.tsv')
    inherited_bad = [x['anchor'] for x in inherited if x != original.get(x['anchor'])]
    check('800_inherited_rows_unchanged', len(inherited)==800 and not inherited_bad, inherited_bad)
    route_bad=[]
    for x in use:
        if x['inherited_reading_task_id']:
            old=original.get(x['anchor'])
            if not old or x['inherited_reading_task_id'] != old['chinese_reading_task_id'] or x['inherited_judgment_ref'] != old['literary_judgment_refs']:
                route_bad.append(x['anchor'])
    check('inherited_author_and_reference_routes', not route_bad, sorted(set(route_bad)))
    headings=rows(P/'heading-dispositions.tsv')
    units={json.loads(l)['source_unit_id']: json.loads(l) for l in (AY/'build/inputs/source-units.jsonl').read_text(encoding='utf-8').splitlines()}
    heading_details=[]
    for x in headings:
        u=units[x['anchor'].split('#')[0]]
        heading_details.append({'anchor':x['anchor'],'record':u,'P_heading':x['chinese']})
        check('heading:'+x['anchor'], x['chinese'] in u.values())
    check('Sun_heading_not_invented', '第662章 谋玉' in units['SU-000647'].values())
    direct=sorted(read_ids | extra_ids)
    with (JOB/'read-evidence.jsonl').open('w',encoding='utf-8') as f:
        for a in direct:
            q=paragraphs[a]
            f.write(json.dumps({'anchor':a,'paragraph_sha256':q['critical_sha256'],'source_line':q['source_line'],
                                'reading_task_id':C_ID,'mode':'complete paragraph displayed and read by this C; not a corpus-wide reread'},ensure_ascii=False)+'\n')
    write_json('input-locks.json', {'counter_reviewer_task_id':C_ID,'producer_task_id':P_ID,'identity_events':{'C':ce,'P':pe},
        'P_handoff_sha256':sha(P/'handoff-locks.json'),'inputs':locked_files,
        'scope_note':'Input presence/hashing is not a claim of whole-file literary rereading. Actual new and inherited scope is in review.md and read-evidence.jsonl.'})
    write_json('heading-checks.json',heading_details)
    write_json('qa.json',{'counter_reviewer_task_id':C_ID,'scope':'limited read-only mechanical audit; no formal pipeline merge or PROJECT gate',
        'checks':checks,'failures':failures,'counts':{'choices':len(choices),'use_map_rows':len(use),'candidate_paragraphs':len({x['anchor'] for x in use}),
        'direct_paragraphs':len(direct),'P_packet_paragraphs':len(read_ids),'additional_unique_paragraphs':len(extra_ids-read_ids),
        'inherited_rows':len(inherited),'overrides':len(overrides),'supplements':len(supplements),'headings':len(headings)},
        'literary_effect':'Passes do not accept English or infer co-reference; explicit C opinions govern. Future A is not signed.'})
    print(json.dumps({'failures':failures,'direct':len(direct),'extra':len(extra_ids-read_ids),'checks':len(checks)},ensure_ascii=False))

if __name__=='__main__':
    main()
