from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


JOB = Path(__file__).resolve().parents[1]
REPO = JOB.parents[3]
FROZEN = REPO / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate"
REPRO = JOB / "candidate-reproduction-01"
OUT = JOB / "build"
TASK_ID = "01a12995-0033-79f0-908c-11f7f7f5b094"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def sha(path: Path) -> str:
    return digest(path.read_bytes())


def jread(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def jlread(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def must(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def verify_lock(root: Path, rows: list[dict]) -> list[dict]:
    root = root.resolve()
    result = []
    for row in rows:
        path = (root / row["path"]).resolve()
        path.relative_to(root)
        raw = path.read_bytes()
        result.append({"path": row["path"], "sha256": digest(raw), "bytes": len(raw),
                       "matches_sha256": digest(raw) == row["sha256"],
                       "matches_bytes": len(raw) == row["bytes"]})
    return result


def para_id(unit: int, ordinal: int) -> str:
    return f"SU-{unit:06d}-P{ordinal:04d}"


def main() -> None:
    first_event = json.loads((JOB / "stdout.jsonl").open(encoding="utf-8").readline())
    must(first_event.get("type") == "thread.started" and first_event.get("thread_id") == TASK_ID,
         "first thread.started does not match this verifier")

    frozen_lock = jread(FROZEN / "handoff-locks.json")
    frozen_inputs = verify_lock(REPO, frozen_lock["inputs"])
    frozen_outputs = verify_lock(FROZEN, frozen_lock["outputs"])
    prep = REPO / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/prepare_source_candidate.py"
    must(sha(prep) == frozen_lock["preparer_script"]["sha256"], "frozen preparer hash mismatch")
    must(all(x["matches_sha256"] and x["matches_bytes"] for x in frozen_inputs + frozen_outputs),
         "a frozen input/output lock mismatch was found")
    must(sha(FROZEN / "delivery.md") == "84021AB1867C2E3480BF387232A1F7B8BD60A20DCDAEFBEBCE139A775942D8B7",
         "delivery.md hash changed")
    must(sha(FROZEN / "handoff-locks.json") == "18587319442054AEBC3B63510798B91E9FCA5E974217B28032966409533CBA5E",
         "frozen handoff-locks.json hash changed")

    repro_lock = jread(REPRO / "handoff-locks.json")
    repro_inputs = verify_lock(REPO, repro_lock["inputs"])
    repro_outputs = verify_lock(REPRO, repro_lock["outputs"])
    must(repro_lock.get("task_id") == TASK_ID, "reproduction identity mismatch")
    must(all(x["matches_sha256"] and x["matches_bytes"] for x in repro_inputs + repro_outputs),
         "a reproduced input/output lock mismatch was found")
    core_paths = [
        "candidate-patches.json", "candidate-patch-additions.json", "source-patch-lineage.json",
        "source-version-impact.json", "non-source-dispositions.json",
        "candidate-build/zh-critical.txt", "candidate-build/manifests/paragraphs.jsonl",
        "candidate-build/manifests/source-units.jsonl", "candidate-build/manifests/paratext.jsonl",
        "candidate-build/manifests/patch-log.jsonl", "candidate-build/manifests/volumes.jsonl",
    ]
    core_replay = []
    for rel in core_paths:
        same = (FROZEN / rel).read_bytes() == (REPRO / rel).read_bytes()
        core_replay.append({"path": rel, "frozen_sha256": sha(FROZEN / rel),
                            "reproduced_sha256": sha(REPRO / rel), "byte_identical": same})
    must(all(x["byte_identical"] for x in core_replay), "core replay differs from frozen bytes")

    # Independently rebuild the current base and successor with the standard pipeline functions.
    pipeline_path = REPO / "scripts/novel_pipeline.py"
    sys.path.insert(0, str(REPO))
    spec = importlib.util.spec_from_file_location("novel_pipeline_verification", pipeline_path)
    pipeline = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pipeline
    spec.loader.exec_module(pipeline)
    pipeline.ROOT = REPRO / "pipeline-root"
    base_config = jread(REPRO / "candidate-project.json")
    base_config["patches_path"] = "../baseline-patches.json"
    candidate_config = jread(REPRO / "candidate-project.json")

    def build(config: dict, expected_hash: str) -> dict:
        pipeline.validate_baseline_manifest(config)
        ledger = jread((pipeline.ROOT / config["patches_path"]).resolve())
        pipeline.validate_patch_ledger(ledger, config)
        raw, source_text, original_lines, stats = pipeline.read_and_validate_baseline(config)
        records, patch_log = pipeline.apply_patches(original_lines, config)
        critical = ("\r\n".join(record.text for record in records) + "\r\n").encode("utf-8")
        must(digest(critical) == expected_hash, "standard pipeline critical hash mismatch")
        corpus = pipeline.segment_corpus(records, original_lines, config)
        return {"raw": raw, "source_text": source_text, "original_lines": original_lines,
                "stats": stats, "records": records, "patch_log": patch_log,
                "critical": critical, "corpus": corpus}

    base = build(base_config, "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0")
    candidate = build(candidate_config, "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A")
    must(base["critical"] == (REPO / "build/zh-critical.txt").read_bytes(), "current critical byte mismatch")
    must(candidate["critical"] == (FROZEN / "candidate-build/zh-critical.txt").read_bytes(),
         "candidate critical byte mismatch")

    base_paras = [dataclasses.asdict(x) for x in base["corpus"].paragraphs]
    base_units = [dataclasses.asdict(x) for x in base["corpus"].units]
    cand_paras = [dataclasses.asdict(x) for x in candidate["corpus"].paragraphs]
    cand_units = [dataclasses.asdict(x) for x in candidate["corpus"].units]
    official_paras = jlread(REPO / "build/manifests/paragraphs.jsonl")
    official_units = jlread(REPO / "build/manifests/source-units.jsonl")
    must(len(base_paras) == len(official_paras) == 120697, "paragraph count mismatch")
    must(len(base_units) == len(official_units) == 2079, "source-unit count mismatch")
    must(all(a == b for a, b in zip(official_paras, base_paras)),
         "current official paragraph manifest differs from standard rebuild")
    must([r["source_unit_id"] for r in official_units] == [r["source_unit_id"] for r in base_units],
         "current source-unit IDs/order differ")
    unit_diffs = []
    for index, (old, new) in enumerate(zip(official_units, base_units), 1):
        fields = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if fields:
            unit_diffs.append({"row": index, "record_id": old["source_unit_id"], "fields": fields,
                               "existing_values": {k: old.get(k) for k in fields},
                               "pipeline_values": {k: new.get(k) for k in fields}})
    must([(x["row"], x["record_id"], x["fields"]) for x in unit_diffs] == [
        (169, "SU-000169", ["critical_sha256"]),
        (289, "SU-000289", ["critical_sha256"]),
        (298, "SU-000298", ["critical_sha256"])],
        "current source-unit differences exceed the three derived hash fields")

    frozen_paras = jlread(FROZEN / "candidate-build/manifests/paragraphs.jsonl")
    frozen_units = jlread(FROZEN / "candidate-build/manifests/source-units.jsonl")
    must(len(frozen_paras) == len(cand_paras) and all(a == b for a, b in zip(frozen_paras, cand_paras)),
         "candidate paragraph manifest differs from standard rebuild")
    must(len(frozen_units) == len(cand_units) and all(a == b for a, b in zip(frozen_units, cand_units)),
         "candidate source-unit manifest differs from standard rebuild")
    must([x["paragraph_id"] for x in base_paras] == [x["paragraph_id"] for x in cand_paras],
         "candidate paragraph IDs/order changed")
    must([x["source_unit_id"] for x in base_units] == [x["source_unit_id"] for x in cand_units],
         "candidate source-unit IDs/order changed")
    must(base["corpus"].coverage["structure_signature_sha256"] ==
         candidate["corpus"].coverage["structure_signature_sha256"], "structure signature changed")
    must(base["corpus"].coverage["topology_signature_sha256"] ==
         candidate["corpus"].coverage["topology_signature_sha256"], "chapter topology changed")
    must(len(base["original_lines"]) == 126983, "baseline physical line count mismatch")
    must(len(base["records"]) == len(candidate["records"]) ==
         (REPO / "build/zh-critical.txt").read_bytes().count(b"\r\n"),
         "current/candidate critical physical record count changed")
    inherited_line_events = {"PATCH-STRUCT-0001": 2, "PATCH-TERM-0001": 2, "PATCH-STRUCT-0003": 0}
    base_log = {x["patch_id"]: x for x in base["patch_log"]}
    must(all(base_log[pid]["output_records"] == count for pid, count in inherited_line_events.items()),
         "inherited current line split/deletion events differ")
    must(len(base["records"]) - len(base["original_lines"]) ==
         sum(count - 1 for count in inherited_line_events.values()) == 1,
         "current critical line-count delta is not explained by its three inherited line events")

    lineage = jread(FROZEN / "source-patch-lineage.json")["patches"]
    additions = jread(FROZEN / "candidate-patch-additions.json")["patches"]
    add_by_id = {x["patch_id"]: x for x in additions}
    base_ledger = jread(FROZEN / "baseline-patches.json")
    candidate_ledger = jread(FROZEN / "candidate-patches.json")
    must(len(lineage) == len(additions) == 30, "expected 30 new source patches")
    must(len({x["patch_id"] for x in lineage}) == 30, "duplicate patch IDs")
    must(len({x["baseline_source_line"] for x in lineage}) == 30, "patches overlap on physical lines")
    must(candidate_ledger["patches"][:len(base_ledger["patches"])] == base_ledger["patches"],
         "original patch records not preserved")
    must(candidate_ledger["patches"][len(base_ledger["patches"]):] == additions,
         "candidate patch additions differ from appended bytes")

    base_lines = {r.source_line: r.text for r in base["records"]}
    cand_lines = {r.source_line: r.text for r in candidate["records"]}
    changed_positions = [i for i, (old, new) in enumerate(zip(base["records"], candidate["records"]))
                         if old.text != new.text]
    changed_lines = [base["records"][i].source_line for i in changed_positions]
    must(len(base["records"]) == len(candidate["records"]) and
         [(r.source_line, r.split_part) for r in base["records"]] ==
         [(r.source_line, r.split_part) for r in candidate["records"]],
         "current/candidate physical record mapping changed")
    must(set(changed_lines) == {x["baseline_source_line"] for x in lineage} and len(changed_lines) == 30,
         "critical changed lines differ from the 30 adopted anchors")
    applied_new = {x["patch_id"]: x for x in candidate["patch_log"]}
    must(all(applied_new[x["patch_id"]]["output_records"] == 1 for x in lineage),
         "a candidate source patch changed output record count")
    critical_positions = {}
    for index, record in enumerate(candidate["records"], start=1):
        critical_positions.setdefault(record.source_line, []).append(index)
    base_para = {x["paragraph_id"]: x for x in base_paras}
    cand_para = {x["paragraph_id"]: x for x in cand_paras}
    base_unit = {x["source_unit_id"]: x for x in base_units}
    cand_unit = {x["source_unit_id"]: x for x in cand_units}
    diff_rows = []
    for x in lineage:
        pid, pkg, patch = x["patch_id"], x["package"], x["candidate_patch_record"]
        line, para, unit = int(x["baseline_source_line"]), x["stable_paragraph_id"], x["stable_source_unit_id"]
        must(add_by_id[pid] == patch and patch["status"] == "approved" and
             x["formal_installation"] is False, "candidate patch identity/status mismatch: " + pid)
        must(x["baseline_sha256"] == "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
             "patch baseline mismatch: " + pid)
        old_base, old, new = base["original_lines"][line - 1], base_lines[line], cand_lines[line]
        must(len(critical_positions.get(line, [])) == 1, "candidate anchor is not one physical output record: " + pid)
        must(old_base == x["full_baseline_line"] == old == x["old_critical_line"],
             "baseline/current old line mismatch: " + pid)
        must(new == x["new_critical_line"], "candidate new line mismatch: " + pid)
        for text, key in ((old_base, "full_baseline_line_sha256_utf8_without_eol"),
                          (old, "old_critical_line_sha256_utf8_without_eol"),
                          (new, "new_critical_line_sha256_utf8_without_eol")):
            must(digest(text.encode("utf-8")) == x[key], "exact line hash mismatch: " + pid)
        kind, expected, replacement = patch["kind"], patch["expected"], patch["replacement"]
        if kind == "replace_line":
            must(old == expected and old_base.count(expected) == 1, "replace_line anchor/count mismatch: " + pid)
            must(isinstance(replacement, list) and len(replacement) == 1 and new == replacement[0],
                 "replace_line replacement mismatch: " + pid)
            occurrences = 1
        elif kind == "replace_text":
            occurrences = old.count(expected)
            must(occurrences == patch["expected_occurrences"] == x["expected_occurrences"],
                 "replace_text expected occurrence mismatch: " + pid)
            must(new == old.replace(expected, replacement), "replace_text output mismatch: " + pid)
        else:
            raise AssertionError("unsupported patch kind: " + pid)
        must(patch["reason"] == x["adjudicated_reason_used"], "candidate reason linkage mismatch: " + pid)
        must(para in base_para and para in cand_para and
             base_para[para]["source_line"] == cand_para[para]["source_line"] == line and
             base_para[para]["source_unit_id"] == cand_para[para]["source_unit_id"] == unit,
             "stable ID/line linkage mismatch: " + pid)
        must(base_para[para]["critical_sha256"] == x["old_paragraph_sha256"] and
             cand_para[para]["critical_sha256"] == x["new_paragraph_sha256"] and
             base_unit[unit]["critical_sha256"] == x["old_source_unit_critical_sha256"] and
             cand_unit[unit]["critical_sha256"] == x["new_source_unit_critical_sha256"],
             "paragraph/source-unit hash linkage mismatch: " + pid)
        must(pid in cand_para[para]["patch_ids"], "applied patch ID missing from paragraph: " + pid)

        proposal_doc = jread(REPO / x["proposal_path"])
        if pkg in {"measures", "persons", "species", "organizations"}:
            rows = [r for r in proposal_doc.get("patches", []) if r.get("patch_id") == pid]
            must(len(rows) == 1 and rows[0] == x["original_producer_proposal_record"],
                 "actual P payload differs from lineage: " + pid)
            raw_p = rows[0]
            must(raw_p["source_line"] == line and raw_p["expected"] == expected and
                 raw_p["replacement"] == replacement and
                 raw_p.get("expected_occurrences", 1 if kind == "replace_line" else None) ==
                 patch.get("expected_occurrences", 1 if kind == "replace_line" else None),
                 "actual P old/new/count differs: " + pid)
        elif pkg == "canglong-three":
            rows = [r for r in proposal_doc.get("proposals", []) if r.get("proposal_id") == pid]
            must(len(rows) == 1, "actual canglong P proposal missing: " + pid)
            raw_p = rows[0]
            must(raw_p["baseline_source_line"] == line and raw_p["old"] == expected and
                 raw_p["new"] == replacement and raw_p["expected_occurrences_in_anchor"] == patch["expected_occurrences"],
                 "actual canglong P old/new/count differs: " + pid)
        else:
            raw_p = proposal_doc.get("candidate_patch_record")
            must(raw_p == x["original_producer_proposal_record"] and raw_p["source_line"] == line and
                 raw_p["expected"] == expected and raw_p["replacement"] == replacement and
                 raw_p.get("expected_occurrences", 1 if kind == "replace_line" else None) ==
                 patch.get("expected_occurrences", 1 if kind == "replace_line" else None),
                 "actual special P payload differs: " + pid)
        anchor_text = (REPO / x["anchor_path"]).read_text(encoding="utf-8")
        must(para in anchor_text and x["full_baseline_line"] in anchor_text and str(line) in anchor_text,
             "actual P anchor lacks exact ID/line/text: " + pid)
        c_text = (REPO / x["counter_review_path"]).read_text(encoding="utf-8")
        a_text = (REPO / x["adjudication_path"]).read_text(encoding="utf-8")
        must(x["counter_task_id"] in c_text and para in c_text, "actual C identity/paragraph link missing: " + pid)
        must(all(t in a_text for t in (x["producer_task_id"], x["counter_task_id"], x["adjudicator_task_id"])) and
             str(line) in a_text, "actual A identity/source-line link missing: " + pid)
        must(len({x["producer_task_id"], x["counter_task_id"], x["adjudicator_task_id"], TASK_ID}) == 4,
             "P/C/A/mechanical IDs not distinct: " + pid)
        diff_rows.append({
            "package": pkg, "patch_id": pid, "issue_id": x["issue_id"], "kind": kind,
            "baseline_source_line": line, "source_unit_id": unit, "paragraph_id": para,
            "critical_physical_line": critical_positions[line][0],
            "expected_occurrences": occurrences, "expected_payload": expected,
            "replacement_payload": replacement, "baseline_full_line": old_base,
            "old_critical_line": old, "new_critical_line": new,
            "baseline_line_sha256": x["full_baseline_line_sha256_utf8_without_eol"],
            "old_line_sha256": x["old_critical_line_sha256_utf8_without_eol"],
            "new_line_sha256": x["new_critical_line_sha256_utf8_without_eol"],
            "old_paragraph_sha256": x["old_paragraph_sha256"],
            "new_paragraph_sha256": x["new_paragraph_sha256"],
            "old_source_unit_critical_sha256": x["old_source_unit_critical_sha256"],
            "new_source_unit_critical_sha256": x["new_source_unit_critical_sha256"],
            "old_source_unit_character_count": base_unit[unit].get("character_count"),
            "new_source_unit_character_count": cand_unit[unit].get("character_count"),
            "producer_task_id": x["producer_task_id"], "counter_task_id": x["counter_task_id"],
            "adjudicator_task_id": x["adjudicator_task_id"],
            "proposal_path": x["proposal_path"], "proposal_sha256": x["proposal_sha256"],
            "anchor_path": x["anchor_path"], "anchor_sha256": x["anchor_sha256"],
            "counter_review_path": x["counter_review_path"], "counter_review_sha256": x["counter_review_sha256"],
            "adjudication_path": x["adjudication_path"], "adjudication_sha256": x["adjudication_sha256"],
            "adjudicated_reason_used": x["adjudicated_reason_used"]})

    must(len({x["paragraph_id"] for x in diff_rows}) == 30 and
         len({x["source_unit_id"] for x in diff_rows}) == 29, "expected 30 paragraphs/29 source units")
    para_diffs = []
    for old, new in zip(base_paras, cand_paras):
        fields = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if fields:
            para_diffs.append({"paragraph_id": old["paragraph_id"], "fields": fields})
    unit_diffs_candidate = []
    for old, new in zip(base_units, cand_units):
        fields = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if fields:
            unit_diffs_candidate.append({"source_unit_id": old["source_unit_id"], "fields": fields,
                "old_character_count": old.get("character_count"),
                "new_character_count": new.get("character_count"),
                "old_critical_sha256": old.get("critical_sha256"),
                "new_critical_sha256": new.get("critical_sha256")})
    must({x["paragraph_id"] for x in para_diffs} == {x["paragraph_id"] for x in diff_rows} and
         all(set(x["fields"]) == {"critical_sha256", "patch_ids", "zh_critical"} for x in para_diffs),
         "candidate paragraph diff changed unexpected fields")
    must({x["source_unit_id"] for x in unit_diffs_candidate} == {x["source_unit_id"] for x in diff_rows} and
         all(x["fields"] == (["character_count", "critical_sha256"] if x["source_unit_id"] == "SU-001664"
                              else ["critical_sha256"]) for x in unit_diffs_candidate),
         "candidate source-unit diff changed unexpected fields")
    row1664 = next(x for x in unit_diffs_candidate if x["source_unit_id"] == "SU-001664")
    must(row1664["new_character_count"] - row1664["old_character_count"] == 2,
         "1664P52 character count delta differs from the two added characters")
    candidate_formal_diffs = []
    for index, (old, new) in enumerate(zip(official_units, cand_units), 1):
        fields = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if fields:
            candidate_formal_diffs.append({"row": index, "record_id": old["source_unit_id"], "fields": fields,
                "formal_values": {k: old.get(k) for k in fields},
                "candidate_values": {k: new.get(k) for k in fields}})
    must(len(candidate_formal_diffs) == 32, "candidate/formal manifest difference count mismatch")

    # Specific scope exclusions and bounded unresolved source faces.
    scopes = {
        "measure-1969P3": [para_id(1969, 3)],
        "person-506P2": [para_id(506, 2)],
        "species-798P36": [para_id(798, 36)],
        "species-Ji-Jiqiong-local-chain": [x["paragraph_id"] for x in base_paras if x["source_unit_id"] in
            {"SU-001098", "SU-001112", "SU-001114"}],
        "organization-R004": [*[para_id(83, n) for n in range(1, 9)], para_id(219, 62), para_id(221, 86)],
        "organization-R021": [para_id(1358, n) for n in range(11, 18)],
        "organization-R036": [para_id(1992, n) for n in range(17, 26)],
        "organization-R037": [para_id(1071, n) for n in range(40, 49)],
        "organization-R042": [para_id(1512, n) for n in (18, 22, 23, 25, 26, 33, 38, 39, 40, 41, 42)],
        "organization-R043": [para_id(1498, 18), para_id(1499, 42), para_id(1502, 19)],
        "organization-R044": [para_id(1195, 1), para_id(1509, 53)],
        "camp-1518-P30-out-of-scope": [para_id(1518, 30)],
        "camp-source-unit-1537-out-of-scope": [x["paragraph_id"] for x in base_paras if x["source_unit_id"] == "SU-001537"],
        "canglong-1253P16-retained": [para_id(1253, 16)],
    }
    scope_results = []
    for label, ids in scopes.items():
        must(ids and all(p in base_para and p in cand_para for p in ids), "missing source paragraph in scope " + label)
        must(all(base_para[p] == cand_para[p] for p in ids), "source face changed in bounded scope " + label)
        scope_results.append({"scope": label, "paragraph_count_checked": len(ids),
                              "paragraph_ids": ids, "candidate_identical_to_current": True})

    by_patch = {x["patch_id"]: x for x in diff_rows}
    p1103 = by_patch["PATCH-M3-PERSONS-ZH-20261007-BT-07"]
    must(p1103["old_critical_line"].count("青霜") == 2 and
         p1103["new_critical_line"] == p1103["old_critical_line"].replace("青霜", "青霖", 1) and
         p1103["new_critical_line"].count("青霜") == 1, "1103P26 did not change only first occurrence")
    p1664 = by_patch["PATCH-M3-PERSONS-ZH-20261007-BT-12"]
    must(p1664["old_critical_line"].replace("直奔烨寞。", "直奔烨寞之子。") == p1664["new_critical_line"],
         "1664P52 insertion position differs")
    org_fragments = {
        "PATCH-M3-ORG-ZH-001906-0028": ("宗族", "宗主"),
        "PATCH-M3-ORG-ZH-001911-0053": ("宗主", "老祖"),
        "PATCH-M3-ORG-ZH-001982-0026": ("悼亡祖", "悼亡族"),
        "PATCH-M3-ORG-ZH-002025-0016": ("古道一脉", "道古一脉"),
    }
    for pid, (old, new) in org_fragments.items():
        row = by_patch[pid]
        must(old in row["old_critical_line"] and new in row["new_critical_line"] and
             row["old_critical_line"].replace(old, new) == row["new_critical_line"],
             "organization exact fragment mismatch: " + pid)
    p670 = by_patch["PATCH-PROPOSED-SU-000670-P0055"]
    raw670 = lineage[[x["patch_id"] for x in lineage].index(p670["patch_id"])]
    must("SU-000666-P0052—P0054" in p670["adjudicated_reason_used"] and
         "SU-000667-P0001—P0006" in p670["adjudicated_reason_used"] and
         "SU-000667-P0052—P0006" not in p670["adjudicated_reason_used"] and
         "SU-000667-P0052—P0006" in raw670["original_producer_proposal_record"]["reason"],
         "670 corrected reason or preserved P locator mismatch")
    p1518 = by_patch["PATCH-M3-1518P10-BOUNDARY-0001"]
    must(p1518["baseline_source_line"] == 93501 and "界外之修" in p1518["old_critical_line"] and
         "界内之修" in p1518["new_critical_line"], "1518 patch exceeded P10 anchor")
    must(Path(candidate_config["source_path"]).name == "仙逆.txt" and
         "source-cleaning-log.md" not in candidate_config["source_path"],
         "cleaning log was configured as corpus text")
    for patch in additions:
        forbidden = [k for k in patch if any(word in k.casefold() for word in
                     ("note", "claim", "alias", "name", "form", "owner"))]
        must(not forbidden, "non-source field found in source patch: " + patch["patch_id"])

    patch_diff = {"schema_version": 1, "task_id": TASK_ID, "accepted": False,
                  "formal_installation": False, "patches": diff_rows}
    manifest_diff = {"schema_version": 1, "task_id": TASK_ID,
                     "formal_source_units_rewritten": False,
                     "formal_manifest_sha256": sha(REPO / "build/manifests/source-units.jsonl"),
                     "formal_and_rebuilt_rows_exact_match": False,
                     "difference_scope": "only derived critical_sha256 values; not full-match",
                     "formal_vs_current_pipeline_rebuild": unit_diffs,
                     "candidate_vs_formal_current_manifest_difference_count": len(candidate_formal_diffs),
                     "candidate_vs_formal_current_manifest": candidate_formal_diffs,
                     "pipeline_base_vs_candidate_changes": unit_diffs_candidate}
    (OUT / "patch-diff.json").write_text(json.dumps(patch_diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "source-unit-manifest-diff.json").write_text(json.dumps(manifest_diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    result = {
        "schema_version": 1, "task_id": TASK_ID,
        "identity_source": "job-01/stdout.jsonl first thread.started.thread_id",
        "role": "independent mechanical verification of frozen M3 Chinese-source candidate",
        "accepted": False, "formal_installation": False, "new_literary_adjudication": False,
        "candidate_delivery_sha256": sha(FROZEN / "delivery.md"),
        "candidate_handoff_locks_sha256": sha(FROZEN / "handoff-locks.json"),
        "candidate_hashes": {"patches": sha(FROZEN / "candidate-patches.json"),
          "critical": sha(FROZEN / "candidate-build/zh-critical.txt"),
          "paragraphs": sha(FROZEN / "candidate-build/manifests/paragraphs.jsonl"),
          "source_units": sha(FROZEN / "candidate-build/manifests/source-units.jsonl")},
        "frozen_lock_check_counts": {"inputs": len(frozen_inputs), "outputs": len(frozen_outputs), "mismatches": 0},
        "reproduction": {"root": "candidate-reproduction-01", "task_id": TASK_ID,
          "handoff_locks_sha256": sha(REPRO / "handoff-locks.json"),
          "verified_output_count": len(repro_outputs), "core_artifacts": core_replay,
          "metadata_byte_differences": [{"path": p, "frozen_sha256": sha(FROZEN / p),
            "reproduced_sha256": sha(REPRO / p)} for p in
            ("delivery.md", "read-only-verification.json", "handoff-locks.json")]},
        "standard_pipeline": {"current_critical_sha256": digest(base["critical"]),
          "candidate_critical_sha256": digest(candidate["critical"]),
          "physical_baseline_lines": len(base["original_lines"]),
          "physical_critical_lines": len(candidate["records"]), "paragraphs": len(cand_paras),
          "inherited_line_count_delta": {"net": len(base["records"]) - len(base["original_lines"]),
            "events": inherited_line_events},
          "source_units": len(cand_units), "current_official_source_unit_manifest_exact_match": False,
          "current_source_unit_manifest_differences": unit_diffs,
          "candidate_vs_formal_current_manifest_differences": candidate_formal_diffs,
          "pipeline_base_vs_candidate_source_unit_differences": unit_diffs_candidate,
          "candidate_source_unit_manifest_exact_rebuild_match": True,
          "changed_lines": len(changed_lines), "changed_paragraphs": 30, "changed_source_units": 29,
          "structure_signature_sha256": candidate["corpus"].coverage["structure_signature_sha256"],
          "topology_signature_sha256": candidate["corpus"].coverage["topology_signature_sha256"]},
        "patch_count": len(diff_rows), "package_patch_counts": {
          package: sum(1 for x in diff_rows if x["package"] == package) for package in
          ("measures", "persons", "species", "organizations", "canglong-three", "container-670", "camp-1518")},
        "bounded_scope_checks": scope_results,
        "special_scope_checks": ["1103P26: only first 青霜 changed", "1664P52: 之子 inserted at final 烨寞 reference",
          "organizations 1906/1911/1982/2025: four exact fragments only",
          "670 reason: corrected 666P52–54/667P1–6; P locator history retained",
          "1518: P10 only; P30 and 1537 unchanged", "canglong: 1253P16 unchanged"],
        "formal_write_performed": False}
    (OUT / "verification-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"task_id": TASK_ID, "result": "verified", "frozen_locks": [len(frozen_inputs), len(frozen_outputs)],
      "core_reproduction_identical": sum(x["byte_identical"] for x in core_replay),
      "patches": len(diff_rows), "changed_paragraphs": 30, "changed_source_units": 29,
      "source_unit_manifest_differences": len(unit_diffs), "bounded_scopes": len(scope_results)},
      ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
