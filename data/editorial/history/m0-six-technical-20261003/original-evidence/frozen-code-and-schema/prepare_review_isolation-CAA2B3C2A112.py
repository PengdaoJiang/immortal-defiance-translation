"""Select only build/test inputs; all new writes stay under this job."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
BASE = ROOT / 'build/staging/m1-source-merge-20261003-a'
PRODUCER = ROOT / 'build/cli-construction/resume-m0-compatibility-20261003-a/job-01'
DEST = JOB / 'isolated'
DEST.mkdir(exist_ok=False)

def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()

inventory = []
def copy_input(origin, relative):
    target = DEST / relative
    if target.exists():
        assert target.read_bytes() == origin.read_bytes(), relative
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = origin.read_bytes()
    with target.open('xb') as handle:
        handle.write(raw)
    inventory.append({'origin': str(origin), 'path': relative.as_posix(),
                      'length': len(raw), 'sha256': digest(raw)})

for name in ('仙逆.txt', 'AGENTS.md', 'project.json', 'source-cleaning-log.md'):
    copy_input(BASE / name, Path(name))
for item in (BASE / 'scripts').glob('*.py'):
    if item.name in {'novel_pipeline.py', 'pipeline_governance.py', 'm2_recovery_successor.py'}:
        copy_input(item, item.relative_to(BASE))
for folder in ('alignment', 'editorial', 'governance', 'source', 'termbase'):
    for item in (BASE / 'data' / folder).rglob('*'):
        if item.is_file():
            copy_input(item, item.relative_to(BASE))
for folder in ('data/nomenclature', 'data/research', 'translation', 'docs/editorial'):
    for item in (BASE / folder).glob('*'):
        if item.is_file():
            copy_input(item, item.relative_to(BASE))
for item in (BASE / 'data/nomenclature/batches').glob('*'):
    if item.is_file():
        copy_input(item, item.relative_to(BASE))
with (BASE / 'data/governance/task-receipts.tsv').open(encoding='utf-8', newline='') as handle:
    for row in csv.DictReader(handle, delimiter='\t'):
        relative = Path(row['output_path'])
        copy_input(BASE / relative, relative)
# Explicit discovery inputs consumed by the pipeline, rather than its unrelated
# candidate pools, historical R1 drafts, TP inputs or workflow history.
pipeline_text = (BASE / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
for item in (BASE / 'data/nomenclature/discovery').glob('*'):
    if item.is_file() and item.name in pipeline_text:
        copy_input(item, item.relative_to(BASE))
copy_input(BASE / 'docs/workflow/route-revision-20260919.md', Path('docs/workflow/route-revision-20260919.md'))
for item in (ROOT / 'schemas').glob('*.json'):
    copy_input(item, item.relative_to(ROOT))
for name in ('__init__.py', 'receipt_helpers.py', 'test_m2_recovery_successor.py',
             'test_gate_projections.py', 'test_milestones.py', 'test_codex_governance.py'):
    origin = ROOT / 'tests' / name
    if origin.is_file():
        copy_input(origin, Path('tests') / name)

locks = json.loads((PRODUCER / 'delivery-byte-locks.json').read_text(encoding='utf-8'))
for relative, expected in locks['files'].items():
    origin = PRODUCER / relative if relative == 'minimal-operational.patch' else PRODUCER / 'delivery' / relative
    assert digest(origin.read_bytes()) == expected, relative
assert digest((DEST / 'scripts/novel_pipeline.py').read_bytes()) == locks['base_pipeline_sha256']
checks = []
env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(JOB))
for suffix in (['--check'], []):
    command = ['git', '-c', 'core.autocrlf=false', 'apply', *suffix, str(PRODUCER / 'minimal-operational.patch')]
    result = subprocess.run(command, cwd=DEST, env=env, text=True, capture_output=True)
    checks.append({'command': command, 'exit_code': result.returncode,
                   'stdout': result.stdout, 'stderr': result.stderr})
    assert result.returncode == 0, result.stderr
for relative, expected in locks['files'].items():
    if relative != 'minimal-operational.patch':
        assert digest((DEST / relative).read_bytes()) == expected, relative

source_test = PRODUCER / 'test_m0_compatibility.py'
raw = source_test.read_bytes()
assert raw.count(b"JOB / 'delivery'") == 1
with (JOB / 'test_m0_compatibility.py').open('xb') as handle:
    handle.write(raw.replace(b"JOB / 'delivery'", b"JOB / 'isolated'"))
protected = []
for base in (ROOT, BASE):
    for relative in ('仙逆.txt', 'AGENTS.md', 'scripts/novel_pipeline.py',
                     'scripts/m2_recovery_successor.py', 'data/editorial/patches.json',
                     'data/editorial/gate.json', 'data/governance/task-receipts.tsv',
                     'data/governance/schema.md', 'docs/workflow/route-revision-20260919.md'):
        item = base / relative
        protected.append({'path': str(item), 'sha256': digest(item.read_bytes())})
with (JOB / 'isolation-inputs.json').open('x', encoding='utf-8', newline='\n') as handle:
    json.dump({'copied_inputs': inventory, 'protected_inputs': protected,
               'patch_application': checks, 'delivery_byte_equivalence': True,
               'source_test_sha256': digest(raw), 'test_only_edit': "delivery -> isolated import path"},
              handle, ensure_ascii=False, indent=2)
print(json.dumps({'copied_files': len(inventory), 'copied_bytes': sum(row['length'] for row in inventory),
                  'patch_applied': True, 'delivery_byte_equivalence': True}))
