"""Finite read-only checks for this C package, never a literary acceptance test.

Default writes qa.json in this job before freeze. --check-only writes nothing.
No repository tables, P artifacts, source text, or host files are modified.
"""
import hashlib
import json
import pathlib
import re
import sys

JOB = pathlib.Path(__file__).resolve().parent
ROOT = JOB.parents[3]
OLD = ROOT / 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
NEW = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04'
C_TASK = '01a1157b-60bf-7d20-864f-097978ad96f2'
SUBJECT_HASH = '1BE7DB5D74BF2386CDB37116720136E6887EB73E91D1985234AED4A9D467DB10'
HANDOFF_HASH = 'B42BEFEEC49CB41DF7096BBCD9975B0C28ECC71F069E2C45C229155054FA942A'

def read(path):
    return path.read_text(encoding='utf-8-sig')

def data(path):
    return json.loads(read(path))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def refs(obj):
    if isinstance(obj, dict):
        if isinstance(obj.get('path'), str) and isinstance(obj.get('sha256'), str):
            yield obj
        for v in obj.values():
            yield from refs(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from refs(v)

checks = []
def check(name, passed, detail=None):
    checks.append({'check': name, 'passed': bool(passed), 'detail': detail})

subject = data(NEW / 'production-subject.json')
p_handoff = data(NEW / 'handoff-locks.json')
with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
    identity = json.loads(stream.readline())
check('C first thread.started identity', identity.get('type') == 'thread.started' and identity.get('thread_id') == C_TASK)
check('distinct from direct and inherited P', C_TASK not in [subject['producer_task_id'], subject['inherited_producer_task_id']])
check('exact reviewed subject file', sha(NEW / 'production-subject.json') == SUBJECT_HASH)
check('exact reviewed handoff-locks file', sha(NEW / 'handoff-locks.json') == HANDOFF_HASH)
check('exact P handoff prose', sha(NEW / 'handoff.md') == '5F4D960B7D0B76ED3643BFFD16A8E746699EC11B44BAE3B1C5D30185278F0F0F')
references = list(refs(subject)) + list(refs(p_handoff))
failed_refs = [r['path'] for r in references if sha(ROOT / r['path']) != r['sha256']]
check('all P reference hashes remain unchanged', not failed_refs, {'reference_occurrences': len(references), 'failed': failed_refs})

def rows(path, pattern):
    return [line.split('|')[1:-1] for line in read(path).splitlines() if re.match(pattern, line)]

c_items = rows(JOB / 'item-review.md', r'^\| NOM-\d{6} \|')
c_forms = rows(JOB / 'form-review.md', r'^\| FORM-\d{6} \|')
item_ids = [r[0].strip() for r in c_items]
form_ids = [r[0].strip() for r in c_forms]
check('106 item opinions exact set, no duplicates', len(item_ids) == len(set(item_ids)) == 106 and set(item_ids) == set(subject['scope_item_ids']))
check('25 form opinions exact set, no duplicates', len(form_ids) == len(set(form_ids)) == 25 and set(form_ids) == set(subject['scope_form_ids']))
p_items = rows(OLD / 'naming-decisions.md', r'^\| NOM-\d{6} ')
p_item_names = {r[0].strip().split()[0]: r[1].strip().split('；')[0] for r in p_items}
name_differences = [{'item_id': r[0].strip(), 'P': p_item_names.get(r[0].strip()), 'C quoted': r[1].strip()} for r in c_items if p_item_names.get(r[0].strip()) != r[1].strip()]
check('C quotations of all main names match unchanged P choices', not name_differences, name_differences)
p_forms = rows(NEW / 'naming-decisions-final.md', r'^\| \d{6} ')
p_form_quotes = {'FORM-' + r[0].strip().split()[0]: r[1].strip() for r in p_forms}
# P displays the numeric part of each existing FORM ID. Record both strings;
# contextual alternatives remain in the readable literary tables.
form_comparison = [{'form_id': r[0].strip(), 'P': p_form_quotes.get(r[0].strip()), 'C quoted': r[1].strip()} for r in c_forms]
check('all 25 quoted forms match final P actual English', len(p_form_quotes) == 25 and all(r['P'] == r['C quoted'] for r in form_comparison))

paragraphs = {}
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as stream:
    for line in stream:
        r = json.loads(line)
        paragraphs[r['paragraph_id']] = r
events = [json.loads(line) for line in read(JOB / 'context-displays.jsonl').splitlines()]
displayed = [r for e in events for r in e['displayed']]
anchor_errors = [r['paragraph_id'] for r in displayed if r['paragraph_id'] not in paragraphs or paragraphs[r['paragraph_id']]['critical_sha256'] != r['critical_sha256']]
check('C displayed source anchors and hashes resolve', not anchor_errors, {'events': len(events), 'displayed': len(displayed), 'unique': len({r['paragraph_id'] for r in displayed}), 'errors': anchor_errors})
core_ids = ['SU-000124-P0056', 'SU-000382-P0047', 'SU-000506-P0002', 'SU-000619-P0060', 'SU-000798-P0036', 'SU-000841-P0039', 'SU-000343-P0011', 'SU-001181-P0050', 'SU-001630-P0020', 'SU-001440-P0017', 'SU-001440-P0018', 'SU-001440-P0048', 'SU-001217-P0027', 'SU-001217-P0038', 'SU-001218-P0001', 'SU-001237-P0046']
core_evidence = [{'paragraph_id': pid, 'critical_sha256': paragraphs[pid]['critical_sha256'], 'zh_critical': paragraphs[pid]['zh_critical']} for pid in core_ids]
check('named local-conflict anchors present', len(core_evidence) == len(core_ids))
source_keys = re.findall(r'^\| (E-[A-Z]+)：', read(JOB / 'source-review.md'), re.M)
check('15 source opinions are separate', len(source_keys) == len(set(source_keys)) == 15, source_keys)

extra_inputs = [
    ('data/nomenclature/discovery/r1-20261004-bounded-exclusions.counter-review.md', 'CB43D47E864333A0632F14BFB0A37137EC070E022CCF1CB5624F1B5062CEC7DD'),
    ('data/nomenclature/discovery/r1-20261004-bounded-exclusions.adjudication.md', '80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519'),
]
for path, expected in extra_inputs:
    check('additional M2 dependency ' + path, sha(ROOT / path) == expected)

frozen_lock_present = (JOB / 'handoff-locks.json').exists()
if frozen_lock_present:
    lock = data(JOB / 'handoff-locks.json')
    failures = [r['path'] for r in refs(lock) if sha(ROOT / r['path']) != r['sha256']]
    review_manifest = data(JOB / 'review-subject.json')
    failures.extend(r['path'] for r in refs(review_manifest) if sha(ROOT / r['path']) != r['sha256'])
    check('frozen C handoff and review manifest references', not failures, failures)

report = {
    'counter_task_id': C_TASK,
    'producer_task_id': subject['producer_task_id'],
    'reviewed_production_subject_file_sha256': SUBJECT_HASH,
    'checks': checks,
    'all_mechanical_checks_pass': all(c['passed'] for c in checks),
    'form_quotation_comparison_for_readable_review': form_comparison,
    'core_evidence': core_evidence,
    'limitations': 'Mechanical scope, hashes and anchors only. 835 displayed contexts are not a true naming-use count or proof of literary reading. No formal receipt, future source state, assembly, or acceptance is asserted.'
}
if '--check-only' not in sys.argv:
    if frozen_lock_present:
        raise SystemExit('Frozen package: use --check-only; do not overwrite qa.json.')
    (JOB / 'qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'all_mechanical_checks_pass': report['all_mechanical_checks_pass'], 'checks': len(checks), 'failed': [c for c in checks if not c['passed']], 'forms_for_manual_comparison': form_comparison}, ensure_ascii=False, indent=2))
raise SystemExit(0 if report['all_mechanical_checks_pass'] else 1)
