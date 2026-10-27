"""Bounded, local evidence extraction and read-only checks for this C job.

This is not a novel transformation, pipeline gate, or literary decision engine.
Only the two named files beside this script may be generated; frozen runs check only.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
P = ROOT / "build/cli-construction/m3-artifacts-minimum-chinese-local-20261007-cj/job-01"
P_LOCK = "E85D9B1087FC38291EABBF10865FEF11CC166816F00B27B2ED203EBE296F3F6F"
C_ID = "01a11680-b480-7fe3-8000-fed573583abf"
P_ID = "01a11647-6971-7e51-82f2-d95d7f4090d3"

# Exact windows displayed and read by this C. Endpoints exceeding a unit's last
# paragraph are recorded only as requested bounds, never as nonexistent evidence.
WINDOWS = [
    (20,1,4),(32,26,30),(52,19,25),(86,30,52),(87,1,20),(99,25,37),
    (167,43,48),(189,90,99),(191,112,118),(195,64,68),(203,50,57),
    (211,1,6),(211,26,31),(211,70,77),
    (279,55,58),(283,5,17),(311,30,36),(312,27,33),(314,48,54),
    (369,1,68),(370,1,20),(371,13,17),(372,18,22),(373,35,55),
    (374,35,40),(404,1,7),(405,12,26),
    (608,8,16),(608,45,56),(610,1,36),(610,52,56),(611,1,12),
    (622,11,18),(631,1,14),(729,19,24),(772,25,37),(780,64,77),
    (872,20,34),(1107,22,33),(1164,38,49),(1249,27,33),
    (1291,1,25),(1305,1,11),
    (1688,40,58),(1689,1,27),(1690,1,13),(1690,24,27),
    (1792,34,42),(1907,12,28),
]
NAVIGATIONS = [
    {"units": [1684,1685,1686,1687,1688], "terms": ["魂魔","幻","祭坛","九层"]},
    {"units": [1689,1690,1691], "terms": ["魂魔","幻","祭坛","九层"]},
    {"units": [729,1792], "terms": ["傀儡","木人","木头"]},
]

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def lock(path):
    b = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(b), "bytes": len(b)}

def rows(name, key):
    with (ROOT / "data/nomenclature" / name).open(encoding="utf-8-sig", newline="") as f:
        return {x[key]: x for x in csv.DictReader(f, delimiter="\t")}

def main():
    args = argparse.ArgumentParser()
    args.add_argument("--check", action="store_true")
    opt = args.parse_args()
    assert sha((P / "handoff-locks.json").read_bytes()) == P_LOCK
    ph = readj(P / "handoff-locks.json")
    prop = readj(P / "proposed-local-repair.json")
    pscope = readj(P / "source-read-scope.json")
    identities = []
    for folder, expected in [(JOB,C_ID),(P,P_ID)]:
        with (folder / "stdout.jsonl").open(encoding="utf-8-sig") as f:
            first = json.loads(next(f))
        assert first == {"type":"thread.started", "thread_id":expected}
        identities.append({"path":(folder / "stdout.jsonl").relative_to(ROOT).as_posix(),
                           "line":1, "event":first})
    assert C_ID != P_ID
    checked = []
    for x in ph["input_locks"] + ph["locked_review_chain_inputs"] + [ph["accepted_successor_check"]]:
        actual = lock(ROOT / x["path"])
        assert actual["sha256"] == x["sha256"], x["path"]
        if "bytes" in x:
            assert actual["bytes"] == x["bytes"], x["path"]
        checked.append(actual)
    for x in ph["outputs"]:
        actual = lock(P / x["path"])
        assert actual["sha256"] == x["sha256"] and actual["bytes"] == x["bytes"]
        checked.append(actual)
    checked.append(lock(P / "handoff-locks.json"))
    snapshot = readj(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    assert snapshot["chinese_projection_sha256"] == ph["fixed_chinese_projection_sha256"]
    items = rows("items.tsv", "item_id")
    forms = rows("forms.tsv", "form_id")
    claims = rows("chinese-origins.tsv", "claim_id")
    assert len(prop["item_note_changes"]) == 12
    assert len(prop["m3_local_use_attachments"]) == 7
    for x in prop["item_note_changes"]:
        assert x["field"] == "notes"
        assert items[x["item_id"]]["notes"] == x["old_value"], x["item_id"]
    p_anchors = {}
    for g in pscope["groups"]:
        for a in g["anchors"]:
            if a["paragraph_id"] in p_anchors:
                assert a == p_anchors[a["paragraph_id"]]
            p_anchors[a["paragraph_id"]] = a
    assert all(a in p_anchors for x in prop["item_note_changes"] for a in x["basis"])
    excerpts, navigation = [], []
    windows = [{"source_unit_id":f"SU-{u:06d}", "first":a, "last":b, "anchors":[]} for u,a,b in WINDOWS]
    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig")
    critical_lines = set(critical.splitlines())
    matched_p = set()
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as f:
        for line in f:
            x = json.loads(line)
            u, n = int(x["source_unit_id"][3:]), x["ordinal"]
            in_windows = [i for i,(su,lo,hi) in enumerate(WINDOWS) if u == su and lo <= n <= hi]
            is_nav = any(u in q["units"] and any(t in x["zh_critical"] for t in q["terms"]) for q in NAVIGATIONS)
            if x["paragraph_id"] in p_anchors:
                a = p_anchors[x["paragraph_id"]]
                assert a["text"] == x["zh_critical"]
                assert a["critical_sha256"] == x["critical_sha256"]
                matched_p.add(x["paragraph_id"])
            if in_windows or is_nav or x["paragraph_id"] in p_anchors:
                assert sha(x["zh_critical"].encode("utf-8")) == x["critical_sha256"]
                assert x["zh_critical"] in critical_lines
                record = {"paragraph_id":x["paragraph_id"], "critical_sha256":x["critical_sha256"],
                          "text":x["zh_critical"], "read_kind":"continuous-window" if in_windows else
                          "producer-anchor-verified-against-source" if x["paragraph_id"] in p_anchors else "navigation-hit-read-only"}
                excerpts.append(record)
                if is_nav and not in_windows:
                    navigation.append(x["paragraph_id"])
                for i in in_windows:
                    windows[i]["anchors"].append(x["paragraph_id"])
    assert matched_p == set(p_anchors)
    actual_ids = {a["paragraph_id"] for a in excerpts}
    assert all(x["anchor"] in actual_ids for x in prop["m3_local_use_attachments"])
    for w in windows:
        assert len(w["anchors"]) == w["last"] - w["first"] + 1, w
    scope = {"schema_version":1, "artifact_type":"independent-counter-review-source-read-scope",
             "counter_reviewer_task_id":C_ID, "producer_task_id":P_ID,
             "critical_text":ph["input_locks"][0], "paragraph_manifest":ph["input_locks"][-1],
             "producer_scope_sha256":sha((P / "source-read-scope.json").read_bytes()),
             "producer_groups_read":len(pscope["groups"]), "producer_unique_anchors_read":len(p_anchors),
             "continuous_windows":windows, "navigation_specifications":NAVIGATIONS,
             "navigation_hits_outside_windows":navigation,
             "unique_paragraphs_displayed_and_read":len(excerpts),
             "continuous_window_paragraphs":sum(len(w["anchors"]) for w in windows),
             "full_book_read":False, "full_316_package_reread":False,
             "reading_limit":"Navigation hits outside windows were displayed and read as individual paragraphs, not as whole chapters. Parsing the manifest and checking hashes is mechanical access, not literary reading. The reviewer supplied windows after actual displayed reads.",
             "paragraphs":excerpts}
    report = {"schema_version":1, "artifact_type":"bounded-read-only-counter-review-qa",
              "counter_reviewer_task_id":C_ID, "producer_task_id":P_ID,
              "identities":identities, "locked_inputs_checked":checked,
              "snapshot_projection_binding":snapshot["chinese_projection_sha256"],
              "projection_recomputed":False,
              "checks":{"producer_handoff_hash":True,"all_input_and_p_output_hashes":True,
                        "identities_distinct":True,"exact_12_old_values":True,
                        "all_147_producer_anchors_match_manifest_and_critical":len(matched_p)==147,
                        "all_note_basis_and_7_attachments_locate":True,
                        "source_excerpt_hashes":True,"continuous_windows_complete":True},
              "nonchange_rows":{x["item_id"]:(forms if x["item_id"].startswith("FORM") else items)[x["item_id"]] for x in prop["explicit_non_changes"]},
              "frozen_claim_rows":{x["claim_id"]:claims[x["claim_id"]] for x in prop["m2_claim_support_supplements"]},
              "no_new_external_access":True,
              "limitations":"This checks identity, bytes, anchors and old values only. Literary findings, applicability and dispositions are in review.md and delta-dispositions.json. F0CA is checked as the D82B snapshot binding, not newly recomputed or accepted."}
    if opt.check:
        assert readj(JOB / "source-read-scope.json") == scope
        assert readj(JOB / "qa-bounded.json") == report
        d = readj(JOB / "delta-dispositions.json")
        assert len(d["item_note_reviews"]) == 12 and len(d["attachment_reviews"]) == 7
        for i, x in enumerate(d["item_note_reviews"]):
            assert x["reviewed_delta"] == prop["item_note_changes"][i]
        for i, x in enumerate(d["attachment_reviews"]):
            assert x["reviewed_attachment"] == prop["m3_local_use_attachments"][i]
        print(json.dumps({"result":"bounded-checks-pass", "producer_anchors":len(matched_p), "reviewer_unique_paragraphs":len(excerpts), "continuous_paragraphs":scope["continuous_window_paragraphs"]}, ensure_ascii=False))
    else:
        assert not (JOB / "handoff-locks.json").exists(), "Frozen bundle: no regeneration permitted"
        for filename, payload in [("source-read-scope.json",scope),("qa-bounded.json",report)]:
            (JOB / filename).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"producer_anchors_verified":len(matched_p), "unique_paragraphs":len(excerpts), "continuous_paragraphs":scope["continuous_window_paragraphs"], "navigation_only":len(navigation)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
