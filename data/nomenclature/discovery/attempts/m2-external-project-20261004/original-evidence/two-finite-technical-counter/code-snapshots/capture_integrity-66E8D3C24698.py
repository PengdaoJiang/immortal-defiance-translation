"""Hash-only evidence capture; no host-owned file is written."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = next(p for p in JOB.parents if (p / "scripts/novel_pipeline.py").is_file())
PJOB = REPO / "build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


request = json.loads((PJOB / "request.json").read_text(encoding="utf-8"))
with (PJOB / "stdout.jsonl").open(encoding="utf-8") as stream:
    events = [json.loads(line) for line in stream]
assert request["status"] == "completed" and request["exit_code"] == 0
assert events[0] == {"type": "thread.started", "thread_id": "01a1053f-bce4-75e0-b741-29e2cc0ba029"}
assert request["task_id"] == events[0]["thread_id"]
assert sum(event.get("type") == "thread.started" for event in events) == 1
assert events[-1]["type"] == "turn.completed"
assert request["result_sha256"].upper() == sha(PJOB / "result.md")

with (JOB / "stdout.jsonl").open("rb") as stream:
    first_line = stream.readline()
first_event = json.loads(first_line)
assert first_event == {"type": "thread.started", "thread_id": "01a10554-e3ff-7c60-aaad-b5a2fa2c080e"}
own_request = json.loads((JOB / "request.json").read_text(encoding="utf-8"))
identity = {
    "captured_at": datetime.now(timezone.utc).isoformat(),
    "producer": {"task_id": events[0]["thread_id"], "request_status": request["status"],
                 "exit_code": request["exit_code"], "first_event": events[0], "last_event_type": events[-1]["type"],
                 "requested_model": request["requested_model"], "requested_effort": request["requested_effort"]},
    "counter_reviewer": {"task_id": first_event["thread_id"], "identity_source": "this job stdout.jsonl first thread.started",
                         "first_event": first_event, "first_event_line_sha256": hashlib.sha256(first_line).hexdigest().upper(),
                         "requested_model": own_request["requested_model"], "requested_effort": own_request["requested_effort"]},
    "limit": "C's active request/stdout are host-maintained and not frozen here. The host records completion later. No owner or inherited environment identity is used.",
}
(JOB / "runtime-identity.json").write_text(json.dumps(identity, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

paths = [
    REPO / "AGENTS.md", REPO / "scripts/novel_pipeline.py", REPO / "scripts/m2_recovery_successor.py",
    REPO / "scripts/pipeline_governance.py", REPO / "scripts/m2_recall_projection.py",
    REPO / "tests/test_m2_external_route.py", REPO / "tests/test_m2_inherited_chain.py",
    REPO / "data/nomenclature/schema.md",
    *[PJOB / name for name in ("request.json", "stdout.jsonl", "result.md", "handoff.md",
                               "lineage-uncertain-qualified-inheritance.patch", "test_lineage_qualification_candidate.py")],
]
inputs = {p.relative_to(REPO).as_posix(): sha(p) for p in paths}
observed = json.loads((JOB / "structured-observation.json").read_text(encoding="utf-8"))["input_sha256"]
for relative, expected in observed.items():
    assert sha(REPO / relative) == expected, relative
inputs.update(observed)
assert inputs["scripts/novel_pipeline.py"] == "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
assert inputs["scripts/m2_recovery_successor.py"] == "FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81"
outputs = {}
for name in ("review_tests.py", "test-output.txt", "test-results.json", "check_structured_observation.py",
             "structured-observation.json", "runtime-identity.json", "capture_integrity.py",
             "reviewed-candidate.patch", "candidate/scripts/novel_pipeline.py"):
    outputs[name] = sha(JOB / name)
assert (JOB / "reviewed-candidate.patch").read_bytes() == (PJOB / "lineage-uncertain-qualified-inheritance.patch").read_bytes()
manifest = {"inputs_sha256": inputs, "outputs_sha256": outputs,
            "counter_reviewer_task_id": first_event["thread_id"],
            "note": "counter-review.md is separately hashed after writing, avoiding self-reference; no acceptance or formal merge."}
(JOB / "integrity-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"identity": identity, "outputs_sha256": outputs,
                  "integrity_manifest_sha256": sha(JOB / "integrity-manifest.json")}, ensure_ascii=False, indent=2))
