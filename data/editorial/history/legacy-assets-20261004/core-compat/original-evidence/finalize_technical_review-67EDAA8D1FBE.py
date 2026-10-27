"""Bind the locked P handoff and this C's frozen manifest without re-signing P."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

CANDIDATE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

spec = importlib.util.spec_from_file_location('legacy_asset_candidate_successor', CANDIDATE / 'm2_recovery_successor.py')
successor = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(successor)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def canonical(value: object) -> str:
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))


def locked_ref(path: Path) -> dict:
    resolved = path.resolve()
    if not resolved.is_relative_to(ROOT) or not resolved.is_file():
        raise ValueError('technical evidence must be a file inside the repository')
    return {'path': resolved.relative_to(ROOT).as_posix(), 'sha256': digest(resolved.read_bytes())}


def finalize(candidate_path: Path, producer_path: Path, review_path: Path, output_path: Path) -> dict:
    output_path = output_path.resolve()
    if output_path.parent != CANDIDATE or output_path.exists():
        raise ValueError('output must be a new file directly inside this job candidate directory')
    if (locked_ref(candidate_path) != successor.LEGACY_ASSET_CANDIDATE
        or locked_ref(producer_path) != successor.LEGACY_ASSET_PRODUCER):
        raise ValueError('finalizer requires the exact existing frozen P candidate and handoff')
    review_path = review_path.resolve()
    if review_path.parent != CANDIDATE:
        raise ValueError('C manifest must belong to this job candidate directory')
    candidate = json.loads(candidate_path.read_text(encoding='utf-8'))
    if candidate.get('technical_evidence') != []:
        raise ValueError('P candidate must remain pending and unchanged')
    review_ref = locked_ref(review_path)
    review = json.loads(review_path.read_text(encoding='utf-8'))
    candidate['technical_evidence'] = [
        {'task_id': successor.LEGACY_ASSET_PRODUCER_ID, 'artifact': successor.LEGACY_ASSET_PRODUCER},
        {'task_id': review.get('task_id'), 'artifact': review_ref},
    ]
    candidate['notes'] = ('Exact seven previously adjudicated edits. P is the original frozen handoff; '
                          'C owns the later review manifest. No new literary acceptance or formal installation.')
    raw = (json.dumps(candidate, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    # Validate before publishing. A failed validation leaves no finalized output.
    with tempfile.TemporaryDirectory(prefix='finalizer-check-', dir=CANDIDATE) as folder:
        temporary = Path(folder) / 'candidate.json'
        temporary.write_bytes(raw)
        result = successor.validate_legacy_asset_successor(pipeline, temporary, pipeline.validate_task_receipts())
    with output_path.open('xb') as handle:
        handle.write(raw)
    return {**result, 'output': output_path.relative_to(ROOT).as_posix(),
            'compatibility_path': output_path.relative_to(ROOT).as_posix(),
            'compatibility_sha256': digest(raw), 'subject_sha256': review['subject_sha256']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', type=Path, default=ROOT / successor.LEGACY_ASSET_CANDIDATE['path'])
    parser.add_argument('--producer', type=Path, default=ROOT / successor.LEGACY_ASSET_PRODUCER['path'])
    parser.add_argument('--review', type=Path, default=CANDIDATE / 'technical-review.json')
    parser.add_argument('--output', type=Path, default=CANDIDATE / 'compatibility-finalized.json')
    args = parser.parse_args()
    print(json.dumps(finalize(args.candidate, args.producer, args.review, args.output), ensure_ascii=False, indent=2))
