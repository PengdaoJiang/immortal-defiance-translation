from pathlib import Path
import hashlib
import json
JOB = Path(__file__).resolve().parent
BASE = Path('./build/staging/m1-source-merge-20261003-a')
rows = []
for name in ('m2_recall_projection.py', 'm2_review_evidence_census.py'):
    source = BASE / 'scripts' / name
    target = JOB / 'isolated/scripts' / name
    raw = source.read_bytes()
    with target.open('xb') as handle:
        handle.write(raw)
    rows.append({'origin': str(source), 'path': 'scripts/' + name,
                 'sha256': hashlib.sha256(raw).hexdigest().upper(), 'length': len(raw)})
with (JOB / 'import-inputs.json').open('x', encoding='utf-8') as handle:
    json.dump(rows, handle, indent=2)
print(json.dumps(rows))
