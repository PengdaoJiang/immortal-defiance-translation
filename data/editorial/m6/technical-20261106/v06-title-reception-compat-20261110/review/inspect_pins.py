"""Read-only pinned-input proof, not an A reader, candidate prepare or real QA."""
import hashlib
import json
import pathlib
import subprocess
import sys

R = pathlib.Path(sys.argv[1]).resolve()
H = R.parent
D = pathlib.Path(__file__).resolve().parent
P = H / 'v06-title-reception-compat-20261110'
PREFIX = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and PREFIX
assert not pathlib.Path(PREFIX).exists() and not pathlib.Path(PREFIX).is_symlink()
sys.path.insert(0, str(R / 'scripts/optimized_translation'))
import mainline_bridge as b

FIXED = 'c684b1691f20adf36fe0d2932d76e79a19e03535'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
s = b.Snapshot(R, FIXED, H / 'pinned-source-index-v2.json', INDEX_SHA)
head_before = s.git('rev-parse', 'HEAD').strip().decode()
producer_pins = json.loads((P / 'PINS.json').read_bytes())
verified = {}
for label, row in producer_pins.items():
    path = H / row['path']
    raw = path.read_bytes()
    assert len(raw) == row['bytes'] and b.sha(raw) == row['sha256'], label
    verified[label] = row
assert b.sha((P / 'REPORT.md').read_bytes()) == 'f8a9ddb2bda2c34bd43dc1684919becd59a36eff67cc75d5326cdb1986f765bb'

original_p = 'data/editorial/m6/v06/read-522-537-continuation-20261110/output-locks.json'
original_c = 'data/editorial/m6/v06/counter-522-537-continuation-20261110/output-locks.json'
title_path = 'data/editorial/m6/v06/read-522-537-continuation-20261110/title-change.json'
target_path = 'translation/en/units/SU-000531.json'
source_path = 'data/source/history/source-units-8E0A7047DCB2.jsonl'
plock, clock = s.doc(original_p), s.doc(original_c)
assert len(s.read(original_c)) == 14732 and b.sha(s.read(original_c)) == 'bdea05328ea1399ad1f307ef1426b02889e5af5f92171e5032a973d9dc571ce1'
outputs = lambda root: root.get('files', root.get('outputs'))
pi = next(row for row in outputs(plock) if row['path'].endswith('/input-locks.json'))
ci = next(row for row in outputs(clock) if row['path'].endswith('/input-locks.json'))
s.verify(pi); s.verify(ci)
pinputs, cinputs = s.doc(pi['path']), s.doc(ci['path'])
same = lambda left, right: all(left[key] == right[key] for key in ('path','bytes','sha256'))
title = s.evidence(title_path)
assert same(plock['candidate']['title_change_file'], title)
assert any(same(row, title) for row in outputs(plock))
assert any(same(row, title) for row in b.collect_rows(cinputs))
assert any(same(row, s.evidence(original_p)) for row in b.collect_rows(cinputs))
assert any(same(row, s.evidence(target_path)) for row in b.collect_rows(pinputs))
assert any(same(row, s.evidence(source_path)) for row in b.collect_rows(pinputs))

# Reuse the existing authenticated SU531 observation only after exact relevant
# source/target/code/P blobs still match. No source JSONL ranges are re-read here.
observation = json.loads((P / 'INPUT_OBSERVATION.json').read_bytes())
for path, oid in observation['relevant_git_blobs'].items(): assert s.ref(path) == oid, path
paths = set(observation['relevant_git_blobs']) | {original_c, pi['path'], ci['path']}
end = s.git('rev-parse', 'HEAD').strip().decode()
current = b.Snapshot(R, end)
for path in paths: assert s.ref(path) == current.ref(path), path
# Validate selected current worktree bytes for non-source files without touching
# either full source payload or the immutable Chinese baseline.
source_only = {'仙逆.txt','data/editorial/patches.json', *s.admitted}
for path in paths - source_only:
    raw = (R / path).read_bytes()
    assert hashlib.sha1(('blob %d\0' % len(raw)).encode()+raw).hexdigest() == s.ref(path), path

result = {
    'status': 'PASS_BOUNDED_READ_ONLY_DIRECT_INPUT_AND_PIN_CHECKS',
    'fixed_review_commit': FIXED, 'observed_HEAD_before': head_before, 'observed_HEAD_after': end,
    'relevant_Git_identities_unchanged': True,
    'producer_pins_verified': verified,
    'producer_report': {'bytes':len((P/'REPORT.md').read_bytes()), 'sha256':b.sha((P/'REPORT.md').read_bytes())},
    'additional_exact_current_originals': [s.evidence(path) for path in (original_c, pi['path'], ci['path'], target_path)],
    'selected_C_inputs_contain_title_and_exact_P_root': True,
    'selected_P_inputs_contain_current_SU531_and_authenticated_source_units': True,
    'reused_authenticated_SU531_observation': {'path':'v06-title-reception-compat-20261110/INPUT_OBSERVATION.json','sha256':b.sha((P/'INPUT_OBSERVATION.json').read_bytes()),'relevant_git_blobs':observation['relevant_git_blobs']},
    'no_A_read_or_generated': True, 'no_source_payload_reread': True,
    'no_real_prepare_QA_install_Git_writes_native_or_fullbook_operations': True,
    'project_import_prefix_never_created': not pathlib.Path(PREFIX).exists(),
}
(D/'INPUT_PROOF.json').write_bytes(json.dumps(result,ensure_ascii=False,indent=2).encode()+b'\n')
print(json.dumps({'status':result['status'],'verified_producer_pins':len(verified),'additional_originals':len(result['additional_exact_current_originals']),'fixed_review_commit':FIXED,'observed_HEAD_after':end}))
