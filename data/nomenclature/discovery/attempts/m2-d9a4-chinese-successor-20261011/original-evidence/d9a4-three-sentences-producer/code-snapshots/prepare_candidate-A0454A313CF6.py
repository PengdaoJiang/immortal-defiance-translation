from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(r".")
JOB = Path(__file__).resolve().parent.parent
BASE_JOB = ROOT / "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01"
BASE_ROOT = BASE_JOB / "build/candidate-root"
CANDIDATE_ROOT = JOB / "build/candidate-root"
P_JSON_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.json"
P_MD_REL = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.md"
INPUT_LOCK_REL = "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/input-locks.json"
OUTPUT_LOCK_REL = "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/output-locks.json"
CHECK_REL = "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/standard-check.json"
HANDOFF_REL = "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/handoff-locks.json"
P_RECEIPT = "RCP-20261011-5007"
C_RECEIPT_RESERVED = "RCP-20261011-5008"
A_RECEIPT_RESERVED = "RCP-20261011-5009"
EXPECTED_CRITICAL_SHA = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
EXPECTED_PRIOR_SHA = "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC"
EXPECTED_BASE_TREE = "BA6BF9A2DB02CFA216334E9216BDF35DA1AB687DF48F60A3667930C9B0328522"

SOURCE_PATHS = {
    "workspace_rules": "AGENTS.md",
    "project_config": "project.json",
    "immutable_baseline": "仙逆.txt",
    "editorial_patches": "data/editorial/patches.json",
    "pipeline": "scripts/novel_pipeline.py",
    "pipeline_governance": "scripts/pipeline_governance.py",
    "m2_recall_projection": "scripts/m2_recall_projection.py",
    "m3_m2_validation_reuse": "scripts/m3_m2_validation_reuse.py",
    "prior_stale_snapshot": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json",
    "base_input_locks": "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/input-locks.json",
    "base_output_locks": "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/output-locks.json",
    "base_handoff_locks": "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/handoff-locks.json",
    "base_standard_check": "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/standard-check.json",
    "old_producer_json": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.json",
    "old_producer_md": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.md",
    "old_counter_json": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.counter-review.json",
    "old_counter_md": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.counter-review.md",
    "old_adjudication_json": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.adjudication.json",
    "old_adjudication_md": "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.adjudication.md",
    "FC_C02_residuals": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/C02-residuals.json",
    "FC_governance_119": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/governance-119-continuation.json",
    "FC_receipt_candidate": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/receipt-candidate.json",
    "FC_input_locks": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/input-locks.json",
    "FC_output_locks": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/output-locks.json",
    "FC_handoff_locks": "build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01/build/handoff-locks.json",
    "FE_C02_remedies": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/C02-adjudicated-remedies.json",
    "FE_governance_119": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/governance-119-adjudication.json",
    "FE_receipt_candidate": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/receipt-candidate.json",
    "FE_input_locks": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/input-locks.json",
    "FE_output_locks": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/output-locks.json",
    "FE_handoff_locks": "build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01/build/handoff-locks.json",
}

EXPECTED_HASHES = {
    "base_input_locks": "0DD8CB03E418A08DF5185AE9E87E1C88378B45954F409BDDAD721F404881F69E",
    "base_output_locks": "7A1B827B3F17C73DE51B40715A02589E41F95B7351635B6B4D875BB5BBC9194A",
    "base_handoff_locks": "9F2633E58DEA5EF9BDBD5DAF6AC223DFC416959BD03B0D88CEC0448977253C3B",
    "old_producer_json": "2394EB29A5408C1571F95DD26812D300B9ABE217810B058A10EFE9F98ECFCB5F",
    "old_producer_md": "7E23621085FC935F5BD53855B0A6295380F20C4B27610749206EA07615939ACC",
    "old_counter_json": "2F3A86B4BAB6F76BB6B28CC8FD96EE2720F651536DA8943E3BC31A6766FBAE6A",
    "old_counter_md": "22024BE2A8912EE7927EE1EF1A849A9571C59DFAB38C0FF288B03363C600F3FA",
    "old_adjudication_json": "78C59C71277393FBAC2A8C85C9B97E6F8BD04E05F7A383E31F434B980FD88C8A",
    "old_adjudication_md": "18FDB3B55EFAB86229AA5A00F25E4C275AAF6ABFA037D9A1BD487E180E240046",
    "FC_C02_residuals": "E64E7ACD8D74D10A102DA8936D0EA9EA9184D00C61816C8E30D069EFB99ECE2F",
    "FC_governance_119": "CCC6852F30E186A6AC4517B79A6173107F285E772FB79C7CD80BB16D38CBF70A",
    "FE_governance_119": "2F83EEC72F4E81AA1B9C13198DDEB9F4ECE517ED607C74B10F9E7876BD0A4BBE",
    "FE_input_locks": "7FD8AD69333473C2AEA002F65D0B3FC3CD9225BF2E4C8716F911C14584B90410",
    "FE_output_locks": "355481622C9C59D47577D6D4AD3FEFA232B260B9DB8BC47B3EABCEAAA2126776",
    "FE_handoff_locks": "DE2DE064DFF451ABAF1213447095D368544DF81E9430D9F057F60C693F335509",
}

REPAIRS = (
    {
        "item_id": "NOM-003362",
        "line_1based": 3343,
        "old_sentence": "当前首个字面称名锚为SU-000250-P0027。",
        "new_sentence": "当前首个字面称名锚为SU-000247-P0038。",
        "anchor": "SU-000247-P0038",
        "group_id": "M2-SCREEN-ORG-NEW-003362",
        "reason": "247P38首次直接称名四派联盟；250P27、250P34和259P06保留为地域、成员动员和战场等后出用法。",
    },
    {
        "item_id": "NOM-003381",
        "line_1based": 3362,
        "old_sentence": "当前首个字面称名锚为SU-001472-P0024。",
        "new_sentence": "当前首个字面称名锚为SU-000655-P0019。",
        "anchor": "SU-000655-P0019",
        "group_id": "M2-SCREEN-ORG-NEW-003381",
        "reason": "655P19孙泰回述在东临星做吕家百年杂役，P20—P22接续说明；1472P24等是后出用法，1472P28的向家分支披露仍限少数老怪知晓。",
    },
    {
        "item_id": "NOM-003386",
        "line_1based": 3367,
        "old_sentence": "当前首个字面称名锚为SU-000647-P0017。",
        "new_sentence": "当前首个字面称名锚为SU-000645-P0035。",
        "anchor": "SU-000645-P0035",
        "group_id": "M2-SCREEN-ORG-NEW-003386",
        "reason": "645P35孙雪山自报冉云星孙家族人；647P17、647P19/P31和650—651的城池、本家与支系用法继续保留。",
    },
)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def json_bytes(value: object) -> bytes:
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


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def tsv_line(row: dict[str, str], header: list[str], terminator: str) -> bytes:
    output = io.StringIO(newline="")
    csv.writer(output, delimiter="\t", lineterminator=terminator).writerow(
        [row.get(field, "") for field in header]
    )
    return output.getvalue().encode("utf-8")


def append_receipt_rows(path: Path, rows: list[dict[str, str]]) -> None:
    raw = path.read_bytes()
    _, existing = read_tsv(path)
    existing_ids = {row["receipt_id"] for row in existing}
    if any(row["receipt_id"] in existing_ids for row in rows):
        raise RuntimeError("receipt already present in inherited candidate registry")
    if b"\r\n" in raw:
        terminator = "\r\n"
    else:
        terminator = "\n"
    if not raw.endswith((b"\n", b"\r")):
        raw += terminator.encode("ascii")
    header, _ = read_tsv(path)
    appended = b"".join(tsv_line(row, header, terminator) for row in rows)
    write_job(path, raw + appended)
    if path.read_bytes()[: len(raw)] != raw:
        raise RuntimeError("inherited task-receipts.tsv prefix changed")
    _, after = read_tsv(path)
    new_ids = [row["receipt_id"] for row in after[-len(rows) :]]
    if new_ids != [row["receipt_id"] for row in rows]:
        raise RuntimeError("receipt append did not round-trip in the declared order")


def candidate_tree(root: Path) -> tuple[list[dict[str, object]], str]:
    manifest: list[dict[str, object]] = []
    files = sorted(
        (path for path in root.rglob("*") if path.is_file()),
        key=lambda path: path.relative_to(root).as_posix().casefold(),
    )
    for path in files:
        data = path.read_bytes()
        manifest.append(
            {
                "path": path.relative_to(root).as_posix(),
                "sha256": sha_bytes(data),
                "bytes": len(data),
            }
        )
    return manifest, sha_bytes(canonical_json_bytes(manifest))


def current_timestamp() -> str:
    prior_input = JOB / "build/input-locks.json"
    if prior_input.exists():
        previous = read_json(prior_input)
        if isinstance(previous, dict) and previous.get("task_id") == current_task_event()[0]:
            saved = previous.get("created_at")
            if isinstance(saved, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", saved):
                return saved
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def current_task_event() -> tuple[str, str]:
    stdout_path = JOB / "stdout.jsonl"
    lines = stdout_path.read_bytes().splitlines()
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


def source_file_records() -> list[dict[str, object]]:
    records = []
    for label, rel in SOURCE_PATHS.items():
        path = ROOT / Path(rel)
        if not path.is_file():
            raise RuntimeError(f"required input is missing: {rel}")
        digest = sha_file(path)
        expected = EXPECTED_HASHES.get(label)
        if expected and digest != expected:
            raise RuntimeError(f"locked input drift for {label}: {digest} != {expected}")
        records.append({"id": label, "path": rel, "sha256": digest, "bytes": path.stat().st_size})
    return records


def validate_locked_chain(inputs: dict[str, Path]) -> dict[str, object]:
    p_path = inputs["old_producer_json"]
    c_path = inputs["old_counter_json"]
    a_path = inputs["old_adjudication_json"]
    p = read_json(p_path)
    c = read_json(c_path)
    a = read_json(a_path)
    c02 = read_json(inputs["FC_C02_residuals"])
    c119 = read_json(inputs["FC_governance_119"])
    a119 = read_json(inputs["FE_governance_119"])
    remedies = read_json(inputs["FE_C02_remedies"])
    c_receipt = read_json(inputs["FC_receipt_candidate"])["row"]
    a_receipt = read_json(inputs["FE_receipt_candidate"])["row"]

    if (p["producer_receipt_id"], p["task_id"]) != (
        "RCP-20261011-5004",
        "01a12a9b-1680-7eb2-b05b-7d85aee9cdc5",
    ):
        raise RuntimeError("locked 5004 producer identity changed")
    if p["candidate_root"] != root_rel(BASE_ROOT):
        raise RuntimeError("locked 5004 producer points to a different candidate root")
    if p["candidate_output_locks"].get("candidate_file_count") != 68:
        raise RuntimeError("locked 5004 candidate count is not 68")
    if (c["counter_review_receipt_id"], c["task_id"], c["producer_task_id"]) != (
        "RCP-20261011-5005",
        "01a12b00-7bbd-7ad0-87ed-79ed36ab96a9",
        p["task_id"],
    ):
        raise RuntimeError("locked 5005 counter-review identity/edge changed")
    if (
        c["producer_output_sha256"] != sha_file(p_path)
        or c["status"] != "completed"
        or c["overall_disposition"] != "rework-required"
        or c["stage_accepted"] is not False
    ):
        raise RuntimeError("locked 5005 output or disposition is inconsistent")
    if (
        a["adjudication_receipt_id"],
        a["task_id"],
        a["producer_task_id"],
        a["counter_reviewer_task_id"],
        a["review_of_receipt_id"],
    ) != (
        "RCP-20261011-5006",
        "01a12b14-6829-7650-b224-0d1eba0bfa25",
        p["task_id"],
        c["task_id"],
        "RCP-20261011-5005",
    ):
        raise RuntimeError("locked 5006 adjudication identity/edge changed")
    if (
        a["review_output_sha256"] != sha_file(c_path)
        or a["status"] != "rework-required"
        or a["stage_accepted"] is not False
        or a["subject_sha256"] != p["subject_sha256"]
    ):
        raise RuntimeError("locked 5006 output or disposition is inconsistent")
    if (p["source_critical_sha256"], p["prior_snapshot_sha256"] if "prior_snapshot_sha256" in p else p["source_and_prior_limits"]["prior_snapshot_sha256"]) != (
        EXPECTED_CRITICAL_SHA,
        EXPECTED_PRIOR_SHA,
    ):
        raise RuntimeError("locked M1/prior-snapshot version changed")

    if len(c02["residuals"]) != 3 or len(remedies["residuals"]) != 3:
        raise RuntimeError("the authorized C02 repair scope is not exactly three rows")
    adjudicated_c02 = {row["item_id"]: row for row in a["C02_residual_adjudications"]}
    remedies_by_id = {row["item_id"]: row for row in remedies["residuals"]}
    c02_by_id = {row["item_id"]: row for row in c02["residuals"]}
    if set(c02_by_id) != {repair["item_id"] for repair in REPAIRS}:
        raise RuntimeError("C02 residual IDs differ from the three authorized repairs")
    for repair in REPAIRS:
        item_id = repair["item_id"]
        residual = c02_by_id[item_id]
        adjudication = adjudicated_c02[item_id]
        remedy = remedies_by_id[item_id]
        for row in (residual, adjudication, remedy):
            if (
                row["line_1based"] != repair["line_1based"]
                or row["conflicting_current_sentence"] != repair["old_sentence"]
                or row["supported_replacement_sentence"] != repair["new_sentence"]
                or row["already_correct_context_anchor"] != repair["anchor"]
            ):
                raise RuntimeError(f"FE/C02 exact remedy mismatch for {item_id}")
        if (
            adjudication["A_disposition"] != "rework-required"
            or adjudication["repair_authority"]
            != "C已提议且P字段已确认的最小修复；本A未产生或直接安装替换候选。"
        ):
            raise RuntimeError(f"FE did not authorize the bounded remedy for {item_id}")
        if remedies["candidate_modified"] is not False:
            raise RuntimeError("FE remedy attachment claims candidate modification")

    if len(c119["rows"]) != 119 or len(a119["rows"]) != 119:
        raise RuntimeError("the locked governance continuation is not 119 rows")
    if a119["stage_accepted"] is not False or a119["scope"]["formal_pointer_changes_made"] is not False:
        raise RuntimeError("FE 119 attachment is not an unapplied successor responsibility")
    fc_rows = {(row["table"], row["id"]): row for row in c119["rows"]}
    fe_rows = {(row["table"], row["id"]): row for row in a119["rows"]}
    if set(fc_rows) != set(fe_rows):
        raise RuntimeError("FC and FE 119 row scopes differ")
    row_inventory = []
    for key, arow in fe_rows.items():
        crow = fc_rows[key]
        if crow["row"] != arow["current_exact_row"] or crow["row_sha256"] != arow["current_row_sha256"]:
            raise RuntimeError(f"FC/FE locked 119-row value differs: {key}")
        if arow["successor_pointer_value"] is not None:
            raise RuntimeError(f"FE prefilled a future 119-row pointer: {key}")
        row_inventory.append(
            {
                "table": arow["table"],
                "id": arow["id"],
                "line": arow["line_1based"],
                "field": arow["field"],
                "current_pointer": arow["current_old_pointer"],
                "row_sha256": arow["current_row_sha256"],
                "A_disposition": arow["A_disposition"],
                "application_state": arow["application_state"],
            }
        )
    origin_rows = [row for row in fe_rows.values() if row["table"] == "chinese-origins.tsv"]
    name_rows = [row for row in fe_rows.values() if row["table"] == "name-analysis.tsv"]
    if len(origin_rows) != 13 or len(name_rows) != 106:
        raise RuntimeError("the 119-row composition is not 13 origin plus 106 NAME rows")
    if any(row["current_old_pointer"] != "RCP-20261007-4001" for row in origin_rows):
        raise RuntimeError("the inherited origin pointer set drifted")
    if any(row["current_old_pointer"] != "RCP-20261007-4002" for row in name_rows):
        raise RuntimeError("the inherited NAME pointer set drifted")
    row_inventory.sort(key=lambda row: (row["table"], row["line"], row["id"]))
    row_inventory_sha = sha_bytes(canonical_json_bytes(row_inventory))
    return {
        "producer": p,
        "counter": c,
        "adjudication": a,
        "C02": c02,
        "C119": c119,
        "A119": a119,
        "C_receipt_row": c_receipt,
        "A_receipt_row": a_receipt,
        "C02_inventory": c02_by_id,
        "governance_row_inventory": row_inventory,
        "governance_row_inventory_sha256": row_inventory_sha,
    }


def validate_base_lock() -> tuple[list[dict[str, object]], str, dict[str, object]]:
    base_lock_path = ROOT / Path(SOURCE_PATHS["base_output_locks"])
    base_lock = read_json(base_lock_path)
    files, tree_sha = candidate_tree(BASE_ROOT)
    declared = base_lock["files"]
    if len(files) != 68 or len(declared) != 68:
        raise RuntimeError("the EW candidate base is not exactly 68 files")
    if files != declared or tree_sha != EXPECTED_BASE_TREE:
        raise RuntimeError("the 68-file EW candidate does not match its exact output lock")
    if base_lock["candidate_tree_sha256"] != tree_sha:
        raise RuntimeError("the EW candidate tree does not match its declared tree hash")
    return files, tree_sha, base_lock


def identity_for_generation() -> tuple[str, str]:
    task_id, event_sha = current_task_event()
    if task_id == "01a12a9b-1680-7eb2-b05b-7d85aee9cdc5":
        raise RuntimeError("current thread identity aliases the inherited producer")
    return task_id, event_sha


def verify_candidate_119_rows(locked: dict[str, object]) -> None:
    tables = {
        "chinese-origins.tsv": CANDIDATE_ROOT / "nomenclature/chinese-origins.tsv",
        "name-analysis.tsv": CANDIDATE_ROOT / "nomenclature/name-analysis.tsv",
    }
    rows_by_table = {}
    for table, path in tables.items():
        header, rows = read_tsv(path)
        key = "claim_id" if table == "chinese-origins.tsv" else "name_analysis_id"
        rows_by_table[table] = (header, rows, {row[key]: (index + 2, row) for index, row in enumerate(rows)})
    for item in locked["governance_row_inventory"]:
        table = item["table"]
        fe_row = next(
            row
            for row in locked["A119"]["rows"]
            if row["table"] == table and row["id"] == item["id"]
        )
        header, _, indexed = rows_by_table[table]
        line, row = indexed[item["id"]]
        row_hash = sha_bytes(canonical_json_bytes(row))
        if line != item["line"] or row != fe_row["current_exact_row"] or row_hash != item["row_sha256"]:
            raise RuntimeError(f"119-row candidate value drift: {table}:{item['id']}")
        if row[item["field"]] != item["current_pointer"]:
            raise RuntimeError(f"119-row current pointer changed: {table}:{item['id']}")
        if list(row.keys()) != header:
            raise RuntimeError("TSV row field order changed while verifying 119 rows")


def apply_three_sentence_repairs(c02: dict[str, object]) -> dict[str, object]:
    path = CANDIDATE_ROOT / "nomenclature/items.tsv"
    header, rows = read_tsv(path)
    if "item_id" not in header or "notes" not in header or "context_anchor" not in header:
        raise RuntimeError("candidate items.tsv is missing a required repair field")
    by_id = {row["item_id"]: (index + 2, row) for index, row in enumerate(rows)}
    raw = path.read_bytes()
    records = {row["item_id"]: row for row in c02["residuals"]}
    if len(records) != 3:
        raise RuntimeError("C02 residual evidence is not exactly three rows")
    results = []
    for repair in REPAIRS:
        item_id = repair["item_id"]
        residual = records[item_id]
        line, row = by_id[item_id]
        if line != repair["line_1based"] or residual["line_1based"] != line:
            raise RuntimeError(f"candidate item line moved: {item_id}")
        if row["notes"] != residual["current_full_value"]:
            raise RuntimeError(f"candidate notes differ from locked C02 value: {item_id}")
        if sha_bytes(row["notes"].encode("utf-8")) != residual["current_value_sha256_utf8"]:
            raise RuntimeError(f"candidate notes hash differs from locked C02 value: {item_id}")
        if row["context_anchor"] != repair["anchor"]:
            raise RuntimeError(f"candidate context_anchor is not already correct: {item_id}")
        if row["notes"].count(repair["old_sentence"]) != 1:
            raise RuntimeError(f"old sentence is not unique in notes for {item_id}")
        old_bytes = repair["old_sentence"].encode("utf-8")
        new_bytes = repair["new_sentence"].encode("utf-8")
        if raw.count(old_bytes) != 1:
            raise RuntimeError(f"old sentence is not unique in items.tsv for {item_id}")
        raw = raw.replace(old_bytes, new_bytes, 1)
        new_notes = row["notes"].replace(repair["old_sentence"], repair["new_sentence"], 1)
        results.append(
            {
                "item_id": item_id,
                "line_1based": line,
                "group_id": repair["group_id"],
                "field": "notes",
                "old_sentence": repair["old_sentence"],
                "new_sentence": repair["new_sentence"],
                "anchor": repair["anchor"],
                "old_notes_sha256": residual["current_value_sha256_utf8"],
                "new_notes_sha256": sha_bytes(new_notes.encode("utf-8")),
                "new_notes": new_notes,
                "source_reason": repair["reason"],
            }
        )
    write_job(path, raw)
    _, updated_rows = read_tsv(path)
    updated = {row["item_id"]: row for row in updated_rows}
    for result in results:
        if result["new_notes"] != updated[result["item_id"]]["notes"]:
            raise RuntimeError(f"full notes field did not round-trip for {result['item_id']}")
        if updated[result["item_id"]]["context_anchor"] != result["anchor"]:
            raise RuntimeError(f"context anchor changed for {result['item_id']}")
    return {"items": results, "path": "nomenclature/items.tsv"}


def copy_base_candidate(base_files: list[dict[str, object]]) -> None:
    if CANDIDATE_ROOT.exists():
        existing = sorted(
            path.relative_to(CANDIDATE_ROOT).as_posix()
            for path in CANDIDATE_ROOT.rglob("*")
            if path.is_file()
        )
        expected = sorted(str(row["path"]) for row in base_files)
        if existing != expected:
            raise RuntimeError("existing job candidate has unexpected files; refusing to remove or overwrite extras")
    shutil.copytree(BASE_ROOT, CANDIDATE_ROOT, dirs_exist_ok=True, copy_function=shutil.copyfile)


def validate_old_registry_and_append_inherited_rows(locked: dict[str, object]) -> None:
    path = CANDIDATE_ROOT / "task-receipts.tsv"
    _, rows = read_tsv(path)
    by_id = {row["receipt_id"]: row for row in rows}
    expected_statuses = {
        "RCP-20261007-4001": "stale",
        "RCP-20261007-4002": "stale",
        "RCP-20261007-4003": "stale",
        "RCP-20261011-5001": "completed",
        "RCP-20261011-5002": "completed",
        "RCP-20261011-5003": "rework-required",
        "RCP-20261011-5004": "completed",
    }
    for receipt_id, status in expected_statuses.items():
        if receipt_id not in by_id or by_id[receipt_id]["status"] != status:
            raise RuntimeError(f"inherited registry status changed: {receipt_id}")
    p_row = by_id["RCP-20261011-5004"]
    if (
        p_row["task_id"] != "01a12a9b-1680-7eb2-b05b-7d85aee9cdc5"
        or p_row["output_sha256"] != EXPECTED_HASHES["old_producer_json"]
        or p_row["review_of_receipt_id"] != ""
    ):
        raise RuntimeError("frozen 5004 producer row is inconsistent")
    for receipt_id in ("RCP-20261011-5005", "RCP-20261011-5006", P_RECEIPT):
        if receipt_id in by_id:
            raise RuntimeError(f"newer receipt already exists in base candidate: {receipt_id}")
    c_row = locked["C_receipt_row"]
    a_row = locked["A_receipt_row"]
    if (
        c_row["receipt_id"] != "RCP-20261011-5005"
        or c_row["task_id"] != "01a12b00-7bbd-7ad0-87ed-79ed36ab96a9"
        or c_row["input_sha256"] != EXPECTED_HASHES["old_producer_json"]
        or c_row["output_sha256"] != EXPECTED_HASHES["old_counter_json"]
        or c_row["review_of_receipt_id"] != "RCP-20261011-5004"
        or c_row["context_policy"] != "full-context"
        or c_row["status"] != "completed"
    ):
        raise RuntimeError("the archived C5005 receipt-candidate row is inconsistent")
    if (
        a_row["receipt_id"] != "RCP-20261011-5006"
        or a_row["task_id"] != "01a12b14-6829-7650-b224-0d1eba0bfa25"
        or a_row["input_sha256"] != EXPECTED_HASHES["old_counter_json"]
        or a_row["output_sha256"] != EXPECTED_HASHES["old_adjudication_json"]
        or a_row["review_of_receipt_id"] != "RCP-20261011-5005"
        or a_row["context_policy"] != "full-context"
        or a_row["status"] != "rework-required"
    ):
        raise RuntimeError("the archived A5006 receipt-candidate row is inconsistent")
    append_receipt_rows(path, [c_row, a_row])


def make_input_lock(task_id: str, event_sha: str, created_at: str, base_tree: str) -> tuple[dict[str, object], str]:
    records = source_file_records()
    script_rel = root_rel(Path(__file__))
    script_sha = sha_file(Path(__file__))
    lock = {
        "schema_version": 1,
        "task_id": task_id,
        "producer_receipt_id": P_RECEIPT,
        "stage": "M2",
        "scope_id": "PROJECT",
        "created_at": created_at,
        "identity_source": {
            "path": root_rel(JOB / "stdout.jsonl"),
            "event_type": "thread.started",
            "thread_id": task_id,
            "first_event_sha256": event_sha,
            "host_owned_read_only": True,
        },
        "base_candidate": {
            "candidate_root": root_rel(BASE_ROOT),
            "candidate_file_count": 68,
            "candidate_tree_sha256": base_tree,
            "input_locks_path": SOURCE_PATHS["base_input_locks"],
            "input_locks_sha256": EXPECTED_HASHES["base_input_locks"],
            "output_locks_path": SOURCE_PATHS["base_output_locks"],
            "output_locks_sha256": EXPECTED_HASHES["base_output_locks"],
            "handoff_locks_path": SOURCE_PATHS["base_handoff_locks"],
            "handoff_locks_sha256": EXPECTED_HASHES["base_handoff_locks"],
        },
        "locked_inputs": records,
        "generator": {"path": script_rel, "sha256": script_sha},
        "authorized_change_set": [
            {
                "path": "nomenclature/items.tsv",
                "item_ids": [repair["item_id"] for repair in REPAIRS],
                "fields": ["notes"],
                "repair_source": "FC C02 residuals + FE C02 adjudicated remedies; exact three-sentence scope",
            },
            {
                "path": "task-receipts.tsv",
                "change": "append exact archived RCP-20261011-5005 and RCP-20261011-5006 rows, then this actual producer RCP-20261011-5007 row",
                "source": "original FC/FE receipt-candidate rows and the frozen EW P5004 row",
            },
        ],
        "prohibited_changes": [
            "Do not rewrite any inherited P/C/A or source/control artifact.",
            "Do not change chinese-successors/field-diff.jsonl historical rows 133/137/141.",
            "Do not modify the 119 origin/NAME rows, their statuses, old pointers, source evidence or dates.",
            "Do not create a future C/A task identity or output, formal receipt write, M2 acceptance or English candidate.",
        ],
        "calculation": {
            "standard_pipeline": "scripts.novel_pipeline._current_corpus_for_assembly + validate_nomenclature(_chinese_only=True) + m2_nomenclature_snapshot_subject_sha256",
            "full_candidate_validation_runs": 1,
            "formal_assembly": False,
            "final_acceptance_qa": False,
        },
    }
    path = JOB / "build/input-locks.json"
    write_job(path, json_bytes(lock))
    return lock, sha_file(path)


def run_one_standard_calculation() -> tuple[dict[str, object], dict[str, object]]:
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline

    config, source_text, lines, source_records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    del config, source_text, lines, source_records
    if critical_sha != EXPECTED_CRITICAL_SHA:
        raise RuntimeError(f"generated corpus is not the locked D9A4 text: {critical_sha}")
    prior_path = ROOT / Path(SOURCE_PATHS["prior_stale_snapshot"])
    if sha_file(prior_path) != EXPECTED_PRIOR_SHA:
        raise RuntimeError("the inherited BFBA prior snapshot changed")
    report = pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=CANDIDATE_ROOT / "nomenclature",
        manifest_path=CANDIDATE_ROOT / "nomenclature/manifest.json",
        research_sources_path=CANDIDATE_ROOT / "research/sources.tsv",
        receipt_path=CANDIDATE_ROOT / "task-receipts.tsv",
        coverage_path=CANDIDATE_ROOT / "nomenclature/n0-inventory-coverage.tsv",
        m2_seed_path=CANDIDATE_ROOT / "nomenclature/m2-seed-obligations.tsv",
        m2_snapshot_path=prior_path,
        _chinese_only=True,
    )
    subject = pipeline.m2_nomenclature_snapshot_subject_sha256(report, critical_sha)
    screening = report.get("external_screening") or {}
    if screening.get("input_total") != 3802 or len(screening.get("groups", [])) != 2156:
        raise RuntimeError(
            f"screening scope changed: {screening.get('input_total')} inputs / {len(screening.get('groups', []))} groups"
        )
    if (report.get("item_count"), report.get("active_item_count")) != (3375, 3355):
        raise RuntimeError("the candidate item census differs from the assigned scope")
    return report, {
        "subject_sha256": subject,
        "screening_sha256": screening["screening_sha256"],
        "critical_sha256": critical_sha,
        "input_census_sha256": screening.get("input_census_sha256"),
        "projection_sha256": report.get("chinese_projection_sha256"),
        "screening": screening,
    }


def build_readable_report(
    task_id: str,
    created_at: str,
    event_sha: str,
    input_sha: str,
    p_json_sha: str,
    output_lock_sha: str,
    candidate_files: list[dict[str, object]],
    candidate_tree_sha: str,
    check: dict[str, object],
    repair_results: dict[str, object],
    chain: dict[str, object],
) -> str:
    repair_rows = repair_results["items"]
    rows = "\n".join(
        "| {item_id} | {line_1based} | {old_sentence} | {new_sentence} |".format(**row)
        for row in repair_rows
    )
    candidate_changed = check["candidate_delta"]["changed_paths"]
    screening = check["screening"]
    nomenclature = check["nomenclature"]
    registry = check["candidate_registry_after_producer"]
    p = chain["producer"]
    c = chain["counter"]
    a = chain["adjudication"]
    return f"""# D9A4 中文 M2 三句首锚返修生产稿

producer_task_id: {task_id}  
producer_receipt_id: {P_RECEIPT}  
created_at: {created_at}  
subject_sha256: {check["project_subject_sha256"]}

## 当前产物与身份

本稿只交付当前 job 的完整候选副本、可复现生成器和锁。真实生产身份来自本 job 宿主 stdout.jsonl 首条 thread.started；该行 SHA-256 为 {event_sha}。本次没有用 owner、环境继承 ID 或旧任务身份代签。

P JSON：{P_JSON_REL}，SHA-256 {p_json_sha}。  
输入锁：{INPUT_LOCK_REL}，SHA-256 {input_sha}。  
候选输出锁：{OUTPUT_LOCK_REL}，SHA-256 {output_lock_sha}。  
候选树：{root_rel(CANDIDATE_ROOT)}，{len(candidate_files)} 文件，tree SHA-256 {candidate_tree_sha}。

## 有效锁链和唯一返修

受审有效链为：

- P5004：{p["task_id"]}，producer JSON SHA-256 {EXPECTED_HASHES["old_producer_json"]}，正文 SHA-256 {EXPECTED_HASHES["old_producer_md"]}。
- C5005：{c["task_id"]}，反审 JSON SHA-256 {EXPECTED_HASHES["old_counter_json"]}，正文 SHA-256 {EXPECTED_HASHES["old_counter_md"]}，full-context/completed，整体意见 rework-required。
- A5006：{a["task_id"]}，终裁 JSON SHA-256 {EXPECTED_HASHES["old_adjudication_json"]}，正文 SHA-256 {EXPECTED_HASHES["old_adjudication_md"]}，full-context/rework-required，关闭 5004→5005→5006 尝试，subject {a["subject_sha256"]}。

三份正文均已完整读取。另已核 FC 的三项残留及锁定 119 行表，FE 的 C02 精确救济与 119 行裁定；所有内容及原 job 的 input/output/handoff 锁均在 input-locks.json 中逐字节锁定。旧链仍关闭，本稿不在 5004 或 5005 下分叉。

FE 认定唯一文学返修是 notes 后半段三句仍把旧锚说成“当前首个”。字段 context_anchor 与同条 notes 前段已经是 D9A4 实值。依裁定，本 P 在全量 68 文件副本中仅将下列三个句子各替换一次：

| 条目 | items.tsv 行 | 原句 | 冻结新句 |
| --- | ---: | --- | --- |
{rows}

## 中文判断与局部边界

我对 D9A4 批判文本逐段复核了三处首锚及必要后出用法。四派联盟在 SU-000247-P0038 的对话中已经直接称名；P0039 接续谈联盟内修士地位。SU-000250-P0027 的国境杀气、P0034 对境内修士动员并列水墨门、白云宗、青木崖、黑魂派，SU-000259-P0006 的四派战场，是后续组织／地域与行动用法，不改首次称名。成员范围仍以明列四方为限，不由国境用法扩成境内所有修士成员，不与五派联盟合并，也不推成立时间。

吕家在 SU-000655-P0019 首次出现为孙泰回述自己在东临星“做了吕家百年的杂役”；P0020 接述烙印，P0021 王林复问，P0022 只列许、吕、刘三姓。1472P24 的禁制描述和1474后见战事继续作为后出组织用法；1472P28 才披露三家为向家分支，且限于少数老怪知晓。保留吕家→向家的方向、披露时点与不确定范围；不把655P22扩成刘家完整称名，不将许家或东临家族并入。

孙家在 SU-000645-P0035 由孙雪山自报为冉云星孙家族人；647P17、647P19/P31及650—651的城池、本家与支系用法继续保留。首锚修复不将一处城池支系扩成所有孙姓家族或家族史。

候选的 anchor 字段和三条 notes 既有正确前半段保持不变。chinese-successors/field-diff.jsonl 第133、137、141行为受审历史 before/after，逐字继承，不追改；不删旧锚对应的后出用法，也不改刘家完整称名首锚。

## 119 行责任承接和未变有效裁定

我按 FE 的逐行实值与锁链承接 119 行，不改其内容、研究来源、日期、status、签名或字段指针：

- 13 条 supported origin：ZHOR-019252—019263、019266，chinese-origins.tsv 第8877—8889行，当前 evidence_receipt_id 仍为 RCP-20261007-4001。
- 106 条 reviewed NAME：以 FE 锁定附表的 ID/行号为准，当前 review_receipt_id 仍为 RCP-20261007-4002。
- FE 逐行候选实值清单摘要 SHA-256：{chain["governance_row_inventory_sha256"]}；C continuation SHA-256 {EXPECTED_HASHES["FC_governance_119"]}；A governance adjudication SHA-256 {EXPECTED_HASHES["FE_governance_119"]}。

本 P 承接这些实值在当前版本的生产责任。原指针暂留；不把5004/5005指作新链，不预填 future A 或 receipt hash。只有实际新 P/C/A 链成立并完成所需 QA 后，根的唯一正式出口才可将13个字段指向实际后继 P、106个字段指向实际后继 C。旧研究来源、作者、访问日期和历史签名均保持。

其它六项修复及 C02 已正确部分完整继承 FE 限域支持。包括公孙家“同指未证、不自动合并”；26条现行 notes 与8条 proposed claim的适用范围；化灵草只将058移入单项组、原组其余10项不变；乾风只局部更新N02，另39项不外推；DOS-008004 successor-03与FORM-000241 successor-04分别保持；020262采用1603P71完整引文和本轮2026-10-11日期，006049旧行与2026-08-28不动；四象词族只作中文名称背景，保留辞书转引和小说声源、条件及局部限制。

有效控制记录共1566组：继承1533条未变有效裁定，承接本轮30条限域支持，三条实改组按本 P 新值交独立 C；不称1566组都在本轮重新研究。排除与负向处置只承接其真实有限点检及明示盲点，不声称全量复核。

## 候选差分与标准计算

EW 准确 68 文件候选 tree {EXPECTED_BASE_TREE} 已先与 P 锁逐文件核对。新候选只有以下两个文件字节变化：

{chr(10).join("- " + path for path in candidate_changed)}

items.tsv 中只有上述三条 notes 句变化；task-receipts.tsv 原有字节前缀未动，仅追加真实归档的5005/5006收据行及本次真实5007生产行。其余66个文件均与 EW 锁定副本字节相同，包含所有历史差分和旧生命周期／M0、M1、旧M3材料。新输出锁逐文件覆盖全部68文件。

按标准只读管道完成一次必要计算：批判文本 SHA-256 {check["source_critical_sha256"]}，subject {check["project_subject_sha256"]}，筛查 SHA-256 {check["screening"]["screening_sha256"]}。筛查 {screening["input_total"]} 输入／{screening["group_count"]}组，valid={screening["valid"]}，complete={screening["complete"]}，errors={screening["error_count"]}；候选 {nomenclature["item_count"]} 项、{nomenclature["active_item_count"]} 项active。项目 nomenclature valid={nomenclature["valid"]}、中文研究 complete={nomenclature["chinese_research_complete"]}、errors={nomenclature["error_count"]}，其中119项对应仍指向stale 4001/4002的治理字段，另1项是当前尚无accepted M2/PROJECT裁定。状态和错误原样记录在 standard-check.json。另对本地候选收据注册表作定点校验；2项均因RCP-5007的canonical dossier尚未由根归档，分别是输出dossier缺失／漂移、subject_sha256无法从该canonical dossier核验。它们不改变本job锁定的P正文，也不构成接受。

这次计算用于锁 subject/screening 和核对当前输入覆盖，不是新M2标准QA或PROJECT接受。新A与根正式装配后的最终标准QA仍须按真实链完成。

## 下一交付边界

P产物、候选、生成器和锁已冻结在本job，供独立真实 C5008 读取和反审。RCP-20261011-5008 与 RCP-20261011-5009 仅是预留 receipt ID；没有创建未来 task 身份、输出或裁定。根未正式写入，M2未接受；没有新增英文研究、英语候选、英语选词、M4/TP5、试译或全文翻译。
"""


def main() -> None:
    if not JOB.resolve().is_relative_to(ROOT.resolve()):
        raise RuntimeError("current job is outside the authorized workspace")
    task_id, event_sha = identity_for_generation()
    created_at = current_timestamp()
    base_files, base_tree_sha, base_lock = validate_base_lock()
    if base_tree_sha != EXPECTED_BASE_TREE:
        raise RuntimeError("the assigned immutable base candidate tree changed")

    inputs = {key: ROOT / Path(rel) for key, rel in SOURCE_PATHS.items()}
    source_records = source_file_records()
    chain = validate_locked_chain(inputs)
    if base_lock["task_id"] != chain["producer"]["task_id"]:
        raise RuntimeError("base output lock task does not match archived P5004")

    copy_base_candidate(base_files)
    verify_candidate_119_rows(chain)
    repair_results = apply_three_sentence_repairs(chain["C02"])
    validate_old_registry_and_append_inherited_rows(chain)
    verify_candidate_119_rows(chain)

    input_lock, input_sha = make_input_lock(task_id, event_sha, created_at, base_tree_sha)
    report, computed = run_one_standard_calculation()

    registry_path = CANDIDATE_ROOT / "task-receipts.tsv"
    _, registry_before_p = read_tsv(registry_path)
    if any(row["receipt_id"] == P_RECEIPT for row in registry_before_p):
        raise RuntimeError("current P receipt unexpectedly exists before dossier freeze")

    p_dossier = {
        "schema_version": 2,
        "stage": "M2",
        "scope_id": "PROJECT",
        "task_id": task_id,
        "title": "D9A4 bounded three-sentence first-anchor repair producer dossier",
        "status": "completed-producer-candidate; not accepted",
        "created_at": created_at,
        "producer_receipt_id": P_RECEIPT,
        "subject_sha256": computed["subject_sha256"],
        "screening_sha256": computed["screening_sha256"],
        "source_critical_sha256": computed["critical_sha256"],
        "chinese_projection_sha256": computed["projection_sha256"],
        "input_census_sha256": computed["input_census_sha256"],
        "input_manifest": {"path": INPUT_LOCK_REL, "sha256": input_sha},
        "candidate_root": root_rel(CANDIDATE_ROOT),
        "candidate_output_locks": {
            "path": OUTPUT_LOCK_REL,
            "candidate_file_count": 68,
            "base_candidate_tree_sha256": base_tree_sha,
        },
        "readable_producer": {"path": P_MD_REL},
        "generator": {"path": root_rel(Path(__file__)), "sha256": sha_file(Path(__file__))},
        "identity_source": {
            "path": root_rel(JOB / "stdout.jsonl"),
            "event_type": "thread.started",
            "task_id": task_id,
            "first_event_sha256": event_sha,
            "host_owned_read_only": True,
        },
        "locked_predecessor_chain": {
            "producer": {
                "task_id": chain["producer"]["task_id"],
                "receipt_id": chain["producer"]["producer_receipt_id"],
                "json": {"path": SOURCE_PATHS["old_producer_json"], "sha256": EXPECTED_HASHES["old_producer_json"]},
                "readable": {"path": SOURCE_PATHS["old_producer_md"], "sha256": EXPECTED_HASHES["old_producer_md"]},
            },
            "counter_review": {
                "task_id": chain["counter"]["task_id"],
                "receipt_id": chain["counter"]["counter_review_receipt_id"],
                "json": {"path": SOURCE_PATHS["old_counter_json"], "sha256": EXPECTED_HASHES["old_counter_json"]},
                "readable": {"path": SOURCE_PATHS["old_counter_md"], "sha256": EXPECTED_HASHES["old_counter_md"]},
                "disposition": chain["counter"]["overall_disposition"],
            },
            "adjudication": {
                "task_id": chain["adjudication"]["task_id"],
                "receipt_id": chain["adjudication"]["adjudication_receipt_id"],
                "json": {"path": SOURCE_PATHS["old_adjudication_json"], "sha256": EXPECTED_HASHES["old_adjudication_json"]},
                "readable": {"path": SOURCE_PATHS["old_adjudication_md"], "sha256": EXPECTED_HASHES["old_adjudication_md"]},
                "disposition": chain["adjudication"]["overall_disposition"],
                "closed_subject_sha256": chain["adjudication"]["subject_sha256"],
            },
            "status": "closed-rework-required; not resumed or forked",
        },
        "repair_authority": {
            "C_residuals": {
                "path": SOURCE_PATHS["FC_C02_residuals"],
                "sha256": EXPECTED_HASHES["FC_C02_residuals"],
                "candidate_modified_by_C": False,
            },
            "A_remedies": {
                "path": SOURCE_PATHS["FE_C02_remedies"],
                "sha256": sha_file(inputs["FE_C02_remedies"]),
                "candidate_modified_by_A": False,
                "only_current_literary_repairs": 3,
            },
            "residual_adjudications": chain["adjudication"]["C02_residual_adjudications"],
        },
        "repair_decisions": repair_results["items"],
        "inherited_valid_decisions": {
            "scope": "The locked FE final adjudication's unchanged support and conditions are inherited; this P makes no new external-research or naming decision.",
            "six_other_repairs": [
                "C03: 公孙家两处同形用法同指未证；不自动合并，不裁为已证相同或不同。",
                "C04: 26条现行notes及8条proposed origin后继按FE逐项实值和局部适用范围承接；所有proposal状态及空新receipt保留。",
                "C04: 化灵草仅058转单项组并保留identity_change=true，原组其余10项不变；乾风N02限于FE指定字段、8锚与2附件，其余39项不外推。",
                "C05/C06: DOS-008004保持successor-03；FORM-000241保持自身successor-04；020262完整定位引文和2026-10-11新日期保留，006049及2026-08-28旧值不动。",
                "C07: 四象五份中文辞书仅作名称构件／并列意象背景；白虎1633P21归战将发言，反事实、术法显化及虎灵心绪分层，限制和无新增claim结论保留。",
            ],
            "effective_group_review_scope": {
                "total_control_records": 1566,
                "unchanged_valid_adjudications_inherited": 1533,
                "current_bounded_support_inherited": 30,
                "three_modified_groups_delivered_to_new_C": [
                    repair["group_id"] for repair in REPAIRS
                ],
                "not_claimed_as_researched_anew": True,
            },
            "negative_scope": "继承FE记录的真实有限点检和发现盲点；本P不声称穷尽复核排除池。",
            "source": {
                "path": SOURCE_PATHS["old_adjudication_json"],
                "sha256": EXPECTED_HASHES["old_adjudication_json"],
            },
        },
        "governance_119": {
            "status": "unchanged literary values supported for bounded current-version responsibility; formal pointer changes not applied",
            "counter_attachment": {
                "path": SOURCE_PATHS["FC_governance_119"],
                "sha256": EXPECTED_HASHES["FC_governance_119"],
            },
            "adjudication_attachment": {
                "path": SOURCE_PATHS["FE_governance_119"],
                "sha256": EXPECTED_HASHES["FE_governance_119"],
            },
            "exact_row_inventory_sha256": chain["governance_row_inventory_sha256"],
            "supported_origin_rows": {
                "count": 13,
                "ids": [row["id"] for row in chain["A119"]["rows"] if row["table"] == "chinese-origins.tsv"],
                "line_start": 8877,
                "line_end": 8889,
                "field": "evidence_receipt_id",
                "current_value": "RCP-20261007-4001",
                "eventual_pointer_role": "actual successor P only after full real P/C/A chain and final QA",
            },
            "reviewed_name_rows": {
                "count": 106,
                "ids": [row["id"] for row in chain["A119"]["rows"] if row["table"] == "name-analysis.tsv"],
                "line_start": min(row["line_1based"] for row in chain["A119"]["rows"] if row["table"] == "name-analysis.tsv"),
                "line_end": max(row["line_1based"] for row in chain["A119"]["rows"] if row["table"] == "name-analysis.tsv"),
                "field": "review_receipt_id",
                "current_value": "RCP-20261007-4002",
                "eventual_pointer_role": "actual successor C only after full real P/C/A chain and final QA",
            },
            "future_pointer_values": None,
            "future_A_task_or_hash": None,
            "source_author_dates_status_and_historical_receipts_unchanged": True,
        },
        "receipt_registry_disposition": {
            "source_candidate": root_rel(BASE_ROOT / "task-receipts.tsv"),
            "base_registry_sha256": next(row["sha256"] for row in base_files if row["path"] == "task-receipts.tsv"),
            "RCP-20261011-5004": "preserved exactly from the frozen EW P row",
            "RCP-20261011-5005": {"source": SOURCE_PATHS["FC_receipt_candidate"], "actual_row": chain["C_receipt_row"]},
            "RCP-20261011-5006": {"source": SOURCE_PATHS["FE_receipt_candidate"], "actual_row": chain["A_receipt_row"]},
            "RCP-20261011-5007": "this actual producer; output hash is the frozen JSON hash in the candidate registry",
            "old_5001_to_5003": "retained with original identities and closed disposition",
            "old_4001_to_4003": "retained stale with original identities and histories",
            "future_C_A": "5008/5009 reserved receipt IDs only; no future task IDs or outputs",
        },
        "current_candidate_counts": {
            "screening_inputs": computed["screening"]["input_total"],
            "screening_groups": len(computed["screening"]["groups"]),
            "items": report["item_count"],
            "active_items": report["active_item_count"],
        },
        "source_version": {
            "M1_critical_sha256": computed["critical_sha256"],
            "prior_snapshot_sha256": EXPECTED_PRIOR_SHA,
            "prior_snapshot_status": "stale predecessor only",
            "English_research_or_selection": False,
        },
        "standard_calculation": {
            "path": CHECK_REL,
            "performed_once": True,
            "formal_assembly": False,
            "final_standard_QA": False,
        },
        "review_chain": {
            "producer_receipt_id": P_RECEIPT,
            "counter_review_receipt_id_reserved_only": C_RECEIPT_RESERVED,
            "adjudication_receipt_id_reserved_only": A_RECEIPT_RESERVED,
            "future_task_ids_or_outputs_created": False,
            "next_action": "a distinct actual C reviews this locked P; a third distinct actual A reads the complete locked P/C chain and expressly disposes of it",
        },
        "formal_acceptance": False,
        "english_work_started": False,
        "english_work_authorized": False,
        "formal_assembly_run": False,
        "production_conclusion": "This P confirms and freezes the FE-limited three-sentence repair on a complete 68-file candidate and inherits the unchanged supported chain. It does not accept M2 or authorize English work.",
    }
    p_json_path = JOB / Path(P_JSON_REL)
    write_job(p_json_path, json_bytes(p_dossier))
    p_json_sha = sha_file(p_json_path)

    p_receipt_row = {
        "receipt_id": P_RECEIPT,
        "task_id": task_id,
        "role": "producer",
        "stage": "M2",
        "scope_id": "PROJECT",
        "input_sha256": input_sha,
        "output_path": P_JSON_REL,
        "output_sha256": p_json_sha,
        "review_of_receipt_id": "",
        "context_policy": "full-context",
        "status": "completed",
        "created_at": created_at,
        "notes": "本job已完成并锁定D9A4三句首锚返修与完整候选；正式归档由根按真实独立审裁链执行。",
    }
    append_receipt_rows(registry_path, [p_receipt_row])

    _, after_rows = read_tsv(registry_path)
    p_row = next(row for row in after_rows if row["receipt_id"] == P_RECEIPT)
    if p_row["task_id"] != task_id or p_row["output_sha256"] != p_json_sha or p_row["input_sha256"] != input_sha:
        raise RuntimeError("current P receipt row failed exact readback")

    # The single full calculation above locks subject/screening. This is a separate lightweight registry check.
    from scripts import pipeline_governance as governance

    registry_report = governance.validate_task_receipts(registry_path, workspace_root=ROOT)
    final_files, final_tree_sha = candidate_tree(CANDIDATE_ROOT)
    if len(final_files) != 68:
        raise RuntimeError("candidate output file count is not 68")
    base_hashes = {row["path"]: row["sha256"] for row in base_files}
    final_hashes = {row["path"]: row["sha256"] for row in final_files}
    changed_paths = sorted(
        path for path in base_hashes if base_hashes[path] != final_hashes[path]
    )
    if changed_paths != ["nomenclature/items.tsv", "task-receipts.tsv"]:
        raise RuntimeError(f"unexpected candidate changes: {changed_paths}")
    if set(base_hashes) != set(final_hashes):
        raise RuntimeError("candidate file path set changed from the 68-file base")
    verify_candidate_119_rows(chain)

    output_locks = {
        "schema_version": 1,
        "task_id": task_id,
        "scope_id": "M2/PROJECT",
        "subject_sha256": computed["subject_sha256"],
        "candidate_root": root_rel(CANDIDATE_ROOT),
        "candidate_file_count": len(final_files),
        "candidate_tree_sha256": final_tree_sha,
        "base_candidate": {
            "candidate_root": root_rel(BASE_ROOT),
            "candidate_tree_sha256": base_tree_sha,
            "output_locks_sha256": EXPECTED_HASHES["base_output_locks"],
        },
        "changed_paths": changed_paths,
        "files": final_files,
    }
    output_lock_path = JOB / "build/output-locks.json"
    write_job(output_lock_path, json_bytes(output_locks))
    output_lock_sha = sha_file(output_lock_path)

    check = {
        "checked_at": created_at,
        "validator": "scripts.novel_pipeline._current_corpus_for_assembly + validate_nomenclature(_chinese_only=True)",
        "full_candidate_validation_runs": 1,
        "source_critical_sha256": computed["critical_sha256"],
        "prior_snapshot": {
            "path": SOURCE_PATHS["prior_stale_snapshot"],
            "sha256": EXPECTED_PRIOR_SHA,
            "status": "stale",
            "used_as": "stale predecessor witness only",
        },
        "project_subject_sha256": computed["subject_sha256"],
        "screening_sha256": computed["screening_sha256"],
        "input_census_sha256": computed["input_census_sha256"],
        "chinese_projection_sha256": computed["projection_sha256"],
        "nomenclature": {
            "valid": report.get("valid"),
            "chinese_research_complete": report.get("chinese_research_complete"),
            "acceptance_profile": report.get("acceptance_profile"),
            "item_count": report.get("item_count"),
            "active_item_count": report.get("active_item_count"),
            "chinese_projection_sha256": report.get("chinese_projection_sha256"),
            "error_count": len(report.get("errors", [])),
            "errors": report.get("errors", []),
            "warning_count": len(report.get("warnings", [])),
            "warnings": report.get("warnings", []),
        },
        "screening": {
            "valid": computed["screening"].get("valid"),
            "complete": computed["screening"].get("complete"),
            "input_total": computed["screening"].get("input_total"),
            "disposed_inputs": computed["screening"].get("disposed_inputs"),
            "group_count": len(computed["screening"].get("groups", [])),
            "external_required_inputs": computed["screening"].get("external_required_inputs"),
            "external_satisfied_inputs": computed["screening"].get("external_satisfied_inputs"),
            "input_census_sha256": computed["screening"].get("input_census_sha256"),
            "screening_sha256": computed["screening"].get("screening_sha256"),
            "error_count": len(computed["screening"].get("errors", [])),
            "errors": computed["screening"].get("errors", []),
        },
        "candidate_delta": {
            "base_tree_sha256": base_tree_sha,
            "candidate_tree_sha256": final_tree_sha,
            "file_count": len(final_files),
            "changed_paths": changed_paths,
            "changed_item_ids": [repair["item_id"] for repair in REPAIRS],
            "historical_field_diff_133_137_141_preserved": True,
            "119_governance_rows_unchanged": True,
        },
        "candidate_registry_after_producer": {
            "path": root_rel(registry_path),
            "sha256": sha_file(registry_path),
            "valid": registry_report.get("valid"),
            "receipt_count": registry_report.get("receipt_count"),
            "accepted_chains": registry_report.get("accepted_chains"),
            "error_count": len(registry_report.get("errors", [])),
            "errors": registry_report.get("errors", []),
        },
        "acceptance": {
            "P_receipt_id": P_RECEIPT,
            "current_C_or_A_created": False,
            "formal_M2_accepted": False,
            "formal_assembly_run": False,
            "future_task_ids_or_outputs_created": False,
            "final_standard_QA_required_after_real_chain": True,
        },
    }
    check_path = JOB / "build/standard-check.json"
    write_job(check_path, json_bytes(check))

    md = build_readable_report(
        task_id,
        created_at,
        event_sha,
        input_sha,
        p_json_sha,
        output_lock_sha,
        final_files,
        final_tree_sha,
        check,
        repair_results,
        chain,
    )
    p_md_path = JOB / Path(P_MD_REL)
    write_job(p_md_path, md.encode("utf-8"))
    p_md_sha = sha_file(p_md_path)

    handoff = {
        "schema_version": 1,
        "task_id": task_id,
        "stage": "M2",
        "scope_id": "PROJECT",
        "producer_receipt_id": P_RECEIPT,
        "producer_output_path": P_JSON_REL,
        "producer_output_sha256": p_json_sha,
        "producer_readable_path": P_MD_REL,
        "producer_readable_sha256": p_md_sha,
        "input_manifest_path": INPUT_LOCK_REL,
        "input_manifest_sha256": input_sha,
        "output_locks_path": OUTPUT_LOCK_REL,
        "output_locks_sha256": output_lock_sha,
        "candidate_root": root_rel(CANDIDATE_ROOT),
        "candidate_file_count": len(final_files),
        "candidate_tree_sha256": final_tree_sha,
        "standard_check_path": CHECK_REL,
        "standard_check_sha256": sha_file(check_path),
        "generator_path": root_rel(Path(__file__)),
        "generator_sha256": sha_file(Path(__file__)),
        "candidate_registry_path": root_rel(registry_path),
        "candidate_registry_sha256": sha_file(registry_path),
        "subject_sha256": computed["subject_sha256"],
        "screening_sha256": computed["screening_sha256"],
        "inherited_governance_row_inventory_sha256": chain["governance_row_inventory_sha256"],
        "next_receipts_reserved_only": {
            "counter_review": C_RECEIPT_RESERVED,
            "adjudication": A_RECEIPT_RESERVED,
        },
        "future_task_ids_or_outputs_created": False,
        "formal_acceptance": False,
    }
    write_job(JOB / "build/handoff-locks.json", json_bytes(handoff))

    # Read back every deliverable hash and the fixed identity before declaring the handoff ready.
    if read_json(p_json_path)["task_id"] != task_id:
        raise RuntimeError("frozen producer dossier task identity failed readback")
    if sha_file(p_json_path) != p_json_sha or sha_file(p_md_path) != p_md_sha:
        raise RuntimeError("producer dossier bytes changed after lock")
    if sha_file(output_lock_path) != output_lock_sha or candidate_tree(CANDIDATE_ROOT)[1] != final_tree_sha:
        raise RuntimeError("candidate output lock failed final readback")

    print(
        json.dumps(
            {
                "task_id": task_id,
                "producer_receipt_id": P_RECEIPT,
                "producer_json_sha256": p_json_sha,
                "producer_md_sha256": p_md_sha,
                "input_locks_sha256": input_sha,
                "output_locks_sha256": output_lock_sha,
                "candidate_file_count": len(final_files),
                "candidate_tree_sha256": final_tree_sha,
                "changed_paths": changed_paths,
                "subject_sha256": computed["subject_sha256"],
                "screening_sha256": computed["screening_sha256"],
                "screening_valid": computed["screening"].get("valid"),
                "screening_complete": computed["screening"].get("complete"),
                "screening_inputs": computed["screening"].get("input_total"),
                "screening_groups": len(computed["screening"].get("groups", [])),
                "nomenclature_valid": report.get("valid"),
                "nomenclature_error_count": len(report.get("errors", [])),
                "registry_valid": registry_report.get("valid"),
                "registry_error_count": len(registry_report.get("errors", [])),
                "formal_acceptance": False,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
