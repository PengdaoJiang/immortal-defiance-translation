from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


sys.dont_write_bytecode = True

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
BUILD = JOB / "build"
CANDIDATE = BUILD / "candidate-combination"

FB_JOB = REPO / "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01"
FB_BUILD = FB_JOB / "build"
FB_CANDIDATE = FB_BUILD / "candidate-combination"
FD_REPORT = REPO / "build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md"

FN_ROOT = REPO / "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn"
FN01_JOB = FN_ROOT / "job-01"
FN01_BUILD = FN01_JOB / "build"
FN01_CANDIDATE = FN01_BUILD / "candidate-root"
FN02_JOB = FN_ROOT / "job-02"
FN02_BUILD = FN02_JOB / "build"
FN03_JOB = FN_ROOT / "job-03"
FN03_BUILD = FN03_JOB / "build"
FP_REPORT = REPO / "build/cli-construction/m3-en02-local-precedent-independent-verification-20261011-fp/job-01/independent-verification.md"

M2_SNAPSHOT = REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json"
GATE = REPO / "data/editorial/gate.json"
FORMAL_NOMENCLATURE = REPO / "data/nomenclature"

EXPECTED_DIRECT = {
    "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/handoff.md": "C6570E75E403D046DF25422A78E44922A4AD799F3387BE0423F2789280DB2A8C",
    "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/reconciliation-report.md": "AB6C3A47AA9B023E3FFAC95079807340D79E88363AD4EAC0F2DBC0DCB3A49416",
    "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/output-locks.json": "4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB",
    "build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md": "C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/handoff.md": "A53CF88A70A517359FD8315180A13A80583F552CEAE83582565D52556369C95B",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/input-locks.json": "331F87F0EAD1166E7751212A8785D8244C728E6127EF1B20CE2F8A344429A804",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/output-locks.json": "FA3858238E5AB88AB7879E4E7E76053A85F52CB12CD8781AB05371B922245200",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/correspondence.md": "29B3946FF575F7FC85B493E4540CC48CA172F790D88D2C96EBD99F4FFD040597",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/localized-after-delta.jsonl": "80BA2F5B1C0A8DA42EC818F455C7E737412F81360965E8B2563277AF36AB32D5",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/input-output-locks.json": "4BC0E0B66657795447E7847DDBA3749ACE6A1EE3EAFD4489E5DE7F728CBB2678",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-03/build/reconciliation.md": "1E1943C22EAB5FD70655DD8E537F8F34125364ED725ACB43F88A26EC10AF3AB2",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-03/build/enpr-local-payload.tsv": "49DA7D99B7ACC55E07023A4AD28AD748AD3C61769B4CC8327A492B8E62BBD1A2",
    "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-03/build/output-locks.json": "C3655145C01BA2041E0659FA8989AC99D00C98AE899491CC2265E40277AA0CC3",
    "build/cli-construction/m3-en02-local-precedent-independent-verification-20261011-fp/job-01/independent-verification.md": "2D8A02CEB17E419BD7B77CB540A3FB573860222459EADA834CD8B64ADFC5C26D",
    "data/editorial/m2-chinese-nomenclature-snapshot.json": "423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53",
    "data/nomenclature/items.tsv": "5D576AD3EFFECD21E2978E39969F470AE5D85ABCD01C01586BB0188C20FDB04A",
    "data/nomenclature/forms.tsv": "AA5A2C7EF4E87F1E62E8FD155F89575D59E01933189143B4A4E7D152CE965D3E",
    "data/nomenclature/chinese-origins.tsv": "EC918E99D4DEDAB3C6FF9872E00E1026DDECA7447C6268DAAF8E12B811EEA43C",
    "data/nomenclature/name-analysis.tsv": "FC9F0D4FA28A475E596C356014B32ABC83DCB6200359527F5108117995B68560",
    "data/editorial/gate.json": None,
}

M2_ITEM_FIELDS = [
    "item_id", "zh_form", "kind", "first_source_unit", "context_anchor", "depth",
    "cultural_density", "recurrence_scope", "mistranslation_risk", "source_status",
    "alignment_issue_ids", "notes",
]
M3_ITEM_FIELDS_PRESERVED = ["research_status", "canonical_owner_id"]
ID_RE = re.compile(r"^NOM-\d{6}$")
ENPR_RE = re.compile(r"^ENPR-(\d{6})$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def canonical_sha(value: Any) -> str:
    return sha256_bytes(canonical_json_bytes(value))


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if line.strip():
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError(f"{path}:{line_no}: JSONL row is not an object")
                rows.append(value)
    return rows


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
            stream.write("\n")


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if not reader.fieldnames:
            raise ValueError(f"Missing TSV header: {path}")
        return list(reader.fieldnames), [dict(row) for row in reader]


def write_tsv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: "" if row.get(key) is None else row.get(key, "") for key in fieldnames})


def repo_rel(path: Path) -> str:
    return path.resolve().relative_to(REPO.resolve()).as_posix()


def check_hash(path: Path, expected: str, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Locked input missing ({label}): {path}")
    actual = sha256_file(path)
    if expected and actual != expected.upper():
        raise ValueError(f"Locked input hash mismatch ({label}): {path}; expected {expected}, got {actual}")
    return {"path": repo_rel(path), "sha256": actual, "bytes": path.stat().st_size, "role": label}


def verify_locked_tree(lock_path: Path, root: Path, label: str) -> dict[str, Any]:
    lock = read_json(lock_path)
    records = lock.get("files")
    if not isinstance(records, list):
        raise ValueError(f"{label} lock has no files list: {lock_path}")
    verified = []
    for record in records:
        path = root / record["path"]
        info = check_hash(path, record["sha256"], f"{label} locked file")
        if info["bytes"] != record.get("bytes"):
            raise ValueError(f"Locked byte count mismatch ({label}): {record['path']}")
        verified.append({"path": record["path"], "sha256": info["sha256"], "bytes": info["bytes"]})
    return {"lock_path": repo_rel(lock_path), "lock_sha256": sha256_file(lock_path), "root": repo_rel(root), "file_count": len(verified), "files": verified}


def verify_input_list(records: list[dict[str, Any]], label: str) -> list[dict[str, Any]]:
    verified = []
    for record in records:
        path = REPO / record["path"]
        verified.append(check_hash(path, record["sha256"], f"{label} input"))
    return verified


def verify_inputs() -> tuple[dict[str, Any], dict[str, Any]]:
    direct = []
    for rel, expected in EXPECTED_DIRECT.items():
        path = REPO / Path(rel)
        info = check_hash(path, expected or "", "pinned project input")
        direct.append(info)

    gate = read_json(GATE)
    decisions = gate.get("editorial_decisions", {})
    if decisions.get("full_text_alignment_completed") is not True or decisions.get("chinese_nomenclature_research_completed") is not True:
        raise ValueError("Current M1/M2 gate is not formally true")
    if decisions.get("english_naming_system_approved") is not False:
        raise ValueError("Current M3 gate is not false; this continuation must not change acceptance state")

    fb_lock = FB_CANDIDATE / "output-locks.json"
    fn01_lock = FN01_BUILD / "output-locks.json"
    fn02_lock = FN02_BUILD / "input-output-locks.json"
    fn03_lock = FN03_BUILD / "output-locks.json"
    fn03_inputs_lock = FN03_BUILD / "input-locks.json"
    fn01_inputs_lock = FN01_BUILD / "input-locks.json"

    lock_reports = {
        "FB_candidate": verify_locked_tree(fb_lock, FB_CANDIDATE, "FB candidate"),
        "FN01_candidate_root": verify_locked_tree(fn01_lock, FN01_BUILD, "FN01 candidate root"),
        "FN03_outputs": verify_locked_tree(fn03_lock, FN03_BUILD, "FN03 outputs"),
    }
    fn01_inputs = read_json(fn01_inputs_lock)
    fn03_inputs = read_json(fn03_inputs_lock)

    fn02_input_output = read_json(fn02_lock)
    fn02_input_records = fn02_input_output.get("inputs", [])
    fn02_source_records = fn02_input_output.get("source_artifacts", [])
    fn02_outputs = []
    for record in fn02_input_output.get("outputs", []):
        fn02_outputs.append(check_hash(FN02_JOB / record["path"], record["sha256"], "FN02 locked output"))

    formal_hashes = {}
    for name in ("items.tsv", "forms.tsv", "chinese-origins.tsv", "name-analysis.tsv"):
        p = FORMAL_NOMENCLATURE / name
        formal_hashes[name] = sha256_file(p)
    snapshot = read_json(M2_SNAPSHOT)
    if snapshot.get("item_count") != 3375 or snapshot.get("chinese_projection_sha256") != "9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC":
        raise ValueError("Accepted M2 snapshot count or projection differs from the declared base")

    thread_id = read_thread_id()
    input_lock = {
        "schema_version": 1,
        "status": "all declared inputs and upstream lock entries verified; this is a mechanical M3 candidate only",
        "task_identity": {"thread_id": thread_id, "identity_source": "unique thread.started event in this job stdout.jsonl; no receipt or signature implied"},
        "direct_inputs": direct,
        "formal_m2_tables": [{"path": repo_rel(FORMAL_NOMENCLATURE / name), "sha256": digest} for name, digest in formal_hashes.items()],
        "m2_snapshot": {"path": repo_rel(M2_SNAPSHOT), "sha256": sha256_file(M2_SNAPSHOT), "chinese_projection_sha256": snapshot["chinese_projection_sha256"], "item_count": snapshot["item_count"], "receipt_ids": [snapshot["producer_receipt_id"], snapshot["review_receipt_id"], snapshot["adjudication_receipt_id"]]},
        "gate": {"path": repo_rel(GATE), "sha256": sha256_file(GATE), "M1": decisions["full_text_alignment_completed"], "M2": decisions["chinese_nomenclature_research_completed"], "M3": decisions["english_naming_system_approved"]},
        "locked_trees": lock_reports,
        "FN01_input_sources": {"lock_path": repo_rel(fn01_inputs_lock), "lock_sha256": sha256_file(fn01_inputs_lock), "locked_source_entry_count": len(fn01_inputs.get("sources", [])), "replay_scope": "upstream sources were not re-read; FN01's complete output tree was replayed from its locked output list and the direct handoff/output artifacts were hash-checked"},
        "FN02_inputs": {"lock_path": repo_rel(fn02_lock), "lock_sha256": sha256_file(fn02_lock), "locked_input_entry_count": len(fn02_input_records), "locked_source_artifact_count": len(fn02_source_records), "replay_scope": "the direct correspondence/delta files and FB base candidate output lock were hash-checked; historical source artifacts were not re-read" , "verified_outputs": fn02_outputs},
        "known_upstream_source_version_difference": {"path": "scripts/novel_pipeline.py", "locked_sha256_in_FN01_FN02": "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A", "current_sha256": sha256_file(REPO / "scripts/novel_pipeline.py"), "handling": "Upstream M3 preparation outputs were reused without replay. The current repository validator version was used read-only against the accepted current M2 snapshot; this task did not modify the script."},
        "FN03_input_sources": {"lock_path": repo_rel(fn03_inputs_lock), "lock_sha256": sha256_file(fn03_inputs_lock), "locked_source_entry_count": len(fn03_inputs.get("inputs", [])), "replay_scope": "upstream source tree was not re-read; FN03 payload/reconciliation/output lock and independent FP report were hash-checked"},
        "scope_note": "No upstream writer was run. No M3 acceptance, P/C/A chain, receipt, research, or English selection was created.",
    }
    lock_report = {
        "direct_count": len(direct),
        "fb_files": lock_reports["FB_candidate"]["file_count"],
        "fn01_files": lock_reports["FN01_candidate_root"]["file_count"],
        "fn01_inputs": len(fn01_inputs.get("sources", [])),
        "fn02_inputs": len(fn02_input_records),
        "fn02_source_artifacts": len(fn02_source_records),
        "fn03_outputs": lock_reports["FN03_outputs"]["file_count"],
        "fn03_inputs": len(fn03_inputs.get("inputs", [])),
        "formal_hashes": formal_hashes,
    }
    return input_lock, lock_report


def read_thread_id() -> str:
    stdout = JOB / "stdout.jsonl"
    found: list[str] = []
    with stdout.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("type") == "thread.started":
                value = event.get("thread_id")
                if isinstance(value, str) and value:
                    found.append(value)
    unique = sorted(set(found))
    if len(unique) != 1:
        raise ValueError(f"Expected one distinct thread.started identity in host stdout; found {len(unique)}")
    return unique[0]


def update_candidate_m2(candidate: Path) -> dict[str, Any]:
    item_path = candidate / "nomenclature/items.tsv"
    fields, old_items = read_tsv(item_path)
    formal_fields, formal_items = read_tsv(FORMAL_NOMENCLATURE / "items.tsv")
    if fields != formal_fields:
        raise ValueError("Candidate and formal items.tsv headers differ")
    old_by_id = {row["item_id"]: row for row in old_items}
    formal_by_id = {row["item_id"]: row for row in formal_items}
    selection_fields, selections = read_tsv(candidate / "nomenclature/english-main-selections.tsv")
    selections_by_id = {row["item_id"]: row for row in selections}
    if len(selections_by_id) != len(selections):
        raise ValueError("Duplicate item_id in current main selection table")
    missing = sorted(set(formal_by_id) - set(old_by_id))
    extra = sorted(set(old_by_id) - set(formal_by_id))
    expected_missing = [f"NOM-{n:06d}" for n in range(3359, 3396)]
    if missing != expected_missing or extra:
        raise ValueError(f"Unexpected FB/current M2 item-set difference: missing={missing[:8]} ({len(missing)}), extra={extra[:8]} ({len(extra)})")

    changed = Counter()
    merged = []
    for formal in formal_items:
        item_id = formal["item_id"]
        out = dict(formal)
        if item_id in old_by_id:
            old = old_by_id[item_id]
            for key in M3_ITEM_FIELDS_PRESERVED:
                if old.get(key, "") != formal.get(key, ""):
                    changed[key] += 1
                out[key] = old.get(key, "")
        else:
            selection = selections_by_id.get(item_id)
            if not selection or not selection.get("standard_owner_id", "").strip():
                raise ValueError(f"Reserved active item lacks exact existing standard_owner_id: {item_id}")
            out["canonical_owner_id"] = selection["standard_owner_id"]
        merged.append(out)
    write_tsv(item_path, fields, merged)

    for name in ("forms.tsv", "chinese-origins.tsv", "name-analysis.tsv"):
        shutil.copyfile(FORMAL_NOMENCLATURE / name, candidate / "nomenclature" / name)

    return {"candidate_rows_before": len(old_items), "formal_snapshot_rows": len(formal_items), "added_reserved_rows": len(missing), "missing_ids": missing, "preserved_m3_field_differences": dict(changed), "formal_m2_table_hashes": {name: sha256_file(FORMAL_NOMENCLATURE / name) for name in ("items.tsv", "forms.tsv", "chinese-origins.tsv", "name-analysis.tsv")}}


def preserve_name_proposals(candidate: Path) -> dict[str, Any]:
    _, old_rows = read_tsv(FB_CANDIDATE / "nomenclature/name-analysis.tsv")
    _, current_rows = read_tsv(FORMAL_NOMENCLATURE / "name-analysis.tsv")
    old_by_id = {row["name_analysis_id"]: row for row in old_rows}
    current_by_id = {row["name_analysis_id"]: row for row in current_rows}
    overlay = []
    for name_id, old in sorted(old_by_id.items()):
        current = current_by_id.get(name_id)
        if not current:
            continue
        changed_proposal = any(old.get(field, "") and old.get(field, "") != current.get(field, "") for field in ("pinyin_form", "recommended_strategy"))
        if not changed_proposal:
            continue
        overlay.append({
            "overlay_status": "carried M3 candidate proposal; not a current M2 field and not accepted",
            "name_analysis_id": name_id,
            "item_id": old["item_id"],
            "base_candidate_row_sha256": canonical_sha(old),
            "current_formal_row_sha256": canonical_sha(current),
            "pinyin_form": old.get("pinyin_form", ""),
            "recommended_strategy": old.get("recommended_strategy", ""),
            "candidate_status": old.get("status", ""),
            "candidate_notes": old.get("notes", ""),
        })
    if len(overlay) != 270:
        raise ValueError(f"Expected 270 FB-only NAME strategy/pinyin proposals, got {len(overlay)}")
    write_jsonl(candidate / "materialization/m3-name-proposal-overlay.jsonl", overlay)
    return {"proposal_rows": len(overlay), "formal_name_analysis_rows": len(current_rows), "stale_review_receipt_ids_carried": 0}


def merge_dossiers(candidate: Path) -> dict[str, Any]:
    path = candidate / "nomenclature/dossiers.tsv"
    fields, base_rows = read_tsv(path)
    fn_fields, fn_rows = read_tsv(FN01_CANDIDATE / "nomenclature/dossiers.tsv")
    if fields != fn_fields:
        raise ValueError("FB and FN01 dossiers.tsv headers differ")
    if len(base_rows) != 8008:
        raise ValueError(f"Expected the inherited 8008 dossier rows; got {len(base_rows)}")
    by_id = {row["dossier_id"]: row for row in fn_rows}
    if len(by_id) != len(fn_rows):
        raise ValueError("Duplicate dossier_id in FN01 dossier table")
    base_ids = {row["dossier_id"] for row in base_rows}
    for row in base_rows:
        inherited = by_id.get(row["dossier_id"])
        if inherited != row:
            raise ValueError(f"FN01 changed inherited dossier history row {row['dossier_id']}")
    new_rows = [row for row in fn_rows if row["dossier_id"] not in base_ids]
    new_rows.sort(key=lambda row: row["dossier_id"])
    expected = [f"DOS-{n:06d}" for n in range(8009, 11364)]
    if [row["dossier_id"] for row in new_rows] != expected or len(new_rows) != 3355:
        raise ValueError("FN01 new dossier rows do not exactly span DOS-008009 through DOS-011363")
    for row in new_rows:
        if row.get("producer_receipt_id") or row.get("review_receipt_id") or row.get("adjudication_receipt_id"):
            raise ValueError(f"New dossier row fabricates a future literary receipt: {row['dossier_id']}")
    write_tsv(path, fields, base_rows + new_rows)
    return {"inherited_history_rows_byte_values_unchanged": len(base_rows), "appended_candidate_rows": len(new_rows), "new_id_range": "DOS-008009 through DOS-011363", "future_receipts_created": 0}


def append_enpr(candidate: Path) -> dict[str, Any]:
    path = candidate / "nomenclature/english-precedents.tsv"
    fields, base_rows = read_tsv(path)
    ids = [row["precedent_id"] for row in base_rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate precedent_id in FB candidate")
    numbers = [int(match.group(1)) for value in ids if (match := ENPR_RE.fullmatch(value))]
    if len(numbers) != len(ids) or max(numbers) != 2740:
        raise ValueError(f"Unexpected existing ENPR allocation ceiling: {max(numbers) if numbers else None}")
    payload_path = FN03_BUILD / "enpr-local-payload.tsv"
    local_fields, local_rows = read_tsv(payload_path)
    if len(local_rows) != 21 or len({row["precedent_id"] for row in local_rows}) != 21:
        raise ValueError("FN03 payload is not the locked 21 unique local precedents")
    existing = set(ids)
    item_ids = {row["item_id"] for row in read_tsv(candidate / "nomenclature/items.tsv")[1]}
    id_map = []
    appended = []
    for offset, source in enumerate(local_rows, 2741):
        new_id = f"ENPR-{offset:06d}"
        if new_id in existing:
            raise ValueError(f"ENPR allocation collision: {new_id}")
        row = dict(source)
        old_id = row["precedent_id"]
        row["precedent_id"] = new_id
        if row["item_id"] not in item_ids:
            raise ValueError(f"FN03 precedent points outside current M2 item set: {row['item_id']}")
        appended.append(row)
        id_map.append({"local_precedent_id": old_id, "standard_precedent_id": new_id, "item_id": row["item_id"], "source_row_sha256": canonical_sha(source), "prior_disposition": row["status"], "current_task_acceptance": "none"})
    write_tsv(path, fields, base_rows + appended)
    map_fields = ["local_precedent_id", "standard_precedent_id", "item_id", "source_row_sha256", "prior_disposition", "current_task_acceptance"]
    write_tsv(candidate / "materialization/enpr-local-id-map.tsv", map_fields, id_map)
    return {"existing_rows": len(base_rows), "appended_rows": len(appended), "new_id_range": "ENPR-002741 through ENPR-002761", "id_map_path": "materialization/enpr-local-id-map.tsv"}


def forms_as_strings(forms: list[dict[str, Any]]) -> list[str]:
    return [str(row["form"]) for row in forms]


def update_fn02(candidate: Path, members_by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
    delta_path = FN02_BUILD / "localized-after-delta.jsonl"
    deltas = read_jsonl(delta_path)
    if len(deltas) != 30:
        raise ValueError(f"Expected 30 localized after deltas, got {len(deltas)}")
    selection_path = candidate / "nomenclature/english-main-selections.tsv"
    selection_fields, selection_rows = read_tsv(selection_path)
    selection_keyed = {(row["item_id"], row.get("rendering_id", "")): row for row in selection_rows}
    if len(selection_keyed) != len(selection_rows):
        raise ValueError("Duplicate item/rendering carrier in english-main-selections.tsv")
    json_paths = [candidate / "materialization/english-main-selections.jsonl", candidate / "materialization/english-main-selections-with-source-payloads.jsonl"]
    json_maps = []
    for path in json_paths:
        rows = read_jsonl(path)
        keyed = {(row["item_id"], row.get("rendering_id", "")): row for row in rows}
        if len(keyed) != len(rows):
            raise ValueError(f"Duplicate current selection carrier in {path.name}")
        json_maps.append((path, rows, keyed))
    linkage_path = candidate / "materialization/rendering-linkage-after-combination.tsv"
    linkage_fields, linkage_rows = read_tsv(linkage_path)
    linkage_by_item = {row["item_id"]: row for row in linkage_rows}
    render_path = candidate / "nomenclature/rendering-candidates.tsv"
    render_fields, render_rows = read_tsv(render_path)
    render_by_id = {row["rendering_id"]: row for row in render_rows}
    alloc_path = candidate / "materialization/rendering-id-allocation.tsv"
    alloc_fields, alloc_rows = read_tsv(alloc_path)
    alloc_by_id = defaultdict(list)
    for row in alloc_rows:
        if row.get("id_type") == "REND":
            alloc_by_id[row.get("standard_id", "")].append(row)

    conditional_path = candidate / "materialization/conditional-forms-and-local-limits.jsonl"
    old_conditionals = read_jsonl(conditional_path)
    conditional_by_item = {row["item_id"]: row for row in old_conditionals}
    applied = []
    rendering_updates = 0
    conditional_only_detaches = 0

    for delta in deltas:
        item_id = delta["item_id"]
        key = (item_id, delta["carrier"]["key"].get("rendering_id") or "")
        carrier = selection_keyed.get(key)
        if not carrier:
            raise ValueError(f"FN02 carrier missing in current main selection: {key}")
        before = delta["before"]
        for field, expected in before.items():
            if carrier.get(field, "") != expected:
                raise ValueError(f"FN02 before mismatch on {item_id}.{field}: {carrier.get(field)!r} != {expected!r}")
        after = delta["after"]
        forms = after.get("conditional_forms", [])
        if not isinstance(forms, list):
            raise ValueError(f"FN02 conditional_forms is not a list on {item_id}")
        form_values = forms_as_strings(forms)
        carrier["english_main"] = after["english_main"]
        carrier["raw_selected_expression"] = after["raw_selected_expression"]
        carrier["conditional_constructions"] = "; ".join(form_values)
        carrier["conditional_limit"] = after.get("conditional_limit", "")

        for path, _rows, keyed in json_maps:
            current = keyed.get(key)
            if current is None:
                raise ValueError(f"FN02 carrier missing in {path.name}: {key}")
            current["english_main"] = after["english_main"]
            current["raw_selected_expression"] = after["raw_selected_expression"]
            current["conditional_constructions"] = form_values
            current["conditional_limit"] = after.get("conditional_limit", "")
            current["conditional_form_conditions"] = forms

        link = linkage_by_item.get(item_id)
        if not link:
            raise ValueError(f"FN02 item missing from current rendering linkage: {item_id}")
        link["english_main"] = after["english_main"]
        selected_rend = key[1]
        prior_rend = selected_rend
        if selected_rend and after["english_main"]:
            ids = [part.strip() for part in link.get("candidate_rendering_ids", "").split(";") if part.strip()]
            if selected_rend not in ids:
                raise ValueError(f"Selected REND linkage mismatch on {item_id}/{selected_rend}")
            render = render_by_id.get(selected_rend)
            if not render or render["item_id"] != item_id or render["english_form"] != before["english_main"]:
                raise ValueError(f"Rendering candidate before mismatch on {item_id}/{selected_rend}")
            render["english_form"] = after["english_main"]
            # Rebuild the display string from the candidate rows, because a
            # legitimate English form can itself contain semicolons.
            forms_by_id = {row["rendering_id"]: row["english_form"] for row in render_rows}
            link["candidate_rendering_forms"] = "; ".join(forms_by_id.get(render_id, "") for render_id in ids)
            allocs = alloc_by_id.get(selected_rend, [])
            if len(allocs) != 1 or allocs[0]["item_id"] != item_id or allocs[0]["english_form"] != before["english_main"]:
                raise ValueError(f"Rendering ID allocation before mismatch on {item_id}/{selected_rend}")
            allocs[0]["english_form"] = after["english_main"]
            rendering_updates += 1
        elif selected_rend:
            # This exact after value has no main form. Keep the existing REND
            # candidate and allocation as proposed history, but remove the
            # current main-to-REND link instead of attaching it to an empty main.
            ids = [part.strip() for part in link.get("candidate_rendering_ids", "").split(";") if part.strip()]
            render = render_by_id.get(selected_rend)
            allocs = alloc_by_id.get(selected_rend, [])
            if selected_rend not in ids or not render or render["item_id"] != item_id or render["english_form"] != before["english_main"] or len(allocs) != 1 or allocs[0]["english_form"] != before["english_main"]:
                raise ValueError(f"Conditional-only REND history mismatch on {item_id}/{selected_rend}")
            link["rendering_id"] = ""
            link["linkage_status"] = "conditional-only after value; no selected main-to-REND link; prior REND remains proposed history"
            carrier["rendering_id"] = ""
            for _path, _rows, keyed in json_maps:
                current_row = keyed[key]
                current_row["prior_localized_rendering_id"] = selected_rend
                current_row["rendering_id"] = ""
            selected_rend = ""
            conditional_only_detaches += 1

        member = members_by_id.get(item_id)
        if not member:
            raise ValueError(f"FN02 item missing from current package members: {item_id}")
        surface = member.get("fb_current_main_selection_surface")
        if not surface or surface.get("english_main") != before["english_main"] or surface.get("raw_selected_expression") != before["raw_selected_expression"]:
            raise ValueError(f"FN02 package member before mismatch on {item_id}")
        surface["english_main"] = after["english_main"]
        surface["raw_selected_expression"] = after["raw_selected_expression"]
        surface["conditional_constructions"] = form_values
        surface["conditional_limit"] = after.get("conditional_limit", "")
        surface["conditional_form_conditions"] = forms
        selected = member.get("current_selected_rendering_candidate")
        if prior_rend and not selected_rend:
            if not selected or selected.get("rendering_id") != prior_rend or selected.get("english_form") != before["english_main"]:
                raise ValueError(f"Conditional-only member REND history mismatch on {item_id}/{prior_rend}")
            member["prior_selected_rendering_candidate_before_conditional_only_after"] = selected
            member["current_selected_rendering_candidate"] = None
            surface["rendering_id_before_conditional_only_after"] = prior_rend
            surface["rendering_id"] = ""
            surface["rendering_linkage_disposition"] = "conditional-only after value; prior REND retained as proposed history"
        elif selected_rend:
            if not selected or selected.get("rendering_id") != selected_rend or selected.get("english_form") != before["english_main"]:
                raise ValueError(f"FN02 package selected REND before mismatch on {item_id}/{selected_rend}")
            selected["english_form"] = after["english_main"]

        conditional = conditional_by_item.get(item_id)
        if conditional is None:
            conditional = {"item_id": item_id, "source_records": []}
            old_conditionals.append(conditional)
            conditional_by_item[item_id] = conditional
        conditional["english_main_lexeme"] = after["english_main"]
        conditional["raw_P_expression"] = after["raw_selected_expression"]
        conditional["conditional_constructions"] = form_values
        conditional["conditional_forms"] = forms
        conditional["local_limit"] = after.get("conditional_limit", "")
        conditional["localized_delta_ref"] = {"path": "provenance/fn02-localized-after-delta.jsonl", "item_id": item_id, "carrier": key, "delta_sha256": canonical_sha(delta)}
        applied.append({"item_id": item_id, "rendering_id": selected_rend, "prior_rendering_id": prior_rend if prior_rend != selected_rend else "", "delta_kind": delta.get("delta_kind", ""), "before_values_matched": "true", "after_values_installed_on_current_candidate": "true", "conditional_form_count": len(forms)})

    write_tsv(selection_path, selection_fields, selection_rows)
    for path, rows, _keyed in json_maps:
        write_jsonl(path, rows)
    write_tsv(linkage_path, linkage_fields, linkage_rows)
    write_tsv(render_path, render_fields, render_rows)
    write_tsv(alloc_path, alloc_fields, alloc_rows)
    old_conditionals.sort(key=lambda row: row["item_id"])
    write_jsonl(conditional_path, old_conditionals)
    write_tsv(candidate / "materialization/fn02-localized-delta-application.tsv", ["item_id", "rendering_id", "prior_rendering_id", "delta_kind", "before_values_matched", "after_values_installed_on_current_candidate", "conditional_form_count"], applied)
    return {"applied_deltas": len(applied), "exact_rendering_rows_updated": rendering_updates, "conditional_only_rendering_detaches": conditional_only_detaches, "multi_form_or_held_items_without_selected_rend": sum(1 for row in applied if not row["rendering_id"] and not row["prior_rendering_id"]), "unchanged_dispatch_controls": 9, "controls_source": "FN02 input-output-locks.json preparation_validation.scoped_items_without_delta_ids"}


def copy_after_consumer_sources(candidate: Path) -> int:
    copied = 0
    for package_dir in sorted((FN01_CANDIDATE / "packages").iterdir()):
        source_dir = package_dir / "after-consumer-sources"
        if not source_dir.is_dir():
            continue
        dest_dir = candidate / "candidate-root/packages" / package_dir.name / "after-consumer-sources"
        for source in sorted(source_dir.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(source_dir)
            dest = dest_dir / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
            if sha256_file(source) != sha256_file(dest):
                raise ValueError(f"After-consumer source copy hash mismatch: {source}")
            copied += 1
    return copied


def install_members(candidate: Path) -> tuple[dict[str, dict[str, Any]], dict[str, str], dict[str, Any]]:
    _, formal_items = read_tsv(FORMAL_NOMENCLATURE / "items.tsv")
    formal_by_id = {row["item_id"]: row for row in formal_items}
    _, formal_forms = read_tsv(FORMAL_NOMENCLATURE / "forms.tsv")
    forms_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in formal_forms:
        forms_by_item[row["item_id"]].append(row)
    snapshot = read_json(M2_SNAPSHOT)
    m2_binding = {
        "status": "bound to the current formally accepted M2 snapshot; this M3 combination remains a candidate",
        "accepted_snapshot_sha256": sha256_file(M2_SNAPSHOT),
        "accepted_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "source_critical_sha256": snapshot["source_critical_sha256"],
        "accepted_project_receipt_ids": {"producer": snapshot["producer_receipt_id"], "counter_review": snapshot["review_receipt_id"], "adjudication": snapshot["adjudication_receipt_id"]},
    }
    members: dict[str, dict[str, Any]] = {}
    member_packages: dict[str, str] = {}
    group_counts: Counter[str] = Counter()
    for group_dir in sorted((FN01_CANDIDATE / "packages").iterdir()):
        path = group_dir / "members.jsonl"
        if not path.is_file():
            continue
        package_rows = read_jsonl(path)
        if not package_rows:
            raise ValueError(f"Empty FN01 member group: {group_dir.name}")
        package_name = package_rows[0]["original_package"]
        if any(row["original_package"] != package_name for row in package_rows):
            raise ValueError(f"Mixed original_package values in {group_dir.name}")
        if not package_name:
            raise ValueError(f"Missing original_package in {group_dir.name}")
        for row in package_rows:
            item_id = row["item_id"]
            if item_id not in formal_by_id or item_id in members:
                raise ValueError(f"Duplicate or absent active item in package members: {item_id}")
            old_binding = row.get("m2_binding")
            if "m2_binding_from_fj_candidate" not in row:
                row["m2_binding_from_fj_candidate"] = old_binding
            row["m2_binding"] = dict(m2_binding)
            row["m2_chinese_reference_status"] = "formal current accepted M2 snapshot bound; M3 candidate not accepted"
            row["m2_chinese_fields_from_accepted_snapshot"] = {field: formal_by_id[item_id].get(field, "") for field in M2_ITEM_FIELDS}
            row["m2_chinese_forms_from_accepted_snapshot"] = sorted(forms_by_item.get(item_id, []), key=lambda form: form["form_id"])
            row["current_m2_snapshot_binding"] = dict(m2_binding)
            members[item_id] = row
            member_packages[item_id] = package_name
            group_counts[package_name] += 1
        dest = candidate / "packages" / package_name / "members.jsonl"
        write_jsonl(dest, package_rows)
    if len(members) != 3355:
        raise ValueError(f"Expected 3355 active package members, got {len(members)}")
    return members, member_packages, {"member_count": len(members), "group_count": len(group_counts), "members_by_package": dict(sorted(group_counts.items())), "m2_snapshot_sha256": sha256_file(M2_SNAPSHOT), "m2_projection_sha256": snapshot["chinese_projection_sha256"]}


def explicit_item_ids(value: Any) -> set[str]:
    accepted = {"item_id", "item_ids", "candidate_item_ids", "target_item_ids", "to", "targets", "layer_target", "conditional_target_item_id", "lexical_parent_id", "original_to", "output_priority_item", "retained_distinct_items", "scope_items", "item_interface", "reserved_item_id", "items"}
    found: set[str] = set()

    def visit(node: Any, parent_key: str = "") -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                visit(child, key)
        elif isinstance(node, list):
            for child in node:
                visit(child, parent_key)
        elif isinstance(node, str) and parent_key in accepted:
            found.update(re.findall(r"NOM-\d{6}", node))
    visit(value)
    return found


def route_package(source_path: str, payload: dict[str, Any]) -> tuple[str, str]:
    if source_path.endswith("daomo-title-use-after.jsonl"):
        return "titles", "locked source path daomo-title-use-after"
    if source_path.endswith("inherited-effective-use-payloads.jsonl"):
        package = payload.get("package", "")
        if package not in {"persons", "titles", "organizations", "places", "species", "other", "measures", "wanglin", "0078", "0079", "0080", "allusions", "abilities", "techniques", "artifacts", "materials", "formations", "culture"}:
            raise ValueError(f"Unknown shared inherited package key: {package}")
        return package, "exact shared inherited review document package key"
    if source_path.endswith("organizations-37-use-after.jsonl") or source_path.endswith("organizations-37-use-units-after.jsonl"):
        return "organizations", "locked organizations 37-use source path"
    if source_path.endswith("title-inherited-delta-use-after.jsonl"):
        return "titles", "locked title inherited-delta source path"
    if source_path.endswith("local-A-after-values.jsonl"):
        stream = payload.get("stream", "")
        if stream in {"species", "abilities"}:
            return stream, "exact local-A stream selector"
        if stream in {"spirit-shared-root", "consciousness-spirit"}:
            return "shared", "exact cross-package local-A stream selector; retain item links only when structured"
        if not stream:
            target = (payload.get("job_local_P_source_copy", "")
                      or payload.get("job_local_projection_copy", "")
                      or (payload.get("P_after_operation") or {}).get("path", ""))
            if "candidate/packages/0079/" in target or "derived-use-routing.jsonl" in target:
                return "0079", "exact job-local P source-copy path under package 0079"
            if payload.get("record_type") == "inherited-route-reason-after" and isinstance(payload.get("base_route_after"), dict):
                return "0079", "exact inherited route selector for package 0079 derived-use after consumer"
        raise ValueError(f"Unexpected FN02 local-A stream/target selector: {stream}")
    if source_path.endswith("realms-A-after-operations-mirrors-uses.jsonl") or source_path.endswith("derived-use-routing-after-realms-A.jsonl"):
        return "0079", "locked realm after-consumer source path"
    if source_path.endswith("species-context-use-map.jsonl") or source_path.endswith("species-supplement-use-map.jsonl"):
        return "species", "locked species context/supplement source path"
    if source_path.endswith("other-local-afters.jsonl"):
        return "other", "locked EN03 local-after source path"
    if source_path.endswith("03FC14881462-nie-use-bindings.json"):
        return "places", "locked place NIE use binding source path"
    if source_path.endswith("wanglin/uses.jsonl"):
        return "wanglin", "locked Wanglin use source path"
    if source_path.endswith("measures/base-map-overrides.jsonl") or source_path.endswith("measures/prose-overrides.jsonl"):
        return "measures", "locked measures policy/override source path"
    raise ValueError(f"No exact package route for actual-use source path: {source_path}")


def actual_use_routing(candidate: Path, member_packages: dict[str, str]) -> dict[str, Any]:
    raw_source = FN01_CANDIDATE / "unrouted-actual-use-records.jsonl"
    raw_rows = read_jsonl(raw_source)
    if len(raw_rows) != 6459:
        raise ValueError(f"Expected 6459 FN01 unrouted records, got {len(raw_rows)}")
    raw_keys = [row["source_record_key"] for row in raw_rows]
    if len(set(raw_keys)) != len(raw_keys):
        raise ValueError("Duplicate source_record_key among FN01 unrouted records")

    local_map_fields, local_map_rows = read_tsv(FN01_CANDIDATE / "preserved-owner-inputs/local-to-standard-id-map.tsv")
    nonblank_local_rows = [row for row in local_map_rows if row["local_key"]]
    local_map = {row["local_key"]: row for row in nonblank_local_rows}
    if len(local_map) != len(nonblank_local_rows):
        raise ValueError("Duplicate nonblank local_key in FN01 local-to-standard map")

    # The exact place binding and the locked after-consumer row share the complete
    # original file/line/anchor/span/surface selector.
    nie_after_path = FN01_CANDIDATE / "packages/M3-N2N4-20261011-PLACES/after-consumer-sources/nie-trial-uses-after-combination.jsonl"
    nie_index: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in read_jsonl(nie_after_path):
        binding = row["source_use_record"]["exact_P_binding"]
        key = (binding["upstream_source_file"], str(binding["upstream_line_1_based"]), binding["source_anchor"], tuple(binding["upstream_span"]), binding["upstream_surface"])
        nie_index[key].append(row)

    realm_route_path = FN01_CANDIDATE / "packages/M3-N2N4-20261011-0079/after-consumer-sources/derived-use-routing-after-realms-A.jsonl"
    realm_route_rows = read_jsonl(realm_route_path)
    if len(realm_route_rows) != 1638 or not realm_route_rows or realm_route_rows[0].get("record") != "routing_manifest":
        raise ValueError("The locked 0079 derived-use routing after-consumer source has an unexpected row count or manifest")

    formal_item_ids = {row["item_id"] for row in read_tsv(FORMAL_NOMENCLATURE / "items.tsv")[1]}
    _, candidate_forms = read_tsv(candidate / "nomenclature/forms.tsv")
    form_to_item = {form["form_id"]: form["item_id"] for form in candidate_forms}
    if len(form_to_item) != len(candidate_forms):
        raise ValueError("Duplicate form_id in current candidate forms table")

    output = []
    package_counts: Counter[str] = Counter()
    class_counts: Counter[str] = Counter()
    direct_counts: Counter[str] = Counter()
    cross_package = 0
    for row in raw_rows:
        source = row["source_record"]
        source_path = source["source_path"]
        payload = source.get("payload", {})
        package, package_basis = route_package(source_path, payload)
        linked = set()
        evidence = "source-path/package rule"
        exact_join = ""

        if source_path.endswith("inherited-effective-use-payloads.jsonl"):
            classification = "shared inherited package guidance; no individual use binding"
            evidence = "exact package key and locked inherited review document hash"
        elif source_path.endswith("daomo-title-use-after.jsonl"):
            classification = "explicitly excluded from the two title successors"
            evidence = "locked A disposition and after_mode"
        elif source_path.endswith("organizations-37-use-after.jsonl"):
            p_use = payload.get("P_use") or {}
            disposition = p_use.get("disposition", "")
            if disposition == "proposed-object-use":
                keys = [part.strip() for part in str(p_use.get("local_key", payload.get("local_key", ""))).split(";") if part.strip()]
                if not keys:
                    raise ValueError(f"Proposed organization object use lacks local key: {row['source_record_key']}")
                for local_key in keys:
                    mapped = local_map.get(local_key)
                    if not mapped or mapped.get("key_type") != "reserved-nomenclature-item" or mapped.get("package") != "organizations":
                        raise ValueError(f"Organization local key does not map exactly to reserved NOM: {local_key}")
                    linked.add(mapped["standard_id"])
                classification = "exact local-key association for proposed object use"
                evidence = "P_use.local_key exact match in FN01 local-to-standard-id-map.tsv; P disposition proposed-object-use"
            else:
                classification = f"source-bounded organization disposition: {disposition or 'unspecified'}"
                evidence = "P/C/A exact source record; no object link inferred from surface"
        elif source_path.endswith("03FC14881462-nie-use-bindings.json"):
            key = (payload["source_file"], str(payload["line_1_based"]), payload["source_anchor"], tuple(payload["span"]), payload["surface"])
            matches = nie_index.get(key, [])
            match_ids = {match["item_id"] for match in matches}
            if len(match_ids) != 1:
                raise ValueError(f"NIE use exact join not unique for {row['source_record_key']}: {sorted(match_ids)}")
            linked.update(match_ids)
            exact_join = "candidate-root/packages/M3-N2N4-20261011-PLACES/after-consumer-sources/nie-trial-uses-after-combination.jsonl"
            classification = "exact source-file/line/anchor/span/surface join to after-combination place use"
            evidence = "complete five-field key; one resulting item_id"
        elif source_path.endswith("other-local-afters.jsonl"):
            after_line = payload.get("after_line", "")
            nom_match = re.match(r"^\s*(?:\|\s*)?(NOM-\d{6})(?=\s*(?:\||\t))", after_line)
            form_match = re.match(r"^\s*(?:\|\s*)?(FORM-\d{6})(?=\s*(?:\||\t))", after_line)
            if nom_match:
                linked.add(nom_match.group(1))
                classification = "exact structured NOM row key on locked after_line"
                evidence = "after_line begins with a standard item row key, in pipe or TSV form"
            elif form_match:
                form_id = form_match.group(1)
                if form_id not in form_to_item:
                    raise ValueError(f"EN03 after_line FORM key is absent from the current candidate form table: {form_id}")
                linked.add(form_to_item[form_id])
                classification = "exact structured FORM row key mapped through current forms.tsv"
                evidence = f"after_line begins with {form_id}; current candidate forms.tsv maps it to {form_to_item[form_id]}"
            else:
                if source.get("item_id") or source.get("associated_item_ids"):
                    raise ValueError(f"EN03 record has declared item associations not reflected by its structured after_line: {row['source_record_key']}")
                classification = "locked EN03 aggregate or narrative after record without an individual item key"
                evidence = "exact after_line, source hash, and operation IDs retained; source declares empty item_id/associated_item_ids; no prose association inferred"
        elif source_path.endswith("local-A-after-values.jsonl") and payload.get("record_type") == "inherited-route-reason-after":
            base_route = payload.get("base_route_after")
            if not isinstance(base_route, dict) or not base_route:
                raise ValueError(f"Inherited route reason lacks base_route_after selector: {row['source_record_key']}")
            matches = [route for route in realm_route_rows[1:] if all(route.get(key) == value for key, value in base_route.items())]
            if len(matches) != 1:
                raise ValueError(f"Inherited route reason exact after-consumer join is not unique for {row['source_record_key']}: {len(matches)}")
            exact_join = "packages/M3-N2N4-20261011-0079/after-consumer-sources/derived-use-routing-after-realms-A.jsonl#" + json.dumps(base_route, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            if matches[0].get("r") == "X":
                classification = "exact inherited route-reason selector joined to a 0079 local-exception route"
                evidence = "all base_route_after fields uniquely match; route code X has no direct item target, so none is inferred"
            else:
                target_ids = matches[0].get("to")
                if not isinstance(target_ids, list) or not target_ids or any(not isinstance(item_id, str) or not ID_RE.fullmatch(item_id) for item_id in target_ids):
                    raise ValueError(f"Exact 0079 route after-consumer row has no valid `to` item IDs: {row['source_record_key']}")
                linked.update(target_ids)
                classification = "exact inherited route-reason selector joined to one locked 0079 after-consumer route"
                evidence = "all base_route_after fields uniquely match; linked item IDs come only from that row's `to` field"
        else:
            linked.update(explicit_item_ids(payload))
            if linked:
                classification = "exact structured item reference in source record"
                evidence = "explicit item_id/item_ids/target list/route target field; no prose-name matching"
            elif source_path.endswith("title-inherited-delta-use-after.jsonl"):
                classification = f"locked title delta without an individual item key: {payload.get('category', 'category unspecified')}"
                evidence = "exact P/C/A operation, selector, and inherited source-use payload retained"
            elif source_path.endswith("local-A-after-values.jsonl"):
                local_payload = payload.get("payload", {})
                stream = payload.get("stream", "")
                if stream in {"spirit-shared-root", "consciousness-spirit"}:
                    classification = f"shared {stream} after material without one item key"
                    evidence = "exact stream and P/A selectors retained; no item inferred from wording"
                elif not stream:
                    classification = "locked 0079 after-consumer record without a structured item key"
                    evidence = "exact job-local P/projection source-copy path and operation selector retained"
                else:
                    classification = f"locked local-A selector without item key: {local_payload.get('id', payload.get('record_type', 'record'))}"
                    evidence = "exact delta path/hash/operation selector retained; no item inferred from wording"
            elif source_path.endswith("realms-A-after-operations-mirrors-uses.jsonl"):
                classification = "locked realm operation mirror without an item key"
                evidence = "exact A/P operation and destination selector retained"
            elif source_path.endswith("derived-use-routing-after-realms-A.jsonl"):
                classification = "shared realm routing manifest without an item key"
                evidence = "manifest record retained as package-level routing policy"
            elif source_path.endswith("species-context-use-map.jsonl"):
                classification = "shared species context map; no object association supplied"
                evidence = "exact anchor and critical-text hash retained; context map is not an item-use binding"
            elif source_path.endswith("species-supplement-use-map.jsonl"):
                classification = "species supplement navigation record; no object association supplied"
                evidence = "exact navigation file/index/anchor retained; no item inferred from source surface"
            elif source_path.endswith("wanglin/uses.jsonl"):
                classification = f"Wanglin use record retained under exact review selector {payload.get('review_item', 'unknown')}"
                evidence = "locked effective-use-after and late-A source references; no item_id supplied"
            elif source_path.endswith("measures/base-map-overrides.jsonl"):
                classification = "shared measures predicate policy; no object owner"
                evidence = "locked R6 shared-rule pointers and preserve boundary"
            elif source_path.endswith("measures/prose-overrides.jsonl"):
                classification = "shared measures prose policy; no object owner"
                evidence = "locked source line, exact old/new span, and preserve boundary"
            else:
                classification = "package-level locked source record without an item key"
                evidence = "source path and exact payload retained"

        invalid = sorted(item_id for item_id in linked if not ID_RE.fullmatch(item_id) or item_id not in formal_item_ids)
        if invalid:
            raise ValueError(f"Routed item ids absent from formal M2 item table: {invalid}")
        linked = {item_id for item_id in linked if ID_RE.fullmatch(item_id)}
        cross = sorted(item_id for item_id in linked if item_id in member_packages and member_packages[item_id] != package)
        if cross:
            cross_package += 1
        if linked:
            direct_counts[package] += 1
        entry = {
            "source_record_key": row["source_record_key"],
            "unrouted_file_line_1_based": row["source_line_1_based"],
            "source_path": source_path,
            "source_sha256": source["source_sha256"],
            "source_record_number": source["record_number"],
            "route": source["route"],
            "package": package,
            "package_route_basis": package_basis,
            "linked_item_ids": sorted(linked, key=lambda value: int(value[4:])),
            "cross_package_item_ids": cross,
            "disposition_class": classification,
            "binding_evidence": evidence,
            "exact_after_consumer_ref": exact_join,
            "source_payload_sha256": canonical_sha(payload),
            "full_source_record_retained_at": "materialization/unrouted-actual-use-records.jsonl",
        }
        output.append(entry)
        package_counts[package] += 1
        class_counts[classification] += 1

    shutil.copyfile(raw_source, candidate / "materialization/unrouted-actual-use-records.jsonl")
    write_jsonl(candidate / "materialization/actual-use-routing-index.jsonl", output)
    summary_fields = ["package", "record_count", "item_linked_record_count", "unlinked_record_count"]
    summary_rows = []
    for package in sorted(package_counts):
        total = package_counts[package]
        linked_count = direct_counts[package]
        summary_rows.append({"package": package, "record_count": total, "item_linked_record_count": linked_count, "unlinked_record_count": total - linked_count})
    write_tsv(candidate / "materialization/actual-use-route-summary.tsv", summary_fields, summary_rows)
    class_summary = [{"disposition_class": key, "record_count": count} for key, count in sorted(class_counts.items())]
    write_tsv(candidate / "materialization/actual-use-route-class-summary.tsv", ["disposition_class", "record_count"], class_summary)
    return {"total_records": len(output), "all_source_records_retained": True, "package_count": len(package_counts), "records_by_package": dict(sorted(package_counts.items())), "directly_item_linked_records_by_package": dict(sorted(direct_counts.items())), "item_linked_records": sum(direct_counts.values()), "unlinked_records": len(output) - sum(direct_counts.values()), "cross_package_linked_records": cross_package, "disposition_classes": dict(sorted(class_counts.items())), "exact_NIE_bindings": sum(1 for row in output if row["source_path"].endswith("03FC14881462-nie-use-bindings.json") and row["exact_after_consumer_ref"]), "exact_after_consumer_joins": sum(1 for row in output if row["exact_after_consumer_ref"])}


def copy_provenance(candidate: Path) -> None:
    provenance = candidate / "provenance"
    provenance.mkdir(parents=True, exist_ok=True)
    copies = [
        (FB_CANDIDATE / "manifest.json", provenance / "fb-manifest.json"),
        (FB_CANDIDATE / "output-locks.json", provenance / "fb-output-locks.json"),
        (FN01_JOB / "build/handoff.md", provenance / "fn01-handoff.md"),
        (FN01_BUILD / "input-locks.json", provenance / "fn01-input-locks.json"),
        (FN01_BUILD / "output-locks.json", provenance / "fn01-output-locks.json"),
        (FN02_BUILD / "localized-after-delta.jsonl", provenance / "fn02-localized-after-delta.jsonl"),
        (FN02_BUILD / "correspondence.md", provenance / "fn02-correspondence.md"),
        (FN02_BUILD / "input-output-locks.json", provenance / "fn02-input-output-locks.json"),
        (FN03_BUILD / "enpr-local-payload.tsv", provenance / "fn03-enpr-local-payload.tsv"),
        (FN03_BUILD / "reconciliation.md", provenance / "fn03-reconciliation.md"),
        (FN03_BUILD / "output-locks.json", provenance / "fn03-output-locks.json"),
        (FD_REPORT, provenance / "fd-independent-verification.md"),
        (FP_REPORT, provenance / "fp-independent-verification.md"),
    ]
    for source, dest in copies:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    pending = candidate / "materialization/current-version-binding-pending.json"
    if pending.is_file():
        shutil.copyfile(pending, provenance / "fb-current-version-binding-pending.json")


def build_manifest(candidate: Path, input_lock: dict[str, Any], m2_merge: dict[str, Any], dossier_result: dict[str, Any], enpr_result: dict[str, Any], fn02_result: dict[str, Any], member_result: dict[str, Any], use_result: dict[str, Any], name_result: dict[str, Any]) -> dict[str, Any]:
    snapshot = read_json(M2_SNAPSHOT)
    script_hash = sha256_file(Path(__file__))
    old_manifest = read_json(FB_CANDIDATE / "manifest.json")
    upstream = {
        "candidate_manifest_sha256": sha256_file(FB_CANDIDATE / "manifest.json"),
        "candidate_output_lock_sha256": sha256_file(FB_CANDIDATE / "output-locks.json"),
        "fd_independent_verification_sha256": sha256_file(FD_REPORT),
        "fn01_output_lock_sha256": sha256_file(FN01_BUILD / "output-locks.json"),
        "fn02_input_output_lock_sha256": sha256_file(FN02_BUILD / "input-output-locks.json"),
        "fn03_output_lock_sha256": sha256_file(FN03_BUILD / "output-locks.json"),
        "fp_independent_verification_sha256": sha256_file(FP_REPORT),
    }
    manifest = {
        "schema_version": 1,
        "artifact": "single-combination M3 final candidate with current accepted M2 binding",
        "status": "mechanically combined candidate for producer confirmation; not accepted and not formally written",
        "generated_for": "2026-10-13",
        "reproducer": {"path": "compose_candidate.py", "sha256": script_hash, "mode": "standard-library copy/field merge/lock replay; no upstream writer"},
        "current_M2_binding": {
            "snapshot_path": "data/editorial/m2-chinese-nomenclature-snapshot.json",
            "snapshot_sha256": sha256_file(M2_SNAPSHOT),
            "chinese_projection_sha256": snapshot["chinese_projection_sha256"],
            "source_critical_sha256": snapshot["source_critical_sha256"],
            "item_count": snapshot["item_count"],
            "package_member_count": member_result["member_count"],
            "accepted_project_receipt_ids": {"producer": snapshot["producer_receipt_id"], "counter_review": snapshot["review_receipt_id"], "adjudication": snapshot["adjudication_receipt_id"]},
        },
        "inherited_FB_scope_snapshot": {"status": "historical FB scope counts; superseded by this continuation", "source_manifest_sha256": sha256_file(FB_CANDIDATE / "manifest.json"), "scope": old_manifest.get("scope", {})},
        "this_continuation": {
            "M2_item_merge": m2_merge,
            "formal_forms_origins_name_analysis_copied_exactly": True,
            "name_proposal_overlay": name_result,
            "dossier_rows": dossier_result,
            "FN02_localized_after_values": fn02_result,
            "FN03_local_precedent_ids": enpr_result,
            "package_members": member_result,
            "actual_use_routes": use_result,
        },
        "upstream_evidence": upstream,
        "non_acceptance": [
            "M3 remains false in data/editorial/gate.json; this artifact does not change acceptance states.",
            "No producer, counter-reviewer, adjudicator, receipt, signature, or literary completion status was fabricated.",
            "No research, naming choice, M4/TP5 work, pilot translation, or formal assembly was performed.",
            "FD and FP reports are reused only within their recorded mechanical scopes; FN02 independent verification is not claimed.",
        ],
        "input_lock_sha256": sha256_file(BUILD / "input-locks.json"),
    }
    write_json(candidate / "manifest.json", manifest)
    return manifest


def build_current_m2_binding(candidate: Path) -> None:
    snapshot = read_json(M2_SNAPSHOT)
    binding = {
        "schema_version": 1,
        "status": "bound to the current formally accepted M2 snapshot; M3 candidate remains unaccepted",
        "snapshot_path": "data/editorial/m2-chinese-nomenclature-snapshot.json",
        "snapshot_sha256": sha256_file(M2_SNAPSHOT),
        "chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "source_critical_sha256": snapshot["source_critical_sha256"],
        "item_count": snapshot["item_count"],
        "project_receipts": {"producer": snapshot["producer_receipt_id"], "counter_review": snapshot["review_receipt_id"], "adjudication": snapshot["adjudication_receipt_id"]},
        "candidate_install_condition": "M2 tables in nomenclature/ must retain the accepted Chinese projection; M3 remains subject to its own complete producer/counter-review/adjudicator chain.",
        "prior_pending_binding_preserved_at": "provenance/fb-current-version-binding-pending.json",
    }
    write_json(candidate / "materialization/current-version-binding.json", binding)
    pending = candidate / "materialization/current-version-binding-pending.json"
    if pending.exists():
        pending.unlink()


def candidate_diff(candidate: Path) -> list[dict[str, Any]]:
    old_lock = read_json(FB_CANDIDATE / "output-locks.json")
    old_hash = {row["path"]: row["sha256"] for row in old_lock["files"]}
    rows = []
    for path in sorted(candidate.rglob("*")):
        if not path.is_file() or path.name == "output-locks.json":
            continue
        rel = path.relative_to(candidate).as_posix()
        digest = sha256_file(path)
        before = old_hash.get(rel, "")
        if before == digest:
            continue
        action = "added" if not before else "modified"
        reason = "composite candidate source/materialization" if rel.startswith("candidate-root/") or rel.startswith("provenance/") else "current M2 binding, localized after values, precedent allocation, member integration, or exact route index"
        rows.append({"path": rel, "action": action, "before_sha256": before, "after_sha256": digest, "reason": reason})
    write_tsv(BUILD / "candidate-diff.tsv", ["path", "action", "before_sha256", "after_sha256", "reason"], rows)
    return rows


def lock_candidate(candidate: Path) -> dict[str, Any]:
    files = []
    for path in sorted(candidate.rglob("*")):
        if not path.is_file() or path == candidate / "output-locks.json":
            continue
        files.append({"path": path.relative_to(candidate).as_posix(), "sha256": sha256_file(path), "bytes": path.stat().st_size})
    lock = {"schema_version": 1, "status": "complete mechanical M3 candidate; not acceptance", "candidate_root": "candidate-combination", "file_count": len(files), "files": files, "self_hash_note": "output-locks.json is not recursively hashed"}
    write_json(candidate / "output-locks.json", lock)
    return lock


def verify_candidate_lock(candidate: Path) -> dict[str, Any]:
    lock = read_json(candidate / "output-locks.json")
    checked = 0
    for record in lock["files"]:
        path = candidate / record["path"]
        if not path.is_file() or sha256_file(path) != record["sha256"] or path.stat().st_size != record["bytes"]:
            raise ValueError(f"Candidate output lock verification failed: {record['path']}")
        checked += 1
    if checked != lock.get("file_count"):
        raise ValueError("Candidate output lock file_count mismatch")
    return {"verified_files": checked, "candidate_output_lock_sha256": sha256_file(candidate / "output-locks.json")}


def validate_with_pipeline(candidate: Path) -> dict[str, Any]:
    sys.path.insert(0, str(REPO / "scripts"))
    import novel_pipeline as pipeline  # noqa: PLC0415

    _config, _source, _lines, _records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    report = pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=candidate / "nomenclature",
        manifest_path=FORMAL_NOMENCLATURE / "manifest.json",
        research_sources_path=REPO / "data/research/sources.tsv",
        receipt_path=REPO / "data/governance/task-receipts.tsv",
        coverage_path=FORMAL_NOMENCLATURE / "n0-inventory-coverage.tsv",
        termbase_dir=REPO / "data/termbase",
        m2_seed_path=FORMAL_NOMENCLATURE / "m2-seed-obligations.tsv",
        m2_snapshot_path=M2_SNAPSHOT,
        _chinese_only=True,
    )
    snapshot = pipeline.validate_m2_nomenclature_snapshot(report, critical_sha, snapshot_path=M2_SNAPSHOT, receipt_path=REPO / "data/governance/task-receipts.tsv")
    nomenclature_errors = report.get("errors", [])
    error_categories = Counter(
        "unknown canonical_owner_id" if ": unknown canonical_owner_id " in error else "other"
        for error in nomenclature_errors
    )
    write_jsonl(BUILD / "candidate-validator-errors.jsonl", [
        {"validator": "validate_nomenclature", "category": "unknown canonical_owner_id" if ": unknown canonical_owner_id " in error else "other", "error": error}
        for error in nomenclature_errors
    ])
    write_jsonl(BUILD / "m2-snapshot-validator-errors.jsonl", [
        {"validator": "validate_m2_nomenclature_snapshot", "error": error}
        for error in snapshot.get("errors", [])
    ])
    result = {
        "validator": "scripts/novel_pipeline.py validate_nomenclature + validate_m2_nomenclature_snapshot; read-only; no m3-assemble",
        "source_critical_sha256": critical_sha,
        "candidate_chinese_projection_sha256": report.get("chinese_projection_sha256"),
        "m2_snapshot_projection_sha256": read_json(M2_SNAPSHOT).get("chinese_projection_sha256"),
        "nomenclature_valid": report.get("valid"),
        "nomenclature_error_count": len(report.get("errors", [])),
        "nomenclature_error_categories": dict(sorted(error_categories.items())),
        "complete_nomenclature_error_list": "candidate-validator-errors.jsonl",
        "nomenclature_errors": report.get("errors", [])[:30],
        "m2_snapshot_complete": snapshot.get("complete"),
        "m2_snapshot_error_count": len(snapshot.get("errors", [])),
        "complete_m2_snapshot_error_list": "m2-snapshot-validator-errors.jsonl",
        "m2_snapshot_errors": snapshot.get("errors", [])[:30],
        "candidate_projection_matches_accepted_snapshot": report.get("chinese_projection_sha256") == read_json(M2_SNAPSHOT).get("chinese_projection_sha256"),
        "read_only": True,
        "formal_files_written": False,
    }
    result["valid"] = result["nomenclature_valid"] is True and result["m2_snapshot_complete"] is True and result["candidate_projection_matches_accepted_snapshot"] is True
    write_json(BUILD / "validation-summary.json", result)
    return result


def make_reports(candidate: Path, input_lock: dict[str, Any], lock_report: dict[str, Any], m2_merge: dict[str, Any], name_result: dict[str, Any], dossier_result: dict[str, Any], enpr_result: dict[str, Any], fn02_result: dict[str, Any], member_result: dict[str, Any], use_result: dict[str, Any], validation: dict[str, Any], diff_rows: list[dict[str, Any]], candidate_lock: dict[str, Any]) -> None:
    thread_id = read_thread_id()
    write_json(BUILD / "task-metadata.json", {"thread_id": thread_id, "identity_source": "unique thread.started record in host-maintained stdout.jsonl", "role": "Luna/max mechanical combination and standard-ID allocation outlet", "literary_P_C_A": False, "receipt_or_acceptance": False})
    report = f"""# M3 mechanical combination reconciliation\n\nStatus: complete candidate for producer confirmation; not accepted, not formally written. The formal M1/M2 gate remains true and M3 remains false.\n\n## Bound inputs and checks\n\n- Accepted M2 snapshot: `{sha256_file(M2_SNAPSHOT)}`; Chinese projection: `{read_json(M2_SNAPSHOT)['chinese_projection_sha256']}`; 3,375 snapshot items.\n- Locked input trees verified: FB {lock_report['fb_files']} files, FN01 {lock_report['fn01_files']} files, FN01 {lock_report['fn01_inputs']} source locks, FN02 {lock_report['fn02_inputs']} inputs + {lock_report['fn02_source_artifacts']} source artifacts, FN03 {lock_report['fn03_inputs']} inputs and {lock_report['fn03_outputs']} outputs. FD and FP reports were reused at their declared mechanical scopes. FN01/FN03 historical source lock entries were recorded but not replayed; the FN01/02 locked producer script hash differs from the current pipeline hash, so upstream outputs were reused and the current pipeline was used only for read-only M2 validation.\n- Existing pipeline read-only validation: candidate Chinese projection matches the accepted snapshot. `validate_nomenclature` returned {validation['nomenclature_valid']} with {validation['nomenclature_error_count']} errors, all {validation['nomenclature_error_categories'].get('unknown canonical_owner_id', 0)} unknown `canonical_owner_id` references from preserved M3 candidate fields absent from the current termbase; the itemized list is `build/candidate-validator-errors.jsonl`. `validate_m2_nomenclature_snapshot` returned {validation['m2_snapshot_complete']} because it requires `chinese_research_complete` from that same report; its exact error is in `build/m2-snapshot-validator-errors.jsonl`. The direct candidate projection hash matches accepted M2; formal M1/M2 acceptance remains unchanged. No `m3-assemble` or formal write ran.\n\n## Combination\n\n- Candidate contains 3,375 current M2 item rows and all 3,355 active M3 members across 18 groups. The 37 reserved active items `NOM-003359`–`NOM-003395` were added using current formal Chinese fields and their exact existing owner selection; the 20 retired rows remain present outside active membership.\n- The 8,008 existing dossier-history rows `DOS-000001`–`DOS-008008` were checked unchanged and retained. FN01's 3,355 unreceipted preparation rows `DOS-008009`–`DOS-011363` were appended without adding P/C/A receipts.\n- `forms.tsv`, `chinese-origins.tsv`, and `name-analysis.tsv` are exact current formal M2 copies. The 13 current origin receipt links and 106 current NAME receipt links therefore follow the accepted chain. The 270 FB-only pinyin/strategy proposals are isolated in `materialization/m3-name-proposal-overlay.jsonl`; stale review receipt IDs were not carried.\n- FN02's 30 after values were installed only after all exact carrier before-values matched. {fn02_result['exact_rendering_rows_updated']} selected REND rows were updated; {fn02_result['conditional_only_rendering_detaches']} conditional-only REND link was removed from the active main while its prior REND candidate remains preserved as proposed history; {fn02_result['multi_form_or_held_items_without_selected_rend']} held/multi-form rows remain without selected REND. The nine no-delta dispatch controls remain unchanged.\n- FN03's 21 source rows were appended as `ENPR-002741`–`ENPR-002761`, with a one-to-one local-key map. FP's independent report is attached as scope-limited evidence; this task did not accept the external conclusions.\n- The 6,459 FN01 unrouted source records are all retained byte-for-byte with an exact package route index. {use_result['item_linked_records']} rows have structured or exact-key item links; {use_result['unlinked_records']} remain package-level, shared, bounded, or explicitly excluded records. The 175 NIE use bindings all matched their locked after-consumer rows on source file, line, anchor, span, and surface. No association was inferred from English wording.\n- The candidate diff contains {len(diff_rows)} added or modified paths. Four owner-category holds, owner field proposals, category/phonology/type/lifecycle holds, ENT-0348 holds, and source-side historical projections remain inherited unchanged.\n\n## Remaining independent work\n\nThe candidate still needs the exact literary producer confirmation and the separate counter-review and adjudication chain required for M3. Four owner-category interfaces remain unresolved; the seven inherited single-field expression holds and the technical FR type/digit candidate remain as held. Some raw after records have no structured single-item key; their full payload, exact source selector, source package, and bounded disposition are in `materialization/actual-use-routing-index.jsonl` for local P handling. No whole-package rereview is requested by this mechanical report.\n\nOutput candidate: `candidate-combination/`\nCandidate file lock: `{sha256_file(candidate / 'output-locks.json')}`\nTask identity: `{thread_id}` (read from this job's unique `thread.started`; not a receipt or signature).\n"""
    (BUILD / "reconciliation-report.md").write_text(report, encoding="utf-8", newline="\n")
    handoff = f"""# Handoff\n\nThe complete, nonaccepted candidate is `build/candidate-combination/`. Its internal output lock covers {candidate_lock['file_count']} files and hashes to `{sha256_file(candidate / 'output-locks.json')}`. The main task can consume the package member JSONLs, current M2 binding, FN02 applied surfaces, ENPR allocation map, and exact 6,459-row route index directly.\n\nM1/M2 remain accepted; M3 remains false. The standard-library pipeline read-only validation found that the candidate Chinese projection matches accepted M2, but returned `valid=false`: all {validation['nomenclature_error_categories'].get('unknown canonical_owner_id', 0)} nomenclature errors are preserved candidate `canonical_owner_id` references absent from the current termbase, and the snapshot validator consequently reports `complete=false`. The complete error list is `build/candidate-validator-errors.jsonl`; no accepted M2 field, formal gate, or termbase entry was changed. No literary P/C/A work, receipts, acceptance, formal writes, or M3 assembly occurred. The 270 NAME proposals remain a separate unaccepted overlay; 21 ENPR rows use the single allocation range `ENPR-002741`–`ENPR-002761`; all 6459 original use rows remain preserved.\n\nSee `build/reconciliation-report.md`, `build/candidate-diff.tsv`, `build/input-locks.json`, and `build/output-locks.json`. FN02 independent verification is not claimed. The exact thread identity recorded for this work is `{thread_id}` from `stdout.jsonl`'s `thread.started` event; no receipt or signature was made.\n"""
    (BUILD / "handoff.md").write_text(handoff, encoding="utf-8", newline="\n")


def build() -> None:
    input_lock, lock_report = verify_inputs()
    BUILD.mkdir(parents=True, exist_ok=True)
    write_json(BUILD / "input-locks.json", input_lock)

    if CANDIDATE.exists():
        resolved = CANDIDATE.resolve()
        if resolved.parent != BUILD.resolve() or resolved.name != "candidate-combination":
            raise ValueError(f"Refusing to replace unexpected candidate target: {resolved}")
        shutil.rmtree(resolved)
    shutil.copytree(FB_CANDIDATE, CANDIDATE)
    copy_provenance(CANDIDATE)
    # The old self-lock and pending manifest are copied to provenance first.
    (CANDIDATE / "output-locks.json").unlink(missing_ok=True)
    (CANDIDATE / "manifest.json").write_bytes((CANDIDATE / "provenance/fb-manifest.json").read_bytes())
    copy_after_count = copy_after_consumer_sources(CANDIDATE)

    m2_merge = update_candidate_m2(CANDIDATE)
    name_result = preserve_name_proposals(CANDIDATE)
    dossier_result = merge_dossiers(CANDIDATE)
    enpr_result = append_enpr(CANDIDATE)
    members, member_packages, member_result = install_members(CANDIDATE)
    fn02_result = update_fn02(CANDIDATE, members)
    # Member values are written after FN02 has updated the in-memory records.
    for package in sorted(set(member_packages.values())):
        rows = [row for row in members.values() if row["original_package"] == package]
        rows.sort(key=lambda row: int(row["item_id"][4:]))
        write_jsonl(CANDIDATE / "packages" / package / "members.jsonl", rows)
    use_result = actual_use_routing(CANDIDATE, member_packages)
    build_current_m2_binding(CANDIDATE)

    # Preserve the upstream lock/manifest as provenance, while writing a current
    # composite manifest and current candidate lock in this isolated output.
    manifest = build_manifest(CANDIDATE, input_lock, m2_merge, dossier_result, enpr_result, fn02_result, member_result, use_result, name_result)
    (BUILD / "compose_candidate.py").write_bytes(Path(__file__).read_bytes())
    (CANDIDATE / "provenance" / "fn01-after-consumer-file-count.json").write_text(json.dumps({"copied_files": copy_after_count}, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Existing pipeline validators are read-only. The custom M3 assembler is not run.
    validation = validate_with_pipeline(CANDIDATE)
    diffs = candidate_diff(CANDIDATE)
    candidate_lock = lock_candidate(CANDIDATE)
    candidate_verify = verify_candidate_lock(CANDIDATE)
    write_json(BUILD / "candidate-verification.json", {"candidate_lock": candidate_verify, "input_lock_counts": lock_report, "m2_pipeline_validation": validation, "after_consumer_source_files_copied": copy_after_count, "candidate_diff_rows": len(diffs), "manifest_sha256": sha256_file(CANDIDATE / "manifest.json")})
    make_reports(CANDIDATE, input_lock, lock_report, m2_merge, name_result, dossier_result, enpr_result, fn02_result, member_result, use_result, validation, diffs, candidate_lock)

    output_files = []
    for path in sorted(BUILD.rglob("*")):
        if path.is_file() and path.name != "output-locks.json":
            output_files.append({"path": path.relative_to(BUILD).as_posix(), "sha256": sha256_file(path), "bytes": path.stat().st_size})
    out_lock = {"schema_version": 1, "status": "job-local mechanically reproducible M3 candidate; no acceptance", "output_root": "build", "file_count": len(output_files), "files": output_files, "self_hash_note": "output-locks.json is not recursively hashed"}
    write_json(BUILD / "output-locks.json", out_lock)
    print(json.dumps({"candidate": str(CANDIDATE), "candidate_lock": candidate_verify, "build_output_file_count": len(output_files), "actual_use": use_result, "m2_validation": validation}, ensure_ascii=False, indent=2))


def verify_outputs() -> None:
    if not CANDIDATE.is_dir():
        raise FileNotFoundError(f"Candidate directory missing: {CANDIDATE}")
    candidate_report = verify_candidate_lock(CANDIDATE)
    build_lock_path = BUILD / "output-locks.json"
    build_lock = read_json(build_lock_path)
    checked = 0
    for record in build_lock["files"]:
        path = BUILD / record["path"]
        if not path.is_file() or sha256_file(path) != record["sha256"] or path.stat().st_size != record["bytes"]:
            raise ValueError(f"Build output lock verification failed: {record['path']}")
        checked += 1
    if checked != build_lock.get("file_count"):
        raise ValueError("Build output lock file_count mismatch")
    print(json.dumps({"candidate": candidate_report, "build_verified_files": checked}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="verify existing output locks without writing")
    args = parser.parse_args()
    if args.verify:
        verify_outputs()
    else:
        build()


if __name__ == "__main__":
    main()
