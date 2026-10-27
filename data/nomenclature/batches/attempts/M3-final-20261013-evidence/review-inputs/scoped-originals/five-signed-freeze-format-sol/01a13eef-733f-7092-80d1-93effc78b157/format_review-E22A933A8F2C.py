"""Freeze only: narrow CLI-C adaptation of the frozen 0080/WANGLIN mechanism.

Formatting stays at the original five-package entry. This entry never writes
opinions or confirmation text; the executing C supplies and confirms both.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
FIVE = ROOT/'build/cli-construction/m3-five-next-packages-reading-sol-20261015/job-01'
DONOR = ROOT/'build/cli-construction/m3-0080-wanglin-reading-sol-20261015/job-01'
SCOPES = ('ARTIFACTS', 'SPECIES', 'ABILITIES', 'MATERIALS', 'OTHER')
LOCKS = {
    FIVE: 'EB8DDE60556153B2EBF0A57174C5DD17CE9DBBECDF422E1A120592915D245380',
    DONOR: '41DAE07335B8AF3CDA4D5BAC4664B3F0441F82632411A89FBA3F778249465BCA',
}

def digest(b): return hashlib.sha256(b).hexdigest().upper()
def encode(v): return (json.dumps(v, ensure_ascii=False, indent=2)+'\n').encode('utf8')

def frozen_config(scope):
    assert scope in SCOPES
    locked = {}
    mechanical = set()
    for job, expected in LOCKS.items():
        raw = (job/'output-locks.json').read_bytes()
        assert digest(raw) == expected, 'dispatched mechanism lock changed'
        obj = json.loads(raw)
        locked[job] = {x['path']: x for x in obj['files']}
        mechanical.add(obj['mechanical_task_id'])
    def read(path):
        raw = path.read_bytes()
        ref = locked[FIVE][path.relative_to(ROOT).as_posix()]
        assert digest(raw) == ref['sha256'] and len(raw) == ref['bytes']
        return json.loads(raw)
    boundary = read(FIVE/scope/'reuse-boundary.json')
    predecessor = read(FIVE/scope/'C-format-predecessor.json')
    ev = json.loads((JOB/'stdout.jsonl').open('rb').readline())
    assert ev['type'] == 'thread.started'
    mechanical.add(ev['thread_id'])
    mechanical.add(boundary['complete_unsigned_metadata']['mechanical_preparation']['intended_actual_producer_task_id'])
    return boundary, predecessor, mechanical

def actual_identity(args):
    log = Path(args.c_log).resolve()
    work = Path.cwd().resolve()
    assert work.is_relative_to(ROOT/'build/cli-construction')
    assert log.name == 'stdout.jsonl' and log.parent == work, 'use the executing CLI C own job and host stdout'
    with log.open('rb') as f: ev = json.loads(f.readline())
    assert ev['type'] == 'thread.started'
    assert re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', ev['thread_id']), 'actual canonical CLI identity required'
    return ev

def identity_is_distinct(ev, prohibited):
    assert ev['thread_id'] not in prohibited, 'producer or mechanical task cannot sign as this C'

def freeze_target(path, work):
    target = Path(path).resolve()
    assert target.is_relative_to(work) and target != work, 'candidate must be in executing C own child directory'
    assert target.is_dir()
    for parent in [target, *target.parents]:
        if not parent.is_relative_to(work): break
        assert not (parent/'output-locks.json').exists(), 'candidate or containing job already frozen'
    assert not (target/'actual-C-confirmation.json').exists(), 'confirmation already handed off'
    return target

def checked_confirmation(path, work, ev, candidate_sha):
    note = Path(path).resolve()
    assert note.is_relative_to(work) and note.is_file(), 'confirmation must be authored in the same C job'
    raw = note.read_bytes()
    text = raw.decode('utf-8-sig')
    assert ev['thread_id'] in text, 'confirmation must identify the executing real C'
    # Require an affirmative exact-SHA statement, not merely a nonempty note or
    # a hash mentioned in a pending/to-do sentence. The C writes its own words.
    statements = [line.strip().lstrip('-* ').strip() for line in text.splitlines()]
    negative = r'不确认|未确认|不予|不批准|不冻结|尚未|待确认|拒绝|\b(?:not|pending|reject|unconfirmed)\b'
    assert any(re.match(r'(?:我确认|I confirm\b)', line, re.I)
               and re.search(r'(?<![0-9a-f])'+candidate_sha+r'(?![0-9a-f])', line, re.I)
               and not re.search(negative, line, re.I) for line in statements), 'same C explicit exact-SHA confirmation required'
    return note, raw

def freeze_candidate(args):
    # Only the same executing C may invoke this after inspecting exact bytes.
    ev = actual_identity(args)
    boundary, predecessor, prohibited = frozen_config(args.scope)
    identity_is_distinct(ev, prohibited)
    work = Path.cwd().resolve()
    target = freeze_target(args.freeze_candidate, work)
    cp = target/'counter-review.candidate.json'
    qp = target/'format-qa.json'
    assert cp.resolve().parent == target and qp.resolve().parent == target
    raw, qa_raw = cp.read_bytes(), qp.read_bytes()
    sha = digest(raw)
    assert re.fullmatch(r'[A-Fa-f0-9]{64}', args.expected_sha256) and sha == args.expected_sha256.upper(), 'candidate exact SHA mismatch'
    assert re.fullmatch(r'[A-Fa-f0-9]{64}', args.expected_p_sha256), 'exact dispatched signed P SHA required'
    review, qa = json.loads(raw), json.loads(qa_raw)
    assert review['counter_reviewer_task_id'] == ev['thread_id']
    assert review['producer_output_sha256'] == args.expected_p_sha256.upper()
    for key in ['batch_id', 'subject_sha256', 'input_manifest_sha256']:
        assert review[key] == predecessor[key], ('scope binding changed', key)
    assert review['subject_sha256'] == boundary['subject_sha256']
    assert review['input_manifest_sha256'] == boundary['input_manifest_sha256']
    assert qa['candidate_sha256'] == sha and qa['actual_C_event'] == ev
    assert qa['producer_sha256'] == review['producer_output_sha256']
    assert qa['errors'] == [] and qa['registry_written'] is False
    assert qa['literary_recommendations_added_by_formatter'] is False
    note, note_raw = checked_confirmation(args.confirmation, work, ev, sha)
    assert note not in {cp.resolve(), qp.resolve()}, 'confirmation must be a separate C-authored note'
    approval = {'actual_C_identity': ev, 'candidate_sha256': sha,
        'actual_C_authored_confirmation': {'path': note.as_posix(), 'sha256': digest(note_raw),
                                         'content_utf8': note_raw.decode('utf-8-sig')},
        'limit': 'Same-C exact-byte confirmation supplied at invocation; no adjudication or receipt issuance.'}
    out = target/'actual-C-confirmation.json'
    lock = target/'output-locks.json'
    # Recheck immediately before the only writes. All preexisting inputs stay
    # read-only, including the candidate, QA, host log and authored note.
    freeze_target(target, work)
    assert cp.read_bytes() == raw and qp.read_bytes() == qa_raw and note.read_bytes() == note_raw
    with out.open('xb') as f: f.write(encode(approval))
    refs = []
    for q in [cp, qp, out] + ([note] if note.is_relative_to(target) else []):
        b = q.read_bytes()
        refs.append({'path': q.as_posix(), 'sha256': digest(b), 'bytes': len(b)})
    with lock.open('xb') as f:
        f.write(encode({'counter_reviewer_task_id': ev['thread_id'], 'files': refs}))
    print(json.dumps({'candidate_sha256': sha, 'frozen_directory': target.as_posix(),
                      'limit': 'C candidate frozen on that C explicit confirmation; not accepted.'}))

def main():
    if sys.flags.optimize: raise SystemExit('Run with python -B; optimized assertions are unsupported.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scope', choices=SCOPES, required=True)
    ap.add_argument('--freeze-candidate', required=True)
    ap.add_argument('--c-log', required=True)
    ap.add_argument('--expected-p-sha256', required=True)
    ap.add_argument('--expected-sha256', required=True)
    ap.add_argument('--confirmation', required=True)
    freeze_candidate(ap.parse_args())

if __name__ == '__main__': main()
