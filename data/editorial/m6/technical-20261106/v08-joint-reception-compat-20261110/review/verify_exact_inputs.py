"""Read-only exact-byte and conditional P reconstruction audit. No P/C/A or QA creation."""
import ast
import copy
import difflib
import hashlib
import json
import os
import pathlib
import subprocess
import sys

REVIEW = pathlib.Path(__file__).resolve().parent
H = REVIEW.parent
R = H / 'latest-main'
D = H / 'v08-joint-reception-compat-20261110'
SNAPSHOT = '41548298b4cc0b9d231711d9b5584b7ba5484ae0'
P_ROOT = 'data/editorial/m6/v08/read-907-922-continuation-20261110/output-locks.json'
ROOT_SHA = '7ff29d3cd7bea3bf9aa4882153e35518b8f01e0d0988628bc3e144f0ccd687fa'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
blob = lambda raw: hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()
canonical = lambda obj: json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def git(*args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    return subprocess.check_output(['git', '-C', str(R), *args], env=env)

def exact(path, digest, size=None):
    raw = path.read_bytes()
    assert sha(raw) == digest, str(path)
    if size is not None: assert len(raw) == size
    return {'bytes': len(raw), 'sha256': sha(raw), 'git_blob': blob(raw)}

head = git('rev-parse', 'HEAD').decode().strip()
manifest = json.loads((D / 'MANIFEST.json').read_bytes())
verified_manifest = {row['path']: exact(D / row['path'], row['sha256'], row['bytes']) for row in manifest['files']}
baseline = H / 'H/receive_title_aware_rolling_slices_20261110.py'
receiver = D / 'receive_title_aware_rolling_slices_20261110.py'
pins = {'baseline_receiver': exact(baseline, 'fe48d105fe388b3bfb3e0aa099ec507c78d565e5d7f48c08a5b86773de25fcd3'),
        'proposed_receiver': exact(receiver, '6a71f2322c2a5f734653d5d891d6a630123f3e3ed9095789595aee25beb56d79')}
for name, digest in [('combined_adjudication.py', '3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0'), ('scoped_source.py', '73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3'), ('mainline_bridge.py', 'b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf')]:
    path = 'scripts/optimized_translation/' + name
    pins[name] = exact(R / path, digest)
    assert (R / path).read_bytes() == git('cat-file', 'blob', SNAPSHOT + ':' + path)
expected_diff = ''.join(difflib.unified_diff(baseline.read_text().splitlines(True), receiver.read_text().splitlines(True), fromfile='a/' + receiver.name, tofile='b/' + receiver.name))
assert expected_diff.encode() == (D / 'receiver.patch').read_bytes()
test = D / 'proposal/scripts/optimized_translation/test_note_reception.py'
expected_test_diff = ''.join(difflib.unified_diff([], test.read_text().splitlines(True), fromfile='/dev/null', tofile='b/scripts/optimized_translation/test_note_reception.py'))
assert expected_test_diff.encode() == (D / 'test-note-reception.patch').read_bytes()

def slices(path):
    tree = ast.parse(path.read_text())
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in n.targets))
old_slices, new_slices = slices(baseline), slices(receiver)
added_slices = {'v08-907-922': {'volume': 'v08', 'first': 907, 'last': 922, 'previous': 906}, 'v04-289-304': {'volume': 'v04', 'first': 289, 'last': 304, 'previous': 288}, 'v06-538-553': {'volume': 'v06', 'first': 538, 'last': 553, 'previous': 537}}
assert new_slices == old_slices | added_slices and len(new_slices) == len(old_slices) + 3
root_raw = (R / P_ROOT).read_bytes()
assert root_raw == git('cat-file', 'blob', SNAPSHOT + ':' + P_ROOT)
assert len(root_raw) == 7875 and sha(root_raw) == ROOT_SHA
root = json.loads(root_raw)
children = {}
for row in root['outputs']:
    raw = (R / row['path']).read_bytes()
    assert raw == git('cat-file', 'blob', SNAPSHOT + ':' + row['path'])
    assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
    children[row['path']] = {'bytes': len(raw), 'sha256': sha(raw), 'git_blob': blob(raw)}
root_directory = str(pathlib.PurePosixPath(P_ROOT).parent)
delta = json.loads((R / root_directory / 'changes.json').read_bytes())
title = json.loads((R / root_directory / 'title-change.json').read_bytes())
scope = ['translation/en/units/SU-%06d.json' % n for n in range(907, 923)]
before, target_pins = {}, {}
for path in scope:
    raw = git('cat-file', 'blob', SNAPSHOT + ':' + path)
    assert raw == (R / path).read_bytes() == git('cat-file', 'blob', head + ':' + path)
    before[path] = json.loads(raw)
    target_pins[path] = {'bytes': len(raw), 'sha256': sha(raw), 'git_blob': blob(raw)}
assert sum(len(doc['segments']) for doc in before.values()) == 908
assert all(doc['status'] == 'draft' for doc in before.values())
assert sum('notes' not in s for d in before.values() for s in d['segments']) == 906
assert sum('notes' in s for d in before.values() for s in d['segments']) == 2
candidate = copy.deepcopy(before)
counts = {'en': 0, 'notes': 0, 'titles': 0}
operations = []
for ch in delta['changes']:
    path, pointer = ch['path'], ch['pointer']
    _, field, number, kind = pointer.split('/')
    assert field == 'segments' and kind in ('en', 'notes') and str(int(number)) == number
    segment = before[path]['segments'][int(number)]
    assert ch['target_segment_id'] == segment['target_segment_id'] and ch['source_paragraph_ids'] == segment['source_paragraph_ids']
    assert ch['base_file_bytes'] == target_pins[path]['bytes'] and ch['base_file_sha256'] == target_pins[path]['sha256'] and ch['base_git_blob'] == target_pins[path]['git_blob']
    assert ch['source_unit_critical_sha256'].lower() == before[path]['source_critical_sha256'].lower()
    if kind == 'en':
        assert ch['before'] == segment['en'] and type(ch['after']) is str and ch['before'] != ch['after']
        assert sha(ch['before'].encode()) == ch['before_sha256'] and sha(ch['after'].encode()) == ch['after_sha256']
    else:
        assert path == 'translation/en/units/SU-000914.json' and pointer == '/segments/53/notes'
        assert ch['op'] == 'add' and ch['before_present'] is False and ch['before'] is None and ch['after_present'] is True
        assert 'notes' not in segment and type(ch['after']) is str and ch['after'].strip()
        joint = ch['joint_carrier']
        assert joint['inseparable'] is True and joint['before']['en'] == joint['after']['en'] == segment['en']
        assert joint['before']['notes_present'] is False and joint['after']['notes_present'] is True and joint['after']['notes'] == ch['after']
        assert joint['en_pointer'] == '/segments/53/en' and sha(segment['en'].encode()) == joint['en_utf8_sha256']
        assert sha(ch['after'].encode()) == ch['after_sha256'] == ch['after_notes_sha256'] and ch['after_notes'] == ch['after']
    candidate[path]['segments'][int(number)][kind] = ch['after']
    counts[kind] += 1
    operations.append((path, int(number), kind))
assert len(title['changes']) == 1
ch = title['changes'][0]
assert ch['path'] == 'translation/en/units/SU-000912.json' and ch['pointer'] == '/chapter_title_en'
assert ch['before'] == before[ch['path']]['chapter_title_en'] and ch['before'] != ch['after']
assert ch['base_file_bytes'] == target_pins[ch['path']]['bytes'] and ch['base_file_sha256'] == target_pins[ch['path']]['sha256'] and ch['base_git_blob'] == target_pins[ch['path']]['git_blob']
for field in ('before', 'after'): assert sha(ch[field].encode()) == ch[field + '_utf8_sha256']
candidate[ch['path']]['chapter_title_en'] = ch['after']; counts['titles'] += 1
assert counts == {'en': 13, 'notes': 1, 'titles': 1}
changed_files = [path for path in scope if canonical(before[path]) != canonical(candidate[path])]
assert len(changed_files) == 10
inverse = copy.deepcopy(candidate)
for path, number, kind in operations:
    if kind == 'notes': del inverse[path]['segments'][number]['notes']
    else: inverse[path]['segments'][number]['en'] = before[path]['segments'][number]['en']
inverse[ch['path']]['chapter_title_en'] = ch['before']
assert canonical(inverse) == canonical(before)
assert candidate['translation/en/units/SU-000914.json']['segments'][53]['en'] == before['translation/en/units/SU-000914.json']['segments'][53]['en']
assert sum('notes' not in s for d in candidate.values() for s in d['segments']) == 905
assert sum('notes' in s for d in candidate.values() for s in d['segments']) == 3
result = {'status': 'PASS_EXACT_INPUTS_AND_CONDITIONAL_P_STRUCTURE_ONLY_NOT_LITERARY_ACCEPTANCE', 'selected_snapshot': SNAPSHOT, 'observed_head': head, 'pins': pins, 'proposal_manifest_verified_files': verified_manifest, 'receiver_patch_exact': True, 'test_patch_exact': True, 'literal_added_maps_only': added_slices, 'real_producer_root': {'path': P_ROOT, 'bytes': len(root_raw), 'sha256': sha(root_raw), 'git_blob': blob(root_raw)}, 'real_producer_children_verified': children, 'selected_target_pins': target_pins, 'current_selected_target_bytes_equal_fixed_snapshot': True, 'conditional_only': {'units': 16, 'paragraphs': 908, 'changed_target_files': 10, 'en_changes': 13, 'notes_additions': 1, 'title_changes': 1, 'normalized_operations': 15, 'paragraph_operations': 14, 'unchanged_en_paragraphs': 895, 'preserved_missing_notes': 905, 'preserved_present_notes': 2, 'new_note': 1, 'joint_full_retained_en_equal_current_base': True, 'whole_unit_inverse_exact': True}, 'formal_prepare_QA_install_invoked': False, 'source_ranges_reread': False}
(REVIEW / 'EXACT_INPUT_AUDIT.json').write_bytes(json.dumps(result, ensure_ascii=False, indent=2).encode() + b'\n')
print(json.dumps({key: result[key] for key in ('status', 'selected_snapshot', 'observed_head', 'conditional_only', 'formal_prepare_QA_install_invoked', 'source_ranges_reread')}, ensure_ascii=False))
