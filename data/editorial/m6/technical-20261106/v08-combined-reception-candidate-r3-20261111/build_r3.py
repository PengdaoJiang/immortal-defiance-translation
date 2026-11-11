#!/usr/bin/env python3
"""Build only against current reviewed r2+V13 helper; never install it."""
import difflib
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
BASE = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
TEMP = R.parent / 'v08-combined-reception-r3-testing-20261111'


def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError('exact baseline context changed: ' + old[:90])
    return text.replace(old, new)


def build():
    raw = BASE.read_bytes()
    if len(raw) != 121624 or hashlib.sha256(raw).hexdigest() != 'd52aad98eddbfb014f515c29af35d7d525ff892acb3155a14058e1f8a8f0b1cd':
        raise RuntimeError('baseline changed; preserve later parent fixes through a reviewed exact rebase')
    base = raw.decode()
    helpers = (HERE / 'successor_helpers.py').read_text()
    if 'V08_SUCCESSOR_C_PIN = None' in helpers or "raise RuntimeError('successor C exact frozen structure not yet selected')" in helpers:
        raise RuntimeError('real frozen C identity and shape must arrive before candidate build')
    base_signature = 'def configure(contract):\n'
    new_signature = 'def configure(contract, *, v08_successor_A=False):\n'
    new = once(base, '\ndef prepare(args, repo, out, modules):\n',
               '\n' + helpers + '\n\ndef prepare(args, repo, out, modules):\n')
    new = once(new, base_signature, new_signature)
    new = once(new,
        "        need(Path(role['output_lock']['path']).parent == Path(role['input_lock']['path']).parent,\n"
        "             'same exact role domain directory')\n",
        "        need(Path(role['output_lock']['path']).parent == Path(role['input_lock']['path']).parent or\n"
        "             (v08_successor_A is True and role is roles[2] and\n"
        "              scope['scope_id'] == 'TR-V08' and role['task_id'] == V08_NEW_IDS[2] and\n"
        "              role['output_lock']['path'] == V08_SUCCESSOR_A_VIEW and\n"
        "              v08_same_content(role['input_lock'], V08_SUCCESSOR_A_INPUT)),\n"
        "             'same exact role domain directory')\n")
    new = once(new, "    return CONTRACT.get('format') == V08_CONTRACT_FORMAT\n",
               "    return CONTRACT.get('format') in (V08_CONTRACT_FORMAT, V08_SUCCESSOR_FORMAT)\n")
    new = once(new,
        '    original_view_paths = v08_role_views(snapshot, repo, governance, roots) if is_v08_combined() else set()\n',
        "    successor = CONTRACT['format'] == V08_SUCCESSOR_FORMAT\n"
        '    original_view_paths = ((v08_successor_roles if successor else v08_role_views)(\n'
        '        snapshot, repo, governance, roots) if is_v08_combined() else set())\n')
    new = once(new, '        v08_combined_plan(plan)\n',
               '        (v08_successor_plan if successor else v08_combined_plan)(plan)\n')
    new = once(new,
        '    (configure_narrow if narrow else configure_v08 if v08 else configure)(contract)\n',
        '    successor = type(contract) is dict and contract.get("format") == V08_SUCCESSOR_FORMAT\n'
        '    (configure_narrow if narrow else configure_v08_successor if successor\n'
        '     else configure_v08 if v08 else configure)(contract)\n')
    compile(new, 'receive_volume_candidate_r3.py', 'exec')
    TEMP.mkdir(exist_ok=True)
    candidate = TEMP / 'receive_volume_candidate_r3.py'
    candidate.write_text(new)
    patch = ''.join(difflib.unified_diff(base.splitlines(True), new.splitlines(True),
        fromfile='volume-scope-candidate-20261110/receive_volume.py',
        tofile='volume-scope-candidate-20261110/receive_volume.py'))
    (HERE / 'receiver-v08-r3.patch').write_text(patch)
    for name, payload in [('base', raw), ('candidate', new.encode()), ('patch', patch.encode())]:
        print('%s bytes=%d sha256=%s' % (name, len(payload), hashlib.sha256(payload).hexdigest()))
    print('candidate_path=' + str(candidate))
    return candidate

if __name__ == '__main__':
    build()
