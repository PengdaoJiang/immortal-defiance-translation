"""Freeze the explicit local C deliverables once; no formal project writes."""
import hashlib
import json
import pathlib

job = pathlib.Path(__file__).resolve().parent
target = job / 'output-locks.json'
if target.exists():
    raise SystemExit('Already frozen; do not overwrite the output manifest.')

final_files = [
    'counter-review.json', 'item-review.tsv', 'review.md', 'reading-scope.md',
    'findings.json', 'identity.json', 'input-locks.json', 'qa-report.json',
    'source-window-1.json',
]
support_files = [
    'audit_nav.py', 'authored-item-judgments.tsv', 'build_review.py',
    'finish_nav.py', 'initial-input-check.json',
    'projection-residual-navigation.jsonl', 'residual_nav.py',
    'verify_review.py', 'working-item-notes.tsv', 'freeze_delivery.py',
]
files = []
for role, names in [('final-deliverable', final_files), ('supporting-input-or-code', support_files)]:
    for name in names:
        payload = (job / name).read_bytes()
        files.append({'path': name, 'role': role, 'bytes': len(payload),
                      'sha256': hashlib.sha256(payload).hexdigest().upper()})

identity = json.loads((job / 'identity.json').read_text(encoding='utf-8'))
manifest = {
    'schema_version': 1,
    'batch_id': 'M3-N2N4-20261011-TECHNIQUES',
    'stage': 'M3',
    'role': 'counter-reviewer',
    'task_id': identity['task_id'],
    'frozen_date': '2026-10-13',
    'state': 'counter-review-frozen-awaiting-independent-adjudication',
    'recommendations': {'accepted': 443, 'rework-required': 2},
    'acceptance_limit': 'C recommendations only; no A signature, formal receipt or M3 acceptance.',
    'excluded': ['output-locks.json (self-reference)', 'host-maintained files',
                 '__pycache__', 'findings-draft.md (superseded working note)'],
    'files': files,
}
with target.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(manifest, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'files': len(files), 'output_locks_sha256':
                  hashlib.sha256(target.read_bytes()).hexdigest().upper()}))
