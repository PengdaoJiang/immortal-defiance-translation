"""Finalize the minimal change, including every newly consumed cache dependency."""
from pathlib import Path
import difflib
import hashlib
import json
import os
import subprocess

JOB = Path(__file__).resolve().parent
BASE = Path('./build/staging/m1-source-merge-20261003-a')
FINAL = JOB / 'final'
DEST = JOB / 'delivery'
REPLAY = JOB / 'patch-verification'
assert not DEST.exists() and not REPLAY.exists()
DEST.mkdir()
REPLAY.mkdir()
for item in FINAL.rglob('*'):
    if not item.is_file():
        continue
    rel = item.relative_to(FINAL)
    if rel.parts[0] == 'build' or '__pycache__' in rel.parts:
        continue
    raw = item.read_bytes()
    if rel.as_posix() == 'scripts/novel_pipeline.py':
        old = b'        M0_OPERATIONAL_COMPATIBILITY_PATH,\n'
        new = old + b'        M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,\n        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,\n        M2_RECOVERY_ROUTE_SUCCESSOR_PATH,\n'
        assert raw.count(old) == 1
        raw = raw.replace(old, new, 1)
    target = DEST / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as out:
        out.write(raw)
rels = ('scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py',
        'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json',
        'docs/workflow/m0-operational-compatibility-20261003.md')
diff = []
for rel in rels:
    old = (BASE / rel).read_text(encoding='utf-8') if (BASE / rel).exists() else ''
    new = (DEST / rel).read_text(encoding='utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                fromfile='a/' + rel if old else '/dev/null', tofile='b/' + rel))
    if old:
        target = REPLAY / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as out:
            out.write((BASE / rel).read_bytes())
patch = JOB / 'minimal-operational.patch'
with patch.open('xb') as out:
    out.write(''.join(diff).encode('utf-8'))
env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(JOB))
checks = []
for suffix in (['--check'], []):
    command = ['git', '-c', 'core.autocrlf=false', 'apply', *suffix, str(patch)]
    result = subprocess.run(command, cwd=REPLAY, env=env, text=True, capture_output=True)
    checks.append({'command': command, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    if result.returncode:
        raise SystemExit(result.stderr)
for rel in rels:
    assert (DEST / rel).read_bytes() == (REPLAY / rel).read_bytes(), rel
locks = {rel: hashlib.sha256((DEST / rel).read_bytes()).hexdigest().upper() for rel in rels}
locks['minimal-operational.patch'] = hashlib.sha256(patch.read_bytes()).hexdigest().upper()
with (JOB / 'accepted-delivery-byte-locks.candidate.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'formal_acceptance': False, 'files': locks, 'patch_application': checks,
               'validated_byte_equivalence': True, 'delivery_root': str(DEST),
               'base_pipeline_sha256': '95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27',
               'superseded_patches': ['minimal.patch', 'compatibility.patch', 'm0-compatibility.patch']},
              out, ensure_ascii=False, indent=2)
print(json.dumps({'patch_lines': len(''.join(diff).splitlines()), 'all_bytes_match': True, 'locks': locks}))
