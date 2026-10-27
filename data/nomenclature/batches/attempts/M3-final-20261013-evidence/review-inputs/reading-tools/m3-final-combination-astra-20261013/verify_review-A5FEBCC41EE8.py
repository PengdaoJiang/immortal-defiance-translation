"""Bounded read-only validation; writes reports only in this unfrozen C job."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import subprocess
import sys
from collections import defaultdict

ROOT = Path('.')
HERE = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-05'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def lock(p, base=ROOT):
    return {'path': p.relative_to(base).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size}

def write(name, obj):
    assert not (HERE/'handoff-locks.json').exists(), 'C is frozen'
    assert (HERE/name).resolve().parent == HERE
    (HERE/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def run():
    frozen = (HERE/'handoff-locks.json').exists()
    expected = {
        'handoff-locks.json': 'B81E175C601839593C484052C644CBDDF4B232C0D680CF7CE9B5FB2EFABC5DEF',
        'producer.md': '8D2A71C67A8FF080C91FD0EC26A36F78D2B2C08C5E95918D62A703E8B44D7202',
        'precise-delta.json': 'FAB92B131F0200D56F737AEED33367B9BB1C7CF662944D1D7074106F1313BA94',
        'english-evidence.md': '23289C1D6264DB31AF850D1117D08BAA0578E51772E504D5C00DBC32AAA5635F'
    }
    for name, digest in expected.items():
        assert sha(P/name) == digest, name
    ph = read(P/'handoff-locks.json')
    deps = {ROOT/x['path']: x['sha256'] for x in ph['inputs']}
    deps.update({P/x['path']: x['sha256'] for x in ph['outputs']})
    deps[P/'handoff-locks.json'] = expected['handoff-locks.json']
    for path, digest in deps.items():
        assert sha(path) == digest, path
    for path in (ROOT/'AGENTS.md', ROOT/'data/governance/schema.md'):
        deps[path] = sha(path)
    with (HERE/'stdout.jsonl').open(encoding='utf-8-sig') as f:
        event = json.loads(next(f))
    assert event['type'] == 'thread.started'
    assert event['thread_id'] == '01a11560-6495-75e1-9985-455471cf11b4'
    assert event['thread_id'] not in (ph['task_id'], '01a0b8cd-4168-7bb2-a7fd-afa33b150d85')
    # Inspected P verifier forces read-only mode after its handoff exists.
    checked = subprocess.run([sys.executable, str(P/'verify_delivery.py'), 'check'], capture_output=True, text=True, encoding='utf-8', check=True)
    p_report = json.loads(checked.stdout.strip())
    d = read(P/'precise-delta.json')
    groups = d['deltas']
    spans = defaultdict(list)
    text_targets = defaultdict(list)
    counts = []
    for g in groups:
        counts.append({'group': g['review_item'], 'uses': len(g['uses']), 'old_maps': sum(len(s['lines']) for s in g['map_selectors']), 'text_selectors': len(g['text_selectors'])})
        for n,u in enumerate(g['uses'], 1):
            spans[u['anchor']].append((u['source_lock']['span_0_based'],g['review_item'],n))
        for s in g['text_selectors']:
            text_targets[(s['file'], s['expected_text']['line'])].append(g['review_item'])
    overlaps = []
    for anchor, ss in spans.items():
        for i,(ab,g,n) in enumerate(ss):
            for cd,h,m in ss[i+1:]:
                if max(ab[0],cd[0]) < min(ab[1],cd[1]):
                    overlaps.append([anchor,g,n,h,m])
    assert not overlaps, overlaps
    duplicate_text = [{'file': k[0], 'line': k[1], 'groups': v} for k,v in text_targets.items() if len(v)>1]
    assert duplicate_text == [{'file':'review7','line':37,'groups':['R2','R3']}]
    sources = [json.loads(x) for x in (P/'local-source-lock.jsonl').read_text('utf-8-sig').splitlines()]
    extras = [json.loads(x) for x in (HERE/'additional-source-lock.jsonl').read_text('utf-8-sig').splitlines()]
    selected = {x['paragraph_id']:x for x in sources+extras}
    assert len(selected) == len(sources)+len(extras) == 258
    matched = set()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            x=json.loads(line)
            if x['paragraph_id'] in selected:
                assert x == selected[x['paragraph_id']]
                matched.add(x['paragraph_id'])
    assert matched == selected.keys()
    with (ROOT/d['files']['current_items']).open(encoding='utf-8-sig') as f:
        items=list(csv.DictReader(f, delimiter='\t'))
    inheritor = [x['item_id'] for x in items if x['zh_form']=='传承者']
    assert not inheritor
    report = {'task_id':event['thread_id'], 'passed':True, 'P_readonly_verification':p_report,
        'input_files_unique':len(deps), 'groups':counts, 'exact_source_records_checked':len(matched),
        'additional_source_records':len(extras), 'current_uses_overlap':overlaps,
        'shared_text_locations_for_literary_review':duplicate_text,
        'current_items_exact_传承者':inheritor,
        'limits':'Deterministic location, hashes, spans and literal intersections only. Literary judgments, including R4 role-direction defect, are in counter-review.md. No full pipeline, assembly, subject, receipt or acceptance.'}
    if frozen:
        h=read(HERE/'handoff-locks.json')
        for x in h['outputs']:
            assert sha(HERE/x['path'])==x['sha256']
        assert read(HERE/'verification.json') == report
    else:
        write('input-locks.json', {'task_id':event['thread_id'], 'input_base':str(ROOT), 'inputs':[lock(path) for path in sorted(deps)], 'hash_only_not_full_read':'P dependencies outside this review scope remain inherited; locking their bytes does not claim literary rereading.'})
        write('identity-events.json', {'task_id':event['thread_id'], 'path':(HERE/'stdout.jsonl').relative_to(ROOT).as_posix(), 'line':1, 'event':event, 'producer_task_id':ph['task_id'], 'authority':'Only actual thread.started; no owner/environment substitution.'})
        write('verification.json',report)
    print(json.dumps(report, ensure_ascii=False))
    if not frozen and '--freeze' in sys.argv:
        names = ['counter-review.md', 'input-locks.json', 'identity-events.json',
                 'additional-source-lock.jsonl', 'verification.json',
                 'read_review.py', 'verify_review.py']
        handoff = {
            'task_id':event['thread_id'], 'role':'counter-reviewer', 'stage':'M3',
            'status':'completed-counter-review-frozen-unaccepted',
            'recommendation':'rework-required',
            'scope':'Six bounded rework groups of the fifteen-item Wang Lin literary package; locked base plus ax delta.',
            'frozen_at_utc':datetime.now(timezone.utc).isoformat(),
            'identity_basis':read(HERE/'identity-events.json'),
            'direct_producer_task_id':ph['task_id'],
            'direct_producer_handoff':lock(P/'handoff-locks.json'),
            'reviewed_literary_payload':[lock(P/n) for n in ('producer.md','precise-delta.json','english-evidence.md')],
            'input_base':str(ROOT), 'inputs':read(HERE/'input-locks.json')['inputs'],
            'input_manifest':lock(HERE/'input-locks.json'),
            'output_base':str(HERE), 'outputs':[lock(HERE/n,HERE) for n in names],
            'canonical_literary_output':'counter-review.md',
            'findings':[
                {'location':'precise-delta.json:1817 /deltas/3/uses/3/referent',
                 'requirement':'Clarify Wang Lin as benefactor and the old man as beneficiary; preserve supported Benefactor! English and exact span.'},
                {'location':'producer.md:43 1479恩公 row',
                 'requirement':'Correct or remove three-syllable claim; dictionary pronunciation has four. No new English selection needed.'}],
            'support':'All 51 actual English use expressions supported; R1/R2/R3/R5/R6 supported in full and R4 remaining 21 uses supported. Exact role field and sound explanation require correction.',
            'source_binding':d['source_binding'],
            'reading_scope':{'ax_local_full_paragraphs':244,'additional_full_paragraphs':14,'unique_full_paragraphs':258,'headings':1,'inherited':'Unchanged fifteen main names and unaffected uses along aa/al/root A; no new claim to reread 52887 targets, aa 318 or al 674.'},
            'external_source_contact':{'date':'2026-10-07 Asia/Shanghai','successful_primary_pages':['https://www.merriam-webster.com/dictionary/'+x for x in ('fellow','benefactor','head','sir','devour','inheritor')],'source_reasoning':'counter-review.md'},
            'next_step':'Eligible distinct adjudicator examines this locked review and P; no approval of future corrected bytes, formal subject, table, receipt or M3 acceptance.',
            'stop_scope':'Freeze and stop; M3 only.',
            'self_hash_policy':'Handoff excludes itself and host-maintained mutable files; hash is emitted at completion.'}
        write('handoff-locks.json',handoff)
        print('COUNTER_REVIEW_SHA256',sha(HERE/'counter-review.md'))
        print('HANDOFF_SHA256',sha(HERE/'handoff-locks.json'))

if __name__=='__main__':
    run()
