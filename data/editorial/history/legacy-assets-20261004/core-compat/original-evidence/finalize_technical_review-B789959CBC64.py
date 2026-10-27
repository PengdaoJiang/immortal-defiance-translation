"""Finalize the candidate only after real, independent technical P/C artifacts exist."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


CANDIDATE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline  # noqa: E402

spec = importlib.util.spec_from_file_location("legacy_asset_candidate_successor", CANDIDATE / "m2_recovery_successor.py")
successor = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(successor)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def canonical(value: object) -> str:
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def locked_ref(path: Path) -> dict:
    resolved = path.resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError("technical evidence must be stored inside the repository")
    if not resolved.is_file():
        raise ValueError(f"technical evidence file is missing: {resolved}")
    return {"path": resolved.relative_to(ROOT).as_posix(), "sha256": digest(resolved.read_bytes())}


def finalize(candidate_path: Path, producer_path: Path, review_path: Path, output_path: Path) -> dict:
    candidate_path = candidate_path.resolve()
    output_path = output_path.resolve()
    if not candidate_path.is_relative_to(CANDIDATE) or not output_path.is_relative_to(CANDIDATE):
        raise ValueError("candidate and finalized output must stay inside this job's candidate directory")
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    if candidate.get("technical_evidence") != []:
        raise ValueError("candidate is already finalized or contains an unrecognized review record")
    subject = canonical({key: value for key, value in candidate.items() if key not in {"technical_evidence", "notes"}})
    producer_ref, review_ref = locked_ref(producer_path), locked_ref(review_path)
    producer = json.loads((ROOT / producer_ref["path"]).read_text(encoding="utf-8"))
    review = json.loads((ROOT / review_ref["path"]).read_text(encoding="utf-8"))
    canonical_id = pipeline._pipeline_governance.is_canonical_codex_task_id
    producer_id, reviewer_id = producer.get("task_id"), review.get("task_id")
    if not canonical_id(producer_id) or not canonical_id(reviewer_id) or producer_id == reviewer_id:
        raise ValueError("technical P/C task IDs must be real canonical and distinct")
    if producer.get("subject_sha256") != subject or review.get("subject_sha256") != subject:
        raise ValueError("technical P/C records do not bind this exact candidate subject")
    if (review.get("producer_output_sha256") != producer_ref["sha256"]
        or review.get("disposition") != "verified-technical-only"):
        raise ValueError("independent technical C does not bind the locked P output")
    for document in (producer, review):
        readable = document.get("readable_evidence", {})
        ref = locked_ref(ROOT / readable.get("path", ""))
        if ref != readable:
            raise ValueError("readable technical evidence lock differs")
    candidate["technical_evidence"] = [
        {"task_id": producer_id, "artifact": producer_ref},
        {"task_id": reviewer_id, "artifact": review_ref},
    ]
    output_path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    result = successor.validate_legacy_asset_successor(pipeline, output_path, pipeline.validate_task_receipts())
    return {"output": output_path.relative_to(ROOT).as_posix(), "subject_sha256": subject, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, default=CANDIDATE / "compatibility-candidate.json")
    parser.add_argument("--producer", type=Path, required=True, help="real technical P artifact JSON")
    parser.add_argument("--review", type=Path, required=True, help="independent technical C artifact JSON")
    parser.add_argument("--output", type=Path, default=CANDIDATE / "compatibility-finalized.json")
    args = parser.parse_args()
    print(json.dumps(finalize(args.candidate, args.producer, args.review, args.output), ensure_ascii=False, indent=2))
