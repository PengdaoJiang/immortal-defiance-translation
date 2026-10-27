"""Preserve the declared base's LF convention and prove exact Git replay."""
from pathlib import Path
import difflib
import hashlib
import json
import os
import subprocess

JOB = Path(__file__).resolve().parent
SOURCE = Path('./build/staging/m1-source-merge-20261003-a')
TRIAL = JOB / 'isolated'
DEST = JOB / 'final'
assert not DEST.exists()
DEST.mkdir()
rels = ('scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py',
        'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json',
        'docs/workflow/m0-operational-compatibility-20261003.md')
expected = {}
diff = []
for rel in rels:
    old = (SOURCE / rel).read_text(encoding='utf-8') if (SOURCE / rel).exists() else ''
    new = (TRIAL / rel).read_text(encoding='utf-8')
    expected[rel] = new.encode('utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                fromfile='a/' + rel if old else '/dev/null', tofile='b/' + rel))
patch = JOB / 'm0-compatibility.patch'
with patch.open('xb') as out:
    out.write(''.join(diff).encode('utf-8'))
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
env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(JOB))
checks = []
for suffix in (['--check'], []):
    command = ['git', '-c', 'core.autocrlf=false', 'apply', *suffix, str(patch)]
    result = subprocess.run(command, cwd=DEST, env=env, text=True, capture_output=True)
    checks.append({'command': command, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    if result.returncode:
        raise SystemExit(result.stderr)
for rel in rels:
    assert (DEST / rel).read_bytes() == expected[rel], rel
locks = {rel: hashlib.sha256((DEST / rel).read_bytes()).hexdigest().upper() for rel in rels}
locks['m0-compatibility.patch'] = hashlib.sha256(patch.read_bytes()).hexdigest().upper()
with (JOB / 'delivery-locks.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'files': locks, 'patch_application': checks, 'isolated_root': str(DEST),
               'patch_base_pipeline': '95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27',
               'superseded_trials': ['minimal.patch', 'compatibility.patch', 'isolated/', 'validated/', 'verified/']},
              out, ensure_ascii=False, indent=2)
print(json.dumps({'patch_lines': len(''.join(diff).splitlines()), 'exact_byte_replay': True, 'checks': checks}))
