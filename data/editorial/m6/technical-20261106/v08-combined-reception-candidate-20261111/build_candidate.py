#!/usr/bin/env python3
"""Materialize candidate code outside R and a reviewable patch, never install it."""
import difflib
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
BASE = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
TEMP = R.parent / 'v08-combined-reception-testing-20261111'


def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError('candidate exact context no longer unique: ' + old[:90])
    return text.replace(old, new)


def build():
    original = BASE.read_text()
    if hashlib.sha256(original.encode()).hexdigest() != 'd40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8':
        raise RuntimeError('receiver baseline changed; review a precise rebase before rebuilding')
    candidate = once(original, '\ndef prepare(args, repo, out, modules):\n',
        '\n' + (HERE / 'v08_helpers.py').read_text() + '\n\ndef prepare(args, repo, out, modules):\n')
    candidate = once(candidate,
        '    producer_fields = producer_freeze_fields(roots[0], governance, ROLE_IDS[0])\n',
        '    original_view_paths = v08_role_views(snapshot, repo, governance, roots) if is_v08_combined() else set()\n'
        '    producer_fields = (v08_producer_fields(roots[0], governance) if is_v08_combined()\n'
        '                       else producer_freeze_fields(roots[0], governance, ROLE_IDS[0]))\n')
    candidate = once(candidate,
        "    need(plan['scope_units'] == UNIT_PATHS and set(plan['role_ids']) == set(ROLE_IDS),\n"
        "         'combined-A ordered whole-volume scope / identities changed')\n"
        "    need(len(plan['components']) == 1 and\n"
        "         same_row(plan['components'][0]['producer_output_lock'], CONTRACT['roles'][0]['output_lock']) and\n"
        "         same_row(plan['components'][0]['counter_output_lock'], CONTRACT['roles'][1]['output_lock']),\n"
        "         'one exact whole-volume P/C component required')\n",
        "    if is_v08_combined():\n"
        "        v08_combined_plan(plan)\n"
        "    else:\n"
        "        need(plan['scope_units'] == UNIT_PATHS and set(plan['role_ids']) == set(ROLE_IDS),\n"
        "             'combined-A ordered whole-volume scope / identities changed')\n"
        "        need(len(plan['components']) == 1 and\n"
        "             same_row(plan['components'][0]['producer_output_lock'], CONTRACT['roles'][0]['output_lock']) and\n"
        "             same_row(plan['components'][0]['counter_output_lock'], CONTRACT['roles'][1]['output_lock']),\n"
        "             'one exact whole-volume P/C component required')\n")
    candidate = once(candidate,
        '    for rel in sorted(ALLOW | set(retained_paths)):\n',
        '    for rel in sorted(ALLOW | set(retained_paths) | original_view_paths):\n')
    candidate = once(candidate,
        '    (configure_narrow if narrow else configure)(contract)\n',
        '    v08 = type(contract) is dict and contract.get("format") == V08_CONTRACT_FORMAT\n'
        '    (configure_narrow if narrow else configure_v08 if v08 else configure)(contract)\n')
    compile(candidate, str(BASE), 'exec')
    TEMP.mkdir(exist_ok=True)
    path = TEMP / 'receive_volume_candidate.py'
    path.write_text(candidate)
    patch = ''.join(difflib.unified_diff(original.splitlines(keepends=True), candidate.splitlines(keepends=True),
        fromfile='volume-scope-candidate-20261110/receive_volume.py',
        tofile='volume-scope-candidate-20261110/receive_volume.py'))
    (HERE / 'receiver-v08.patch').write_text(patch)
    print('baseline_bytes=%d baseline_sha256=%s' % (len(original.encode()), hashlib.sha256(original.encode()).hexdigest()))
    print('candidate_path=' + str(path))
    print('candidate_bytes=%d candidate_sha256=%s' % (len(candidate.encode()), hashlib.sha256(candidate.encode()).hexdigest()))
    print('patch_sha256=' + hashlib.sha256(patch.encode()).hexdigest())
    return path

if __name__ == '__main__':
    build()
