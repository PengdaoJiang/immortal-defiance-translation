"""Create the local delivery hash index, excluding live host-owned files."""
from pathlib import Path
import hashlib
import json

job = Path(__file__).resolve().parent
paths = [
    'counter-review.md', 'technical-review.md', 'input-locks.json',
    'before/milestones.json', 'before/m2_recovery_successor.py',
    'corrected/milestones.json', 'corrected/milestones.diff',
    'corrected/m2_recovery_successor.py', 'corrected/m2_recovery_successor.py.patch',
    'materialize.py', 'verify_corrected.py', 'test-results.json', 'hash-index.py',
]
rows = {}
for rel in paths:
    raw = (job / rel).read_bytes()
    rows[rel] = {'sha256': hashlib.sha256(raw).hexdigest().upper(), 'bytes': len(raw)}
raw = (json.dumps(rows, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
target = job / 'hashes.json'
if target.exists():
    assert target.read_bytes() == raw, 'refusing to replace a different delivery index'
else:
    target.write_bytes(raw)
print(json.dumps({'hashes.json': hashlib.sha256(raw).hexdigest().upper(),
                  'counter-review.md': rows['counter-review.md']['sha256']}, indent=2))
