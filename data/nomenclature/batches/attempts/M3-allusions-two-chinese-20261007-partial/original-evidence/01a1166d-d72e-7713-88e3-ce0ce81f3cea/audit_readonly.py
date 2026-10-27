"""Read-only, bounded audit. Writes JSON to stdout; never modifies any file."""

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P_JOB = ROOT / "build/cli-construction/m3-allusions-two-chinese-local-20261007-co/job-01"
C_ID = "01a1166d-d72e-7713-88e3-ce0ce81f3cea"
P_ID = "01a11652-83f0-79f3-b4ee-5ef3e4a14973"
A_ID = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
P_HANDOFF = "36C80EBC4919E4DB71E10C3559979F9261821B8C20BC4377614C5EE8ECAAE2F7"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def document(path):
    return json.loads(path.read_text(encoding="utf-8"))


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def run():
    checks = []

    def check(name, ok, **details):
        checks.append({"check": name, "pass": bool(ok), **details})

    bindings = document(JOB / "input-locks.json")
    evidence = document(JOB / "read-evidence.json")
    differences = document(JOB / "difference-dispositions.json")
    for row in bindings["inputs"]:
        actual = digest(ROOT / row["path"])
        check("input hash", actual == row["sha256"], path=row["path"], sha256=actual)

    for role, expected in [("counter", C_ID), ("producer", P_ID)]:
        identity = bindings["identity_events"][role]
        with (ROOT / identity["path"]).open(encoding="utf-8") as handle:
            first = json.loads(handle.readline())
        check("first thread.started", first == identity["event"] and first.get("thread_id") == expected,
              role=role, actual_event=first)
    check("three distinct task identities", len({C_ID, P_ID, A_ID}) == 3)
    check("specified P handoff", digest(P_JOB / "handoff-locks.json") == P_HANDOFF)
    for name, expected in document(P_JOB / "handoff-locks.json")["output_locks"].items():
        check("frozen P output", digest(P_JOB / name) == expected, path=name)

    snapshot = document(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    check("inherited projection binding only",
          snapshot["chinese_projection_sha256"] == bindings["projection_binding"]["chinese_projection_sha256"],
          projection_recomputed=False, projection_installed=False)
    check("snapshot critical binding",
          snapshot["source_critical_sha256"] == digest(ROOT / "build/zh-critical.txt"))

    wanted = {p["paragraph_id"] for p in evidence["paragraphs"]}
    records = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row["paragraph_id"] in wanted:
                records[row["paragraph_id"]] = row
    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8")
    physical = critical.splitlines()
    check("31 distinct directly read paragraphs", len(wanted) == len(evidence["paragraphs"]) == 31)
    for recorded in evidence["paragraphs"]:
        row = records[recorded["paragraph_id"]]
        text = recorded["text"]
        h = hashlib.sha256(text.encode("utf-8")).hexdigest().upper()
        locations = [i + 1 for i, value in enumerate(physical) if value == text]
        ok = (text == row["zh_critical"] and h == row["critical_sha256"] == recorded["paragraph_sha256"]
              and row["source_line"] == recorded["paragraph_manifest_source_line"]
              and row["patch_ids"] == recorded["patch_ids"] and locations == recorded["critical_physical_lines"])
        check("exact read paragraph", ok, paragraph_id=row["paragraph_id"], sha256=h,
              critical_physical_lines=locations)

    payload = document(P_JOB / "proposed-form-use.json")
    for key, expected_id in [("source_issue_670", "SU-000670-P0055"), ("item_issue_2009", "SU-001344-P0008")]:
        proposal = payload[key] if key == "source_issue_670" else payload[key]["use_binding"]
        exact = proposal["exact_text"] if key == "source_issue_670" else proposal["anchor_excerpt"]
        row = records[expected_id]
        check("P target anchor", exact == row["zh_critical"].strip() and proposal["anchor_sha256"] == row["critical_sha256"],
              paragraph_id=expected_id)
    check("exact new-surface count", critical.count("魂飞破散") == 1, count=critical.count("魂飞破散"))

    for path, expected_rows in evidence["current_rows_read"].items():
        current = table(ROOT / path)
        check("selected current rows unchanged", all(row in current for row in expected_rows), path=path,
              selected_row_count=len(expected_rows))
    forms = table(ROOT / "data/nomenclature/forms.tsv")
    check("no installed NOM-002009 form", not any(row["item_id"] == "NOM-002009" for row in forms))
    candidate = payload["item_issue_2009"]["candidate_form_row"]
    check("bounded P form fields", candidate["form_id"] is None and candidate["item_id"] == "NOM-002009"
          and candidate["zh_form"] == "魂飞破散" and candidate["relation_type"] == "other"
          and candidate["context_anchor"] == "SU-001344-P0008" and candidate["source_status"] == "clean"
          and candidate["alignment_issue_ids"] == "")
    check("eight C delta recommendations", len(differences["differences"]) == 8
          and len({d["review_key"] for d in differences["differences"]}) == 8)
    check("C unresolved source destination retained", differences["source_issue_670_destination"]["anchor"] == "SU-000670-P0055"
          and differences["source_issue_670_destination"]["patch_proposed_by_C"] is False)
    check("C is not A or acceptance", differences["accepted"] is False
          and differences["counter_reviewer_task_id"] == C_ID and differences["producer_task_id"] == P_ID)
    check("C no new external contact", evidence["source_limits"]["web_access_this_review"] is False)

    if (JOB / "handoff-locks.json").exists():
        handoff = document(JOB / "handoff-locks.json")
        for name, expected in handoff["output_locks"].items():
            check("frozen C output", digest(JOB / name) == expected, path=name)

    failed = [c for c in checks if not c["pass"]]
    report = {
        "artifact_type": "C read-only bounded QA; not literary adjudication",
        "counter_reviewer_task_id": C_ID,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "result": "bounded mechanical checks pass" if not failed else "bounded mechanical checks failed",
        "check_count": len(checks), "failed_count": len(failed), "checks": checks,
        "literary_recommendation_unchanged": "670 evidential rationale/destination needs local P revision; 1344 may proceed separately to A",
        "limitations": [
            "Hash and anchor checks do not establish literary sufficiency or acceptance.",
            "Projection field binding only; no full pipeline, assembly, corpus rebuild or receipt validation run.",
            "Whole-file hashing and literal scans are not full literary rereading.",
            "No file writes, no P scripts executed, no tests unrelated to this review.",
            "Mutable host logs are checked only for the first public identity event."
        ],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(run())
