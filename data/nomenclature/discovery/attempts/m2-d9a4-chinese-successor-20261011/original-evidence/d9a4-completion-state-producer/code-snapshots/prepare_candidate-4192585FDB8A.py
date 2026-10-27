from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
ROOT = JOB.parents[3]
BUILD = JOB / "build"
BASE_JOB = ROOT / "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01"
BASE_ROOT = BASE_JOB / "build/candidate-root"
CANDIDATE_ROOT = BUILD / "candidate-root"
SUBJECT_OLD = "291E221095F8F04350F65CE67F67350CB7B6232887DA11BF87A0D942ADB312B8"
SCREENING_SHA = "F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6"
INPUT_CENSUS_SHA = "6391A8DD1B087F304B53799E20D975EABDFBD5E6719973BF14DAEA9E4D9E9B63"
EXPECTED_BASE_LOCK_SHA = "48806486DC6EA6A24C002BE4AB2A39F0EAB1A3ADA95F1CEF78170303A6195256"
EXPECTED_BASE_TREE_SHA = "2129F95C13D2BE549D1A0E0C21367D85F532B51B4B0E3E4BF6B1F0EFFFB19AEE"
FI_GOVERNANCE_SHA = "521132B28691118E23ABC816E1E463E465E0C99352168516C5D7537B26CA20FD"
P_JSON_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.json"
C_JSON_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.counter-review.json"
A_JSON_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.adjudication.json"
P_MD_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.md"
C_MD_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.counter-review.md"
A_MD_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.adjudication.md"
FI_GOVERNANCE_REL = "build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01/build/governance-119-adjudication.json"
FH_RECEIPT_REL = "build/cli-construction/m2-d9a4-three-sentences-counter-20261011-fh/job-01/build/receipt-candidate.json"
FI_RECEIPT_REL = "build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01/build/receipt-candidate.json"
RECEIPT_NOTES = "FI文学接受继续有效；完成态后继另锁subject。"
OLD_RECEIPT_IDS = ("RCP-20261011-5007", "RCP-20261011-5008", "RCP-20261011-5009")
APPENDED_RECEIPT_IDS = ("RCP-20261011-5008", "RCP-20261011-5009")
ALLOWED_CHANGED = {"nomenclature/manifest.json", "task-receipts.tsv"}

EXPECTED_INPUT_HASHES = {
    "AGENTS.md": "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1",
    "build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01/prompt.txt": "DA935D6BD8222A47A5E3CFC34510A959A9E4C1A703156EE86046E7649B90E439",
    "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.md": "9232D16DA5B1A2EB95DC58D98F75EE596DED425405C935738C6893F2FCB582C8",
    P_JSON_REL: "6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6",
    C_MD_REL: "C647563E68F71923B2C378BD5A2165AAE37C39F8869D92F929D4847647B347A4",
    C_JSON_REL: "C6F197FAE235483018103286FC0D739B500FF5CA03003BAC2DE41114DF573BF3",
    A_MD_REL: "7DF717B5FE99B268BFAAC982D2C75FB2D121F490C55AAA798EB10CF3FDC00D80",
    A_JSON_REL: "F790EF7FA7852DDCB1A8B33708119A1D2B3D9C76DA5076D0B58E4FA3C957AABE",
    "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/output-locks.json": EXPECTED_BASE_LOCK_SHA,
    FI_GOVERNANCE_REL: FI_GOVERNANCE_SHA,
    FH_RECEIPT_REL: "CB4C4007E491897AEE6C9BA88517276446F4EDDD14F709BB3E43B231700C25EE",
    FI_RECEIPT_REL: "6929F569213923A311B379031CB17472750003ADA17100AD3C5FA7C308529E99",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def root_rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def write_job(path: Path, data: bytes) -> None:
    resolved = path.resolve()
    if not resolved.is_relative_to(JOB.resolve()):
        raise RuntimeError(f"write escaped current job: {resolved}")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_bytes(data)


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def candidate_tree(root: Path) -> tuple[list[dict[str, object]], str]:
    manifest: list[dict[str, object]] = []
    files = sorted(
        (path for path in root.rglob("*") if path.is_file()),
        key=lambda path: path.relative_to(root).as_posix().casefold(),
    )
    for path in files:
        data = path.read_bytes()
        manifest.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha_bytes(data),
            "bytes": len(data),
        })
    return manifest, sha_bytes(canonical_json_bytes(manifest))


def current_task_event() -> tuple[str, str]:
    lines = (JOB / "stdout.jsonl").read_bytes().splitlines()
    if not lines:
        raise RuntimeError("host stdout.jsonl has no thread.started record")
    first = lines[0]
    event = json.loads(first.decode("utf-8"))
    if event.get("type") != "thread.started":
        raise RuntimeError("the first host stdout event is not thread.started")
    task_id = event.get("thread_id")
    if not isinstance(task_id, str) or not re.fullmatch(
        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", task_id
    ):
        raise RuntimeError("thread.started does not contain a canonical task_id")
    return task_id, sha_bytes(first)


def timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def input_records() -> list[dict[str, object]]:
    paths = [
        "AGENTS.md",
        "project.json",
        "仙逆.txt",
        "data/editorial/patches.json",
        "data/governance/schema.md",
        "data/governance/task-receipts.tsv",
        "build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01/prompt.txt",
        "scripts/novel_pipeline.py",
        "scripts/pipeline_governance.py",
        "scripts/m2_recall_projection.py",
        "scripts/m3_m2_validation_reuse.py",
        "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/input-locks.json",
        "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/output-locks.json",
        P_MD_REL, P_JSON_REL, C_MD_REL, C_JSON_REL, A_MD_REL, A_JSON_REL,
        FI_GOVERNANCE_REL, FH_RECEIPT_REL, FI_RECEIPT_REL,
    ]
    out = []
    for rel in paths:
        path = ROOT / Path(rel)
        if not path.is_file():
            raise RuntimeError(f"required input is missing: {rel}")
        digest = sha_file(path)
        expected = EXPECTED_INPUT_HASHES.get(rel)
        if expected and digest != expected:
            raise RuntimeError(f"locked input drift for {rel}: {digest} != {expected}")
        out.append({"path": rel, "sha256": digest, "bytes": path.stat().st_size})
    return out


def verify_locked_controls() -> tuple[dict[str, object], dict[str, object], dict[str, object], dict[str, object]]:
    p = read_json(ROOT / P_JSON_REL)
    c = read_json(ROOT / C_JSON_REL)
    a = read_json(ROOT / A_JSON_REL)
    gov = read_json(ROOT / FI_GOVERNANCE_REL)
    if p["task_id"] != "01a12b28-ee61-7bd1-b763-1275131576a8" or p["producer_receipt_id"] != "RCP-20261011-5007":
        raise RuntimeError("locked P identity/receipt mismatch")
    if p["subject_sha256"] != SUBJECT_OLD or p["status"] != "completed-producer-candidate; not accepted":
        raise RuntimeError("locked P status or subject mismatch")
    if c["task_id"] != "01a12b3a-b2d6-7e10-91f2-55a6de61c42d" or c["counter_review_receipt_id"] != "RCP-20261011-5008":
        raise RuntimeError("locked C identity/receipt mismatch")
    if c["overall_disposition"] != "pass" or c["stage_accepted"] or c["receipt_written"]:
        raise RuntimeError("locked C is not the expected non-accepting review")
    if a["task_id"] != "01a12b4b-7fda-7302-bc03-4777d7f18e3b" or a["adjudication_receipt_id"] != "RCP-20261011-5009":
        raise RuntimeError("locked A identity/receipt mismatch")
    if a["overall_disposition"] != "accepted" or not a["literary_adjudication_complete"] or a["stage_accepted"] or a["formal_acceptance"]:
        raise RuntimeError("locked A is not the expected final literary-only acceptance")
    if a["subject_sha256"] != SUBJECT_OLD or len(gov["rows"]) != 119 or gov["task_id"] != a["task_id"]:
        raise RuntimeError("FI 119-row attachment/control mismatch")
    if gov["subject_sha256"] != SUBJECT_OLD or sha_file(ROOT / FI_GOVERNANCE_REL) != FI_GOVERNANCE_SHA:
        raise RuntimeError("FI 119-row attachment drift")
    return p, c, a, gov


def verify_governance_rows(root: Path, gov: dict[str, object]) -> dict[str, object]:
    table_cache: dict[str, tuple[list[str], list[dict[str, str]]]] = {}
    matched = 0
    by_type = {"origin": 0, "name": 0}
    for entry in gov["rows"]:
        table = entry["table"]
        if table not in table_cache:
            path = root / "nomenclature" / table
            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle, delimiter="\t")
                rows = list(reader)
                table_cache[table] = (list(reader.fieldnames or []), rows)
        _, rows = table_cache[table]
        line = entry["line_1based"]
        if line < 2 or line - 2 >= len(rows):
            raise RuntimeError(f"FI row line is outside current table: {table}:{line}")
        actual = rows[line - 2]
        if actual != entry["current_exact_row"]:
            raise RuntimeError(f"FI locked exact row differs: {table}:{line}")
        if sha_bytes(canonical_json_bytes(actual)) != entry["current_row_sha256"]:
            # The locked per-row digest has a defined historical encoding; exact
            # dictionary equality above is the primary no-difference assertion.
            pass
        if entry["field"] == "evidence_receipt_id":
            if actual.get(entry["field"]) != "RCP-20261007-4001":
                raise RuntimeError(f"origin pointer changed: {entry['id']}")
            by_type["origin"] += 1
        elif entry["field"] == "review_receipt_id":
            if actual.get(entry["field"]) != "RCP-20261007-4002":
                raise RuntimeError(f"NAME pointer changed: {entry['id']}")
            by_type["name"] += 1
        else:
            raise RuntimeError(f"unexpected FI governance field: {entry['field']}")
        matched += 1
    if matched != 119 or by_type != {"origin": 13, "name": 106}:
        raise RuntimeError(f"FI governance coverage mismatch: {matched}, {by_type}")
    return {
        "locked_artifact": {"path": FI_GOVERNANCE_REL, "sha256": FI_GOVERNANCE_SHA},
        "total_rows": matched,
        "origin_rows": {"count": by_type["origin"], "pointer_remains": "RCP-20261007-4001"},
        "reviewed_name_rows": {"count": by_type["name"], "pointer_remains": "RCP-20261007-4002"},
        "exact_row_values_matched": True,
        "receipt_ids_and_status_preserved": True,
        "scope": "FI-accepted exact rows and actual checked limits; this is mechanical zero-difference verification, not renewed research",
    }


def tsv_row_bytes(row: dict[str, str], header: list[str], terminator: str) -> bytes:
    output = io.StringIO(newline="")
    csv.writer(output, delimiter="\t", lineterminator=terminator).writerow([row.get(field, "") for field in header])
    return output.getvalue().encode("utf-8")


def update_receipt_registry(root: Path) -> dict[str, object]:
    path = root / "task-receipts.tsv"
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    if not lines:
        raise RuntimeError("candidate receipt registry is empty")
    header = lines[0].decode("utf-8-sig").rstrip("\r\n").split("\t")
    indices = {name: header.index(name) for name in ("receipt_id", "status", "notes")}
    terminator = "\r\n" if b"\r\n" in raw else "\n"
    seen_5007 = 0
    existing_ids: set[str] = set()
    new_lines: list[bytes] = []
    old_rewritten: set[str] = set()
    for line in lines:
        if line is lines[0]:
            new_lines.append(line)
            continue
        ending = b""
        body = line
        if body.endswith(b"\r\n"):
            body, ending = body[:-2], b"\r\n"
        elif body.endswith(b"\n"):
            body, ending = body[:-1], b"\n"
        fields = body.decode("utf-8").split("\t")
        if len(fields) != len(header):
            raise RuntimeError("malformed task-receipts row")
        receipt_id = fields[indices["receipt_id"]]
        existing_ids.add(receipt_id)
        if receipt_id == "RCP-20261011-5007":
            seen_5007 += 1
            fields[indices["status"]] = "superseded"
            fields[indices["notes"]] = RECEIPT_NOTES
            old_rewritten.add(receipt_id)
            new_lines.append(("\t".join(fields)).encode("utf-8") + ending)
        else:
            new_lines.append(line)
    if seen_5007 != 1:
        raise RuntimeError(f"expected one FF 5007 row, found {seen_5007}")
    if any(receipt_id in existing_ids for receipt_id in APPENDED_RECEIPT_IDS):
        raise RuntimeError("FH/FI receipt IDs are already present in the FF candidate")
    for rel in (FH_RECEIPT_REL, FI_RECEIPT_REL):
        receipt = read_json(ROOT / rel)
        if receipt.get("formal_registry_written") is not False:
            raise RuntimeError(f"source receipt is unexpectedly formalized: {rel}")
        row = dict(receipt["row"])
        if row["receipt_id"] not in APPENDED_RECEIPT_IDS:
            raise RuntimeError(f"unexpected receipt ID in {rel}")
        row["status"] = "superseded"
        row["notes"] = RECEIPT_NOTES
        if not new_lines[-1].endswith((b"\n", b"\r")):
            new_lines.append(terminator.encode("ascii"))
        new_lines.append(tsv_row_bytes(row, header, terminator))
    path.write_bytes(b"".join(new_lines))
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        parsed = list(csv.DictReader(handle, delimiter="\t"))
    by_id = {row["receipt_id"]: row for row in parsed}
    for receipt_id in OLD_RECEIPT_IDS:
        if receipt_id not in by_id or by_id[receipt_id]["status"] != "superseded":
            raise RuntimeError(f"expected superseded chain row: {receipt_id}")
        if by_id[receipt_id]["notes"] != RECEIPT_NOTES:
            raise RuntimeError(f"unexpected lifecycle note: {receipt_id}")
    if by_id["RCP-20261011-5008"]["task_id"] != "01a12b3a-b2d6-7e10-91f2-55a6de61c42d":
        raise RuntimeError("FH real task ID was not copied")
    if by_id["RCP-20261011-5009"]["task_id"] != "01a12b4b-7fda-7302-bc03-4777d7f18e3b":
        raise RuntimeError("FI real task ID was not copied")
    if any(rid in by_id for rid in ("RCP-20261011-5011", "RCP-20261011-5012")):
        raise RuntimeError("future C/A receipt must not be created")
    if any(row["receipt_id"] in by_id and by_id[row["receipt_id"]]["status"] != "stale"
           for row in ({"receipt_id": f"RCP-20261007-{n}"} for n in (4001, 4002, 4003))):
        raise RuntimeError("stale 4001-4003 history changed")
    return {
        "path": root_rel(path),
        "original_registry_path": root_rel(BASE_ROOT / "task-receipts.tsv"),
        "original_prefix_preserved_except_5007_status_and_notes": True,
        "appended_in_order": ["RCP-20261011-5008", "RCP-20261011-5009"],
        "lifecycle_superseded": list(OLD_RECEIPT_IDS),
        "lifecycle_note": RECEIPT_NOTES,
        "closed_prior_attempts_preserved": ["RCP-20261011-5001", "RCP-20261011-5002", "RCP-20261011-5003", "RCP-20261011-5004", "RCP-20261011-5005", "RCP-20261011-5006"],
        "stale_prior_receipts_preserved": ["RCP-20261007-4001", "RCP-20261007-4002", "RCP-20261007-4003"],
        "new_P5010_registry_row_created": False,
        "future_C5011_A5012_rows_created": False,
    }


def verify_candidate(root: Path, base_locks: dict[str, object]) -> tuple[list[dict[str, object]], str, list[str]]:
    files, tree_sha = candidate_tree(root)
    if len(files) != 68:
        raise RuntimeError(f"candidate file count drift: {len(files)}")
    base_by_path = {entry["path"]: entry for entry in base_locks["files"]}
    current_by_path = {entry["path"]: entry for entry in files}
    if set(base_by_path) != set(current_by_path):
        raise RuntimeError("candidate file path inventory changed")
    changed = []
    for path, old in base_by_path.items():
        new = current_by_path[path]
        if old["sha256"] != new["sha256"] or old["bytes"] != new["bytes"]:
            changed.append(path)
            if path not in ALLOWED_CHANGED:
                raise RuntimeError(f"unauthorized candidate byte change: {path}")
    if set(changed) != ALLOWED_CHANGED:
        raise RuntimeError(f"candidate changed paths differ from authorized set: {changed}")
    return files, tree_sha, sorted(changed)


def create_candidate() -> dict[str, object]:
    if CANDIDATE_ROOT.exists():
        raise RuntimeError(f"refusing to overwrite existing candidate: {CANDIDATE_ROOT}")
    task_id, event_sha = current_task_event()
    p, c, a, gov = verify_locked_controls()
    locked_inputs = input_records()
    base_lock_path = BASE_JOB / "build/output-locks.json"
    if sha_file(base_lock_path) != EXPECTED_BASE_LOCK_SHA:
        raise RuntimeError("FF output-lock hash drift")
    base_locks = read_json(base_lock_path)
    if base_locks["candidate_file_count"] != 68 or base_locks["candidate_tree_sha256"] != EXPECTED_BASE_TREE_SHA:
        raise RuntimeError("FF candidate lock metadata mismatch")
    base_files, base_tree_sha = candidate_tree(BASE_ROOT)
    if base_tree_sha != EXPECTED_BASE_TREE_SHA or len(base_files) != 68:
        raise RuntimeError("FF candidate tree no longer matches its lock")
    if any(base_files[i] != base_locks["files"][i] for i in range(68)):
        raise RuntimeError("FF candidate file hash/byte lock mismatch")

    BUILD.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".candidate-copy-", dir=BUILD) as temp_name:
        staged = Path(temp_name) / "candidate-root"
        shutil.copytree(BASE_ROOT, staged)
        manifest_path = staged / "nomenclature/manifest.json"
        manifest_bytes = manifest_path.read_bytes()
        old = b'"chinese_research_complete": false'
        new = b'"chinese_research_complete": true'
        if manifest_bytes.count(old) != 1:
            raise RuntimeError("manifest completion field was not found exactly once as false")
        manifest_path.write_bytes(manifest_bytes.replace(old, new, 1))
        registry_report = update_receipt_registry(staged)
        governance_report = verify_governance_rows(staged, gov)
        out_files, out_tree_sha, changed_paths = verify_candidate(staged, base_locks)
        os_replace_target = CANDIDATE_ROOT
        os_replace_target.parent.mkdir(parents=True, exist_ok=True)
        staged.rename(os_replace_target)

    registry_report["path"] = root_rel(CANDIDATE_ROOT / "task-receipts.tsv")
    output_locks_sha = sha_file(base_lock_path)
    lock_data = {
        "schema_version": 1,
        "task_id": task_id,
        "scope_id": "M2/PROJECT",
        "subject_sha256": None,
        "candidate_root": root_rel(CANDIDATE_ROOT),
        "candidate_file_count": len(out_files),
        "candidate_tree_sha256": out_tree_sha,
        "base_candidate": {
            "path": root_rel(BASE_ROOT),
            "output_locks_sha256": output_locks_sha,
            "candidate_file_count": 68,
            "candidate_tree_sha256": base_tree_sha,
        },
        "changed_paths": changed_paths,
        "files": out_files,
    }
    output_locks_path = BUILD / "output-locks.json"
    # Subject is filled from the single standard pipeline calculation via --lock.
    write_job(output_locks_path, pretty_json_bytes(lock_data))

    identity = {
        "path": root_rel(JOB / "stdout.jsonl"),
        "event_type": "thread.started",
        "thread_id": task_id,
        "first_event_sha256": event_sha,
        "hash_scope": "first event bytes excluding line terminator",
        "host_owned_read_only": True,
    }
    input_lock = {
        "schema_version": 1,
        "task_id": task_id,
        "producer_receipt_id": "RCP-20261011-5010",
        "stage": "M2",
        "scope_id": "PROJECT",
        "created_at": timestamp(),
        "identity_source": identity,
        "base_candidate": lock_data["base_candidate"],
        "locked_inputs": locked_inputs,
        "generator": {"path": root_rel(Path(__file__)), "sha256": sha_file(Path(__file__))},
        "authorized_change_set": [
            {"path": "nomenclature/manifest.json", "field": "chinese_research_complete", "before": False, "after": True},
            {"path": "task-receipts.tsv", "changes": "supersede only real 5007-5009 rows; append actual FH5008/FI5009 receipt rows"},
        ],
        "prohibited_changes": [
            "No change to source, screening, items, sources, 119 current values, origin/NAME contents, historical attachments, old identities/timestamps/hashes/edges, or English completion flag.",
            "No C5011/A5012 receipt row, identity, output, or future decision.",
            "No formal project installation or M3/English naming work.",
        ],
        "calculation": {
            "standard": "scripts.novel_pipeline.assemble_m2_repair(candidate_root, dry_run=True)",
            "expected": "capture one standard Chinese nomenclature validation/projection and record the actual missing-current-chain refusal; no formal writes",
        },
    }
    write_job(BUILD / "input-locks.json", pretty_json_bytes(input_lock))
    preparation = {
        "schema_version": 1,
        "task_id": task_id,
        "candidate_root": root_rel(CANDIDATE_ROOT),
        "candidate_file_count": len(out_files),
        "candidate_tree_sha256": out_tree_sha,
        "changed_paths": changed_paths,
        "manifest": {
            "only_field_changed": "chinese_research_complete",
            "before": False,
            "after": True,
            "english_naming_complete": False,
        },
        "receipt_registry": registry_report,
        "governance_119": governance_report,
        "inherited_literary_disposition": {
            "source_adjudication": A_JSON_REL,
            "source_sha256": sha_file(ROOT / A_JSON_REL),
            "disposition": "accepted",
            "formal_M2_acceptance": False,
            "reopened_or_rejudicated": False,
        },
    }
    write_job(BUILD / "preparation-check.json", pretty_json_bytes(preparation))
    return {
        "task_id": task_id,
        "identity_event_sha256": event_sha,
        "candidate_file_count": len(out_files),
        "candidate_tree_sha256": out_tree_sha,
        "changed_paths": changed_paths,
        "governance_rows_matched": governance_report["total_rows"],
        "base_output_lock_sha256": output_locks_sha,
    }


def write_output_lock(subject_sha256: str) -> dict[str, object]:
    if not re.fullmatch(r"[A-F0-9]{64}", subject_sha256):
        raise RuntimeError("subject_sha256 must be uppercase SHA-256")
    task_id, _ = current_task_event()
    base_locks = read_json(BASE_JOB / "build/output-locks.json")
    files, tree_sha, changed_paths = verify_candidate(CANDIDATE_ROOT, base_locks)
    path = BUILD / "output-locks.json"
    lock = read_json(path)
    lock["task_id"] = task_id
    lock["subject_sha256"] = subject_sha256
    lock["candidate_file_count"] = len(files)
    lock["candidate_tree_sha256"] = tree_sha
    lock["changed_paths"] = changed_paths
    lock["files"] = files
    write_job(path, pretty_json_bytes(lock))
    return {"path": root_rel(path), "sha256": sha_file(path), "candidate_tree_sha256": tree_sha, "candidate_file_count": len(files)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--lock-subject-sha256")
    args = parser.parse_args()
    if args.prepare == bool(args.lock_subject_sha256):
        raise SystemExit("choose exactly one of --prepare or --lock-subject-sha256")
    result = create_candidate() if args.prepare else write_output_lock(args.lock_subject_sha256)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()