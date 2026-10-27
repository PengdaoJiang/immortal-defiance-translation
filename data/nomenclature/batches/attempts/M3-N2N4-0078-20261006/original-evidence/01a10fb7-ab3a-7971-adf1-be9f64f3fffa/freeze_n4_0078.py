import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = ROOT / "build" / "cli-construction" / "m3-first-production-20261006-a" / "job-04"
TASK_ID = "01a10fb7-ab3a-7971-adf1-be9f64f3fffa"
EXPECTED_M2_INPUT_SHA = "F7D0D2DB4D4141A8189C909598767CDDB975546F1747D20E899E42CA7D9B02CC"
INPUTS = [
    "data/nomenclature/items.tsv",
    "data/nomenclature/forms.tsv",
    "data/nomenclature/name-analysis.tsv",
    "data/nomenclature/manifest.json",
    "build/cli-construction/root-m2-combined-20261004-p/nomenclature/input-dispositions.json",
    "build/manifests/paragraphs.jsonl",
    "build/manifests/source-units.jsonl",
]
ARTIFACTS = [
    "use-review.md", "use-mapping.jsonl", "use-reading-log.tsv", "title-mapping.jsonl", "coverage-summary.json",
    "surface-candidates.jsonl", "shortform-candidates.jsonl", "scan_n4_0078.py", "show_candidates.py",
    "audit_n4_0078.py", "input_scope_audit.py", "owner_forms.py", "surname_counts.py", "read_context.py",
    "n4_short_candidates.py", "compile_n4_0078.py", "freeze_n4_0078.py",
]

def lock(path):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return {"sha256": h.hexdigest().upper(), "bytes": size}

with (JOB / "stdout.jsonl").open(encoding="utf-8") as f:
    started = json.loads(f.readline())
if started.get("type") != "thread.started" or started.get("thread_id") != TASK_ID:
    raise SystemExit("job thread.started identity mismatch")

coverage = json.loads((JOB / "coverage-summary.json").read_text(encoding="utf-8"))
if coverage["task_id"] != TASK_ID or coverage["package_id"] != "M3-N2N4-0078":
    raise SystemExit("coverage summary identity mismatch")

source_locks = []
for rel in INPUTS:
    path = ROOT / Path(rel)
    row = {"path": rel, **lock(path)}
    if rel.endswith("input-dispositions.json") and row["sha256"] != EXPECTED_M2_INPUT_SHA:
        raise SystemExit("M2 input-dispositions lock mismatch")
    source_locks.append(row)

artifact_locks = []
for rel in ARTIFACTS:
    path = JOB / rel
    if not path.is_file():
        raise SystemExit("missing handoff artifact: " + rel)
    artifact_locks.append({"path": rel, **lock(path)})

manifest = {
    "schema_version": "construction-local-handoff-locks-v1",
    "package_id": "M3-N2N4-0078",
    "task_id": TASK_ID,
    "task_id_source": "stdout.jsonl first thread.started record",
    "date": "2026-10-06",
    "status": "locked internal production draft; not accepted",
    "scope_item_ids": coverage["scope_item_ids"],
    "scope_counts": {
        "full_name_confirmed_hits": coverage["confirmed_exact_full_name_hits_total"],
        "false_prefix_candidates": coverage["false_prefix_candidate_hits"],
        "short_form_or_title_confirmed_hits": coverage["confirmed_short_form_or_title_hits_total"],
        "short_form_or_title_candidates_read": coverage["short_form_candidate_occurrences_read"],
        "combined_paragraphs_mapped": coverage["paragraphs_in_combined_mapping"],
        "chapter_headings_mapped": coverage["chapter_headings_read"],
    },
    "declared_accepted_source_locks": {
        "critical_text_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
        "m2_snapshot_sha256": "104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B",
        "chinese_projection_sha256": "56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247",
    },
    "read_only_inputs": source_locks,
    "artifacts": artifact_locks,
    "external_sources": [],
    "acceptance": "No formal receipt, acceptance state, registry entry, stage flag, or gate was written by this task.",
}
(JOB / "handoff-locks.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("locked", len(artifact_locks), "artifacts; handoff-locks.json written")
