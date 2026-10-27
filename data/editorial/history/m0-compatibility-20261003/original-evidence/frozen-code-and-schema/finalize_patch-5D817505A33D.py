from pathlib import Path
import difflib
import hashlib
import json
import os
import subprocess

JOB = Path(__file__).resolve().parent
SOURCE = Path('./build/staging/m1-source-merge-20261003-a')
TRIAL = JOB / 'isolated'
VALIDATED = JOB / 'validated'
assert not VALIDATED.exists()
VALIDATED.mkdir()
relpaths = ('scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py',
            'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json',
            'docs/workflow/m0-operational-compatibility-20261003.md')
diff = []
for rel in relpaths:
    old = (SOURCE / rel).read_bytes().decode('utf-8') if (SOURCE / rel).exists() else ''
    new = (TRIAL / rel).read_bytes().decode('utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                fromfile='a/' + rel if old else '/dev/null', tofile='b/' + rel))
patch = JOB / 'compatibility.patch'
with patch.open('xb') as out:
    out.write(''.join(diff).encode('utf-8'))
for item in SOURCE.rglob('*'):
    if not item.is_file():
        continue
    rel = item.relative_to(SOURCE)
    if rel.parts[0] == 'build' or '__pycache__' in rel.parts:
        continue
    target = VALIDATED / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as out:
        out.write(item.read_bytes())
for folder in ('tests', 'schemas'):
    for item in (TRIAL / folder).rglob('*'):
        if item.is_file() and '__pycache__' not in item.parts:
            target = VALIDATED / item.relative_to(TRIAL)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as out:
                out.write(item.read_bytes())
env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(JOB))
checks = []
for suffix in (['--check'], []):
    result = subprocess.run(['git', 'apply', *suffix, str(patch)], cwd=VALIDATED, env=env,
                            text=True, capture_output=True)
    checks.append({'command': ['git', 'apply', *suffix, str(patch)], 'exit_code': result.returncode,
                   'stdout': result.stdout, 'stderr': result.stderr})
    if result.returncode:
        print(result.stderr)
        raise SystemExit(result.returncode)
for rel in relpaths:
    assert (VALIDATED / rel).read_bytes() == (TRIAL / rel).read_bytes(), rel
locks = {rel: hashlib.sha256((VALIDATED / rel).read_bytes()).hexdigest().upper() for rel in relpaths}
locks['compatibility.patch'] = hashlib.sha256(patch.read_bytes()).hexdigest().upper()
with (JOB / 'final-locks.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'files': locks, 'patch_application': checks, 'validated_root': str(VALIDATED),
               'superseded_trial_patch': 'minimal.patch: 原行比较误含验证器内部字段；采用 compatibility.patch。'}, out,
              ensure_ascii=False, indent=2)
print(json.dumps({'patch_application': checks, 'all_bytes_match': True, 'patch_sha256': locks['compatibility.patch']}))
