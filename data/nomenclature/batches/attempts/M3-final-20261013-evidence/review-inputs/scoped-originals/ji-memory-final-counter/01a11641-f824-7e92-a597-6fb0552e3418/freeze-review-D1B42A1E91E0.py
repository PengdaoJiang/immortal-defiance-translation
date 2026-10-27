"""One final local freeze, after the review and finite QA exist."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
assert JOB == ROOT / 'build/cli-construction/m3-four-ready-local-counters-20261007-ci/job-01'
assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen; stop'
report = json.loads((JOB / 'verification.json').read_text(encoding='utf-8'))
assert report['status'] == 'passed' and report['accepted'] is False
subprocess.run([sys.executable, '-B', str(JOB / 'verify-review.py')], check=True)
names = ['counter-review.md', 'review-decisions.json', 'reading-scope.json', 'identity-evidence.json',
         'input-locks.json', 'verification.json', 'handoff.md', 'prepare-review.py', 'verify-review.py', 'freeze-review.py']
excluded = {'prompt.txt', 'prompt.txt.tmp', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
actual_files = {p.name for p in JOB.iterdir() if p.is_file() and p.name not in excluded}
assert actual_files == set(names), actual_files ^ set(names)
outputs = []
for name in names:
    b = (JOB / name).read_bytes()
    assert b
    outputs.append({'path': (JOB / name).relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(b).hexdigest().upper(), 'bytes': len(b)})
lock = {
    'counter_reviewer_task_id': '01a11641-f824-7e92-a597-6fb0552e3418',
    'producer_task_id': '01a11630-8995-78a3-90b9-b18c534337f6',
    'role': 'counter-reviewer', 'stage': 'M3', 'scope_id': 'NOM-002314',
    'status': 'frozen', 'accepted': False,
    'frozen_at': datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z'),
    'reviewed_P_handoff_sha256': '67002BC9CE705300D8A553054ADE7C15B731FC849B417D6AB21133B558709E1E',
    'reviewed_P_production_sha256': '58EE724BCD6992370ADEB817C01E46B02885EE972EA9CC7649A71ED63278C77C',
    'outputs': outputs, 'excluded_host_files': sorted(excluded),
    'limits': '仅C建议，无A、accepted、正式编号或未来版本通过。全部输出锁在冻结前核得，不锁自身。冻结后停止写入及组装。'
}
b = (json.dumps(lock, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
with (JOB / 'handoff-locks.json').open('xb') as f:
    f.write(b)
print(json.dumps({'status': 'frozen', 'output_count': len(outputs), 'handoff_sha256': hashlib.sha256(b).hexdigest().upper(),
                  'review_sha256': next(v['sha256'] for v in outputs if v['path'].endswith('/counter-review.md')), 'accepted': False}))
