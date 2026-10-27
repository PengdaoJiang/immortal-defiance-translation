"""Freeze this bounded technical review without touching formal state."""
import csv
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = next(path for path in OUT.parents if (path / 'AGENTS.md').is_file() and (path / 'scripts/novel_pipeline.py').is_file())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    result = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    for row in inputs['files']:
        path = ROOT / row['path']
        assert sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], row['path']
    expected_rows = result['m5_existing_status_rows_before_after_equal']
    with (ROOT / 'data/alignment/status.tsv').open(encoding='utf-8-sig', newline='') as stream:
        actual = {row['source_unit_id']: row for row in csv.DictReader(stream, delimiter='\t') if row.get('source_unit_id') in expected_rows}
    assert actual == expected_rows
    rows = [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}
        for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'output-locks.json']
    output = OUT / 'output-locks.json'
    output.write_text(json.dumps({'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'role': 'independent bounded technical verification; no formal installation or literary acceptance',
        'files': rows}, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({'review_sha256': sha(OUT / 'review.md'), 'input_locks_sha256': sha(OUT / 'input-locks.json'),
        'input_count': len(inputs['files']), 'output_locks_sha256': sha(output), 'output_count': len(rows),
        'existing_M5_rows_unchanged': len(actual)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
