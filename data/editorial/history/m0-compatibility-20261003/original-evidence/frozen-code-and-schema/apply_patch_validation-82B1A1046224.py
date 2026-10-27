from pathlib import Path
import hashlib
import json
import os
import subprocess

JOB = Path(__file__).resolve().parent
SOURCE = Path('./build/staging/m1-source-merge-20261003-a')
TRIAL = JOB / 'isolated'
DEST = JOB / 'verified'
assert not DEST.exists()
DEST.mkdir()
for base, folders in ((SOURCE, None), (TRIAL, ('tests', 'schemas'))):
    for item in base.rglob('*'):
        if not item.is_file():
            continue
        rel = item.relative_to(base)
        if rel.parts[0] == 'build' or '__pycache__' in rel.parts or (folders and rel.parts[0] not in folders):
            continue
        target = DEST / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as out:
            out.write(item.read_bytes())
patch = JOB / 'compatibility.patch'
env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(JOB))
checks = []
for suffix in (['--check'], []):
    command = ['git', '-c', 'core.autocrlf=false', 'apply', *suffix, str(patch)]
    result = subprocess.run(command, cwd=DEST, env=env, text=True, capture_output=True)
    checks.append({'command': command, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    if result.returncode:
        print(result.stderr)
        raise SystemExit(result.returncode)
rels = ('scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py',
        'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json',
        'docs/workflow/m0-operational-compatibility-20261003.md')
for rel in rels:
    assert (DEST / rel).read_bytes() == (TRIAL / rel).read_bytes(), rel
locks = {rel: hashlib.sha256((DEST / rel).read_bytes()).hexdigest().upper() for rel in rels}
locks['compatibility.patch'] = hashlib.sha256(patch.read_bytes()).hexdigest().upper()
with (JOB / 'final-locks.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'files': locks, 'patch_application': checks, 'verified_root': str(DEST),
               'superseded_trials': ['minimal.patch: 修正前内部字段误比较', 'validated/: 未禁用本机 autocrlf，新文件 raw 锁不符；未作通过证据']},
              out, ensure_ascii=False, indent=2)
print(json.dumps({'all_bytes_match': True, 'checks': checks, 'patch_sha256': locks['compatibility.patch']}))
