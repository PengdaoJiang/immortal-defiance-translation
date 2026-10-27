"""Freeze only this bounded local job; never touches host or project inputs."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
HOST = {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
subprocess.run([sys.executable, str(JOB / 'verify_handoff.py')], check=True, cwd=JOB)
if (JOB / 'output-locks.json').exists():
    print('Frozen output lock already verified; zero writes.')
    raise SystemExit
assert (JOB / 'handoff.md').exists()
files = []
for path in sorted(JOB.rglob('*')):
    if not path.is_file() or path.name in HOST or path.name.startswith('request.json.'):
        continue
    assert path.resolve().is_relative_to(JOB)
    data = path.read_bytes()
    files.append({'path': path.relative_to(ROOT).as_posix(),
                  'sha256': hashlib.sha256(data).hexdigest().upper(), 'bytes': len(data)})
task_id = json.loads((JOB / 'identity-evidence.json').read_text('utf-8'))['mechanical_task_id']
lock = {'mechanical_task_id': task_id,
        'status': 'frozen bounded mechanical handoff; not final P, installation or acceptance',
        'files': files, 'self_hash_policy': 'output lock not included in itself'}
data = (json.dumps(lock, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
(JOB / 'output-locks.json').write_bytes(data)
print(json.dumps({'output_lock_sha256': hashlib.sha256(data).hexdigest().upper(),
                  'frozen_file_count': len(files), 'mechanical_task_id': task_id}))
