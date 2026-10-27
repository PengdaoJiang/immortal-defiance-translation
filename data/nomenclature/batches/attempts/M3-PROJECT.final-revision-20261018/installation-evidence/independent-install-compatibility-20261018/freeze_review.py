"""Freeze this independent review only; never edit source or author delivery."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    for row in inputs['files']:
        path = ROOT / row['path']
        assert path.stat().st_size == row['bytes'] and sha(path) == row['sha256'], row['path']
    assert sha(OUT / 'candidate/scripts/novel_pipeline.py') == '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'
    rows = []
    for path in sorted(OUT.rglob('*')):
        if path.is_file() and path.name != 'output-locks.json':
            rows.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size})
    target = OUT / 'output-locks.json'
    target.write_text(json.dumps({'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'role': 'independent technical verification only', 'not_literary_or_PROJECT_acceptance': True,
        'files': rows}, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({'report_sha256': sha(OUT / 'REPORT.md'), 'input_locks_sha256': sha(OUT / 'input-locks.json'),
        'input_count': len(inputs['files']), 'output_locks_sha256': sha(target), 'output_count': len(rows)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
