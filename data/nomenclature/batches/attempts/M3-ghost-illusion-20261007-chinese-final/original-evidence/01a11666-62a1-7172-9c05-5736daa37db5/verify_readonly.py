"""Bounded input-only checks. Default stdout is QA JSON; --source prints source JSON.

No repository or report files are written. Literary decisions are in counter-review.md.
"""
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
P = "build/cli-construction/m3-ghost-illusion-final-20261007-cp/job-01"
OLDP = "build/cli-construction/m3-ghost-illusion-chinese-local-20261007-ch/job-01"
OLDC = "build/cli-construction/m3-four-ready-local-counters-20261007-ci/job-04"
ADJ = "data/nomenclature/batches/attempts/M3-ghost-illusion-20261007-local-issues/adjudication.md"
EXPECTED_HANDOFF = "67FF2CF64FC7E4D3DB4C7F3919AF7451DEED76051593096225050C75B0AB3EF1"
EXPECTED_C = "01a11666-62a1-7172-9c05-5736daa37db5"
EXPECTED_P = "01a11654-9b74-7862-a388-eaaebf73705b"


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def artifact(path):
    b = (ROOT / path).read_bytes()
    return {"path": path, "sha256": sha(b), "bytes": len(b)}


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def identity(path):
    with (ROOT / path).open("rb") as f:
        line = f.readline()
    return {"path": path, "record": "first line only, thread.started",
            "event": json.loads(line), "first_line_sha256_including_lf": sha(line)}


def table_rows(path, key, values):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r[key] in values]
    assert len(rows) == len(values), (path, key, values)
    return {r[key]: r for r in rows}


def check_lock(path, expected):
    record = artifact(path)
    record["expected_sha256"] = expected
    record["matches"] = record["sha256"] == expected
    return record


def main():
    handoff = read_json(P + "/handoff-locks.json")
    delta = read_json(P + "/precise-delta.json")
    old_delta = read_json(OLDP + "/precise-delta.json")
    c_event = identity(JOB.relative_to(ROOT).as_posix() + "/stdout.jsonl")
    p_event = identity(P + "/stdout.jsonl")
    locks = [check_lock(P + "/handoff-locks.json", EXPECTED_HANDOFF)]
    locks += [check_lock(r["path"], r["sha256"]) for r in handoff["inputs"] + handoff["outputs"]]
    # Old P/C only: verify listed authored outputs, not recursive historical inputs.
    for prefix in (OLDP, OLDC):
        previous = read_json(prefix + "/handoff-locks.json")
        present = {r["path"] for r in locks}
        locks += [check_lock(r["path"], r["sha256"]) for r in previous["outputs"] if r["path"] not in present]

    snapshot = read_json("data/editorial/m2-chinese-nomenclature-snapshot.json")
    binding = delta["source_binding"]
    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig")
    lines = critical.splitlines()
    windows = [("SU-001844", 44, 57), ("SU-001857", 13, 29)]
    wanted = [f"{unit}-P{i:04d}" for unit, start, end in windows for i in range(start, end + 1)]
    records = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as f:
        for line in f:
            if any(w in line for w in ('"SU-001844"', '"SU-001857"')):
                r = json.loads(line)
                if r["paragraph_id"] in wanted:
                    records[r["paragraph_id"]] = r
    assert set(records) == set(wanted)
    source = []
    windows_checked = []
    for unit, start, end in windows:
        ids = [f"{unit}-P{i:04d}" for i in range(start, end + 1)]
        texts = [records[i]["zh_critical"] for i in ids]
        starts = [i for i, value in enumerate(lines) if value == texts[0]]
        matches = [i for i in starts if lines[i:i + len(texts)] == texts]
        assert len(matches) == 1, (unit, matches)
        first = matches[0]
        windows_checked.append({"range": f"{ids[0]}—P{end:04d}", "paragraph_count": len(ids),
                                "exact_consecutive_generated_lines_match": True,
                                "generated_line_start": first + 1, "generated_line_end": first + len(ids)})
        for offset, pid in enumerate(ids):
            r = records[pid]
            t = lines[first + offset]
            source.append({"paragraph_id": pid, "source_line": r["source_line"],
                           "generated_critical_line": first + offset + 1,
                           "zh_critical": t, "critical_sha256": sha(t.encode("utf-8")),
                           "manifest_text_hash_matches": sha(t.encode("utf-8")) == r["critical_sha256"]})

    p_source = (ROOT / P / "source-context.md").read_text(encoding="utf-8-sig")
    item = table_rows("data/nomenclature/items.tsv", "item_id", {"NOM-003122"})["NOM-003122"]
    claims = table_rows("data/nomenclature/chinese-origins.tsv", "claim_id", {"ZHOR-005113", "ZHOR-011502"})
    dossier = table_rows("data/nomenclature/dossiers.tsv", "dossier_id", {"DOS-006077"})["DOS-006077"]
    sources = table_rows("data/research/sources.tsv", "source_id", {"SRC-LOCAL-CRITICAL", "SRC-M2-L499A-035"})
    actual_rows = {"data/nomenclature/items.tsv": item, "data/nomenclature/chinese-origins.tsv": claims["ZHOR-005113"]}
    candidate = delta["final_candidate_payload"]
    checks = []
    for index, d in enumerate(delta["exact_table_deltas"], 1):
        payload = candidate["item_row"] if d["path"].endswith("/items.tsv") else candidate["claim_row"]
        checks.append({"successor_delta_index": index, "field": d["field"],
                       "current_old_value_matches": actual_rows[d["path"]][d["field"]] == d["old"],
                       "complete_payload_new_value_matches": payload[d["field"]] == d["new"]})
    expected_item = dict(item)
    expected_claim = dict(claims["ZHOR-005113"])
    for d in delta["exact_table_deltas"]:
        row = expected_item if d["path"].endswith("/items.tsv") else expected_claim
        row[d["field"]] = d["new"]
    old_to_new = []
    for index, d in enumerate(old_delta["exact_table_deltas"], 1):
        matching = [(i, n) for i, n in enumerate(delta["exact_table_deltas"], 1)
                    if (n["path"], n["key"], n["field"]) == (d["path"], d["key"], d["field"])]
        old_to_new.append({"old_delta_index": index, "field": d["field"],
                           "successor_delta_index": matching[0][0] if matching else None,
                           "relation": "removed-retain-original" if not matching else
                           "new-value-identical" if matching[0][1]["new"] == d["new"] else "new-value-revised"})

    fields = delta["proposed_m3_fields"]
    p17_carriers = {"proposed_m3_fields.delimitation": fields["delimitation"],
                    "item.notes": candidate["item_row"]["notes"],
                    "claim.claim_text": candidate["claim_row"]["claim_text"],
                    "claim.evidence_excerpt_or_fact": candidate["claim_row"]["evidence_excerpt_or_fact"]}
    p29_carriers = {"proposed_m3_fields.novel_sense": fields["novel_sense"],
                    **{k: v for k, v in p17_carriers.items() if k != "proposed_m3_fields.delimitation"}}
    carrier_checks = {
        "p17_tokens_by_carrier": {k: all(t in v for t in ("许德才", "行动", "心神", "思维")) for k, v in p17_carriers.items()},
        "p29_simultaneity_by_carrier": {k: "与此同时" in v for k, v in p29_carriers.items()},
        "old_overbroad_delimitation_absent": all(t not in json.dumps(delta, ensure_ascii=False)
                                                for t in ("按身体限制记述", "属于身体限制叙述")),
        "note_morphology_and_delimitation_exactly_embedded": fields["morphology"] in candidate["item_row"]["notes"] and fields["delimitation"] in candidate["item_row"]["notes"],
    }
    # Token presence is a reproducibility aid, not a literary voice/causality decision.
    formal_preservation = {
        "ZHOR_005113_accessed_at": claims["ZHOR-005113"]["accessed_at"],
        "candidate_accessed_at": candidate["claim_row"]["accessed_at"],
        "accessed_at_delta_absent": all(d["field"] != "accessed_at" for d in delta["exact_table_deltas"]),
        "current_status": claims["ZHOR-005113"]["status"],
        "current_evidence_receipt_id": claims["ZHOR-005113"]["evidence_receipt_id"],
        "candidate_status_receipt_only_flags": all(d.get("candidate_only") and d.get("formal_old_record_unchanged")
                                                    for d in delta["exact_table_deltas"] if d["field"] in ("status", "evidence_receipt_id")),
        "ZHOR_011502_accessed_at": claims["ZHOR-011502"]["accessed_at"],
        "DOS_006077_stage": dossier["stage"], "DOS_006077_status": dossier["status"],
        "no_011502_or_dossier_delta": all(d["key"] not in ({"claim_id": "ZHOR-011502"}, {"dossier_id": "DOS-006077"}) for d in delta["exact_table_deltas"]),
    }
    passed = (all(r["matches"] for r in locks)
              and p_event["event"] == {"type": "thread.started", "thread_id": EXPECTED_P}
              and c_event["event"] == {"type": "thread.started", "thread_id": EXPECTED_C}
              and EXPECTED_C != EXPECTED_P
              and all(r["manifest_text_hash_matches"] for r in source)
              and all(r["zh_critical"] in p_source for r in source)
              and all(r["current_old_value_matches"] and r["complete_payload_new_value_matches"] for r in checks)
              and candidate["item_row"] == expected_item and candidate["claim_row"] == expected_claim
              and candidate["proposed_m3_fields"] == fields
              and snapshot["source_critical_sha256"] == binding["critical"]
              and snapshot["chinese_projection_sha256"] == binding["chinese_projection"]
              and formal_preservation["ZHOR_005113_accessed_at"] == formal_preservation["candidate_accessed_at"] == "2026-08-28"
              and formal_preservation["current_status"] == "supported"
              and formal_preservation["current_evidence_receipt_id"] == "RCP-20260828-0877"
              and formal_preservation["ZHOR_011502_accessed_at"] == "2026-10-04"
              and formal_preservation["DOS_006077_stage"] == "M2"
              and formal_preservation["DOS_006077_status"] == "accepted"
              and all(carrier_checks["p17_tokens_by_carrier"].values())
              and all(carrier_checks["p29_simultaneity_by_carrier"].values())
              and carrier_checks["old_overbroad_delimitation_absent"]
              and carrier_checks["note_morphology_and_delimitation_exactly_embedded"]
              and formal_preservation["accessed_at_delta_absent"]
              and formal_preservation["candidate_status_receipt_only_flags"]
              and formal_preservation["no_011502_or_dossier_delta"])
    qa = {"artifact_type": "bounded-read-only-independent-counter-qa", "stage": "M3", "scope_id": "NOM-003122",
          "counter_reviewer_task_id": EXPECTED_C, "producer_task_id": EXPECTED_P,
          "identity_evidence": [c_event, p_event], "identity_distinct": EXPECTED_C != EXPECTED_P,
          "source_binding": binding, "locked_input_checks": locks,
          "additional_current_input_hashes": [artifact("data/research/sources.tsv"), artifact("data/governance/schema.md")],
          "source_windows": windows_checked, "source_paragraph_count": len(source),
          "source_context_all_paragraphs_match": all(r["zh_critical"] in p_source for r in source),
          "exact_form_search": {"term": "鬼魂幻人之术", "critical_text_occurrences": critical.count("鬼魂幻人之术"),
                                "scope_limit": "完整字串机械计数，不是全书别称、短称或术系共指穷尽复审。"},
          "delta_checks": checks, "old_seven_field_to_successor_mapping": old_to_new,
          "complete_candidate_item_matches_current_plus_exact_deltas": candidate["item_row"] == expected_item,
          "complete_candidate_claim_matches_current_plus_exact_deltas": candidate["claim_row"] == expected_claim,
          "complete_candidate_m3_fields_match": candidate["proposed_m3_fields"] == fields,
          "carrier_checks_mechanical_only": carrier_checks,
          "formal_record_preservation": formal_preservation,
          "current_read_rows": {"item": item, "claims": claims, "dossier": dossier, "sources": sources},
          "all_bounded_mechanical_checks_pass": passed,
          "projection_verification": "D82B绑定与锁定P/旧链F0CA相符；不另重算全projection。",
          "external_visits": 0, "formal_writes": 0, "receipt_lookup_or_recovery": False,
          "project_acceptance_validation_run": False, "tests_run": False,
          "limits": "只读锁、首身份事件、连续锚/字节、旧值和候选一致性；声源、因果、施受、并行和义界由可读C判断。不是A或accepted，不预签未来字节。"}
    reading = {"artifact_type": "independent-continuous-source-reading", "counter_reviewer_task_id": EXPECTED_C,
               "stage": "M3", "scope_id": "NOM-003122", "local_read_date": "2026-10-07",
               "source_binding": binding, "windows": windows_checked, "paragraph_count": len(source),
               "extraction": "从正式段落清单取稳定ID；在B571生成读本找到每窗唯一且逐行连续相等的全文块，以下文字取自该读本。",
               "source_line_note": "source_line来自清单；generated_critical_line为本次读本实测行号，两者不混同。",
               "paragraphs": source, "external_visits": 0, "original_access_dates_overwritten": False,
               "literary_reasoning": "counter-review.md；本文件只承载本轮实读原文，不冒称全书复审。"}
    print(json.dumps(reading if "--source" in sys.argv else qa, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
