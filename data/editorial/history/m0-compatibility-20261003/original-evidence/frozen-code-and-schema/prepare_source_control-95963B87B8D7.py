"""Current formal-source control; never claim a reconstructed historical environment."""
from pathlib import Path
import hashlib
import json
import subprocess

JOB = Path(__file__).resolve().parent
PROJECT = Path('.')
FINAL = JOB / 'final'
DEST = JOB / 'formal-source-control'
assert not DEST.exists()
DEST.mkdir()
formal_paths = {'data/editorial/patches.json', 'data/editorial/issues.tsv',
                'data/editorial/issue-scopes.tsv', 'data/editorial/translation-volume-plan.tsv',
                'data/alignment/zh-review.tsv'}
locks = []
for item in FINAL.rglob('*'):
    if not item.is_file():
        continue
    rel = item.relative_to(FINAL)
    if rel.parts[0] == 'build' or '__pycache__' in rel.parts:
        continue
    origin = PROJECT / rel if rel.as_posix() in formal_paths else item
    raw = origin.read_bytes()
    target = DEST / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as out:
        out.write(raw)
    if rel.as_posix() in formal_paths:
        locks.append({'path': rel.as_posix(), 'origin': str(origin), 'sha256': hashlib.sha256(raw).hexdigest().upper()})
with (JOB / 'formal-source-control-inputs.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'purpose': '现行正式源对照；当前 schema／route／M0 有界兼容，不声称恢复旧全文环境', 'copied_formal_files': locks}, out, ensure_ascii=False, indent=2)
results = []
for root in (DEST, FINAL):
    command = ['python', '-B', 'scripts/m2_recovery_successor.py']
    result = subprocess.run(command, cwd=root, text=True, capture_output=True, encoding='utf-8', errors='replace')
    results.append({'root': str(root), 'command': command, 'exit_code': result.returncode,
                    'stdout': result.stdout, 'stderr': result.stderr})
with (JOB / 'recovery-control-results.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(results, out, ensure_ascii=False, indent=2)
print(json.dumps(results, ensure_ascii=False))
if results[0]['exit_code'] != 0 or results[1]['exit_code'] == 0:
    raise SystemExit(1)
