"""Copy the exact assigned code into this job; never patch the repository."""
import hashlib
import shutil
from pathlib import Path

ROOT = Path('.')
EXPECTED = 'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
source = ROOT / 'scripts/novel_pipeline.py'
assert hashlib.sha256(source.read_bytes()).hexdigest().upper() == EXPECTED
target = Path(__file__).parent / 'candidate/scripts'
target.mkdir(parents=True, exist_ok=True)
for name in ('novel_pipeline.py', 'pipeline_governance.py', 'm2_recall_projection.py',
             'm2_recovery_successor.py', 'm3_m2_validation_reuse.py'):
    shutil.copyfile(ROOT / 'scripts' / name, target / name)
print('Copied five scripts; official files unchanged.')
