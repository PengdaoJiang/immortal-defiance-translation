#!/usr/bin/env python3
"""Two strict-V08 repairs only; retain frozen r1 and current receiver unchanged."""
import difflib
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
R1 = HERE.parent / 'v08-combined-reception-candidate-20261111'
BASE = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
R1_CANDIDATE = R.parent / 'v08-combined-reception-testing-20261111/receive_volume_candidate.py'
TEMP = R.parent / 'v08-combined-reception-r2-testing-20261111'


def checked(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError('pinned input changed: ' + str(path))
    return raw.decode()


def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError('repair context changed or ambiguous: ' + old)
    return text.replace(old, new)


def build():
    base = checked(BASE, 'd40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8')
    old = checked(R1_CANDIDATE, '0841c271f3c82f7dfe1d16ccb7708f7c067cd43b6fc95f3e384678dfa2fa69c6')
    checked(R1 / 'CANDIDATE_LOCK.json', 'bbbdaea905ec5316192c1020094b194ad329353e84fbe1c974ae99405fa8f42a')
    checked(HERE.parent / 'v08-combined-reception-review-20261111/REPORT.md',
            'd033caa32e6ebe61792a7efa620962cd1a647d1a5bc108807ec658d2e465b030')
    checked(HERE.parent / 'v08-combined-reception-review-20261111/identity.json',
            '6abd2f28014eba36672911c0fa5f6f8b8e8d606001754980c44c4c8b5973edb9')
    new = once(old,
        "             (i == 1 or root.get('subject_sha256') == FINAL_SUBJECT),\n",
        "             ((i == 1 and 'subject_sha256' not in root) or\n"
        "              root.get('subject_sha256') == FINAL_SUBJECT),\n")
    new = once(new,
        "            need(view_frozen >= producer_frozen, 'C view cannot predate selected P view')\n",
        "            need(view_frozen >= producer_frozen, 'C view cannot predate selected P view')\n"
        "            adjudicator_frozen = datetime.fromisoformat(\n"
        "                roots[2]['first_frozen_at_utc'].replace('Z', '+00:00'))\n"
        "            need(adjudicator_frozen.tzinfo is not None and\n"
        "                 adjudicator_frozen.utcoffset() == timezone.utc.utcoffset(None) and\n"
        "                 view_frozen.utcoffset() == timezone.utc.utcoffset(None) and\n"
        "                 adjudicator_frozen >= view_frozen,\n"
        "                 'final A and selected C require aware UTC freezes; A cannot predate C view')\n")
    compile(new, 'receive_volume_candidate_r2.py', 'exec')
    TEMP.mkdir(exist_ok=True)
    candidate = TEMP / 'receive_volume_candidate_r2.py'
    candidate.write_text(new)
    delta = ''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
        fromfile='receive_volume_candidate_r1.py', tofile='receive_volume_candidate_r2.py'))
    full = ''.join(difflib.unified_diff(base.splitlines(True), new.splitlines(True),
        fromfile='volume-scope-candidate-20261110/receive_volume.py',
        tofile='volume-scope-candidate-20261110/receive_volume.py'))
    (HERE / 'r1-to-r2.patch').write_text(delta)
    (HERE / 'receiver-v08-r2.patch').write_text(full)
    for name, raw in [('r1-candidate', old.encode()), ('current-base', base.encode()),
                      ('r2-candidate', new.encode()), ('r1-to-r2.patch', delta.encode()),
                      ('receiver-v08-r2.patch', full.encode())]:
        print('%s bytes=%d sha256=%s' % (name, len(raw), hashlib.sha256(raw).hexdigest()))
    print('candidate_path=' + str(candidate))
    return candidate

if __name__ == '__main__':
    build()
