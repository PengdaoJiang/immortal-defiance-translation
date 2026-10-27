#!/usr/bin/env python3
"""Lock this job's local partial draft and its read-boundary attachments."""
import hashlib,json
from pathlib import Path

JOB=Path(__file__).resolve().parent
FILES=[
    "use-review.md",
    "scope-items.jsonl",
    "selected-m2-claims.jsonl",
    "n4-usage-map.jsonl",
    "derivation-candidates.jsonl",
    "anchor-reading.jsonl",
    "anchor-review-log.tsv",
    "reading-status.tsv",
    "long-tail-reading.jsonl",
    "long-tail-metadata.jsonl",
    "input-locks.json",
    "candidate-map-summary.json",
    "build_realm_n4_map.py",
    "finalize_reading_record.py",
    "make_handoff_locks.py",
]

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest().upper()

first=(JOB/"stdout.jsonl").read_text(encoding="utf-8").splitlines()[0]
event=json.loads(first)
assert event.get("type")=="thread.started" and event.get("thread_id")
locks=json.loads((JOB/"input-locks.json").read_text(encoding="utf-8"))
summary=json.loads((JOB/"candidate-map-summary.json").read_text(encoding="utf-8"))
derivation_count=sum(1 for line in (JOB/"derivation-candidates.jsonl").open(encoding="utf-8") if line.strip())
artifact_locks=[]
for rel in FILES:
    p=JOB/rel
    artifact_locks.append({"path":rel,"sha256":sha(p),"bytes":p.stat().st_size})
result={
    "schema_version":1,
    "batch_id":"M3-N2N4-0079",
    "producer_task_id":event["thread_id"],
    "identity_source":"stdout.jsonl first record, type=thread.started",
    "created_on":"2026-10-06",
    "status":"partial local production draft; unaccepted; not N4-complete",
    "scope":{"predicate":"research_status != deprecated and kind == realm","expected_items":94,"indexed_registered_surfaces":108},
    "source_input_hashes":locks["hashes_sha256"],
    "reading_boundary":summary["actual_read_boundary"],
    "candidate_totals":{"body_paragraphs":summary["paragraphs_with_literal_candidates"],"body_spans":9608,"chapter_heading_spans":58,"registered_literal_candidates_total":summary["total_literal_candidates_including_metadata"],"derivation_candidates":derivation_count},
    "known_substring_exclusions":[
        "NOM-001469 空灭道 inside 叛空灭道 at SU-001348-P0015, SU-001448-P0055, SU-001448-P0057"
    ],
    "not_yet_complete":[
        "Full semantic reading of non-anchor exact hits for 52 items",
        "Systematic reading and classification of unregistered step ordinals and condensation-layer variants",
        "Full-item reading for all remaining registered surface candidates",
        "No feedback against N3 English candidates; none were present"
    ],
    "artifact_locks":artifact_locks,
    "formal_acceptance":"none; package P/C/A and root-controlled assembly remain required"
}
(JOB/"handoff-locks.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"producer_task_id":event["thread_id"],"locked_artifacts":len(artifact_locks),"handoff":"partial and unaccepted"},ensure_ascii=False))
