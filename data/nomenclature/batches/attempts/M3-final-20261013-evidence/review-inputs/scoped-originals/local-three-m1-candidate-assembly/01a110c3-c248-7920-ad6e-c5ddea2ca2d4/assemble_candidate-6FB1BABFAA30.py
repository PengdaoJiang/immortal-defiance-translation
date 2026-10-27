from __future__ import annotations

import csv
import difflib
import hashlib
import json
import shutil
import sys
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime
from pathlib import Path


JOB = Path(__file__).resolve().parents[1]
REPO = Path(r".")
CANDIDATE = JOB / "build" / "candidate-root"
OUT = JOB / "build"
CARRY = REPO / "data" / "alignment" / "carryover" / "m3-local-three-20261006"
P_JOB = REPO / "build" / "cli-construction" / "m3-local-three-m1-producer-20261006-ad" / "job-01"
C_JOB = REPO / "build" / "cli-construction" / "m3-local-three-m1-counter-20261006-ag" / "job-01"
EXPECTED_PIPELINE = "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A"
EXPECTED_CRITICAL = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"
EXPECTED_ADJUDICATION = "53779B70C90B8DECAA4A77AF088DE151C43D52DEEF321010EAB7F5EB93E79451"
EXPECTED_P_HANDOFF = "C6C24DC8BB5CD0D87990FBB14CCDC2639D200B096F82F31CB8EC6E1C52F22330"
EXPECTED_C_HANDOFF = "F84D45556B8E15A735946156C94F3C46B0286E4FBDF750CF9E239A36E0B8879B"
EXPECTED_RECEIPTS = "F97295CDFA338F14576458D37C341806344461F3DC937C74D74773EB8358B6F7"
OLD_M1_IDS_PATH = CARRY / "accepted-receipts.tsv"
P_RECEIPTS_PATH = CARRY / "producer-receipts.candidate.tsv"
C_RECEIPTS_PATH = CARRY / "counter-review-receipts.candidate.tsv"
A_RECEIPTS_PATH = CARRY / "adjudication-receipts.candidate.tsv"
P_INDEX_PATH = CARRY / "batch-index.json"
C_INDEX_PATH = CARRY / "counter-review-index.json"
A_INDEX_PATH = CARRY / "adjudication-index.json"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not reader.fieldnames:
            raise RuntimeError(f"TSV has no header: {path}")
        return list(reader.fieldnames), list(reader)


def tsv_bytes(header: list[str], rows: list[dict[str, str]]) -> bytes:
    from io import StringIO

    buffer = StringIO(newline="")
    writer = csv.DictWriter(
        buffer, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="raise"
    )
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def copy_exact(source: Path, target: Path, role: str, copies: dict[str, dict]) -> None:
    if not source.is_file():
        raise RuntimeError(f"Required byte source is missing: {source}")
    payload = source.read_bytes()
    digest = sha_bytes(payload)
    relative = target.relative_to(CANDIDATE).as_posix()
    previous = copies.get(relative)
    if previous:
        if previous["sha256"] != digest:
            raise RuntimeError(f"Conflicting byte sources target candidate path {relative}")
        return
    if target.exists():
        raise RuntimeError(f"Candidate-root path already exists before assembly: {relative}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    if sha_file(target) != digest:
        raise RuntimeError(f"Byte-copy hash mismatch at {relative}")
    copies[relative] = {
        "role": role,
        "source": str(source),
        "candidate_path": relative,
        "bytes": len(payload),
        "sha256": digest,
    }


def check_lockset(job: Path, expected_handoff: str, label: str) -> dict:
    lock_path = job / "handoff-locks.json"
    if sha_file(lock_path) != expected_handoff:
        raise RuntimeError(f"{label} handoff-locks.json does not match its declared lock")
    document = load_json(lock_path)
    results = {}
    mismatches = []
    for key, base in (("input_locks", REPO), ("output_locks", job)):
        entries = document.get(key)
        if not isinstance(entries, list):
            raise RuntimeError(f"{label} lock file lacks {key}")
        checked = 0
        for entry in entries:
            path = base / entry["path"]
            checked += 1
            if not path.is_file():
                mismatches.append({"kind": key, "path": entry["path"], "problem": "missing"})
                continue
            actual = sha_file(path)
            if actual != entry["sha256"]:
                mismatches.append({
                    "kind": key, "path": entry["path"],
                    "expected": entry["sha256"], "actual": actual,
                })
        results[key] = checked
    return {
        "label": label,
        "handoff_path": str(lock_path),
        "handoff_sha256": sha_file(lock_path),
        "declared_handoff_sha256": expected_handoff,
        "checks": results,
        "mismatches": mismatches,
        "valid": not mismatches,
        "document": document,
    }


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    return read_tsv(path)


def check_upstream() -> tuple[dict, dict, dict, list[dict], list[dict], list[dict]]:
    pipeline_path = REPO / "scripts" / "novel_pipeline.py"
    if sha_file(pipeline_path) != EXPECTED_PIPELINE:
        raise RuntimeError("novel_pipeline.py differs from the authorized locked version")
    p_lock = check_lockset(P_JOB, EXPECTED_P_HANDOFF, "P")
    c_lock = check_lockset(C_JOB, EXPECTED_C_HANDOFF, "C")
    if not p_lock["valid"] or not c_lock["valid"]:
        raise RuntimeError("P/C handoff input or output lock mismatch")

    expected_common = {
        "adjudication.md": EXPECTED_ADJUDICATION,
        "inheritance.md": "B4E46EBB122486367F2AED54494B2C43FE523909437D0EC8A44C1C572EF22B91",
        "counter-review.md": "57E8B97D6C83540B0E1F4EFAB192524F38C8587FAECD3CFAAEA2F6220A11DA1A",
        "producer.md": "9095F59737425DBFDB915241232D2712BCBB2C9731035267F09BE3871001ED2D",
    }
    common_hashes = {}
    for name, expected in expected_common.items():
        path = CARRY / name
        actual = sha_file(path)
        if actual != expected:
            raise RuntimeError(f"Archived {name} hash mismatch: {actual} != {expected}")
        common_hashes[name] = actual

    indexes = [load_json(path) for path in (P_INDEX_PATH, C_INDEX_PATH, A_INDEX_PATH)]
    p_rows = read_rows(P_RECEIPTS_PATH)[1]
    c_rows = read_rows(C_RECEIPTS_PATH)[1]
    a_rows = read_rows(A_RECEIPTS_PATH)[1]
    p_by_id = {row["receipt_id"]: row for row in p_rows}
    c_by_id = {row["receipt_id"]: row for row in c_rows}
    a_by_id = {row["receipt_id"]: row for row in a_rows}
    p_batches, c_batches, a_batches = (index["batches"] for index in indexes)
    if not (len(p_batches) == len(c_batches) == len(a_batches) == 182):
        raise RuntimeError("P/C/A batch indexes must each contain 182 entries")
    if [row["batch_id"] for row in p_batches] != [row["batch_id"] for row in c_batches] or [row["batch_id"] for row in p_batches] != [row["batch_id"] for row in a_batches]:
        raise RuntimeError("P/C/A indexes do not share the same batch order")
    if sum(row["scope_count"] for row in p_batches) != 2093:
        raise RuntimeError("P batch index does not cover the declared 2093 scopes")

    p_task = p_lock["document"]["producer_task_id"]
    c_task = c_lock["document"]["counter_task_id"]
    a_task = indexes[2]["adjudicator_task_id"]
    if (p_task, c_task, a_task) != (
        "01a1109f-db65-7b52-b0f2-79b38596b972",
        "01a110b5-7d60-78e0-b98b-b51109b6b92c",
        "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
    ):
        raise RuntimeError("P/C/A indexes point to unexpected real task identities")
    for i, (pb, cb, ab) in enumerate(zip(p_batches, c_batches, a_batches, strict=True), start=1):
        pid, cid, aid = pb["producer_receipt_id"], cb["counter_receipt_id"], ab["adjudication_receipt_id"]
        pr, cr, ar = p_by_id[pid], c_by_id[cid], a_by_id[aid]
        if pr["scope_id"] != pb["batch_id"] or pr["output_sha256"] != pb["producer_sha256"] or pr["input_sha256"] != pb["manifest_sha256"]:
            raise RuntimeError(f"P receipt/index mismatch at ordinal {i}")
        if cr["review_of_receipt_id"] != pid or cr["input_sha256"] != pr["output_sha256"] or cr["output_sha256"] != cb["counter_sha256"]:
            raise RuntimeError(f"C receipt/index chain mismatch at ordinal {i}")
        if ar["review_of_receipt_id"] != cid or ar["input_sha256"] != cr["output_sha256"] or ar["output_sha256"] != ab["sha256"]:
            raise RuntimeError(f"A receipt/index chain mismatch at ordinal {i}")
        if not (pr["task_id"] == p_task and cr["task_id"] == c_task and ar["task_id"] == a_task):
            raise RuntimeError(f"P/C/A identity drift at ordinal {i}")
        if pr["status"] != "completed" or cr["status"] != "completed" or ar["status"] != "accepted":
            raise RuntimeError(f"P/C/A candidate lifecycle drift at ordinal {i}")
        if pb["subject_sha256"] != cb["subject_sha256"] or pb["subject_sha256"] != ab["subject_sha256"]:
            raise RuntimeError(f"P/C/A subject drift at ordinal {i}")
        for row in (pr, cr, ar):
            if row["stage"] != "M1" or row["scope_id"] != pb["batch_id"]:
                raise RuntimeError(f"M1 batch identity mismatch at ordinal {i}")
    common = {
        "pipeline_sha256": sha_file(pipeline_path),
        "P": {k: v for k, v in p_lock.items() if k != "document"},
        "C": {k: v for k, v in c_lock.items() if k != "document"},
        "P_handoff_sha256": EXPECTED_P_HANDOFF,
        "C_handoff_sha256": EXPECTED_C_HANDOFF,
        "common_artifact_hashes": common_hashes,
        "index_hashes": {
            path.name: sha_file(path) for path in (P_INDEX_PATH, C_INDEX_PATH, A_INDEX_PATH)
        },
        "candidate_receipt_hashes": {
            path.name: sha_file(path) for path in (P_RECEIPTS_PATH, C_RECEIPTS_PATH, A_RECEIPTS_PATH)
        },
        "accepted_receipts_sha256": sha_file(OLD_M1_IDS_PATH),
        "batch_count": 182,
        "scope_count": 2093,
        "adjudicator_task_id": a_task,
    }
    return common, indexes[0], indexes[1], p_rows, c_rows, a_rows


def build_receipt_registry(pipeline, p_rows, c_rows, a_rows) -> tuple[bytes, dict]:
    registry_path = REPO / "data" / "governance" / "task-receipts.tsv"
    header, formal = read_tsv(registry_path)
    if header != list(pipeline.TASK_RECEIPT_HEADER):
        raise RuntimeError("Formal task receipt header differs from pipeline contract")
    if len(formal) != 2289 or sha_file(registry_path) != EXPECTED_RECEIPTS:
        raise RuntimeError("Formal receipt registry does not match the declared 2289-row prestate")

    _, accepted = read_tsv(OLD_M1_IDS_PATH)
    if len(accepted) != 546:
        raise RuntimeError("accepted-receipts.tsv must contain the exact 546-row old M1 chain")
    formal_by_id = {row["receipt_id"]: row for row in formal}
    old_by_id = {row["receipt_id"]: row for row in accepted}
    if len(old_by_id) != 546:
        raise RuntimeError("Old M1 accepted receipt IDs are not unique")
    if not set(old_by_id) <= set(formal_by_id):
        raise RuntimeError("The locked old accepted M1 chain is not fully in the current registry")
    for receipt_id, expected in old_by_id.items():
        if formal_by_id[receipt_id] != expected:
            raise RuntimeError(f"Old accepted M1 receipt changed before candidate assembly: {receipt_id}")

    old_note = (
        "superseded per the 2026-10-06 M1 adjudication: the prior task identity, "
        "input/output locks, receipt edge, and literary responsibility remain preserved."
    )
    changed = []
    candidate_formal = []
    for row in formal:
        copy = dict(row)
        if copy["receipt_id"] in old_by_id:
            copy["status"] = "superseded"
            copy["notes"] = (copy["notes"].rstrip() + " " + old_note).strip()
            changed.append(copy["receipt_id"])
        candidate_formal.append(copy)
    if set(changed) != set(old_by_id):
        raise RuntimeError("Supersession did not target exactly the old accepted M1 chain")

    new_rows = p_rows + c_rows + a_rows
    existing_ids = set(formal_by_id)
    if any(row["receipt_id"] in existing_ids for row in new_rows):
        raise RuntimeError("A P/C/A candidate receipt ID is already registered")
    if len({row["receipt_id"] for row in new_rows}) != 546:
        raise RuntimeError("P/C/A candidate receipt IDs are not unique")
    parsed = [datetime.strptime(row["created_at"], "%Y-%m-%dT%H:%M:%SZ") for row in new_rows]
    if parsed != sorted(parsed):
        new_rows = [row for _, row in sorted(enumerate(new_rows), key=lambda pair: pair[1]["created_at"])]
    candidate_formal.extend(new_rows)

    # Preserve every untouched old row byte-semantically as parsed fields.
    for original in formal:
        candidate = next(row for row in candidate_formal if row["receipt_id"] == original["receipt_id"])
        if original["receipt_id"] not in old_by_id and candidate != original:
            raise RuntimeError(f"Non-target formal receipt changed: {original['receipt_id']}")
        if original["receipt_id"] in old_by_id:
            allowed = {**original, "status": "superseded", "notes": candidate["notes"]}
            if candidate != allowed:
                raise RuntimeError(f"Old M1 receipt changed beyond status/notes: {original['receipt_id']}")
    data = tsv_bytes(header, candidate_formal)
    summary = {
        "formal_prestate_rows": len(formal),
        "formal_prestate_sha256": sha_file(registry_path),
        "superseded_old_m1_rows": len(changed),
        "appended_real_p_rows": len(p_rows),
        "appended_real_c_rows": len(c_rows),
        "appended_real_a_rows": len(a_rows),
        "candidate_rows": len(candidate_formal),
        "candidate_sha256": sha_bytes(data),
        "appended_order_receipt_ids": [row["receipt_id"] for row in new_rows],
        "M1_status_counts": dict(Counter(f"{r['role']}:{r['status']}" for r in candidate_formal if r["stage"] == "M1")),
    }
    return data, summary


def copy_candidate_inputs(pipeline, p_rows, c_rows, a_rows, copies: dict[str, dict]) -> None:
    config_doc = load_json(REPO / "project.json")
    for relative in (
        "project.json",
        config_doc["source_path"],
        "data/source/baseline.json",
        config_doc["cleaning_log_path"],
        "data/alignment/zh-review.tsv",
        "data/editorial/gate.json",
        "data/editorial/typo-candidates.tsv",
        "data/governance/task-receipts.tsv",
    ):
        copy_exact(REPO / relative, CANDIDATE / relative, "current-root-read-only-input", copies)

    for name in ("patches.json", "issues.tsv", "issue-scopes.tsv"):
        source = P_JOB / "data" / "editorial" / name
        copy_exact(source, CANDIDATE / "data" / "editorial" / name, "locked-P-target-table", copies)

    for path in (
        CARRY / "adjudication.md",
        CARRY / "inheritance.md",
        CARRY / "counter-review.md",
        CARRY / "producer.md",
        P_INDEX_PATH,
        C_INDEX_PATH,
        A_INDEX_PATH,
        P_RECEIPTS_PATH,
        C_RECEIPTS_PATH,
        A_RECEIPTS_PATH,
        OLD_M1_IDS_PATH,
    ):
        copy_exact(path, CANDIDATE / path.relative_to(REPO), "locked-P-C-A-provenance", copies)

    # Every existing receipt dossier is required by the unchanged whole-registry validator.
    formal_path = REPO / "data" / "governance" / "task-receipts.tsv"
    _, formal = read_tsv(formal_path)
    for row in formal:
        source = REPO / row["output_path"]
        copy_exact(source, CANDIDATE / row["output_path"], "whole-registry-validator-dependency", copies)

    candidate_outputs = []
    for rows, source_root, role in (
        (p_rows, P_JOB, "locked-P-output"),
        (c_rows, C_JOB, "locked-C-output"),
        (a_rows, REPO, "locked-A-output"),
    ):
        for row in rows:
            source = source_root / row["output_path"]
            target = CANDIDATE / row["output_path"]
            copy_exact(source, target, role, copies)
            candidate_outputs.append({
                "receipt_id": row["receipt_id"],
                "role": row["role"],
                "path": row["output_path"],
                "sha256": row["output_sha256"],
                "bytes": target.stat().st_size,
                "root_present_exact": (REPO / row["output_path"]).is_file()
                and sha_file(REPO / row["output_path"]) == row["output_sha256"],
            })
    if len(candidate_outputs) != 546 or not all(row["root_present_exact"] for row in candidate_outputs):
        raise RuntimeError("Not all 546 locked P/C/A dossiers are already present at their exact root paths")
    write_json(OUT / "candidate-output-root-presence.json", {
        "candidate_output_count": len(candidate_outputs),
        "all_root_present_exact": True,
        "outputs": candidate_outputs,
    })


def write_copy_manifest(copies: dict[str, dict]) -> None:
    header = ["role", "source", "candidate_path", "bytes", "sha256"]
    rows = [
        {key: str(value[key]) for key in header}
        for _, value in sorted(copies.items())
    ]
    (OUT / "candidate-copy-manifest.tsv").write_bytes(tsv_bytes(header, rows))


def make_registry_candidate(candidate_registry: bytes) -> None:
    path = CANDIDATE / "data" / "governance" / "task-receipts.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(candidate_registry)


def generate_and_validate(pipeline, candidate_registry_summary: dict, p_index: dict) -> dict:
    pipeline.ROOT = CANDIDATE
    pipeline.CONFIG_PATH = CANDIDATE / "project.json"
    pipeline.TASK_RECEIPTS_PATH = CANDIDATE / "data" / "governance" / "task-receipts.tsv"
    pipeline.CHINESE_REVIEW_STATUS_PATH = CANDIDATE / "data" / "alignment" / "zh-review.tsv"
    pipeline.ISSUE_SCOPES_PATH = CANDIDATE / "data" / "editorial" / "issue-scopes.tsv"

    config = pipeline.load_config()
    pipeline.validate_baseline_manifest(config)
    _, _, original_lines, source_stats = pipeline.read_and_validate_baseline(config)
    patch_records, patch_log = pipeline.apply_patches(original_lines, config)
    critical_text = "\r\n".join(record.text for record in patch_records) + "\r\n"
    critical_bytes = critical_text.encode("utf-8")
    critical_sha = sha_bytes(critical_bytes)
    if critical_sha != EXPECTED_CRITICAL:
        raise RuntimeError(f"Standard patch application produced critical {critical_sha}, expected {EXPECTED_CRITICAL}")
    critical_path = CANDIDATE / "build" / "zh-critical.txt"
    critical_path.parent.mkdir(parents=True, exist_ok=True)
    critical_path.write_bytes(critical_bytes)

    corpus = pipeline.segment_corpus(patch_records, original_lines, config)
    paragraphs_path = CANDIDATE / "build" / "manifests" / "paragraphs.jsonl"
    paragraphs_path.parent.mkdir(parents=True, exist_ok=True)
    pipeline.write_jsonl(paragraphs_path, (asdict(paragraph) for paragraph in corpus.paragraphs))

    # Recreate the accepted prestate in memory from the immutable baseline and the unchanged root patch ledger.
    pipeline.ROOT = REPO
    pipeline.CONFIG_PATH = REPO / "project.json"
    old_config = pipeline.load_config()
    _, _, old_lines, _ = pipeline.read_and_validate_baseline(old_config)
    old_records, _ = pipeline.apply_patches(old_lines, old_config)
    old_critical = ("\r\n".join(record.text for record in old_records) + "\r\n").encode("utf-8")
    if sha_bytes(old_critical) != "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00":
        raise RuntimeError("Current root patch ledger no longer generates the accepted D758 critical")
    if sha_file(REPO / "build" / "zh-critical.txt") != sha_bytes(old_critical):
        raise RuntimeError("Current root generated critical differs from the accepted D758 projection")
    old_corpus = pipeline.segment_corpus(old_records, old_lines, old_config)
    old_paragraphs = {p.paragraph_id: p for p in old_corpus.paragraphs}
    new_paragraphs = {p.paragraph_id: p for p in corpus.paragraphs}
    if list(old_paragraphs) != list(new_paragraphs):
        raise RuntimeError("Candidate source changed stable paragraph IDs or order")
    if pipeline.structure_signature(old_corpus.volumes, old_corpus.units) != pipeline.structure_signature(corpus.volumes, corpus.units):
        raise RuntimeError("Candidate source changed volume/unit structure")
    changed = []
    for paragraph_id in old_paragraphs:
        old_p, new_p = old_paragraphs[paragraph_id], new_paragraphs[paragraph_id]
        old_d, new_d = asdict(old_p), asdict(new_p)
        differing = {key for key in old_d if old_d[key] != new_d[key]}
        if not differing:
            continue
        if not differing <= {"zh_critical", "critical_sha256", "patch_ids"}:
            raise RuntimeError(f"Unexpected non-text paragraph field change at {paragraph_id}: {sorted(differing)}")
        matcher = difflib.SequenceMatcher(a=old_p.zh_critical, b=new_p.zh_critical, autojunk=False)
        changes = [op for op in matcher.get_opcodes() if op[0] != "equal"]
        if len(changes) != 1 or changes[0][0] != "replace" or changes[0][2] - changes[0][1] != 1 or changes[0][4] - changes[0][3] != 1:
            raise RuntimeError(f"Paragraph change is not exactly one replacement character: {paragraph_id}")
        changed.append({
            "paragraph_id": paragraph_id,
            "old": old_p.zh_critical,
            "new": new_p.zh_critical,
            "changed_fields": sorted(differing),
        })
    expected_changed = ["SU-000169-P0097", "SU-000289-P0026", "SU-000298-P0025"]
    if [row["paragraph_id"] for row in changed] != expected_changed:
        raise RuntimeError(f"Critical changed paragraph set/order differs: {[row['paragraph_id'] for row in changed]}")
    p_critical = P_JOB / "build" / "zh-critical.candidate.txt"
    if critical_bytes != p_critical.read_bytes():
        raise RuntimeError("Standard candidate critical differs byte-for-byte from frozen P critical")

    # Return to the isolated root before any validator or assembler can resolve paths.
    pipeline.ROOT = CANDIDATE
    pipeline.CONFIG_PATH = CANDIDATE / "project.json"
    pipeline.TASK_RECEIPTS_PATH = CANDIDATE / "data" / "governance" / "task-receipts.tsv"
    pipeline.CHINESE_REVIEW_STATUS_PATH = CANDIDATE / "data" / "alignment" / "zh-review.tsv"
    pipeline.ISSUE_SCOPES_PATH = CANDIDATE / "data" / "editorial" / "issue-scopes.tsv"

    receipts = pipeline.validate_task_receipts()
    receipt_result = {
        "valid": receipts["valid"],
        "receipt_count": receipts["receipt_count"],
        "accepted_chains": receipts["accepted_chains"],
        "errors": receipts["errors"],
        "candidate_registry_sha256": candidate_registry_summary["candidate_sha256"],
        "candidate_registry_rows": candidate_registry_summary["candidate_rows"],
    }
    if not receipts["valid"]:
        raise RuntimeError("Candidate validate_task_receipts failed: " + "; ".join(receipts["errors"][:12]))

    def counted_validator(*args, **kwargs):
        result = original_batch_validator(*args, **kwargs)
        if result:
            batch_validation_errors.append({"batch_id": kwargs["batch"]["batch_id"], "errors": result})
        else:
            batch_validation_calls.append(kwargs["batch"]["batch_id"])
        return result

    batch_validation_calls: list[str] = []
    batch_validation_errors: list[dict] = []
    original_batch_validator = pipeline.validate_m1_alignment_batch_artifacts
    pipeline.validate_m1_alignment_batch_artifacts = counted_validator
    try:
        assembly_report = pipeline.assemble_m1_alignment_ledger(
            corpus,
            output_path=CANDIDATE / "data" / "alignment" / "zh-review.tsv",
        )
    finally:
        pipeline.validate_m1_alignment_batch_artifacts = original_batch_validator
    assembly_call_counts = Counter(batch_validation_calls)
    expected_batch_ids = [batch["batch_id"] for batch in pipeline.chinese_alignment_batches(corpus)]
    if batch_validation_errors or assembly_call_counts != Counter({batch_id: 2 for batch_id in expected_batch_ids}):
        raise RuntimeError(f"Per-batch artifact validation was incomplete: calls={len(batch_validation_calls)}, errors={len(batch_validation_errors)}")
    explicit_final_calls: list[str] = []
    original_batch_validator = pipeline.validate_m1_alignment_batch_artifacts
    def counted_final_validator(*args, **kwargs):
        result = original_batch_validator(*args, **kwargs)
        if result:
            batch_validation_errors.append({"batch_id": kwargs["batch"]["batch_id"], "errors": result})
        else:
            explicit_final_calls.append(kwargs["batch"]["batch_id"])
        return result
    pipeline.validate_m1_alignment_batch_artifacts = counted_final_validator
    try:
        final_report = pipeline.validate_chinese_alignment(
            corpus,
            status_path=CANDIDATE / "data" / "alignment" / "zh-review.tsv",
        )
    finally:
        pipeline.validate_m1_alignment_batch_artifacts = original_batch_validator
    if not final_report["valid"] or not final_report["complete_for_translation"]:
        raise RuntimeError("Final validate_chinese_alignment failed: " + "; ".join(final_report["errors"][:12]))
    if Counter(explicit_final_calls) != Counter(expected_batch_ids) or batch_validation_errors:
        raise RuntimeError(f"Explicit final batch validation was incomplete: calls={len(explicit_final_calls)}, errors={len(batch_validation_errors)}")

    scope_statuses = Counter(row["review_status"] for row in final_report["scopes"])
    unresolved_relations = sum(
        1 for row in csv.DictReader(
            (CANDIDATE / "data" / "editorial" / "issue-scopes.tsv").open("r", encoding="utf-8", newline=""),
            delimiter="\t",
        ) if row["relation"] == "unresolved-source-condition"
    )
    if scope_statuses != Counter({"approved": 2036, "unresolvable": 57}) or unresolved_relations != 59:
        raise RuntimeError(f"M1 scope or unresolved-relation counts changed: {scope_statuses}, {unresolved_relations}")

    # Only the five pre-existing M1 artifact locks in the gate are rebound.
    gate_path = CANDIDATE / "data" / "editorial" / "gate.json"
    original_gate = load_json(gate_path)
    candidate_gate = deepcopy(original_gate)
    m1_paths = {
        "data/alignment/zh-review.tsv",
        "data/editorial/issues.tsv",
        "data/editorial/issue-scopes.tsv",
        "data/editorial/patches.json",
        "data/editorial/typo-candidates.tsv",
    }
    m1_locks = candidate_gate["artifact_locks"]["full_text_alignment_completed"]
    if {entry["path"] for entry in m1_locks} != m1_paths or len(m1_locks) != 5:
        raise RuntimeError("Gate M1 lock group is not exactly the five current artifacts")
    for entry in m1_locks:
        entry["sha256"] = sha_file(CANDIDATE / entry["path"])
    if candidate_gate["editorial_decisions"] != original_gate["editorial_decisions"]:
        raise RuntimeError("Gate editorial decisions changed during candidate lock update")
    for group, entries in original_gate["artifact_locks"].items():
        if group != "full_text_alignment_completed" and candidate_gate["artifact_locks"][group] != entries:
            raise RuntimeError(f"Non-M1 gate lock group changed: {group}")
    for group in original_gate:
        if group not in {"artifact_locks"} and candidate_gate[group] != original_gate[group]:
            raise RuntimeError(f"Non-M1 gate field changed: {group}")
    pipeline.write_json(gate_path, candidate_gate)

    validation = {
        "pipeline_sha256": EXPECTED_PIPELINE,
        "baseline": {
            "source_sha256": source_stats["sha256"],
            "bytes": source_stats["bytes"],
            "physical_lines": source_stats["physical_lines"],
            "unchanged_from_clean_baseline": True,
        },
        "critical": {
            "current_accepted_sha256": sha_bytes(old_critical),
            "candidate_sha256": critical_sha,
            "candidate_matches_locked_P_byte_for_byte": True,
            "paragraph_count": len(corpus.paragraphs),
            "changed_paragraphs": changed,
            "volume_unit_structure_unchanged": True,
            "candidate_paragraph_manifest_sha256": sha_file(paragraphs_path),
        },
        "receipt_registry_validation": receipt_result,
        "assembly": {
            "batch_artifact_validator_calls_in_assemble_and_its_internal_validation": len(batch_validation_calls),
            "batch_artifact_validator_calls_in_assemble_each": 182,
            "batch_artifact_validator_calls_in_assemble_internal_final_validation": 182,
            "batch_artifact_validator_calls_in_explicit_final_validation": len(explicit_final_calls),
            "batch_artifact_validator_errors": batch_validation_errors,
            "batch_ids_validated_twice_by_assemble_path": expected_batch_ids,
            "batch_ids_validated_by_explicit_final_call": explicit_final_calls,
            "report": assembly_report,
        },
        "final_validate_chinese_alignment": final_report,
        "counts": {
            "batches": final_report["final_batch_count"],
            "scope_rows": final_report["row_count"],
            "final_scopes": final_report["final_scope_count"],
            "approved": scope_statuses["approved"],
            "unresolvable": scope_statuses["unresolvable"],
            "unresolved_source_condition_relations": unresolved_relations,
            "patch_log_records": len(patch_log),
        },
    }
    return validation


def make_protection_and_install_files(registry_summary: dict, copies: dict[str, dict]) -> tuple[dict, dict]:
    config = load_json(REPO / "project.json")
    clean_path = config["cleaning_log_path"]
    protected_paths = [
        "AGENTS.md",
        "scripts/novel_pipeline.py",
        "project.json",
        config["source_path"],
        "data/source/baseline.json",
        clean_path,
        "build/zh-critical.txt",
        "build/manifests/paragraphs.jsonl",
        "data/editorial/typo-candidates.tsv",
        "data/editorial/m2-chinese-nomenclature-snapshot.json",
        "data/alignment/status.tsv",
        "data/nomenclature/forms.tsv",
        "data/nomenclature/items.tsv",
        "data/nomenclature/manifest.json",
        "data/termbase/terms.tsv",
        "data/termbase/corpus-manifest.json",
    ]
    protected = []
    for relative in protected_paths:
        path = REPO / relative
        protected.append({"path": relative, "sha256": sha_file(path), "bytes": path.stat().st_size})
    original_gate_path = REPO / "data/editorial/gate.json"
    original_gate = load_json(original_gate_path)
    protected.append({
        "path": "data/editorial/gate.json (prestate)",
        "sha256": sha_file(original_gate_path),
        "bytes": original_gate_path.stat().st_size,
        "protected_sections": ["editorial_decisions", "machine_checks", "all non-M1 artifact_locks"],
    })
    protection_doc = {
        "root_registry_prestate_sha256": EXPECTED_RECEIPTS,
        "root_registry_prestate_rows": 2289,
        "m2_snapshot_retained_sha256": sha_file(REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json"),
        "m0_and_non_m1_gate_sections_retained": True,
        "typo_candidates_retained_sha256": sha_file(REPO / "data/editorial/typo-candidates.tsv"),
        "protected_root_hashes": protected,
        "old_M1_receipt_output_paths_and_candidate_receipt_dossiers": "see candidate-copy-manifest.tsv and candidate-output-root-presence.json",
        "candidate_copies": len(copies),
    }
    write_json(OUT / "root-protection-hashes.json", protection_doc)

    target_paths = [
        "data/editorial/patches.json",
        "data/editorial/issues.tsv",
        "data/editorial/issue-scopes.tsv",
        "data/alignment/zh-review.tsv",
        "data/governance/task-receipts.tsv",
        "data/editorial/gate.json",
        "build/zh-critical.txt",
        "build/manifests/paragraphs.jsonl",
    ]
    targets = []
    for relative in target_paths:
        current = REPO / relative
        candidate = CANDIDATE / relative
        targets.append({
            "path": relative,
            "preinstall_root_sha256": sha_file(current) if current.is_file() else None,
            "candidate_sha256": sha_file(candidate),
            "candidate_bytes": candidate.stat().st_size,
            "action": "install exact candidate bytes at the main task's authorized safe point",
        })
    output_presence = load_json(OUT / "candidate-output-root-presence.json")
    plan = {
        "status": "candidate only; no formal root write performed",
        "root_prestate_registry_sha256": EXPECTED_RECEIPTS,
        "root_prestate_registry_rows": 2289,
        "candidate_registry_rows": registry_summary["candidate_rows"],
        "exact_root_write_set": targets,
        "candidate_P_C_A_dossiers": {
            "count": output_presence["candidate_output_count"],
            "all_already_present_at_root_with_exact_hashes": output_presence["all_root_present_exact"],
            "per_file_manifest": "candidate-output-root-presence.json",
            "root_action": "retain exact existing dossier bytes; register only through the candidate registry",
        },
        "protected_hashes_file": "root-protection-hashes.json",
        "known_follow_on": "The changed M1 critical makes the captured M2 snapshot stale; no M2 or M3 acceptance is asserted here.",
    }
    write_json(OUT / "root-install-plan.json", plan)
    return protection_doc, plan


def main() -> None:
    if CANDIDATE.exists():
        resolved_job = JOB.resolve()
        resolved_candidate = CANDIDATE.resolve()
        if resolved_candidate == resolved_job or resolved_job not in resolved_candidate.parents:
            raise RuntimeError(f"Refusing to clear a candidate path outside this job: {resolved_candidate}")
        shutil.rmtree(resolved_candidate)
    CANDIDATE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    upstream, p_index, c_index, p_rows, c_rows, a_rows = check_upstream()
    write_json(OUT / "upstream-lock-audit.json", upstream)
    copies: dict[str, dict] = {}
    copy_candidate_inputs(None, p_rows, c_rows, a_rows, copies)

    sys.path.insert(0, str(REPO))
    import scripts.novel_pipeline as pipeline

    candidate_registry, registry_summary = build_receipt_registry(pipeline, p_rows, c_rows, a_rows)
    make_registry_candidate(candidate_registry)
    write_json(OUT / "candidate-registry-summary.json", registry_summary)
    write_copy_manifest(copies)

    validation = generate_and_validate(pipeline, registry_summary, p_index)
    write_json(OUT / "standard-validation-results.json", validation)

    # Verify the gate update changes exactly the requested five M1 artifact hashes.
    gate_source = REPO / "data/editorial/gate.json"
    old_gate = load_json(gate_source)
    new_gate = load_json(CANDIDATE / "data/editorial/gate.json")
    m1_paths = {
        "data/alignment/zh-review.tsv", "data/editorial/issues.tsv",
        "data/editorial/issue-scopes.tsv", "data/editorial/patches.json",
        "data/editorial/typo-candidates.tsv",
    }
    old_entries = {r["path"]: r for r in old_gate["artifact_locks"]["full_text_alignment_completed"]}
    new_entries = {r["path"]: r for r in new_gate["artifact_locks"]["full_text_alignment_completed"]}
    if set(old_entries) != m1_paths or set(new_entries) != m1_paths:
        raise RuntimeError("Candidate gate no longer has the exact M1 five-lock contract")
    gate_diff = []
    for path in sorted(m1_paths):
        if old_entries[path] != {**old_entries[path], "sha256": new_entries[path]["sha256"]}:
            raise RuntimeError(f"Candidate gate modified non-hash M1 lock fields for {path}")
        expected = sha_file(CANDIDATE / path)
        if new_entries[path]["sha256"] != expected:
            raise RuntimeError(f"Candidate gate lock does not match candidate artifact {path}")
        gate_diff.append({"path": path, "old_sha256": old_entries[path]["sha256"], "candidate_sha256": new_entries[path]["sha256"]})
    write_json(OUT / "gate-m1-lock-diff.json", {
        "only_m1_five_artifact_hashes_changed": True,
        "changes": gate_diff,
        "all_other_gate_content_unchanged": True,
    })

    protection, install_plan = make_protection_and_install_files(registry_summary, copies)
    write_copy_manifest(copies)

    # Final read-only guard: this helper must not mutate the repository or any frozen source.
    post_registry_sha = sha_file(REPO / "data/governance/task-receipts.tsv")
    if post_registry_sha != EXPECTED_RECEIPTS:
        raise RuntimeError("Formal root registry changed during isolated assembly")
    post_typo_sha = sha_file(REPO / "data/editorial/typo-candidates.tsv")
    if post_typo_sha != protection["typo_candidates_retained_sha256"]:
        raise RuntimeError("Root typo-candidates.tsv changed during isolated assembly")
    for entry in protection["protected_root_hashes"]:
        if entry["path"].endswith("(prestate)"):
            continue
        if sha_file(REPO / entry["path"]) != entry["sha256"]:
            raise RuntimeError(f"Protected root file changed during isolated assembly: {entry['path']}")
    write_json(OUT / "standard-validation-results.json", validation)

    summary = {
        "candidate_root": str(CANDIDATE),
        "root_writes_performed": False,
        "candidate_registry_sha256": registry_summary["candidate_sha256"],
        "candidate_zh_review_sha256": sha_file(CANDIDATE / "data/alignment/zh-review.tsv"),
        "candidate_gate_sha256": sha_file(CANDIDATE / "data/editorial/gate.json"),
        "candidate_critical_sha256": sha_file(CANDIDATE / "build/zh-critical.txt"),
        "patches_sha256": sha_file(CANDIDATE / "data/editorial/patches.json"),
        "issues_sha256": sha_file(CANDIDATE / "data/editorial/issues.tsv"),
        "issue_scopes_sha256": sha_file(CANDIDATE / "data/editorial/issue-scopes.tsv"),
        "typo_candidates_sha256": sha_file(CANDIDATE / "data/editorial/typo-candidates.tsv"),
        "copy_manifest_sha256": sha_file(OUT / "candidate-copy-manifest.tsv"),
        "root_install_plan_sha256": sha_file(OUT / "root-install-plan.json"),
        "protected_hashes_sha256": sha_file(OUT / "root-protection-hashes.json"),
        "validation_results_sha256": sha_file(OUT / "standard-validation-results.json"),
        "candidate_copy_count": len(copies),
        "candidate_counts": validation["counts"],
        "status": "candidate QA passed; no formal installation or acceptance",
    }
    write_json(OUT / "assembly-summary.json", summary)


if __name__ == "__main__":
    main()
