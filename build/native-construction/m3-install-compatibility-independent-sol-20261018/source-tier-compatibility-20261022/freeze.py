"""Freeze this independent source-tier review; no formal writes."""
import csv
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = next(path for path in OUT.parents if (path / 'AGENTS.md').is_file() and (path / 'scripts/novel_pipeline.py').is_file())


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    result = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    for row in inputs['files']:
        path = ROOT / row['path']
        assert sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], row['path']
    expected = result['existing_M5_status_rows_before_after_equal']
    with (ROOT / 'data/alignment/status.tsv').open(encoding='utf-8-sig', newline='') as stream:
        actual = {row['source_unit_id']: row for row in csv.DictReader(stream, delimiter='\t') if row.get('source_unit_id') in expected}
    assert actual == expected
    rows = [{'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size, 'sha256': sha(path)}
        for path in sorted(OUT.rglob('*')) if path.is_file() and path.name != 'output-locks.json']
    target = OUT / 'output-locks.json'
    target.write_text(json.dumps({'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'role': 'independent bounded technical verification only; no literary approval or formal installation',
        'files': rows}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'review_sha256': sha(OUT / 'review.md'), 'input_locks_sha256': sha(OUT / 'input-locks.json'),
        'input_count': len(inputs['files']), 'output_locks_sha256': sha(target), 'output_count': len(rows),
        'existing_M5_rows_unchanged': len(expected)}, ensure_ascii=False))


if __name__ == '__main__': main()
