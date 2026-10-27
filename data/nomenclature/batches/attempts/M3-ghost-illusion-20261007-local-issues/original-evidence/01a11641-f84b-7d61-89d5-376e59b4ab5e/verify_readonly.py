"""Bounded read-only evidence checks for this C; prints JSON, never edits inputs.

Run with python -B verify_readonly.py. This is not a project acceptance validator
or a corpus transformation. Literary dispositions are in counter-review.md.
"""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
P_REL = "build/cli-construction/m3-ghost-illusion-chinese-local-20261007-ch/job-01"
P = ROOT / P_REL
C_ID = "01a11641-f84b-7d61-89d5-376e59b4ab5e"
P_ID = "01a11632-fe31-7911-8745-c30b5f2dabb2"
H_HASH = "198BD157BA2A8B9A3FA2BB4753592CAEEC3D7201121AF4D7EEB9DAF517CD4AE6"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def run():
    handoff = read_json(P / "handoff-locks.json")
    delta = read_json(P / "precise-delta.json")
    locked = [{"path": P_REL + "/handoff-locks.json", "sha256": H_HASH}]
    locked += handoff["inputs"] + handoff["outputs"]
    input_checks = []
    for item in locked:
        path = ROOT / item["path"]
        actual = digest(path)
        input_checks.append({"path": item["path"], "sha256": actual,
                             "expected_sha256": item["sha256"],
                             "bytes": path.stat().st_size,
                             "matches": actual == item["sha256"]})

    additional = [
        "data/governance/schema.md",
        "data/governance/task-receipts.tsv",
        "data/research/sources.tsv",
        "data/nomenclature/discovery/r1-20261004-late-soul.producer.md",
        "data/nomenclature/discovery/r1-20261004-late-soul.counter-review.md",
        "data/nomenclature/discovery/r1-20261004-late-soul.adjudication.md",
        "data/nomenclature/discovery/r1-20261004-middle-positive-three.counter-review.md",
        "data/nomenclature/discovery/r1-20261004-middle-positive-three.adjudication.md",
    ]
    additional_locks = [{"path": name, "sha256": digest(ROOT / name),
                         "bytes": (ROOT / name).stat().st_size} for name in additional]
    upstream_expected = {
        "r1-20261004-late-soul.producer.md": "1562BEC180FB30232380129B46D6728CB81DADA50E211CFA91C992B9765842E2",
        "r1-20261004-late-soul.counter-review.md": "2F7449B7C56B0B2340414074FC5ED05D2D8B73D3F39D87441637297F8A2C0F5C",
        "r1-20261004-middle-positive-three.counter-review.md": "C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3",
        "r1-20261004-middle-positive-three.adjudication.md": "6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353",
    }
    chain_checks = [{"path": name, "expected_sha256": expected,
                     "actual_sha256": digest(ROOT / "data/nomenclature/discovery" / name),
                     "matches": digest(ROOT / "data/nomenclature/discovery" / name) == expected}
                    for name, expected in upstream_expected.items()]

    identities = []
    for directory, expected in [(P, P_ID), (JOB, C_ID)]:
        with (directory / "stdout.jsonl").open("rb") as stream:
            first_line = stream.readline()
        event = json.loads(first_line.decode("utf-8-sig"))
        identities.append({"path": (directory / "stdout.jsonl").relative_to(ROOT).as_posix(),
                           "record": "first line, thread.started", "event": event,
                           "first_line_sha256": hashlib.sha256(first_line).hexdigest().upper(),
                           "matches": event.get("type") == "thread.started" and
                           event.get("thread_id") == expected})

    source_ids = [f"SU-001844-P{i:04d}" for i in range(44, 58)]
    source_ids += [f"SU-001857-P{i:04d}" for i in range(13, 30)]
    selected = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            item = json.loads(line)
            if item["paragraph_id"] in source_ids:
                selected[item["paragraph_id"]] = item
    critical_lines = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig").splitlines()
    text_positions = {}
    wanted = {item["zh_critical"] for item in selected.values()}
    for line_number, line in enumerate(critical_lines, 1):
        if line in wanted:
            text_positions.setdefault(line, []).append(line_number)
    source_records = []
    p_excerpt = (P / "source-context.md").read_text(encoding="utf-8-sig")
    for anchor in source_ids:
        item = selected[anchor]
        text = item["zh_critical"]
        # The generated text has a one-line offset from source_line in these windows.
        line_number = item["source_line"] + 1
        matches = line_number in text_positions.get(text, [])
        source_records.append({"paragraph_id": anchor, "manifest_source_line": item["source_line"],
                               "critical_line_number": line_number,
                               "zh_critical": text, "critical_sha256": item["critical_sha256"],
                               "text_digest_matches_manifest": hashlib.sha256(text.encode("utf-8")).hexdigest().upper() == item["critical_sha256"],
                               "generated_text_matches": matches,
                               "producer_excerpt_contains_exact_record":
                               f"[{anchor} | source_line {item['source_line']}] {text}" in p_excerpt})
    continuous = []
    for lo, hi in [(0, 14), (14, 31)]:
        numbers = [s["critical_line_number"] for s in source_records[lo:hi]]
        continuous.append(numbers == list(range(numbers[0], numbers[0] + len(numbers))))

    table_cache = {}
    old_checks = []
    for index, change in enumerate(delta["exact_table_deltas"], 1):
        if change["path"] not in table_cache:
            table_cache[change["path"]] = rows(ROOT / change["path"])
        hits = [row for row in table_cache[change["path"]]
                if all(row[k] == v for k, v in change["key"].items())]
        old_checks.append({"delta_index": index, "path": change["path"], "key": change["key"],
                           "field": change["field"], "matched_rows": len(hits),
                           "old_matches": len(hits) == 1 and hits[0][change["field"]] == change["old"]})
    item_row = next(row for row in table_cache["data/nomenclature/items.tsv"] if row["item_id"] == "NOM-003122")
    claim_rows = [row for row in table_cache["data/nomenclature/chinese-origins.tsv"]
                  if row["claim_id"] in {"ZHOR-005113", "ZHOR-011502"}]
    dossier_rows = [row for row in rows(ROOT / "data/nomenclature/dossiers.tsv") if row["item_id"] == "NOM-003122"]
    source_rows = [row for row in rows(ROOT / "data/research/sources.tsv")
                   if row["source_id"] in {"SRC-LOCAL-CRITICAL", "SRC-M2-L499A-035"}]
    old_receipts = {"RCP-20260828-0877", "RCP-20260828-0878", "RCP-20260828-0879"}
    receipt_hits = [row for row in rows(ROOT / "data/governance/task-receipts.tsv") if row["receipt_id"] in old_receipts]
    snapshot = read_json(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    projection = handoff["source_binding"]["chinese_projection"]
    prior = read_json(ROOT / "build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/handoff-locks.json")
    binding_ok = (snapshot["chinese_projection_sha256"] == projection ==
                  prior["source_binding"]["chinese_projection"] == delta["source_binding"]["chinese_projection"])

    all_mechanical = (all(x["matches"] for x in input_checks + identities + chain_checks)
                      and all(x["old_matches"] for x in old_checks)
                      and all(x["generated_text_matches"] and x["text_digest_matches_manifest"]
                              and x["producer_excerpt_contains_exact_record"] for x in source_records)
                      and all(continuous) and binding_ok)
    qa = {
        "artifact_type": "independent-counter-review-read-only-limited-qa",
        "counter_reviewer_task_id": C_ID, "producer_task_id": P_ID,
        "identity_distinct": C_ID != P_ID,
        "scope_id": "NOM-003122", "accepted": False,
        "locked_artifact_anchor_old_value_checks_pass": all_mechanical,
        "literary_recommendation": "targeted-rework; see counter-review.md and delta-review.json",
        "producer_references_checked": 17,
        "producer_handoff_separately_checked": True,
        "locked_inputs": input_checks, "additional_inputs": additional_locks,
        "necessary_dictionary_chain_locks": chain_checks, "identity_evidence": identities,
        "source_binding": handoff["source_binding"],
        "projection_binding_equal": binding_ok,
        "projection_independently_recomputed": False,
        "direct_read_paragraph_count": len(source_records),
        "contiguous_generated_text_windows": continuous,
        "exact_old_value_checks": old_checks,
        "current_item": item_row, "current_dossier": dossier_rows,
        "current_claims": claim_rows, "current_sources": source_rows,
        "old_receipt_lookup": {"path": "data/governance/task-receipts.tsv",
                               "requested_ids": sorted(old_receipts), "matched_rows": receipt_hits,
                               "disposition": "reported limitation; no historical receipt reconstruction or acceptance audit"},
        "exact_full_form_search": {"path": "build/zh-critical.txt", "needle": "鬼魂幻人之术",
                                    "occurrences": sum(line.count("鬼魂幻人之术") for line in critical_lines),
                                    "not_alias_or_all_usage_review": True},
        "external_visits_this_review": 0,
        "project_acceptance_validator_run": False, "tests_run": False,
        "limits": "Checks do not decide meaning, approve a future revision, rebuild projection, recertify legacy receipts, or accept M3."
    }
    source = {"artifact_type": "independently-read-local-source-windows",
              "counter_reviewer_task_id": C_ID,
              "local_read_date": "2026-10-07",
              "source_binding": handoff["source_binding"],
              "paragraph_count": len(source_records), "paragraphs": source_records,
              "scope_note": "31 continuous paragraphs independently read; whole-book exact-form search was mechanical, not a whole-book literary reread."}
    return qa, source


if __name__ == "__main__":
    qa, source = run()
    print(json.dumps({"limited_qa": qa, "source_reading": source}, ensure_ascii=False, indent=2))
