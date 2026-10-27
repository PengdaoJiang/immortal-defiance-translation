"""Read-only inventory and isolation verification for the exact reviewed package."""
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PACKAGE = ROOT / 'build/cli-construction/root-m2-route-adoption-20261004-a'
ISO = JOB / 'isolated'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest().upper()
canonical = lambda value: hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()
frozen = json.loads((PACKAGE / 'freeze.json').read_text(encoding='utf-8'))
assert sha(PACKAGE / 'freeze.json') == '327328B47DAFE42D1A3A13C4382B04C6CC8362E87F94DA71CF9650C6B08594ED'
overlays = {row['path']: row['sha256'] for row in frozen['files']}
for relative, expected in overlays.items():
    assert sha(PACKAGE / 'candidate' / relative) == expected, relative
    assert sha(ISO / relative) == expected, relative
proof = json.loads((ISO / 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json').read_text(encoding='utf-8'))
subject = canonical({key: value for key, value in proof.items() if key not in {'technical_evidence', 'notes'}})
assert subject == frozen['technical_subject_sha256']
records = []
for folder in ('data', 'docs', 'scripts', 'tests', 'schemas', 'translation'):
    for path in sorted((ROOT / folder).rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        digest = sha(path)
        assert sha(ISO / relative) == overlays.get(relative, digest), relative
        records.append(dict(path=relative, sha256=digest))
for path in sorted(ROOT.iterdir()):
    if path.is_file():
        digest = sha(path)
        assert sha(ISO / path.name) == digest, path.name
        records.append(dict(path=path.name, sha256=digest))
prior_refs = []
for row in frozen['files']:
    path = PACKAGE / 'before' / row['path']
    if path.is_file():
        assert path.read_bytes() == (ROOT / row['path']).read_bytes(), row['path']
        prior_refs.append(dict(path=row['path'], sha256=sha(path)))
screen = json.loads((ISO / 'data/nomenclature/input-dispositions.json').read_text(encoding='utf-8'))
for ref in screen['input_locks'] + [screen['prior_snapshot']] + screen['tp_source_migration']['evidence']:
    assert sha(ISO / ref['path']) == ref['sha256'], ref
tp_snapshot = Path('[historical staging]/data/source/zh-critical.snapshot.txt')
assert sha(tp_snapshot) == screen['tp_source_migration']['from_critical_sha256']
result = dict(freeze_sha256=sha(PACKAGE / 'freeze.json'),
              frozen_files=frozen['files'],
              files_combination_sha256=canonical(frozen['files']),
              technical_subject_sha256=subject,
              before=prior_refs, source_input_file_count=len(records),
              source_input_inventory_sha256=canonical(records),
              source_input_records=records,
              tp_actual_snapshot_sha256=sha(tp_snapshot))
(JOB / 'input-integrity.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in result.items() if k not in {'source_input_records', 'frozen_files', 'before'}}, ensure_ascii=False))
