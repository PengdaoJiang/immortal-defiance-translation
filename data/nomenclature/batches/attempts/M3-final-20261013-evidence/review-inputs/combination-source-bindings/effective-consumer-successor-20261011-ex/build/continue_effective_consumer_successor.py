#!/usr/bin/env python3
"""Reproduce an isolated, mechanically reconciled successor of ET02."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path


EXPECTED = {
    "parent_handoff": "9A9639B2BE7C9A6161737C48C5448212C7F58C99324EDA2BD8D49AC6E53ABD0E",
    "parent_manifest": "36375F75EA45D20D2F8339541837820B0D0CF1BA8236AD12F635E7600FF08C38",
    "parent_generator": "E61CA8D64C9C7265363C0934DEEF0539AE8A1C73C28320289E6725D9E114089A",
    "parent_output_locks": "5E757C0464B0E950708E9815C4D67BB44B9205312E689283145B3557ED6D25E1",
    "ev_report": "BA35D7D8CE19DD733BC234B4DD2E280E966E63168A6482FC8C24A51ED4C4427A",
    "ev_output_locks": "1FF83133DDF80B947B4558831A1B20C34B8324C15900B84922B6A8C5ED16D718",
    "en04_cross_package": "BAC97DBCEDAD04477EB49C72C6DA6AE6624859FBA2ABA9743350FB5FA25A2EF7",
    "en04_handoff_locks": "BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C",
    "bx_precise_delta": "1DE78D613E46B9AD2B5E2378BA31BCFD54615331EC2D6605BACA1B1B1A45B81A",
}

OLD_MAIN = "Celestial Venerable’s Nie Trials"
NEW_MAIN = "Heavenly Venerable’s Nie Trials"
OLD_BASE_POLICY = "A bounded nineteen-level trial system/place, not a Celestial Venerable cultivation realm."
NEW_BASE_POLICY = "A bounded nineteen-level trial system/place, not a Heavenly Venerable cultivation realm."
OLD_POLICY = (
    "The nineteen-level trial system and its source-bound spatial metonymy; not the Celestial Venerable cultivation realm. "
    "The generic possessive names participants, not an identified founder or owner. Do not use spatial metonymy to "
    "register an independently established fixed place-name. Celestial Venerable remains the inherited cross-package title interface."
)
NEW_POLICY = (
    "The nineteen-level trial system and its source-bound spatial metonymy; not the Heavenly Venerable cultivation realm. "
    "The generic possessive names participants, not an identified founder or owner. Do not use spatial metonymy to "
    "register an independently established fixed place-name. Heavenly Venerable remains the inherited cross-package title interface."
)

EXPECTED_EXISTING_CHANGES = {
    "manifest.json",
    "materialization/current-version-binding-pending.json",
    "materialization/source-representation-hold.jsonl",
    "materialization/standard-field-confirmations.tsv",
    "packages/0079/effective-items-after-combination.jsonl",
    "packages/0079/effective-ap-projections-after-combination.jsonl",
    "packages/0079/actual-use-after-combination.jsonl",
}
NEW_CANDIDATE_FILES = {"materialization/explicit-field-carryovers.tsv"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def bytes_sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    data = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    path.write_text(data, encoding="utf-8", newline="")


def repo_root_from(script: Path) -> Path:
    for parent in script.resolve().parents:
        if (parent / "AGENTS.md").is_file():
            return parent
    raise RuntimeError("Could not locate repository AGENTS.md above this script")


def verify_hash(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    actual = sha256(path)
    if actual != expected:
        raise RuntimeError(f"{label} SHA-256 mismatch: expected {expected}, got {actual}: {path}")


def verify_locked_tree(root: Path, lock_path: Path, expected_lock_hash: str | None = None) -> dict:
    if expected_lock_hash:
        verify_hash(lock_path, expected_lock_hash, "output lock")
    lock = load_json(lock_path)
    files = lock.get("files", [])
    if len(files) != lock.get("file_count"):
        raise RuntimeError(f"Output lock count mismatch: {lock_path}")
    expected = {row["path"]: row for row in files}
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.resolve() != lock_path.resolve()
    }
    if actual != set(expected):
        missing = sorted(set(expected) - actual)[:5]
        extra = sorted(actual - set(expected))[:5]
        raise RuntimeError(f"Locked file set mismatch at {root}; missing={missing}, extra={extra}")
    for rel, row in expected.items():
        p = root / Path(rel)
        if p.stat().st_size != row["bytes"] or sha256(p) != row["sha256"]:
            raise RuntimeError(f"Locked file mismatch: {p}")
    return lock


def write_output_lock(root: Path, lock_path: Path, status: str) -> dict:
    rows = []
    for p in sorted(x for x in root.rglob("*") if x.is_file() and x.resolve() != lock_path.resolve()):
        rows.append({
            "path": p.relative_to(root).as_posix(),
            "sha256": sha256(p),
            "bytes": p.stat().st_size,
        })
    lock = {
        "status": status,
        "candidate_root": "build/candidate-combination" if root.name == "candidate-combination" else "build",
        "file_count": len(rows),
        "files": rows,
    }
    lock_path.write_bytes(json_bytes(lock))
    return lock


def replace_exact(container: dict, key: str, old: str, new: str, label: str) -> int:
    value = container.get(key)
    if value == old:
        container[key] = new
        return 1
    if value == new:
        return 0
    raise RuntimeError(f"Unexpected value at {label}: {value!r}")


def mutate_jsonl(path: Path, updater) -> tuple[int, int]:
    """Update only changed JSONL records, preserving untouched record bytes."""
    original = path.read_bytes()
    output: list[bytes] = []
    changed_rows = 0
    changed_fields = 0
    for line_number, raw in enumerate(original.splitlines(keepends=True), 1):
        body = raw.rstrip(b"\r\n")
        ending = raw[len(body):]
        if not body:
            output.append(raw)
            continue
        obj = json.loads(body.decode("utf-8"))
        count = updater(obj, line_number)
        if count:
            changed_rows += 1
            changed_fields += count
            output.append(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + ending)
        else:
            output.append(raw)
    path.write_bytes(b"".join(output))
    return changed_rows, changed_fields


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def exact_file_set(root: Path, excluded: set[str]) -> set[str]:
    return {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.relative_to(root).as_posix() not in excluded
    }


def audit_current_consumer_values(candidate_root: Path, deltas: dict[str, dict]) -> dict:
    """Check direct current after fields for the exact 69 changed objects."""
    main_mismatches = []
    policy_mismatches = []
    main_fields_checked = 0
    policy_fields_checked = 0

    def check(iid: str, field_path: str, actual: str, expected: str, line: str) -> None:
        nonlocal main_fields_checked, policy_fields_checked
        if field_path.endswith("/use_policy"):
            policy_fields_checked += 1
            if actual != expected:
                policy_mismatches.append((iid, line, field_path, actual, expected))
        else:
            main_fields_checked += 1
            if actual != expected:
                main_mismatches.append((iid, line, field_path, actual, expected))

    for path in sorted((candidate_root / "packages").rglob("*.jsonl")):
        rel = path.relative_to(candidate_root).as_posix()
        for line_number, raw in enumerate(path.open("r", encoding="utf-8"), 1):
            row = json.loads(raw)
            iid = row.get("item_id")
            if iid not in deltas:
                continue
            delta = deltas[iid]
            expected = delta.get("effective_english_main") or delta.get("ED03_english_main", "")
            line_ref = f"{rel}:{line_number}"
            for key in ("english_main_after_combination", "selected_english_main", "selected_english"):
                if key in row and isinstance(row[key], str):
                    check(iid, "/" + key, row[key], expected, line_ref)
            current_lit = row.get("current_literary_record")
            if isinstance(current_lit, dict):
                if isinstance(current_lit.get("producer_choice"), str):
                    check(iid, "/current_literary_record/producer_choice", current_lit["producer_choice"], expected, line_ref)
                if isinstance(current_lit.get("use_policy"), str) and iid == "NOM-001389":
                    check(iid, "/current_literary_record/use_policy", current_lit["use_policy"], NEW_POLICY, line_ref)
            current_render = row.get("current_rendering_decision")
            if isinstance(current_render, dict) and isinstance(current_render.get("english_form"), str):
                check(iid, "/current_rendering_decision/english_form", current_render["english_form"], expected, line_ref)
            a_render = row.get("A_rendering_decision")
            if isinstance(a_render, dict) and isinstance(a_render.get("selected_english"), str):
                check(iid, "/A_rendering_decision/selected_english", a_render["selected_english"], expected, line_ref)
            if iid == "NOM-001389" and isinstance(row.get("use_policy"), str):
                check(iid, "/use_policy", row["use_policy"], NEW_POLICY, line_ref)

    return {
        "main_fields_checked": main_fields_checked,
        "policy_fields_checked": policy_fields_checked,
        "main_mismatches": main_mismatches,
        "policy_mismatches": policy_mismatches,
    }


def verify_existing_outer_except_script(root: Path, lock_path: Path, script_name: str) -> None:
    """Permit resealing only when the checked-in job script is the sole changed output."""
    lock = load_json(lock_path)
    files = {row["path"]: row for row in lock.get("files", [])}
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.resolve() != lock_path.resolve()
    }
    if actual != set(files):
        raise RuntimeError("Existing output tree differs from its job lock file set")
    script_rel = Path(script_name).name
    if script_rel not in files:
        raise RuntimeError("Existing outer lock does not include the continuation script")
    for rel, row in files.items():
        p = root / Path(rel)
        if rel == script_rel:
            continue
        if p.stat().st_size != row["bytes"] or sha256(p) != row["sha256"]:
            raise RuntimeError(f"Existing output differs from job lock outside the script: {rel}")
    candidate_root = root / "candidate-combination"
    verify_locked_tree(candidate_root, candidate_root / "output-locks.json")


def main() -> int:
    script = Path(__file__).resolve()
    build_dir = script.parent
    job_dir = build_dir.parent
    repo = repo_root_from(script)
    parent_build = repo / "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build"
    parent_candidate = parent_build / "candidate-combination"
    out_candidate = build_dir / "candidate-combination"
    parent_lock_path = parent_candidate / "output-locks.json"
    ev_dir = repo / "build/cli-construction/m3-et-combination-independent-verification-20261011-ev/job-01"
    ev_report = ev_dir / "verification-report.md"
    ev_lock = ev_dir / "build/verification-locks.json"

    # An unchanged rerun is a verification-only no-op. Never overwrite an existing
    # candidate whose full job output lock does not match.
    outer_lock_path = build_dir / "output-locks.json"
    resume_partial = False
    if out_candidate.exists():
        if outer_lock_path.is_file():
            try:
                verify_locked_tree(build_dir, outer_lock_path)
            except RuntimeError:
                verify_existing_outer_except_script(build_dir, outer_lock_path, script.name)
                resume_partial = True
            else:
                print("Existing successor outputs verified; no files rewritten.")
                return 0
        resume_partial = True

    source_checks = [
        (parent_build / "handoff.md", EXPECTED["parent_handoff"], "ET02 handoff"),
        (parent_candidate / "manifest.json", EXPECTED["parent_manifest"], "ET02 manifest"),
        (parent_build / "combine_candidate.py", EXPECTED["parent_generator"], "ET02 generator"),
        (ev_report, EXPECTED["ev_report"], "EV report"),
        (ev_lock, EXPECTED["ev_output_locks"], "EV verification locks"),
        (parent_candidate / "evidence/streams/EN04/candidate/cross-package-interfaces-for-root.jsonl", EXPECTED["en04_cross_package"], "EN04 cross-package source"),
        (parent_candidate / "evidence/streams/EN04/handoff-locks.json", EXPECTED["en04_handoff_locks"], "EN04 handoff locks"),
    ]
    for path, expected, label in source_checks:
        verify_hash(path, expected, label)
    parent_lock = verify_locked_tree(parent_candidate, parent_lock_path, EXPECTED["parent_output_locks"])
    if parent_lock["file_count"] != 500:
        raise RuntimeError("ET02 input candidate must have exactly 500 locked files")

    parent_manifest = load_json(parent_candidate / "manifest.json")
    digest_note = parent_manifest["input_lock_validation"]["EN04_lock_digest_note"]
    if digest_note["dispatch_digest_length"] != 63:
        raise RuntimeError("The known ET02 dispatch digest typo no longer matches this successor's input")
    if digest_note["computed_lock_file_sha256"] != EXPECTED["en04_handoff_locks"]:
        raise RuntimeError("ET02 computed EN04 lock digest differs from the locked handoff")

    source_deltas = {r["item_id"]: r for r in load_jsonl(parent_candidate / "materialization/english-main-selection-deltas.jsonl")}
    if len(source_deltas) != 69:
        raise RuntimeError(f"Expected 69 input selection deltas, got {len(source_deltas)}")
    before_scan = audit_current_consumer_values(parent_candidate, source_deltas)
    if len(before_scan["main_mismatches"]) != 180 or len(before_scan["policy_mismatches"]) != 177:
        raise RuntimeError(
            "Current-field discrepancy set differs from the bounded findings: "
            f"main={len(before_scan['main_mismatches'])}, policy={len(before_scan['policy_mismatches'])}"
        )

    cross_fields = load_jsonl(parent_candidate / "packages/0079/cross-package-fields-after.jsonl")
    if len(cross_fields) != 7:
        raise RuntimeError(f"Expected seven BX field mappings, got {len(cross_fields)}")
    by_ordinal = {row["field_ordinal"]: row for row in cross_fields}
    if set(by_ordinal) != set(range(1, 8)):
        raise RuntimeError("BX field ordinals are not the expected 1–7")
    if by_ordinal[1]["old_value"] != OLD_MAIN or by_ordinal[1]["effective_after_value"] != NEW_MAIN:
        raise RuntimeError("BX main-form mapping changed")
    if by_ordinal[2]["old_value"] != OLD_BASE_POLICY or by_ordinal[2]["effective_after_value"] != NEW_BASE_POLICY:
        raise RuntimeError("BX base use-policy mapping changed")
    if by_ordinal[3]["old_value"] != OLD_POLICY or by_ordinal[3]["effective_after_value"] != NEW_POLICY:
        raise RuntimeError("BX effective use-policy mapping changed")
    if by_ordinal[4]["target_path"].endswith("rendering-decisions.tsv") is False:
        raise RuntimeError("BX rendering-decision target changed")
    if by_ordinal[4]["selector"].get("line_1_based") != 65:
        raise RuntimeError("BX rendering-decision selector changed")
    if by_ordinal[4]["exact_P_sha256"] != EXPECTED["bx_precise_delta"]:
        raise RuntimeError("BX precise-delta lock changed")
    if by_ordinal[5]["old_value"] != OLD_MAIN or by_ordinal[5]["effective_after_value"] != NEW_MAIN:
        raise RuntimeError("BX AP selected-English mapping changed")
    if by_ordinal[6]["old_value"] != OLD_MAIN or by_ordinal[6]["effective_after_value"] != NEW_MAIN:
        raise RuntimeError("BX AP producer-choice mapping changed")
    if by_ordinal[7]["old_value"] != OLD_BASE_POLICY or by_ordinal[7]["effective_after_value"] != NEW_BASE_POLICY:
        raise RuntimeError("BX AP use-policy mapping changed")

    # Copy the exact locked candidate, excluding its now-stale output lock. If an
    # earlier run stopped after producing its own unsealed partial, resume only
    # when its file set and changed-file boundary match this script exactly.
    parent_file_set = {row["path"] for row in parent_lock["files"]}
    if not resume_partial:
        shutil.copytree(parent_candidate, out_candidate, ignore=shutil.ignore_patterns("output-locks.json"))
        if exact_file_set(out_candidate, set()) != parent_file_set:
            raise RuntimeError("Copied candidate does not match the 500-file ET02 lock")
    else:
        partial_file_set = exact_file_set(out_candidate, {"output-locks.json"})
        if partial_file_set != parent_file_set | NEW_CANDIDATE_FILES:
            raise RuntimeError("Existing unsealed partial candidate has an unexpected file set")
        partial_changes = {
            rel for rel in parent_file_set
            if sha256(parent_candidate / rel) != sha256(out_candidate / rel)
        }
        if partial_changes != EXPECTED_EXISTING_CHANGES:
            raise RuntimeError(f"Existing unsealed partial has unexpected edits: {sorted(partial_changes)}")

    # Apply the exact BX successor values only to fields that serve as current
    # after consumers. Historical projection-gap witnesses remain byte-identical.
    edit_counts: Counter[str] = Counter()

    def item_update(row: dict, line: int) -> int:
        if row.get("item_id") != "NOM-001389":
            return 0
        n = 0
        current = row["current_literary_record"]
        n += replace_exact(current, "producer_choice", OLD_MAIN, NEW_MAIN, "effective item current producer_choice")
        n += replace_exact(current, "use_policy", OLD_POLICY, NEW_POLICY, "effective item current use_policy")
        n += replace_exact(row["current_rendering_decision"], "english_form", OLD_MAIN, NEW_MAIN, "effective item current rendering english_form")
        if row.get("english_main_after_combination") != NEW_MAIN or row.get("rendering_id_after_combination") != "REND-005235":
            raise RuntimeError("Effective item outer after fields do not match the locked BX result")
        return n

    def ap_update(row: dict, line: int) -> int:
        if row.get("item_id") != "NOM-001389":
            return 0
        n = 0
        n += replace_exact(row, "selected_english", OLD_MAIN, NEW_MAIN, "effective AP selected_english")
        n += replace_exact(row["A_rendering_decision"], "selected_english", OLD_MAIN, NEW_MAIN, "effective AP current A rendering decision")
        current = row["current_literary_record"]
        n += replace_exact(current, "producer_choice", OLD_MAIN, NEW_MAIN, "effective AP current producer_choice")
        n += replace_exact(current, "use_policy", OLD_POLICY, NEW_POLICY, "effective AP current use_policy")
        history_value = row["ap_baseline_projection_reference"]["historical_projection_gap"]["selected_english"]
        if history_value != OLD_MAIN:
            raise RuntimeError("Expected historical AP projection witness changed")
        if row["ap_baseline_projection_reference"].get("selected_english") != OLD_MAIN:
            raise RuntimeError("Expected AP baseline selected-English witness changed")
        if row.get("english_main_after_combination") != NEW_MAIN or row.get("rendering_id_after_combination") != "REND-005235":
            raise RuntimeError("Effective AP outer after fields do not match the locked BX result")
        return n

    def actual_use_update(row: dict, line: int) -> int:
        if row.get("item_id") != "NOM-001389":
            return 0
        if row.get("english_main_after_combination") != NEW_MAIN or row.get("rendering_id_after_combination") != "REND-005235":
            raise RuntimeError(f"0079 use after fields changed at line {line}")
        n = 0
        n += replace_exact(row, "selected_english_main", OLD_MAIN, NEW_MAIN, f"0079 use selected_english_main line {line}")
        n += replace_exact(row, "use_policy", OLD_POLICY, NEW_POLICY, f"0079 use use_policy line {line}")
        return n

    for rel, updater in (
        ("packages/0079/effective-items-after-combination.jsonl", item_update),
        ("packages/0079/effective-ap-projections-after-combination.jsonl", ap_update),
        ("packages/0079/actual-use-after-combination.jsonl", actual_use_update),
    ):
        rows_changed, fields_changed = mutate_jsonl(out_candidate / rel, updater)
        edit_counts[rel + " rows"] = rows_changed
        edit_counts[rel + " fields"] = fields_changed

    operation_fields_changed = sum(edit_counts[k] for k in edit_counts if k.endswith(" fields"))
    if operation_fields_changed not in (0, 357):
        raise RuntimeError(f"Expected a fresh 357-field application or an idempotent replay, got {operation_fields_changed}")

    # Correct the two candidate-only explanatory records and the stale version
    # binding note; no locked source P/A/evidence file is touched.
    source_hold = out_candidate / "materialization/source-representation-hold.jsonl"

    def source_hold_update(row: dict, line: int) -> int:
        if row.get("source_id") != "SRC-M3-0079-FGS-GLOSSARY-2015":
            return 0
        row["issue"] = (
            "institutional-terminology + dictionary is incompatible with the current source schema; "
            "PDF text was read for printed pages 56–58 (zero-based PDF pages 73–75), but no screenshots "
            "or original online glossary entry were obtained"
        )
        row["disposition"] = (
            "preserve the source row, authority and use limits, and current tier/kind; record the bounded "
            "PDF-text reading without changing metadata, increasing authority, or altering the literary source judgment"
        )
        return 2

    hold_rows, hold_fields = mutate_jsonl(source_hold, source_hold_update)
    if (hold_rows, hold_fields) != (1, 2):
        raise RuntimeError("Expected one FGS source-limit note correction")

    pending_path = out_candidate / "materialization/current-version-binding-pending.json"
    pending = load_json(pending_path)
    historical = pending.pop("current_M2_producer_candidate", None)
    if historical is None:
        historical = pending.get("historical_M2_producer_subject")
    if not isinstance(historical, dict):
        raise RuntimeError("Missing historical M2 producer subject in candidate binding note")
    if historical.get("candidate_subject_sha256") != "2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC":
        raise RuntimeError("Unexpected M2 historical subject in candidate binding note")
    historical["status"] = "historical stale producer subject; rework-required closure is not acceptance"
    pending["status"] = "not bound; current M2 snapshot is stale and no accepted replacement snapshot is available"
    pending["historical_M2_producer_subject"] = historical
    pending["current_M2_status"] = {
        "EO_to_ES_to_EU": "rework-required; closed",
        "EW": "new Chinese P in progress",
        "accepted_successor_snapshot_sha256": None,
        "future_summary_or_digest_prefilled": False,
    }
    pending["binding_rule"] = (
        "Do not bind the historical producer subject as accepted and do not prefill a future M2 summary or digest. "
        "The inherited English witness remains historical; wait for an accepted M2 successor before version binding."
    )
    pending_path.write_bytes(json_bytes(pending))

    # Record only typed field evidence that the locked P/A actually supplies.
    # The one nonempty REND strategy is verified from BX field 4 and already
    # present on REND-005235; no English-string inference is made.
    render_path = out_candidate / "nomenclature/rendering-candidates.tsv"
    render_fields, render_rows = read_tsv(render_path)
    new_renderings = [r for r in render_rows if "REND-004349" <= r["rendering_id"] <= "REND-006969"]
    if len(new_renderings) != 2621:
        raise RuntimeError(f"Expected 2,621 new REND rows, got {len(new_renderings)}")
    target_render = [r for r in new_renderings if r["rendering_id"] == "REND-005235"]
    after_line = by_ordinal[4]["effective_after_value"]
    parts = after_line.split("\t")
    if len(parts) < 6 or parts[0] != "NOM-001389" or parts[1] != NEW_MAIN or parts[2] != "hybrid":
        raise RuntimeError("BX field 4 does not carry the exact hybrid rendering row")
    if len(target_render) != 1 or target_render[0]["english_form"] != NEW_MAIN:
        raise RuntimeError("REND-005235 candidate row is missing or has a different form")
    if target_render[0]["strategy"] not in ("", "hybrid"):
        raise RuntimeError("REND-005235 strategy conflicts with the exact BX value")
    if target_render[0]["strategy"] == "":
        target_render[0]["strategy"] = "hybrid"
        write_tsv(render_path, render_fields, render_rows)
    optional_fields = ("strategy", "register", "semantic_review", "ecological_review", "phonology_review", "morphology_review", "false_association_review", "derivatives")
    optional_counts = {field: sum(bool(row.get(field, "")) for row in new_renderings) for field in optional_fields}
    if optional_counts != {"strategy": 1, "register": 0, "semantic_review": 0, "ecological_review": 0, "phonology_review": 0, "morphology_review": 0, "false_association_review": 0, "derivatives": 0}:
        raise RuntimeError(f"Unexpected typed N3 field values in new REND rows: {optional_counts}")

    # Compare all 521 new TERM rows to their exact EN03 owner projection. There
    # is no pinyin column in that locked projection, so none is inferred.
    term_fields, term_rows = read_tsv(out_candidate / "termbase/terms.tsv")
    local_fields, local_terms = read_tsv(out_candidate / "evidence/streams/EN03/local-term-owner-candidates.tsv")
    id_fields, id_rows = read_tsv(out_candidate / "materialization/local-to-standard-id-map.tsv")
    new_terms = {r["term_id"]: r for r in term_rows if "TERM-0789" <= r["term_id"] <= "TERM-1309"}
    if len(new_terms) != 521 or len(local_terms) != 521:
        raise RuntimeError("New TERM or EN03 owner projection count changed")
    local_to_id = {r["local_key"]: r["standard_id"] for r in id_rows if r.get("key_type") == "term-owner-candidate"}
    if not local_to_id:
        local_to_id = {r["local_key"]: r["standard_id"] for r in id_rows if r.get("standard_id", "").startswith("TERM-") and r.get("local_key", "").startswith("LOCAL-OWNER-")}
    category_matches = 0
    for row in local_terms:
        term_id = local_to_id.get(row["local_owner_ref"])
        if not term_id or term_id not in new_terms:
            raise RuntimeError(f"No candidate TERM mapping for {row['local_owner_ref']}")
        term = new_terms[term_id]
        for source_field, target_field in (("zh", "zh"), ("category", "category"), ("en_preferred", "en_preferred"), ("first_source_unit", "first_source_unit"), ("definition_or_scope", "definition_or_scope")):
            if term.get(target_field, "") != row.get(source_field, ""):
                raise RuntimeError(f"TERM field mismatch {term_id}.{target_field} vs EN03 {row['local_owner_ref']}")
        if row.get("category", ""):
            category_matches += 1
        if term.get("pinyin", ""):
            raise RuntimeError(f"Unexpected inferred pinyin in {term_id}")
    if category_matches != 389 or sum(not r.get("category", "") for r in local_terms) != 132:
        raise RuntimeError("Expected 389 carried categories and 132 explicit category holds")
    if "pinyin" in local_fields:
        raise RuntimeError("EN03 owner projection unexpectedly acquired a pinyin field")
    pending_rows = read_tsv(out_candidate / "materialization/pending-term-fields.tsv")[1]
    category_holds = read_tsv(out_candidate / "materialization/owner-category-holds.tsv")[1]
    if len(pending_rows) != 521 or len(category_holds) != 132:
        raise RuntimeError("TERM pending-field locators or category holds changed")

    confirmations_path = out_candidate / "materialization/standard-field-confirmations.tsv"
    conf_fields, conf_rows = read_tsv(confirmations_path)
    for row in conf_rows:
        if row["object_scope"] == "all newly allocated REND candidates":
            row["current_state"] = (
                "REND-005235.strategy=hybrid is explicitly carried from BX field 4 and its locked P locator; "
                "all remaining typed standard N3 fields stay blank because the locked candidate structures do not "
                "supply those field values; exact P/A payload locators remain attached"
            )
        elif row["object_scope"] == "new EN03 TERM owner candidates":
            row["current_state"] = (
                "All 521 pinyin cells remain blank because the locked EN03 owner projection has no pinyin field; "
                "389 exact categories are already carried and 132 blank categories retain row-specific source locators. "
                "No field is inferred from English"
            )
    write_tsv(confirmations_path, conf_fields, conf_rows)

    # The named current-field discrepancies are bounded to 177 consumer rows.
    # This sidecar provides the exact P/A locator for the one typed N3 field.
    source_bx = load_jsonl(out_candidate / "evidence/streams/EN04/candidate/cross-package-interfaces-for-root.jsonl")
    if len(source_bx) != 1 or source_bx[0].get("item_id") != "NOM-001389":
        raise RuntimeError("EN04 cross-package source row changed")
    source_bx_row = source_bx[0]
    pfield = source_bx_row["current_BX_retained_P_A_fields"][3]["exact_P_field"]
    carry_fields = [
        "object_type", "object_id", "item_id", "field", "exact_value", "candidate_path",
        "source_locator", "source_sha256", "P_source_path", "P_source_sha256", "target_path",
        "selector", "A_disposition",
    ]
    carry_row = {
        "object_type": "REND",
        "object_id": "REND-005235",
        "item_id": "NOM-001389",
        "field": "strategy",
        "exact_value": "hybrid",
        "candidate_path": "nomenclature/rendering-candidates.tsv; rendering_id=REND-005235",
        "source_locator": "evidence/streams/EN04/candidate/cross-package-interfaces-for-root.jsonl; item_id=NOM-001389; current_BX_retained_P_A_fields[3]",
        "source_sha256": EXPECTED["en04_cross_package"],
        "P_source_path": pfield.get("path", ""),
        "P_source_sha256": pfield.get("file_sha256", ""),
        "target_path": by_ordinal[4]["target_path"],
        "selector": json.dumps(by_ordinal[4]["selector"], ensure_ascii=False, separators=(",", ":")),
        "A_disposition": by_ordinal[4]["A_disposition"],
    }
    if carry_row["P_source_sha256"] != EXPECTED["bx_precise_delta"]:
        raise RuntimeError("BX source locator lock mismatch")
    carry_path = out_candidate / "materialization/explicit-field-carryovers.tsv"
    write_tsv(carry_path, carry_fields, [carry_row])

    # Update only the copied successor manifest. Frozen ET02 handoff, manifest,
    # input P/A records, and evidence streams remain untouched.
    manifest_path = out_candidate / "manifest.json"
    manifest = load_json(manifest_path)
    note = manifest["input_lock_validation"]["EN04_lock_digest_note"]
    note["dispatch_digest"] = EXPECTED["en04_handoff_locks"]
    note["dispatch_digest_length"] = 64
    manifest["specific_reconciliations"]["NOM-001389"] = (
        "Heavenly Venerable’s Nie Trials; REND-004319 remains history. All seven BX fields retain exact target/source "
        "mapping; effective item/AP current fields and the 175 current-use selected-main/use-policy fields are synchronized. "
        "The 98/77 place-use constructions and their local short-form conditions remain as locked."
    )
    manifest["specific_reconciliations"]["NOM-003126"] = (
        "the Temple of the Green Demon Scorpion (REND-006730); the Green Demon Temple remains conditional only after "
        "the place is identified, not a global substitute for generic temples."
    )
    manifest["specific_reconciliations"]["NOM-000813"] = (
        "NOM-000813 has no selected English main in this candidate and remains retired; ENT-0348 and SU-000899 are history. "
        "NOM-000514/ENT-0199 remains the active destination. No new form or owner was assigned; a future exact current form remains for P if needed."
    )
    manifest["explicit_non_acceptance"] = [
        "No task identity, producer receipt, counter-review receipt, adjudication receipt, or formal acceptance is asserted.",
        "No m3-assemble command, standard acceptance pipeline, or formal writer was run.",
        "EV independently verified the 500-file mechanical replay and linked-slot inventory; it did not verify the inner current fields corrected here and is not literary P/C/A or M3 acceptance.",
        "No new English literary P/C/A was performed; locked upstream P/A chains remain unchanged evidence and were not re-adjudicated here.",
        "No new English research or English correspondence selection was performed.",
        "No M2 acceptance or future M2 digest, pilot, M4/TP5, or translation is asserted.",
    ]
    script_hash = sha256(script)
    manifest["successor_reconciliation"] = {
        "status": "isolated candidate continuation; not accepted",
        "parent_output_lock_sha256": EXPECTED["parent_output_locks"],
        "continuation_script_sha256": script_hash,
        "modified_candidate_files": sorted(EXPECTED_EXISTING_CHANGES),
        "current_consumer_files": [
            "packages/0079/effective-items-after-combination.jsonl",
            "packages/0079/effective-ap-projections-after-combination.jsonl",
            "packages/0079/actual-use-after-combination.jsonl",
        ],
        "current_consumer_records_updated": 177,
        "current_fields_updated": 357,
        "explicit_field_carryover_file": "materialization/explicit-field-carryovers.tsv",
        "standard_field_disposition": {
            "new_TERM": 521,
            "pinyin_pending": 521,
            "categories_carried": 389,
            "category_holds": 132,
            "new_REND": 2621,
            "explicit_optional_N3_field_carryovers": 1,
        },
        "current_M2_status": "EO→ES→EU rework-required closed; EW new Chinese P in progress; no future digest prefilled",
    }
    manifest_path.write_bytes(json_bytes(manifest))

    # Audit exact after main values for all 69 selection deltas. The candidate
    # keeps all held forms unchanged and does not use English to infer owners.
    deltas = {r["item_id"]: r for r in load_jsonl(out_candidate / "materialization/english-main-selection-deltas.jsonl")}
    selection_fields, selection_rows = read_tsv(out_candidate / "nomenclature/english-main-selections.tsv")
    selection_by_id = {r["item_id"]: r for r in selection_rows}
    if len(deltas) != 69:
        raise RuntimeError(f"Expected 69 combination main-value deltas, got {len(deltas)}")
    for iid, delta in deltas.items():
        selected = selection_by_id.get(iid)
        if selected is None:
            raise RuntimeError(f"Missing main selection for {iid}")
        expected_form = delta.get("effective_english_main", "")
        if selected.get("english_main", "") != expected_form:
            raise RuntimeError(f"Main selection differs from locked delta for {iid}")
    package_after_records = 0
    for path in sorted((out_candidate / "packages").rglob("*.jsonl")):
        for line_number, line in enumerate(path.open("r", encoding="utf-8"), 1):
            row = json.loads(line)
            iid = row.get("item_id")
            if iid not in deltas:
                continue
            expected_form = deltas[iid].get("effective_english_main", "")
            for field in ("english_main_after_combination", "selected_english_main"):
                if field in row:
                    if row[field] != expected_form:
                        raise RuntimeError(f"{path}:{line_number} {iid}.{field} differs from exact selected value")
                    package_after_records += 1

    # Verify the 175 EN04 place-use handoffs and exact local conditions without
    # rewriting those source payloads.
    place_uses_path = out_candidate / "packages/places/nie-trial-uses-after-combination.jsonl"
    place_uses = load_jsonl(place_uses_path)
    place_counts = Counter(row["item_id"] for row in place_uses)
    if place_counts != Counter({"NOM-001389": 98, "NOM-001390": 77}):
        raise RuntimeError(f"Unexpected 175-use link counts: {place_counts}")
    expected_use = {
        "NOM-001389": (NEW_MAIN, "REND-005235", "the Heavenly Venerable’s Nie Trials", "the Nie Trials"),
        "NOM-001390": ("the grounds of the Heavenly Venerable’s Nie Trials", "REND-005236", "the grounds of the Heavenly Venerable’s Nie Trials", "the grounds of the Nie Trials"),
    }
    for row in place_uses:
        form, rend, full, short = expected_use[row["item_id"]]
        binding = row["source_use_record"]["exact_P_binding"]
        if (row["english_main_after_combination"], row["rendering_id_after_combination"], row["exact_P_full_noun_construction"], binding["full_noun_construction"], binding["contextual_short_form"]) != (form, rend, full, full, short):
            raise RuntimeError(f"Nie-trial use link mismatch for {row['item_id']}")
        if binding["short_form_condition"] != "Only when the same named trial system is already unambiguous in local context; no automatic first-mention shortening.":
            raise RuntimeError("Nie-trial short-form condition changed")
    if sha256(place_uses_path) != sha256(parent_candidate / "packages/places/nie-trial-uses-after-combination.jsonl"):
        raise RuntimeError("The locked 175 place-use payload was unexpectedly modified")

    # Preserve and verify the Green Demon Scorpion full form/conditional short form.
    conditional = load_jsonl(out_candidate / "materialization/conditional-forms-and-local-limits.jsonl")
    c3126 = [r for r in conditional if r.get("item_id") == "NOM-003126"]
    c1390 = [r for r in conditional if r.get("item_id") == "NOM-001390"]
    if len(c3126) != 1 or c3126[0]["english_main_lexeme"] != "the Temple of the Green Demon Scorpion" or c3126[0]["conditional_constructions"] != ["the Green Demon Temple"]:
        raise RuntimeError("NOM-003126 full/conditional forms changed")
    if "already been identified" not in c3126[0]["local_limit"]:
        raise RuntimeError("NOM-003126 local short-form condition changed")
    if len(c1390) != 1 or c1390[0]["english_main_lexeme"] != expected_use["NOM-001390"][0] or c1390[0]["conditional_constructions"] != ["the grounds of the Nie Trials"]:
        raise RuntimeError("NOM-001390 current/conditional form mapping changed")

    # Confirm the late EN03 selections and their locked A after carriers agree.
    en03_expected = {
        "NOM-003033": "the Primordial Starfield's universal kill order",
        "NOM-003042": "oath of clan allegiance in the Primordial Starfield",
        "NOM-000936": "Ancient Demon star marks",
    }
    for iid, form in en03_expected.items():
        if selection_by_id[iid].get("english_main") != form:
            raise RuntimeError(f"Late EN03 main selection differs for {iid}")
    en03_afters = load_jsonl(out_candidate / "evidence/streams/EN03/other-local-afters.jsonl")
    after_text = {row.get("source_path", "") + ":" + str(row.get("line_number", "")): row.get("after_line", "") for row in en03_afters}
    if not any("NOM-003033" in text and en03_expected["NOM-003033"] in text for text in after_text.values()):
        raise RuntimeError("EN03 NOM-003033 effective A after value missing")
    if not any("NOM-003042" in text and en03_expected["NOM-003042"] in text for text in after_text.values()):
        raise RuntimeError("EN03 NOM-003042 effective A after value missing")
    if not any("NOM-000936" in text and en03_expected["NOM-000936"] in text for text in after_text.values()):
        raise RuntimeError("EN03 NOM-000936 effective A after value missing")

    # Confirm the ENT-0348 route remains historical and the current 813 main is
    # still unselected in the English-main table.
    items_rows = read_tsv(out_candidate / "nomenclature/items.tsv")[1]
    item813 = [r for r in items_rows if r.get("item_id") == "NOM-000813"]
    if len(item813) != 1 or item813[0].get("research_status") != "deprecated":
        raise RuntimeError("NOM-000813 retired state changed")
    selection813 = selection_by_id.get("NOM-000813")
    if selection813 and selection813.get("english_main", ""):
        raise RuntimeError("A current English main was assigned to retired NOM-000813")
    if "ENT-0348" not in item813[0].get("notes", "") and "ENT-0348" not in item813[0].get("n2_notes", ""):
        if "NOM-000813" not in manifest["specific_reconciliations"].get("NOM-000813", ""):
            raise RuntimeError("Retired ENT-0348 scope is not documented")

    # The evidence directory is an immutable copy of the locked parent.
    for rec in parent_lock["files"]:
        if rec["path"].startswith("evidence/"):
            if sha256(out_candidate / rec["path"]) != rec["sha256"]:
                raise RuntimeError(f"Copied evidence changed: {rec['path']}")

    # Exactly the listed existing candidate files changed, plus one locational
    # carryover table. All other parent candidate outputs remain byte-identical.
    parent_paths = {r["path"] for r in parent_lock["files"]}
    output_paths = exact_file_set(out_candidate, set())
    changed_paths = {
        rel for rel in parent_paths
        if sha256(parent_candidate / rel) != sha256(out_candidate / rel)
    }
    added_paths = output_paths - parent_paths - {"output-locks.json"}
    if changed_paths != EXPECTED_EXISTING_CHANGES:
        raise RuntimeError(f"Unexpected modified candidate files: {sorted(changed_paths)}")
    if added_paths != NEW_CANDIDATE_FILES:
        raise RuntimeError(f"Unexpected added candidate files: {sorted(added_paths)}")

    after_scan = audit_current_consumer_values(out_candidate, deltas)
    if after_scan["main_mismatches"] or after_scan["policy_mismatches"]:
        raise RuntimeError(
            "Current consumer field audit still has mismatches: "
            f"main={after_scan['main_mismatches'][:3]}, policy={after_scan['policy_mismatches'][:3]}"
        )

    candidate_lock = write_output_lock(out_candidate, out_candidate / "output-locks.json", "isolated successor candidate output lock; not an acceptance receipt")
    candidate_lock_hash = sha256(out_candidate / "output-locks.json")

    # Lock the exact source files used and the independent mechanical report.
    input_locks = {
        "schema_version": 1,
        "status": "successor input lock; no acceptance implied",
        "inputs": [
            {"name": "ET02 handoff", "path": "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/handoff.md", "sha256": EXPECTED["parent_handoff"]},
            {"name": "ET02 manifest", "path": "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination/manifest.json", "sha256": EXPECTED["parent_manifest"]},
            {"name": "ET02 generator", "path": "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/combine_candidate.py", "sha256": EXPECTED["parent_generator"]},
            {"name": "ET02 candidate output lock", "path": "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination/output-locks.json", "sha256": EXPECTED["parent_output_locks"], "locked_file_count": 500},
            {"name": "EV verification report", "path": "build/cli-construction/m3-et-combination-independent-verification-20261011-ev/job-01/verification-report.md", "sha256": EXPECTED["ev_report"]},
            {"name": "EV verification locks", "path": "build/cli-construction/m3-et-combination-independent-verification-20261011-ev/job-01/build/verification-locks.json", "sha256": EXPECTED["ev_output_locks"]},
            {"name": "EN04 cross-package candidate with exact P/A fields", "path": "candidate-combination/evidence/streams/EN04/candidate/cross-package-interfaces-for-root.jsonl", "sha256": EXPECTED["en04_cross_package"]},
            {"name": "EN04 handoff lock", "path": "candidate-combination/evidence/streams/EN04/handoff-locks.json", "sha256": EXPECTED["en04_handoff_locks"], "correct_length": 64},
            {"name": "BX precise-delta P source", "path": pfield.get("path", ""), "sha256": EXPECTED["bx_precise_delta"]},
        ],
        "continuation_script_sha256": script_hash,
        "method": "verify the locked 500-file ET02 candidate, copy it to this job, apply exact selector-bound values to current after consumers, then lock every successor output",
    }
    (build_dir / "input-locks.json").write_bytes(json_bytes(input_locks))

    # Correct the explanatory EN04 and FGS notes only in the successor.
    report = f"""# Effective-consumer successor reconciliation

Status: isolated mechanical successor candidate. This is not literary P/C/A, formal acceptance, or a data/ write.

## Locked inputs

- ET02 candidate: 500/500 source output files verified against `5E757C0464B0E950708E9815C4D67BB44B9205312E689283145B3557ED6D25E1`; generator SHA-256 `{EXPECTED['parent_generator']}`. The frozen ET02 directory was read only.
- EV report SHA-256 `{EXPECTED['ev_report']}` and `build/verification-locks.json` SHA-256 `{EXPECTED['ev_output_locks']}` verified. EV's 500-file replay, owner mapping, and 39,019 linked-slot inventory are inherited; those checks do not certify inner fields marked current.
- EN04 `cross-package-interfaces-for-root.jsonl` SHA-256 `{EXPECTED['en04_cross_package']}`; seven retained BX field mappings and their exact P/A locators verified. EN04 handoff-lock SHA-256 is the 64-character `{EXPECTED['en04_handoff_locks']}`.

## Current-consumer corrections

The exact BX transition is `Celestial Venerable’s Nie Trials` → `Heavenly Venerable’s Nie Trials`. A path-specific audit of the 69 main-selection deltas found 180 stale current form fields and 177 stale current use-policy fields across 177 consumer records. All 357 mismatches are now resolved; the post-copy scan found zero current-field mismatches ({after_scan['main_fields_checked']} current form fields and {after_scan['policy_fields_checked']} current policy fields checked). The parent already carried correct appended main/REND values, but those values did not replace the inner fields below:

- `packages/0079/effective-items-after-combination.jsonl`: current `producer_choice`, effective `use_policy`, and `current_rendering_decision.english_form`.
- `packages/0079/effective-ap-projections-after-combination.jsonl`: current top-level `selected_english`, the current A rendering decision, and current literary-record `producer_choice`/`use_policy`. The `ap_baseline_projection_reference` (including its old `selected_english` and `historical_projection_gap`) remains clearly labeled history.
- `packages/0079/actual-use-after-combination.jsonl`: all 175 rows update current `selected_english_main` and `use_policy`; `english_main_after_combination` and `REND-005235` were already correct. Exact-use text, source hashes, routing references, and source locators remain unchanged.

The seven BX values remain in `cross-package-fields-after.jsonl`. The short base use-policy is retained in that exact mapping; the BA use-policy override is the final current policy and is synchronized in the item, AP, and 175 actual-use consumers. No broad replacement was applied outside those exact current fields.

The 175 place-use rows remain byte-identical: 98 link to NOM-001389 / REND-005235 and use `the Heavenly Venerable’s Nie Trials`; 77 link to NOM-001390 / REND-005236 and use `the grounds of the Heavenly Venerable’s Nie Trials`. Their contextual short forms and adoption conditions are unchanged: use only when the same named trial system is already unambiguous locally; no automatic first-mention shortening. NOM-001390 retains `the grounds of the Nie Trials` as its conditional form.

NOM-003126 remains `the Temple of the Green Demon Scorpion` (REND-006730). `the Green Demon Temple` remains conditional only after the place has been identified; it is not a global substitute for generic temples. The three late EN03 main values were checked against their effective A after carriers and remain `the Primordial Starfield's universal kill order`, `oath of clan allegiance in the Primordial Starfield`, and `Ancient Demon star marks`.

## Exact structured fields and open boundaries

- New TERM rows: 521. All 521 pinyin cells remain empty because the locked EN03 owner projection has no pinyin field. 389 exact category values were already carried; the remaining 132 categories retain their item-level P/A source locators. No pinyin or owner ID was inferred from English.
- New REND rows: 2,621. The only explicitly structured optional N3 value found is `REND-005235.strategy=hybrid`, supported by BX field 4 (rendering-decisions selector line 65, precise-delta SHA-256 `{EXPECTED['bx_precise_delta']}`); it is already present and its locator is recorded in `materialization/explicit-field-carryovers.tsv`. Other typed fields remain blank where the locked P/A candidate structures do not state them.
- The 1,236 empty `standard_owner_id` cells and the 85 unresolved owner routes remain as in ET02/EV. No IDs were inferred or allocated. Seven multi-expression holds remain held; 37 organization additions remain pending their accepted Chinese successor.
- NOM-000813 remains retired with no selected English main in the selection table. ENT-0348 and SU-000899 are history; NOM-000514/ENT-0199 remains the active destination. No new current form was assigned.

## Clarified notes and version binding

- The correct EN04 handoff-lock SHA-256 is `{EXPECTED['en04_handoff_locks']}` (64 characters). The 63-character `dispatch_digest` typo was corrected only in this successor manifest; frozen ET02 records were not changed.
- The FGS PDF text was read for printed pages 56–58 (zero-based PDF pages 73–75). No screenshots or original online glossary entry were obtained. The schema tier/kind incompatibility remains; this candidate makes no authority increase or literary-source change.
- Current M2 status is EO→ES→EU rework-required and closed; EW's new Chinese P is in progress. The old subject `{historical['candidate_subject_sha256']}` is retained only as a stale historical witness, not as accepted M2. No future M2 digest or summary is prefilled.
- The inherited English witness remains historical. No M2 acceptance, new English literary P/C/A, formal data/ record, receipt, M4/TP5, pilot, or translation is asserted; the locked upstream English P/A chains remain unchanged evidence.

## Reproduction and locks

From this job directory run `python build/continue_effective_consumer_successor.py`. It verifies the listed input hashes and source tree before generating the isolated candidate. The candidate output lock contains {candidate_lock['file_count']} files; SHA-256 `{candidate_lock_hash}`. The outer `build/output-locks.json` locks this handoff, report, script, input lock, candidate lock, and all candidate files. Re-running against the completed output verifies it and makes no changes.
"""
    (build_dir / "reconciliation-report.md").write_text(report, encoding="utf-8", newline="")

    handoff = f"""# Effective-consumer successor handoff

Status: complete mechanical candidate continuation; not accepted and not formally written.

Read `reconciliation-report.md` for the exact current-field changes, boundary checks, and remaining version conditions.

## Outputs

- Candidate: `build/candidate-combination/`
- Candidate output lock: SHA-256 `{candidate_lock_hash}` ({candidate_lock['file_count']} locked files)
- Input lock: `build/input-locks.json`
- Outer job output lock: `build/output-locks.json`
- Reproducer: `build/continue_effective_consumer_successor.py` (SHA-256 `{script_hash}`)

The parent candidate's 500 locked files, all IDs, full evidence payloads, historical P/A bytes, and actual-use source hashes were retained. Three 0079 consumer files now expose the exact current BX values; no upstream evidence or frozen ET02/EV artifact was edited. Candidate notes clarify the EN04 digest length, the bounded FGS PDF reading, and the stale M2 binding state. No literary selection, new owner, or standard ID was made.

Current M2 remains unbound: EO→ES→EU is rework-required and closed; EW's new Chinese P is in progress. Do not treat the historical subject as accepted or infer a future digest from this candidate. No receipt identity is asserted.
"""
    (build_dir / "handoff.md").write_text(handoff, encoding="utf-8", newline="")

    outer_lock = write_output_lock(build_dir, outer_lock_path, "job output lock; candidate only, not acceptance")
    # A final read-back validates every generated and copied artifact.
    verify_locked_tree(out_candidate, out_candidate / "output-locks.json")
    verify_locked_tree(build_dir, outer_lock_path)
    print(json.dumps({
        "candidate_locked_files": candidate_lock["file_count"],
        "candidate_output_lock_sha256": candidate_lock_hash,
        "job_locked_files": outer_lock["file_count"],
        "job_output_lock_sha256": sha256(outer_lock_path),
        "current_consumer_rows_updated": 177,
        "current_fields_updated": 357,
        "selection_deltas_checked": 69,
        "place_uses_checked": 175,
        "new_terms": 521,
        "new_renderings": 2621,
        "status": "candidate; not accepted",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
