from pathlib import Path
import hashlib, json, shutil

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
OUT = JOB / 'candidate'
FILES = ['scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py', 'scripts/pipeline_governance.py', 'data/editorial/milestones.json', 'data/nomenclature/schema.md']
EXPECTED = {'scripts/novel_pipeline.py': 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3', 'scripts/m2_recovery_successor.py': 'AC1BA9848D88F2E277675FA0A94A167764C28B5DB83ED4E3E398761286939BA7'}
locks = []
for name in FILES:
    raw = (ROOT / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest().upper()
    assert name not in EXPECTED or EXPECTED[name] == digest, name
    locks.append({'path': name, 'sha256': digest})
    dest = OUT / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
(JOB / 'base-locks.json').write_text(json.dumps(locks, indent=2), encoding='utf-8')
# This is an unchanged before witness for the bounded compatibility proof.
(JOB / 'before-milestones.json').write_bytes((ROOT / 'data/editorial/milestones.json').read_bytes())
print('Copied only declared technical inputs into candidate; no project writes.')
