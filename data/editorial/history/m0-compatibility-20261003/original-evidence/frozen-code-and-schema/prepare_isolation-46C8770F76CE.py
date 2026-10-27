"""Copy declared inputs once; never run shared preparation or write shared roots."""
from pathlib import Path
import hashlib
import json
import shutil

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
CANDIDATE = ROOT / 'build/staging/m1-source-merge-20261003-a'
DEST = JOB / 'isolated'
assert not DEST.exists(), 'isolation must be new'
DEST.mkdir()
def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()

inventory = []
for item in CANDIDATE.rglob('*'):
    if not item.is_file():
        continue
    rel = item.relative_to(CANDIDATE)
    if rel.parts[0] == 'build' or '__pycache__' in rel.parts:
        continue
    target = DEST / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = item.read_bytes()
    with target.open('xb') as out:
        out.write(raw)
    inventory.append({'origin': str(item), 'path': rel.as_posix(), 'length': len(raw), 'sha256': sha(raw)})
for folder in ('tests', 'schemas'):
    for item in (ROOT / folder).rglob('*'):
        if item.is_file() and '__pycache__' not in item.parts:
            target = DEST / item.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as out:
                out.write(item.read_bytes())
assert sha((DEST / 'scripts/novel_pipeline.py').read_bytes()) == '95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27'
protected = []
for base in (ROOT, CANDIDATE):
    for rel in ('仙逆.txt', 'scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py',
                'data/editorial/patches.json', 'data/editorial/gate.json',
                'data/governance/task-receipts.tsv', 'data/governance/schema.md',
                'docs/workflow/route-revision-20260919.md', 'data/termbase/entities.tsv'):
        item = base / rel
        protected.append({'path': str(item), 'sha256': sha(item.read_bytes())})
with (JOB / 'input-locks.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump({'copied_files': inventory, 'protected_inputs': protected}, out, ensure_ascii=False, indent=2)
print(json.dumps({'copied_inputs': len(inventory), 'isolated': str(DEST)}))
