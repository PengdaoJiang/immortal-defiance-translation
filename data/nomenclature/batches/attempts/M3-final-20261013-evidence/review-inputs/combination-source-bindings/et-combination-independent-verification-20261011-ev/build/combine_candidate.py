#!/usr/bin/env python3
"""Build the job-local M3 English candidate combination from locked handoffs.

This is preparation only. It writes no repository data tables, receipts, or
formal acceptance state. All generated files remain under this job's build/.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


SCRIPT = Path(__file__).resolve()
JOB = SCRIPT.parents[1]
REPO = SCRIPT.parents[5]
BUILD = JOB / "build"
OUT = BUILD / "candidate-combination"

ED = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"
EN_ROOT = REPO / "build/cli-construction/m3-four-unfinished-english-streams-20261011-en"
EN01 = EN_ROOT / "job-01/build/candidate-preparation"
EN02 = EN_ROOT / "job-02/build/candidate-delivery"
EN03 = EN_ROOT / "job-03/build/candidate-delivery"
EN04 = EN_ROOT / "job-04/build/candidate-delivery"
M2_BUILD = REPO / "build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01/build"
M2_CANDIDATE = M2_BUILD / "candidate-root"
M2_PRODUCER = REPO / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json"
ORG_RESERVATION = REPO / "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json"

EXPECTED = {
    "EN01": "B6B20DC07CEBF0B4B3C7E8CD31378732914F0712DC4D1E386A6ADC612BA1428A",
    "EN02": "0DED6DD9E9A74DFC524C43EC840BF9BB79419869B57E93313660D9803EDBB5BD",
    "EN03": "416DF05EE5EE61DF32916971C751DA69FACC57033339FA829C8092D9D1E43B4D",
    "EN04": "BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C",
    "ED_HANDOFF": "894274D28EA482D7E913612A67C625B6E81847A75F97CC269A033915B9F077B9",
    "ED_MANIFEST": "059E932C53F1F4C5F43774BFA235548605A26CF9B7401DA0DAFEB4A98E55AB79",
    "M2_PRODUCER": "0C8AA6C367C75E16A5026E2D4EA02DA5989FC474B5F06AF64C9727A78BF3A6A6",
    "M2_INPUTS": "61C17CC189AF5992A00DF75745EBA3EBADA1A085C32A14E635F8D94DDB8032A7",
    "M2_PRODUCER_INPUTS": "71F5F5CD75F247CD791FB4CB2FB940CD09BCCBFFB42DA01DB427E1F06E52E233",
    "M2_OUTPUTS": "BF84ABD49E334B405CF77A3D6FC30F5372E324607A782DCC51FBA7EA74F2E575",
    "ORG_RESERVATION": "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01",
    "ORG_ADJUDICATION": "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3",
    "M1_D9A4": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A",
    "OLD_M1_B571": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "OLD_M2_D82B": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
}


def sha256(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest().upper(), size


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if line.strip():
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError(f"{path}:{number}: expected JSON object")
                rows.append(value)
    return rows


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if not reader.fieldnames:
            raise ValueError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)


def write_tsv(path: Path, fields: list[str], rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: "" if row.get(field) is None else row.get(field, "") for field in fields})


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def assert_hash(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"{label}: {path}")
    actual, _ = sha256(path)
    if actual != expected.upper():
        raise ValueError(f"{label}: SHA-256 mismatch; expected {expected}, got {actual}")


def verify_records(records: Iterable[tuple[Path, str, int | None]], label: str) -> int:
    count = 0
    errors: list[str] = []
    for path, expected_hash, expected_size in records:
        count += 1
        if not path.is_file():
            errors.append(f"missing {path}")
            continue
        actual_hash, actual_size = sha256(path)
        if actual_hash != expected_hash.upper() or (expected_size is not None and actual_size != expected_size):
            errors.append(f"mismatch {path}: {actual_hash}/{actual_size}")
    if errors:
        raise ValueError(f"{label}: {len(errors)} lock discrepancy(s):\n" + "\n".join(errors[:12]))
    return count


def records_from_list(values: list[dict[str, Any]], base: Path | None = None) -> list[tuple[Path, str, int | None]]:
    result = []
    for row in values:
        rel = Path(row["path"])
        path = (base / rel) if base else (REPO / rel)
        result.append((path, row["sha256"], row.get("bytes")))
    return result


def relpath(path: Path) -> str:
    return path.resolve().relative_to(REPO.resolve()).as_posix()


def check_locks() -> dict[str, Any]:
    summary: dict[str, Any] = {}

    p = EN01 / "handoff-locks.json"
    assert_hash(p, EXPECTED["EN01"], "EN01 lock")
    l = read_json(p)
    if len(l["input_locks"]) != 105 or len(l["output_locks"]) != 30:
        raise ValueError("EN01 lock scope count changed")
    summary["EN01"] = verify_records(records_from_list(l["input_locks"] + l["output_locks"]), "EN01 records")

    p = EN02 / "handoff-locks.json"
    assert_hash(p, EXPECTED["EN02"], "EN02 lock")
    l = read_json(p)
    input_lock = EN02 / "input-locks.json"
    assert_hash(input_lock, l["input_locks_sha256"], "EN02 input-lock file")
    inputs = read_json(input_lock)["inputs"]
    if len(inputs) != 72 or len(l["output_files"]) != 74:
        raise ValueError("EN02 lock scope count changed")
    repro = l["reproducer"]
    repro_record = (REPO / repro["path"], repro["sha256"], repro["bytes"])
    summary["EN02"] = verify_records(records_from_list(inputs) + records_from_list(l["output_files"], EN02) + [repro_record], "EN02 records")

    p = EN03 / "input-output-locks.json"
    assert_hash(p, EXPECTED["EN03"], "EN03 lock")
    l = read_json(p)
    if len(l["inputs"]) != 60 or len(l["explicit_task_hash_locks"]) != 20 or len(l["outputs_excluding_this_lock"]) != 16:
        raise ValueError("EN03 lock scope count changed")
    outputs = [(REPO / key, value["sha256"], value["bytes"]) for key, value in l["outputs_excluding_this_lock"].items()]
    repro = l["reproducer"]
    repro_record = (REPO / repro["path"], repro["sha256"], repro["bytes"])
    summary["EN03"] = verify_records(records_from_list(l["inputs"] + l["explicit_task_hash_locks"]) + outputs + [repro_record], "EN03 records")

    p = EN04 / "handoff-locks.json"
    assert_hash(p, EXPECTED["EN04"], "EN04 lock")
    l = read_json(p)
    summary["EN04_lock_digest_note"] = {
        "dispatch_digest": "BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129CD9591A3A89C",
        "dispatch_digest_length": 63,
        "computed_lock_file_sha256": EXPECTED["EN04"],
        "validation_basis": "The handoff lock file's actual 64-character SHA-256 plus every embedded base/input/output record hash and the separate handoff/focused-check hashes.",
    }
    if len(l["input_files"]) != 73 or len(l["output_files"]) != 120 or len(l["base_locks"]) != 4:
        raise ValueError("EN04 lock scope count changed")
    base_records = [(ED / key, value, None) for key, value in l["base_locks"].items()]
    input_records = []
    for key, value in l["input_files"].items():
        path = (ED / key[len("ED03/"):]) if key.startswith("ED03/") else (REPO / key)
        input_records.append((path, value, None))
    output_records = [(EN04 / key, value, None) for key, value in l["output_files"].items()]
    summary["EN04"] = verify_records(base_records + input_records + output_records, "EN04 records with ED03 alias")
    assert_hash(EN04 / "handoff.md", l["handoff_sha256"], "EN04 handoff")
    assert_hash(EN04 / "early-focused-check.json", l["focused_check_sha256"], "EN04 focused check")

    assert_hash(ED / "handoff.md", EXPECTED["ED_HANDOFF"], "ED03 handoff")
    assert_hash(ED / "candidate/materialization/m3-materialization-manifest.json", EXPECTED["ED_MANIFEST"], "ED03 materialization manifest")

    assert_hash(M2_PRODUCER, EXPECTED["M2_PRODUCER"], "M2 producer dossier")
    producer = read_json(M2_PRODUCER)
    if producer["status"] != "completed-production-awaiting-independent-review":
        raise ValueError("M2 producer status changed; refusing to bind a changed M2 state")
    if producer["subject_sha256"] != "2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC":
        raise ValueError("M2 producer subject changed")
    input_manifest_path = REPO / producer["input_manifest"]["path"]
    assert_hash(input_manifest_path, EXPECTED["M2_INPUTS"], "M2 input manifest")
    m2_inputs = read_json(input_manifest_path)["inputs"]
    summary["M2 input manifest"] = verify_records(records_from_list(m2_inputs), "M2 input manifest records")

    producer_inputs_path = M2_CANDIDATE / "producer-input-locks.json"
    assert_hash(producer_inputs_path, EXPECTED["M2_PRODUCER_INPUTS"], "M2 candidate producer inputs")
    producer_inputs = read_json(producer_inputs_path)["inputs"]
    summary["M2 producer input locks"] = verify_records(records_from_list(producer_inputs), "M2 producer input records")

    output_lock_path = REPO / producer["candidate_output_locks"]["path"]
    assert_hash(output_lock_path, EXPECTED["M2_OUTPUTS"], "M2 candidate output lock")
    candidate_lock = read_json(output_lock_path)
    if candidate_lock["candidate_root"] != relpath(M2_CANDIDATE) or len(candidate_lock["files"]) != 68:
        raise ValueError("M2 candidate output scope changed")
    summary["M2 candidate root"] = verify_records(records_from_list(candidate_lock["files"], M2_CANDIDATE), "M2 candidate outputs")

    assert_hash(ORG_RESERVATION, EXPECTED["ORG_RESERVATION"], "37-NOM reservation")
    reservation = read_json(ORG_RESERVATION)
    if reservation["chinese_adjudication_sha256"] != EXPECTED["ORG_ADJUDICATION"] or len(reservation["items"]) != 37:
        raise ValueError("37-NOM reservation scope changed")
    expected_ids = [f"NOM-{n:06d}" for n in range(3359, 3396)]
    reserved_ids = sorted(row["item_id"] for row in reservation["items"])
    if reserved_ids != expected_ids:
        raise ValueError("37-NOM reservation IDs changed")
    summary["37 reserved NOM IDs"] = len(reserved_ids)
    return summary


def copy_source_tree(source: Path, target: Path) -> None:
    if target.exists():
        raise FileExistsError(f"unexpected existing evidence target: {target}")
    shutil.copytree(source, target, copy_function=shutil.copy2)


def copy_base_tables() -> dict[str, Any]:
    candidate = ED / "candidate"
    copy_source_tree(candidate, OUT / "evidence/ED03-base/candidate")
    shutil.copy2(ED / "handoff.md", OUT / "evidence/ED03-base/handoff.md")
    shutil.copy2(candidate / "materialization/m3-materialization-manifest.json", OUT / "evidence/ED03-base/m3-materialization-manifest.json")

    for name, source, dest in (
        ("EN01", EN01, OUT / "evidence/streams/EN01"),
        ("EN02", EN02, OUT / "evidence/streams/EN02"),
        ("EN03", EN03, OUT / "evidence/streams/EN03"),
        ("EN04", EN04, OUT / "evidence/streams/EN04"),
    ):
        copy_source_tree(source, dest)

    nsource = candidate / "nomenclature"
    ndest = OUT / "nomenclature"
    ndest.mkdir(parents=True, exist_ok=True)
    for filename in (
        "items.tsv", "forms.tsv", "name-analysis.tsv", "chinese-origins.tsv",
        "dossiers.tsv", "english-precedents.tsv", "rendering-candidates.tsv",
        "n0-inventory-coverage.tsv",
    ):
        shutil.copy2(nsource / filename, ndest / filename)

    term_source = candidate / "termbase"
    term_dest = OUT / "termbase"
    term_dest.mkdir(parents=True, exist_ok=True)
    term_counts = {}
    for filename in ("entities.tsv", "terms.tsv", "aliases.tsv", "relations.tsv", "term-variants.tsv"):
        shutil.copy2(term_source / filename, term_dest / filename)
        _, rows = read_tsv(term_source / filename)
        term_counts[filename] = len(rows)

    research_dest = OUT / "research"
    research_dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(candidate / "research/sources.tsv", research_dest / "sources.tsv")

    material_dest = OUT / "materialization"
    material_dest.mkdir(parents=True, exist_ok=True)
    for filename, output_name in (
        ("retired-destination-index.tsv", "retired-destination-index.tsv"),
        ("m3-package-membership.tsv", "m3-package-membership-before-reservations.tsv"),
        ("m2-dossier-membership.jsonl", "inherited-ed03-m2-dossier-membership.jsonl"),
        ("effective-open-masks.jsonl", "inherited-ed03-effective-open-masks.jsonl"),
        ("0079-actual-use-projection.jsonl", "inherited-ed03-0079-actual-use-projection.jsonl"),
        ("0080-use-delta-linked.jsonl", "inherited-ed03-0080-use-delta-linked.jsonl"),
        ("0080-use-coverage-linked.jsonl", "inherited-ed03-0080-use-coverage-linked.jsonl"),
    ):
        shutil.copy2(candidate / "materialization" / filename, material_dest / output_name)
    return term_counts


def item_number(item_id: str) -> int:
    match = re.fullmatch(r"NOM-(\d{6})", item_id or "")
    if not match:
        raise ValueError(f"invalid NOM id {item_id!r}")
    return int(match.group(1))


def make_main_selections() -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    base = ED / "candidate"
    _, base_rows = read_tsv(base / "nomenclature/english-selection-projection.tsv")
    _, base_links = read_tsv(base / "materialization/rendering-linkage.tsv")
    _, base_membership = read_tsv(base / "materialization/m3-package-membership.tsv")
    links_by_id = {row["item_id"]: row for row in base_links}
    membership_by_id = {row["item_id"]: row for row in base_membership}
    if len(base_rows) != 3318 or len(links_by_id) != 3318 or len(membership_by_id) != 3318:
        raise ValueError("ED03 active selection/linkage scope changed")

    selections: dict[str, dict[str, Any]] = {}
    source_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    conflict_events: list[dict[str, Any]] = []
    for row in base_rows:
        item_id = row["item_id"]
        membership = membership_by_id[item_id]
        selections[item_id] = {
            "item_id": item_id,
            "package": row["package"],
            "english_main": row["english_main"],
            "raw_selected_expression": row["english_main"],
            "selection_state": "inherited ED03 value; effective package adjudication retained unless a locked route supplies an exact after-value",
            "selection_route": "ED03-base",
            "selection_locator": row["source_locator"],
            "selection_source_sha256": row["source_sha256"],
            "effective_A_path": membership["effective_package_A_path"],
            "effective_A_sha256": membership["effective_package_A_sha256"],
            "rendering_id_before_combination": links_by_id[item_id]["rendering_id"],
            "rendering_id": "",
            "standard_owner_id_before_combination": "",
            "standard_owner_id": "",
            "conditional_constructions": [],
        }
        source_records[item_id].append({"route": "ED03-base-selection", "record": row})

    def add_record(item_id: str, route: str, record: dict[str, Any], value: str | None, state: str = "candidate selection") -> None:
        if item_id not in selections:
            raise ValueError(f"{route}: selected item not in ED03 active scope: {item_id}")
        current = selections[item_id]["english_main"]
        if value is not None and current and value != current:
            conflict_events.append({"item_id": item_id, "prior_route": selections[item_id]["selection_route"], "prior_value": current, "new_route": route, "new_value": value})
        if value is not None:
            selections[item_id]["english_main"] = value
            selections[item_id]["raw_selected_expression"] = value
        selections[item_id]["selection_route"] = route
        selections[item_id]["selection_state"] = state
        selections[item_id]["source_record_ref"] = route
        source = record.get("selection_source") if isinstance(record.get("selection_source"), dict) else {}
        producer = record.get("producer_source") if isinstance(record.get("producer_source"), dict) else {}
        if record.get("selection_locator") or record.get("selection_source_locator"):
            selections[item_id]["selection_locator"] = record.get("selection_locator") or record.get("selection_source_locator")
        elif producer.get("locator"):
            selections[item_id]["selection_locator"] = producer["locator"]
        if record.get("selection_source_sha256"):
            selections[item_id]["selection_source_sha256"] = record["selection_source_sha256"]
        elif source.get("sha256"):
            selections[item_id]["selection_source_sha256"] = source["sha256"]
        elif producer.get("sha256"):
            selections[item_id]["selection_source_sha256"] = producer["sha256"]
        if record.get("effective_A_path"):
            selections[item_id]["effective_A_path"] = record["effective_A_path"]
            selections[item_id]["effective_A_sha256"] = record.get("effective_A_sha256", "")
        elif record.get("effective_adjudicator"):
            a = record["effective_adjudicator"]
            selections[item_id]["effective_A_path"] = a.get("path", "")
            selections[item_id]["effective_A_sha256"] = a.get("sha256", "")
        elif record.get("effective_A"):
            a = record["effective_A"]
            selections[item_id]["effective_A_path"] = a.get("path", "")
            selections[item_id]["effective_A_sha256"] = a.get("sha256", "")
        elif record.get("A_source"):
            a = record["A_source"]
            selections[item_id]["effective_A_path"] = a.get("path", "")
            selections[item_id]["effective_A_sha256"] = a.get("sha256", "")
        source_records[item_id].append({"route": route, "record": record})

    en01 = {
        "local": read_jsonl(EN01 / "local-rendering-projections.jsonl"),
        "overrides": read_jsonl(EN01 / "effective-main-overrides.jsonl"),
        "reuse": read_jsonl(EN01 / "existing-rendering-reuse.jsonl"),
        "holds": read_jsonl(EN01 / "multi-expression-holds.jsonl"),
        "org": read_jsonl(EN01 / "organizations-37-main-forms.jsonl"),
    }
    for row in en01["local"]:
        add_record(row["item_id"], "EN01-local-rendering-projection", row, row["english_main_effective_after_local_A"])
    for row in en01["overrides"]:
        add_record(row["item_id"], "EN01-effective-main-override", row, row["effective_english_after"])
    for row in en01["reuse"]:
        add_record(row["item_id"], "EN01-existing-rendering-reuse", row, row["english_main_effective_after_local_A"])
    held: list[dict[str, Any]] = []
    for row in en01["holds"]:
        add_record(row["item_id"], "EN01-single-field-hold", row, None, "held; exact P confirmation required")
        selections[row["item_id"]]["english_main"] = ""
        selections[row["item_id"]]["raw_selected_expression"] = row["english_main_effective_after_local_A"]
        selections[row["item_id"]]["selection_state"] = "held-single-field-P-confirmation"
        held.append({"stream": "EN01", "item_id": row["item_id"], "package": row["package"], "raw_expression": row["english_main_effective_after_local_A"], "local_key": row.get("local_rendering_key", ""), "source_record": row})

    en02_main = read_tsv(EN02 / "candidate/nomenclature/selected-main-values.tsv")[1]
    for row in en02_main:
        add_record(row["item_id"], "EN02-selected-main", row, row["english_main_after_locked_A"])

    en03_main = read_jsonl(EN03 / "selected-rendering-uses.jsonl")
    for row in en03_main:
        add_record(row["item_id"], "EN03-selected-rendering-use", row, row["english_main_after_exact_A_operations"])

    en04_additions = read_jsonl(EN04 / "candidate/rendering-additions.local.jsonl")
    conditional = {
        "NOM-000405": {
            "canonical_lexeme": "city of ice and snow",
            "actual_constructions": ["a city of ice and snow", "the city of ice and snow"],
            "limit": "Use the article that matches the local reference; the P says this describes the visible city and does not establish a formal proper name.",
        },
        "NOM-000520": {
            "canonical_lexeme": "trading planet",
            "actual_constructions": ["a trading planet", "the trading planet"],
            "limit": "Article and capitalization follow generic class versus the current specific instance; the P keeps ordinary mentions lower case.",
        },
        "NOM-001168": {
            "canonical_lexeme": "realm of incense worship",
            "actual_constructions": ["a realm of incense worship", "the realm of incense worship", "an incense realm", "the incense realm", "Simozi's incense realm"],
            "limit": "Later short forms and the Simozi possessive are local constructions; another holder and FORM-000508 remain separately owned.",
        },
        "NOM-001791": {
            "canonical_lexeme": "private market",
            "actual_constructions": ["a private market", "the private market"],
            "limit": "Use private market as the selected word family; secret market is only a sentence-level alternative in the P, not a second canonical form.",
        },
        "NOM-001931": {
            "canonical_lexeme": "Giant-Demon Heaven",
            "actual_constructions": ["a Giant-Demon Heaven", "the Giant-Demon Heaven", "the twelve Giant-Demon Heavens"],
            "limit": "The P distinguishes the singular lexical form from the plural construction for the twelve palaces; do not treat the slash or plural as a second identity.",
        },
    }
    for row in en04_additions:
        item_id = row["item_id"]
        if row["linkage_gap_status"] == "locked-multi-expression-single-field-limit":
            add_record(item_id, "EN04-single-field-hold", row, None, "held; exact P confirmation required")
            selections[item_id]["english_main"] = ""
            selections[item_id]["raw_selected_expression"] = row["english_form"]
            selections[item_id]["selection_state"] = "held-single-field-P-confirmation"
            held.append({"stream": "EN04", "item_id": item_id, "package": row["package"], "raw_expression": row["english_form"], "local_key": row["local_rendering_ref"], "source_record": row})
            continue
        value = row["english_form"]
        if item_id in conditional:
            value = conditional[item_id]["canonical_lexeme"]
        if item_id == "NOM-003126":
            # Exact locked P row 441, explicitly adopted by places A. The ED03
            # projection without its articles is a known materialization error.
            value = "the Temple of the Green Demon Scorpion"
        add_record(item_id, "EN04-effective-rendering-addition", row, value)
        if item_id in conditional:
            selections[item_id]["raw_selected_expression"] = row["english_form"]
            selections[item_id]["conditional_constructions"] = conditional[item_id]["actual_constructions"]
            selections[item_id]["conditional_limit"] = conditional[item_id]["limit"]
            selections[item_id]["selection_state"] = "single lexical form; source-specific constructions retained"
        if item_id == "NOM-003126":
            selections[item_id]["raw_selected_expression"] = "the Temple of the Green Demon Scorpion"
            selections[item_id]["conditional_constructions"] = ["the Green Demon Temple"]
            selections[item_id]["conditional_limit"] = "Local P/A short form only where the place has already been identified; it is not a global substitute for every generic temple."
            selections[item_id]["selection_state"] = "exact P line 441 adopted by places A; local short form remains conditional"

    en04_inherited = read_tsv(EN04 / "candidate/inherited-rendering-links.tsv")[1]
    for row in en04_inherited:
        if row["item_id"] not in selections:
            raise ValueError(f"EN04 inherited item outside base: {row['item_id']}")
        if selections[row["item_id"]]["english_main"] != row["english_main"]:
            conflict_events.append({"item_id": row["item_id"], "prior_route": selections[row["item_id"]]["selection_route"], "prior_value": selections[row["item_id"]]["english_main"], "new_route": "EN04-inherited-link", "new_value": row["english_main"]})
        source_records[row["item_id"]].append({"route": "EN04-inherited-rendering-link", "record": row})

    reserved_forms = en01["org"]
    org_attempt = REPO / "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final"
    org_p_path = org_attempt / "P-choices.tsv"
    org_c_path = org_attempt / "C-item-opinions.tsv"
    org_a_rows_path = org_attempt / "item-adjudication.tsv"
    org_a_path = org_attempt / "adjudication.md"
    org_p_hash = sha256(org_p_path)[0]
    org_c_hash = sha256(org_c_path)[0]
    org_a_rows_hash = sha256(org_a_rows_path)[0]
    org_a_hash = sha256(org_a_path)[0]
    _, org_p_rows = read_tsv(org_p_path)
    _, org_c_rows = read_tsv(org_c_path)
    _, org_a_rows = read_tsv(org_a_rows_path)
    org_p_by_key = {row["local_key"]: (line, row) for line, row in enumerate(org_p_rows, 2)}
    org_c_by_key = {row["local_key"]: (line, row) for line, row in enumerate(org_c_rows, 2)}
    org_a_by_key = {row["local_key"]: (line, row) for line, row in enumerate(org_a_rows, 2)}
    additions: list[dict[str, Any]] = []
    for row in reserved_forms:
        item_id = row["item_id_reserved"]
        local_key = row["producer_local_key"]
        if local_key not in org_p_by_key or local_key not in org_c_by_key or local_key not in org_a_by_key:
            raise ValueError(f"organization P/C/A source row missing for {item_id}/{local_key}")
        p_no, p_row = org_p_by_key[local_key]
        c_no, c_row = org_c_by_key[local_key]
        a_no, a_row = org_a_by_key[local_key]
        if p_row["selected_rendering"] != row["selected_english"] or c_row["P_selected_rendering"] != row["selected_english"] or a_row["P_selected_rendering_adopted"] != row["selected_english"]:
            raise ValueError(f"organization P/C/A selected value mismatch for {item_id}")
        selection = {
            "item_id": item_id,
            "package": "organizations",
            "english_main": row["selected_english"],
            "raw_selected_expression": row["selected_english"],
            "selection_state": "reserved NOM; English P/C/A complete; pending current M2 binding",
            "selection_route": "EN01-organizations-37-main-form",
            "selection_locator": f"{relpath(org_p_path)}:{p_no}",
            "selection_source_sha256": org_p_hash,
            "effective_A_path": relpath(org_a_path),
            "effective_A_sha256": org_a_hash,
            "rendering_id_before_combination": "",
            "rendering_id": "",
            "standard_owner_id_before_combination": "",
            "standard_owner_id": "",
            "conditional_constructions": [],
        }
        if item_id in selections:
            raise ValueError(f"reserved NOM unexpectedly collides with base: {item_id}")
        selections[item_id] = selection
        source_records[item_id].append({
            "route": "EN01-organizations-37-main-form",
            "record": row,
            "source_links": {
                "P": {"path": relpath(org_p_path), "line": p_no, "sha256": org_p_hash},
                "C": {"path": relpath(org_c_path), "line": c_no, "sha256": org_c_hash},
                "A_item": {"path": relpath(org_a_rows_path), "line": a_no, "sha256": org_a_rows_hash},
                "A_adjudication": {"path": relpath(org_a_path), "sha256": org_a_hash},
            },
        })

    cross = read_jsonl(EN04 / "candidate/cross-package-interfaces-for-root.jsonl")
    if len(cross) != 1 or cross[0]["item_id"] != "NOM-001389":
        raise ValueError("EN04 cross-package interface scope changed")
    interface = cross[0]
    new_main = interface["current_BX_retained_P_A_fields"][0]["exact_P_field"]["value"]["new"]
    if new_main != "Heavenly Venerable’s Nie Trials":
        raise ValueError("NOM-001389 cross-package selection changed")
    add_record("NOM-001389", "EN04-retained-BX-cross-package-interface", interface, new_main)
    selections["NOM-001389"]["english_main"] = new_main
    selections["NOM-001389"]["raw_selected_expression"] = new_main
    selections["NOM-001389"]["selection_state"] = "seven exact BX fields carried; Heavenly Venerable’s Nie Trials is current main"
    selections["NOM-001389"]["conditional_limit"] = "Keep the nineteen-level trial system, generic participants, non-realm status, and source-bound spatial metonymy; no new Heavenly root decision."
    exact_p = interface["current_BX_retained_P_A_fields"][0]["exact_P_field"]
    selections["NOM-001389"]["selection_locator"] = f"{exact_p['path']}#{exact_p['json_pointer']}"
    selections["NOM-001389"]["selection_source_sha256"] = exact_p["file_sha256"]
    selections["NOM-001389"]["effective_A_path"] = interface["A_source"]["path"]
    selections["NOM-001389"]["effective_A_sha256"] = interface["A_source"]["sha256"]

    # NOM-001390's selected long form and local short form are both explicit
    # in the locked places P/A payload; retain the short form as conditional.
    selections["NOM-001390"]["conditional_constructions"] = ["the grounds of the Nie Trials"]
    selections["NOM-001390"]["conditional_limit"] = "Use the short form only for the already identified trial grounds; preserve the nineteen-level system, source-bound spatial metonymy, and distinction from NOM-001389 governance records."
    selections["NOM-001390"]["selection_state"] = "full places A form adopted; local short form retained conditionally"

    if len(selections) != 3355 or len(held) != 7:
        raise ValueError(f"main selection scope mismatch: {len(selections)} total, {len(held)} held")
    expected_base_ids = {row["item_id"] for row in base_rows}
    actual_base_ids = set(selections) - {row["item_id_reserved"] for row in reserved_forms}
    if expected_base_ids != actual_base_ids:
        raise ValueError("combined main selection does not cover the exact 3318 ED03 active IDs")

    for item_id, records in source_records.items():
        selections[item_id]["source_records"] = records
    return selections, source_records, held


def new_rendering_rows(selections: dict[str, dict[str, Any]], held: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    additions: list[dict[str, Any]] = []

    def add(local_key: str, item_id: str, package: str, english_form: str, source_route: str, source_record: dict[str, Any], strategy: str = "") -> None:
        if not english_form:
            raise ValueError(f"empty candidate rendering: {local_key}")
        additions.append({
            "local_key": local_key,
            "item_id": item_id,
            "package": package,
            "english_form": english_form,
            "source_route": source_route,
            "source_record": source_record,
            "strategy": strategy,
        })

    for row in read_jsonl(EN01 / "local-rendering-projections.jsonl"):
        add(row["local_rendering_key"], row["item_id"], row["package"], row["english_form"], "EN01", row)
    for row in read_jsonl(EN01 / "organizations-37-main-forms.jsonl"):
        add(row["local_rendering_key"], row["item_id_reserved"], "organizations", row["english_form"], "EN01-organizations-37", row)
    for row in read_jsonl(EN02 / "candidate/nomenclature/rendering-additions.jsonl"):
        add(row["local_rendering_ref"], row["item_id"], row["package"], row["english_form_after"], "EN02", row)
    en03_packages = {row["item_id"]: row["package"] for row in read_jsonl(EN03 / "selected-rendering-uses.jsonl")}
    for row in read_tsv(EN03 / "rendering-candidates.tsv")[1]:
        package = en03_packages.get(row["item_id"])
        if not package:
            raise ValueError(f"EN03 package missing for {row['item_id']}")
        add(row["local_rendering_ref"], row["item_id"], package, row["english_form"], "EN03", row)
    for row in read_jsonl(EN04 / "candidate/rendering-additions.local.jsonl"):
        if row["linkage_gap_status"] == "locked-multi-expression-single-field-limit":
            continue
        item_id = row["item_id"]
        form = selections[item_id]["english_main"]
        add(row["local_rendering_ref"], item_id, row["package"], form, "EN04", row)

    # This one current 0079 form is not the ED03 REND-004319 value. The exact
    # hybrid strategy is present in the locked BX line; no root is re-decided.
    strategy = "hybrid"
    add("interface:0079:NOM-001389", "NOM-001389", "0079", "Heavenly Venerable’s Nie Trials", "EN04-BX-interface", interface_record_for_1389(), strategy)

    base_rows = read_tsv(ED / "candidate/nomenclature/rendering-candidates.tsv")[1]
    used_ids = {row["rendering_id"] for row in base_rows}
    numeric = [int(row["rendering_id"].split("-")[-1]) for row in base_rows]
    next_id = max(numeric) + 1
    local_keys = [row["local_key"] for row in additions]
    item_ids = [row["item_id"] for row in additions]
    if len(local_keys) != len(set(local_keys)):
        raise ValueError("duplicate local rendering keys across streams")
    if len(item_ids) != len(set(item_ids)):
        duplicates = [item_id for item_id, n in Counter(item_ids).items() if n > 1]
        raise ValueError(f"multiple new canonical REND candidates for one item: {duplicates[:12]}")
    if len(additions) != 2621 or next_id != 4349:
        raise ValueError(f"rendering allocation scope changed: {len(additions)} new rows, first ID {next_id}")

    for row in sorted(additions, key=lambda value: (item_number(value["item_id"]), value["local_key"])):
        identifier = f"REND-{next_id:06d}"
        if identifier in used_ids:
            raise ValueError(f"REND ID collision: {identifier}")
        used_ids.add(identifier)
        row["rendering_id"] = identifier
        selections[row["item_id"]]["rendering_id"] = identifier
        next_id += 1

    # Verify the seven held rows did not acquire an unconditional rendering ID.
    held_ids = {row["item_id"] for row in held}
    if any(selections[item_id]["rendering_id"] for item_id in held_ids):
        raise ValueError("a held single-field item received a canonical rendering ID")
    return additions, base_rows


def interface_record_for_1389() -> dict[str, Any]:
    return read_jsonl(EN04 / "candidate/cross-package-interfaces-for-root.jsonl")[0]


def build_id_and_term_tables(selections: dict[str, dict[str, Any]], additions: list[dict[str, Any]]) -> dict[str, Any]:
    base = ED / "candidate"
    # Standard candidate rendering rows; blank N3 evaluations stay blank unless
    # an exact typed P/A value exists. New rows are proposed only.
    render_path = OUT / "nomenclature/rendering-candidates.tsv"
    render_fields, render_rows = read_tsv(base / "nomenclature/rendering-candidates.tsv")
    for addition in additions:
        render_rows.append({
            "rendering_id": addition["rendering_id"],
            "item_id": addition["item_id"],
            "english_form": addition["english_form"],
            "strategy": addition["strategy"],
            "register": "",
            "semantic_review": "",
            "ecological_review": "",
            "phonology_review": "",
            "morphology_review": "",
            "false_association_review": "",
            "derivatives": "",
            "status": "proposed",
            "review_receipt_id": "",
            "notes": "",
        })
    write_tsv(render_path, render_fields, render_rows)

    en03_terms_path = EN03 / "local-term-owner-candidates.tsv"
    _, local_terms = read_tsv(en03_terms_path)
    if len(local_terms) != 521 or len({row["item_id"] for row in local_terms}) != 521:
        raise ValueError("EN03 local term owner candidate scope changed")
    base_term_fields, terms = read_tsv(base / "termbase/terms.tsv")
    term_ids = [int(row["term_id"].split("-")[-1]) for row in terms]
    next_term = max(term_ids) + 1
    if next_term != 789:
        raise ValueError(f"unexpected next TERM ID: {next_term}")
    local_term_map: dict[str, str] = {}
    term_id_rows: list[dict[str, Any]] = []
    additions_terms: list[dict[str, str]] = []
    for row in sorted(local_terms, key=lambda value: item_number(value["item_id"])):
        local_key = row["local_owner_ref"]
        if local_key in local_term_map:
            raise ValueError(f"duplicate local TERM key {local_key}")
        identifier = f"TERM-{next_term:04d}"
        local_term_map[local_key] = identifier
        candidate_term = {
            "term_id": identifier,
            "zh": row["zh"],
            "pinyin": "",
            "category": row["category"],
            "en_preferred": row["en_preferred"],
            "en_forbidden": "",
            "status": "provisional",
            "first_source_unit": row["first_source_unit"],
            "definition_or_scope": row["definition_or_scope"],
            "evidence": row["source_locator"],
            "notes": "",
        }
        additions_terms.append(candidate_term)
        term_id_rows.append({
            "local_key": local_key,
            "key_type": "term-owner-candidate",
            "item_id": row["item_id"],
            "standard_id": identifier,
            "disposition": "candidate-only; pinyin and any blank category remain for exact P confirmation",
            "category": row["category"],
            "source_locator": row["source_locator"],
            "effective_A_path": row["effective_A_path"],
            "effective_A_sha256": row["effective_A_sha256"],
        })
        next_term += 1

    # The 28 inherited proposed rows use a value outside the current termbase
    # enum. Offer provisional as a schema-valid, still-unaccepted candidate
    # representation; retain the exact before/after proposal for P.
    status_proposals: list[dict[str, Any]] = []
    for row in terms:
        if row["status"] == "proposed":
            status_proposals.append({
                "term_id": row["term_id"],
                "field": "status",
                "current_value": "proposed",
                "candidate_value": "provisional",
                "reason": "provisional is an existing termbase enum value that preserves an unaccepted candidate state; P confirmation required",
                "source_row_preserved_in": "evidence/ED03-base/candidate/termbase/terms.tsv",
                "confirmation_status": "pending-literary-P",
            })
            row["status"] = "provisional"
    if len(status_proposals) != 28:
        raise ValueError(f"expected 28 inherited TERM status representation proposals, got {len(status_proposals)}")
    terms.extend(additions_terms)
    write_tsv(OUT / "termbase/terms.tsv", base_term_fields, terms)
    proposal_fields = ["term_id", "field", "current_value", "candidate_value", "reason", "source_row_preserved_in", "confirmation_status"]
    write_tsv(OUT / "termbase/term-status-representation-proposal.tsv", proposal_fields, status_proposals)

    # Apply only EN03's exact P/A owner projections. 521 term rows receive
    # stable candidate TERM IDs; 85 unresolved owner-table routes remain blank.
    _, owner_projection = read_jsonl(EN03 / "owner-projection.jsonl"), None
    # The expression above is intentionally replaced below with a direct JSONL
    # load to keep input type explicit.
    owner_projection = read_jsonl(EN03 / "owner-projection.jsonl")
    local_owner_items = {row["item_id"]: row for row in local_terms}
    unresolved_owner_rows = []
    owner_map_fields = ["item_id", "package", "local_or_existing_owner_ref", "owner_table", "owner_category", "current_canonical_owner_id", "candidate_standard_owner_id", "selected_english_after", "projection_state", "source_locator", "effective_A_path", "effective_A_sha256"]
    owner_map_rows = []
    for row in owner_projection:
        local_ref = row["local_or_existing_owner_ref"]
        candidate_id = local_term_map.get(local_ref, "")
        if row["projection_state"] != "existing owner pointer carried unchanged" and not candidate_id:
            unresolved_owner_rows.append(row)
        owner_map_rows.append({
            "item_id": row["item_id"],
            "package": row["package"],
            "local_or_existing_owner_ref": local_ref,
            "owner_table": row["owner_table"],
            "owner_category": row["owner_category"],
            "current_canonical_owner_id": row["current_canonical_owner_id"],
            "candidate_standard_owner_id": candidate_id or row["current_canonical_owner_id"],
            "selected_english_after": row["selected_english_after"],
            "projection_state": row["projection_state"],
            "source_locator": row["source_locator"],
            "effective_A_path": row["effective_A_path"],
            "effective_A_sha256": row["effective_A_sha256"],
        })
    if len(unresolved_owner_rows) != 85:
        raise ValueError(f"expected 85 unresolved owner-table routes, got {len(unresolved_owner_rows)}")
    write_tsv(OUT / "materialization/item-owner-projection-after.tsv", owner_map_fields, owner_map_rows)

    item_fields, items = read_tsv(base / "nomenclature/items.tsv")
    items_by_id = {row["item_id"]: row for row in items}
    if len(items_by_id) != len(items):
        raise ValueError("duplicate item IDs in ED03 base")
    for item_id, local in local_owner_items.items():
        if item_id not in items_by_id:
            raise ValueError(f"owner candidate references unknown base item {item_id}")
        items_by_id[item_id]["canonical_owner_id"] = local_term_map[local["local_owner_ref"]]
    write_tsv(OUT / "nomenclature/items.tsv", item_fields, items)

    category_holds = []
    pending_term_fields = []
    for row in local_terms:
        term_id = local_term_map[row["local_owner_ref"]]
        missing = ["pinyin"]
        if not row["category"].strip():
            missing.append("category")
            category_holds.append({
                "term_id": term_id,
                "item_id": row["item_id"],
                "field": "category",
                "local_key": row["local_owner_ref"],
                "source_locator": row["source_locator"],
                "effective_A_path": row["effective_A_path"],
                "effective_A_sha256": row["effective_A_sha256"],
                "disposition": "blank in locked P/A candidate; do not infer from English main",
            })
        pending_term_fields.append({
            "term_id": term_id,
            "item_id": row["item_id"],
            "fields_pending": ";".join(missing),
            "local_key": row["local_owner_ref"],
            "source_locator": row["source_locator"],
            "effective_A_path": row["effective_A_path"],
            "effective_A_sha256": row["effective_A_sha256"],
        })
    write_tsv(OUT / "materialization/owner-category-holds.tsv", ["term_id", "item_id", "field", "local_key", "source_locator", "effective_A_path", "effective_A_sha256", "disposition"], category_holds)
    write_tsv(OUT / "materialization/pending-term-fields.tsv", ["term_id", "item_id", "fields_pending", "local_key", "source_locator", "effective_A_path", "effective_A_sha256"], pending_term_fields)

    return {
        "local_term_map": local_term_map,
        "term_id_rows": term_id_rows,
        "owner_projection_rows": owner_map_rows,
        "unresolved_owner_rows": unresolved_owner_rows,
        "pending_categories": category_holds,
        "pending_term_fields": pending_term_fields,
        "status_proposals": status_proposals,
        "term_rows_added": len(additions_terms),
        "term_ids": [row["term_id"] for row in additions_terms],
    }


def write_main_and_rendering_outputs(
    selections: dict[str, dict[str, Any]],
    source_records: dict[str, list[dict[str, Any]]],
    held: list[dict[str, Any]],
    additions: list[dict[str, Any]],
    base_render_rows: list[dict[str, str]],
    term_info: dict[str, Any],
) -> dict[str, Any]:
    base_candidate = ED / "candidate"
    item_rows = read_tsv(base_candidate / "nomenclature/items.tsv")[1]
    item_owner = {row["item_id"]: row.get("canonical_owner_id", "") for row in item_rows}
    for selection in selections.values():
        selection["standard_owner_id_before_combination"] = item_owner.get(selection["item_id"], "")
        selection["standard_owner_id"] = item_owner.get(selection["item_id"], "")
    for row in term_info["owner_projection_rows"]:
        if row["candidate_standard_owner_id"] and row["candidate_standard_owner_id"] != row["current_canonical_owner_id"]:
            selections[row["item_id"]]["standard_owner_id"] = row["candidate_standard_owner_id"]
    for row in read_jsonl(EN01 / "organizations-37-main-forms.jsonl"):
        selections[row["item_id_reserved"]]["standard_owner_id"] = ""

    # Map the one already-existing exact row REND-004264 from EN01. Other exact
    # ED03 links are retained only when their selected form still matches.
    explicit_existing = {"NOM-001452": "REND-004264"}
    candidate_rows_by_id = {row["rendering_id"]: row for row in base_render_rows}
    _, initial_base_links = read_tsv(base_candidate / "materialization/rendering-linkage.tsv")
    base_links_by_id = {row["item_id"]: row for row in initial_base_links}
    for item_id, selection in selections.items():
        if selection["rendering_id"]:
            candidate = next(row for row in additions if row["item_id"] == item_id)
            selection["rendering_id"] = candidate["rendering_id"]
            continue
        if not selection["english_main"]:
            continue
        if item_id in explicit_existing:
            rid = explicit_existing[item_id]
        else:
            base_link = base_links_by_id[item_id]
            rid = base_link["rendering_id"]
            if not rid:
                exact = [row["rendering_id"] for row in base_render_rows if row["item_id"] == item_id and row["english_form"] == selection["english_main"]]
                if len(exact) == 1:
                    rid = exact[0]
            if not rid:
                raise ValueError(f"selected main has no exact/local rendering ID and is not held: {item_id} / {selection['english_main']}")
        row = candidate_rows_by_id.get(rid)
        if row is None or row["item_id"] != item_id or row["english_form"] != selection["english_main"]:
            raise ValueError(f"rendering link is not exact for {item_id}: {rid} / {selection['english_main']}")
        selection["rendering_id"] = rid

    for row in held:
        selections[row["item_id"]]["rendering_id"] = ""
        selections[row["item_id"]]["selection_state"] = "held-single-field-P-confirmation"

    selection_rows = sorted(selections.values(), key=lambda row: item_number(row["item_id"]))
    write_jsonl(OUT / "materialization/english-main-selections.jsonl", selection_rows)

    # Preserve the actual ED03-to-effective-main transitions in a compact
    # reviewable ledger; the route payloads below retain the complete P/A data.
    base_main_by_id = {row["item_id"]: row["english_main"] for row in read_tsv(base_candidate / "nomenclature/english-selection-projection.tsv")[1]}
    delta_rows = []
    for row in selection_rows:
        before = base_main_by_id.get(row["item_id"])
        after = row["english_main"]
        if before != after or before is None:
            delta_rows.append({
                "item_id": row["item_id"], "package": row["package"],
                "ED03_english_main": before, "effective_english_main": after,
                "selection_state": row["selection_state"], "selection_route": row["selection_route"],
                "rendering_id": row["rendering_id"], "selection_locator": row["selection_locator"],
                "selection_source_sha256": row["selection_source_sha256"],
                "effective_A_path": row["effective_A_path"], "effective_A_sha256": row["effective_A_sha256"],
                "conditional_constructions": row.get("conditional_constructions", []),
                "source_records": source_records.get(row["item_id"], []),
            })
    write_jsonl(OUT / "materialization/english-main-selection-deltas.jsonl", delta_rows)

    # Rebuild the full candidate linkage, retaining the ED03 historical rows and
    # making the current 1389/1390/3126/NOM1452 relationships explicit.
    base_link_fields, base_links = read_tsv(base_candidate / "materialization/rendering-linkage.tsv")
    base_links_by_id = {row["item_id"]: row for row in base_links}
    local_add_by_item = {row["item_id"]: row for row in additions}
    held_ids = {row["item_id"] for row in held}
    linkage_rows: list[dict[str, Any]] = []
    for selection in selection_rows:
        item_id = selection["item_id"]
        if item_id in held_ids:
            previous = base_links_by_id.get(item_id, {})
            linkage_rows.append({
                "item_id": item_id, "package": selection["package"], "english_main": "",
                "rendering_id": "", "linkage_status": "single-field expression held for P confirmation",
                "candidate_rendering_ids": previous.get("candidate_rendering_ids", ""),
                "candidate_rendering_forms": selection["raw_selected_expression"],
                "candidate_rendering_statuses": "",
                "selection_locator": selection["selection_locator"],
            })
            continue
        rid = selection["rendering_id"]
        if item_id in local_add_by_item:
            status = "prepared local REND candidate; proposed; not accepted"
            forms = selection["english_main"]
            statuses = "proposed"
        else:
            prev = base_links_by_id[item_id]
            status = prev["linkage_status"]
            forms = prev["candidate_rendering_forms"]
            statuses = prev["candidate_rendering_statuses"]
            if item_id == "NOM-001452":
                status = "exact existing REND-004264 reused; shortlisted; not approved"
                forms = "Great Heavenly Venerable Song Tian"
                statuses = "shortlisted"
            if item_id == "NOM-001389":
                status = "new exact interface REND candidate; old REND-004319 retained as history"
                forms = selection["english_main"]
                statuses = "proposed"
        linkage_rows.append({
            "item_id": item_id,
            "package": selection["package"],
            "english_main": selection["english_main"],
            "rendering_id": rid,
            "linkage_status": status,
            "candidate_rendering_ids": rid,
            "candidate_rendering_forms": forms,
            "candidate_rendering_statuses": statuses,
            "selection_locator": selection["selection_locator"],
        })
    write_tsv(OUT / "materialization/rendering-linkage-after-combination.tsv", base_link_fields, linkage_rows)

    main_fields = ["item_id", "package", "english_main", "selection_state", "rendering_id", "standard_owner_id", "selection_route", "selection_locator", "selection_source_sha256", "effective_A_path", "effective_A_sha256", "raw_selected_expression", "conditional_constructions", "conditional_limit"]
    main_tsv = []
    for row in selection_rows:
        main_tsv.append({**row, "conditional_constructions": "; ".join(row.get("conditional_constructions", []))})
    write_tsv(OUT / "nomenclature/english-main-selections.tsv", main_fields, main_tsv)

    # Deterministic local-key -> standard ID map, including the intentionally
    # unnumbered precedent evidence and the seven fields held for P.
    map_rows: list[dict[str, Any]] = []
    for row in additions:
        map_rows.append({
            "local_key": row["local_key"], "key_type": "rendering-candidate", "item_id": row["item_id"],
            "standard_id": row["rendering_id"], "package": row["package"], "english_value": row["english_form"],
            "disposition": "candidate ID only; status proposed; no acceptance",
            "source_route": row["source_route"],
        })
    for row in term_info["term_id_rows"]:
        map_rows.append({
            "local_key": row["local_key"], "key_type": row["key_type"], "item_id": row["item_id"],
            "standard_id": row["standard_id"], "package": "terms", "english_value": "",
            "disposition": row["disposition"], "source_route": row["source_locator"],
        })
    reservation = read_json(ORG_RESERVATION)
    org_key_by_item = {row["item_id_reserved"]: row["producer_local_key"] for row in read_jsonl(EN01 / "organizations-37-main-forms.jsonl")}
    for item in reservation["items"]:
        map_rows.append({
            "local_key": org_key_by_item[item["item_id"]], "key_type": "reserved-nomenclature-item", "item_id": item["item_id"],
            "standard_id": item["item_id"], "package": "organizations", "english_value": "",
            "disposition": "pre-reserved NOM ID; Chinese row awaits formally accepted M2", "source_route": relpath(ORG_RESERVATION),
        })
    for row in read_jsonl(EN01 / "organizations-37-local-precedent-keys.jsonl"):
        map_rows.append({
            "local_key": row["local_precedent_key"], "key_type": "N2 source evidence key", "item_id": row["reserved_item_id"],
            "standard_id": "", "package": "organizations", "english_value": row["english_form"],
            "disposition": "retained source evidence; not an ENPR row and no ENPR ID assigned", "source_route": row["P_n2_sources_path"],
        })
    for row in held:
        map_rows.append({
            "local_key": row["local_key"], "key_type": "single-field hold", "item_id": row["item_id"],
            "standard_id": "", "package": row["package"], "english_value": row["raw_expression"],
            "disposition": "no canonical REND ID until exact P confirmation", "source_route": row["stream"],
        })
    for row in term_info["unresolved_owner_rows"]:
        map_rows.append({
            "local_key": row["local_or_existing_owner_ref"], "key_type": "owner-table/category unresolved", "item_id": row["item_id"],
            "standard_id": "", "package": row["package"], "english_value": row["selected_english_after"],
            "disposition": "retain unresolved owner-table route; no entity/term ID inferred", "source_route": row["source_locator"],
        })
    for row in read_tsv(EN02 / "candidate/nomenclature/0079-inherited-rendering-id-map.tsv")[1]:
        map_rows.append({
            "local_key": row.get("local_rendering_key", row.get("local_candidate_key", "")), "key_type": "inherited 0079 rendering reference",
            "item_id": row.get("item_id", ""), "standard_id": row.get("rendering_id", ""), "package": "0079",
            "english_value": row.get("english_form", ""), "disposition": "reuse exact locked ED03 candidate ID; preserve source status", "source_route": "EN02 0079 mapping",
        })
    for row in read_tsv(EN02 / "candidate/termbase/0079-inherited-owner-id-map.tsv")[1]:
        map_rows.append({
            "local_key": row.get("local_owner_ref", row.get("local_key", "")), "key_type": "inherited 0079 owner reference",
            "item_id": row.get("item_id", ""), "standard_id": row.get("term_id", row.get("owner_id", "")), "package": "0079",
            "english_value": "", "disposition": "reuse exact locked candidate owner ID", "source_route": "EN02 0079 mapping",
        })
    write_tsv(OUT / "materialization/local-to-standard-id-map.tsv", ["local_key", "key_type", "item_id", "standard_id", "package", "english_value", "disposition", "source_route"], map_rows)

    # New reserved objects are present in M3 package membership, but not in the
    # Chinese item table until M2 is formally accepted.
    membership_fields, membership = read_tsv(base_candidate / "materialization/m3-package-membership.tsv")
    org_main = {row["item_id_reserved"]: row for row in read_jsonl(EN01 / "organizations-37-main-forms.jsonl")}
    for item in reservation["items"]:
        item_id = item["item_id"]
        main = selections[item_id]
        org = org_main[item_id]
        p_line = org.get("P_line") if isinstance(org.get("P_line"), dict) else {}
        a_line = org.get("A_line") if isinstance(org.get("A_line"), dict) else {}
        membership.append({
            "item_id": item_id,
            "kind": "organization",
            "package": "organizations",
            "selected_english_main": main["english_main"],
            "selection_locator": p_line.get("locator", ""),
            "selection_source_sha256": p_line.get("sha256", ""),
            "effective_package_A_id": Path(main["effective_A_path"]).stem,
            "effective_package_A_path": main["effective_A_path"],
            "effective_package_A_sha256": main["effective_A_sha256"],
            "effective_local_overlay_id": "",
            "effective_local_overlay_kind": "",
            "m2_dossier_ids": "",
            "status": "reserved NOM; English P/C/A candidate; pending accepted M2 binding",
        })
    write_tsv(OUT / "materialization/m3-package-membership-after-reservations.tsv", membership_fields, membership)

    # Seven exact BX field values are installed as a local 0079 consumer layer.
    interface = interface_record_for_1389()
    bx_rows = []
    for index, field in enumerate(interface["current_BX_retained_P_A_fields"], 1):
        p = field["exact_P_field"]
        value = p["value"]
        bx_rows.append({
            "interface_item_id": "NOM-001389",
            "field_ordinal": index,
            "target_path": value.get("path", p.get("path", "")),
            "selector": value.get("selector", p.get("selector", "")),
            "old_value": value.get("old", ""),
            "effective_after_value": value.get("new", ""),
            "P_reason": value.get("reason", ""),
            "A_disposition": field.get("A_disposition", ""),
            "exact_P_source": p.get("path", ""),
            "exact_P_sha256": p.get("file_sha256", ""),
        })
    if len(bx_rows) != 7:
        raise ValueError("expected seven retained BX fields")
    write_jsonl(OUT / "packages/0079/cross-package-fields-after.jsonl", bx_rows)

    # A 94-row actual 0079 selection table carries the cross-package after value
    # through to the consumer table, with exact IDs and source locators.
    en02_0079 = [row for row in read_tsv(EN02 / "candidate/nomenclature/selected-main-values.tsv")[1] if row["package"] == "0079"]
    if len(en02_0079) != 94:
        raise ValueError(f"expected 94 EN02/0079 selected rows, got {len(en02_0079)}")
    package_0079_rows = []
    for row in en02_0079:
        current = selections[row["item_id"]]
        package_0079_rows.append({
            "item_id": row["item_id"],
            "package": "0079",
            "english_main_after_combination": current["english_main"],
            "rendering_id_after_combination": current["rendering_id"],
            "source_path": row["selection_source_path"],
            "source_line": row["selection_source_line"],
            "source_sha256": row["selection_source_sha256"],
            "effective_A_path": row["effective_A_path"],
            "effective_A_sha256": row["effective_A_sha256"],
            "inherited_ED_rendering_id": row["inherited_ED_rendering_id"],
            "cross_package_override": "NOM-001389 BX successor applied" if row["item_id"] == "NOM-001389" else "",
        })
    write_tsv(OUT / "packages/0079/main-selections-after.tsv", list(package_0079_rows[0]), package_0079_rows)

    held_rows = []
    for row in held:
        held_rows.append({
            "stream": row["stream"], "item_id": row["item_id"], "package": row["package"],
            "raw_expression": row["raw_expression"], "local_key": row["local_key"],
            "confirmation_needed": "confirm the exact field representation and conditional constructions; do not split or make alternatives unconditional",
            "source_record": row["source_record"],
        })
    write_jsonl(OUT / "materialization/single-field-holds-for-P.jsonl", held_rows)

    # Preserve the exact local article and short-form constructions. The full
    # P/C/A records remain attached in the stream outputs and selection ledger.
    special = []
    for item_id in ("NOM-000405", "NOM-000520", "NOM-001168", "NOM-001791", "NOM-001931", "NOM-003126", "NOM-001390", "NOM-001389"):
        selection = selections[item_id]
        if selection.get("conditional_constructions"):
            special.append({
                "item_id": item_id,
                "english_main_lexeme": selection["english_main"],
                "raw_P_expression": selection["raw_selected_expression"],
                "conditional_constructions": selection["conditional_constructions"],
                "local_limit": selection.get("conditional_limit", ""),
                "source_records": selection.get("source_records", []),
            })
    write_jsonl(OUT / "materialization/conditional-forms-and-local-limits.jsonl", special)

    # Join all selected main candidate rows to their full locked route records.
    write_jsonl(OUT / "materialization/english-main-selections-with-source-payloads.jsonl", [
        {**row, "source_records": source_records.get(row["item_id"], [])}
        for row in selection_rows
    ])

    # The map includes every current main selection and exposes the exact new
    # ranges. No identifier is written to formal data/ tables.
    id_map_rows = [{
        "standard_id": row["rendering_id"], "id_type": "REND", "item_id": row["item_id"],
        "local_key": row["local_key"], "package": row["package"], "english_form": row["english_form"],
        "allocation_state": "job-local candidate ID; not formal row",
    } for row in additions]
    write_tsv(OUT / "materialization/rendering-id-allocation.tsv", list(id_map_rows[0]), id_map_rows)

    # Carry the source registry byte-for-byte and separately identify the one
    # known source representation issue without editing its metadata.
    sources = read_tsv(OUT / "research/sources.tsv")[1]
    fgs = next((row for row in sources if row["source_id"] == "SRC-M3-0079-FGS-GLOSSARY-2015"), None)
    if fgs is None:
        raise ValueError("locked candidate FGS source row missing")
    source_hold = [{
        "source_id": fgs["source_id"], "field": "source_kind", "current_value": fgs["source_kind"],
        "tier": fgs["tier"], "authority_level": fgs["authority_level"],
        "issue": "institutional-terminology + dictionary combination is incompatible with the current source schema; the actual 2015 glossary PDF page evidence and screenshot were not obtained",
        "disposition": "preserve current source row and authority/use limits; no metadata correction or authority increase proposed without the missing PDF evidence and literary P confirmation",
        "source_locator": fgs["locator"], "accessed_at": fgs["accessed_at"],
    }]
    write_jsonl(OUT / "materialization/source-representation-hold.jsonl", source_hold)

    # No source registry rows or ENPR rows are created by the 37 N2 keys.
    if len(read_jsonl(EN01 / "organizations-37-local-precedent-keys.jsonl")) != 65:
        raise ValueError("37-organization source-key scope changed")

    return {
        "main_value_deltas": len(delta_rows),
        "rendering_added": len(additions),
        "rendering_first": min(int(row["rendering_id"].split("-")[-1]) for row in additions),
        "rendering_last": max(int(row["rendering_id"].split("-")[-1]) for row in additions),
        "new_rendering_rows": additions,
        "held_count": len(held),
        "base_active_items": 3318,
        "reserved_new_items": 37,
        "combined_active_scope": 3355,
        "linked_active_items": 3348,
        "term_added": term_info["term_rows_added"],
        "term_first": 789,
        "term_last": 1309,
        "term_pending_pinyin": len(term_info["pending_term_fields"]),
        "term_pending_category": len(term_info["pending_categories"]),
        "term_unresolved_owner_routes": len(term_info["unresolved_owner_rows"]),
        "status_proposals": len(term_info["status_proposals"]),
        "retired_rows": 20,
        "term_ids": term_info["term_ids"],
    }


def copy_integrated_after_payloads(selections: dict[str, dict[str, Any]]) -> dict[str, Any]:
    # Expose the highest-value natural-package after payloads directly under
    # their combined package roots, alongside the complete route evidence.
    specs = [
        ("0080-name-analysis-inherited.jsonl", "packages/0080/name-analysis-after.jsonl", 252),
        ("0080-use-delta-adjudicated.jsonl", "packages/0080/use-delta-after.jsonl", 487),
        ("0080-use-delta-inherited.jsonl", "packages/0080/use-delta-inherited-history.jsonl", 487),
        ("0080-use-coverage-inherited.jsonl", "packages/0080/use-coverage-after.jsonl", 553),
        ("organizations-37-use-after.jsonl", "packages/organizations/actual-use-after.jsonl", 1239),
        ("organizations-37-use-units-after.jsonl", "packages/organizations/use-units-after.jsonl", 4),
        ("organizations-five-span-adoption.jsonl", "packages/organizations/five-span-adoption-after.jsonl", 1),
        ("title-inherited-delta-use-after.jsonl", "packages/titles/inherited-use-delta-after.jsonl", 425),
        ("daomo-title-use-after.jsonl", "packages/titles/daomo-use-after.jsonl", 260),
        ("residual-title-organization-carriers-after.jsonl", "packages/titles/residual-carriers-after.jsonl", 1),
        ("title-interface-operations-after.jsonl", "packages/titles/interface-operations-after.jsonl", 1),
        ("title-interface-decisions-bindings-after.jsonl", "packages/titles/interface-decisions-bindings-after.jsonl", 1),
        ("title-interface-use-after.jsonl", "packages/titles/interface-use-after.jsonl", 287),
    ]
    counts: dict[str, Any] = {}
    for source_name, output_name, expected_count in specs:
        source = EN01 / source_name
        rows = read_jsonl(source)
        if len(rows) != expected_count:
            raise ValueError(f"EN01 integrated after payload count changed for {source_name}: {len(rows)}")
        target = OUT / output_name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        counts[output_name] = len(rows)

    name_rows = read_jsonl(EN01 / "0080-name-analysis-inherited.jsonl")
    for row in name_rows:
        projected = row["P_name_analysis_projection"]
        current = row["unchanged_candidate_name_analysis_row"]
        for field in ("name_analysis_id", "pinyin_form", "recommended_strategy", "status"):
            if projected.get(field) != current.get(field):
                raise ValueError(f"0080 NAME after projection differs from inherited row: {row['item_id']} / {field}")

    title_ops = read_jsonl(EN01 / "title-interface-operations-after.jsonl")[0]
    title_bindings = read_jsonl(EN01 / "title-interface-decisions-bindings-after.jsonl")[0]
    if not all(len(title_ops[key]) == 25 for key in ("P_operations", "C_operations", "A_operations")):
        raise ValueError("EN01 title interface operation coverage changed")
    if len(title_bindings["P_bindings"]) != 110 or len(title_bindings["A_bindings"]) != 110:
        raise ValueError("EN01 title interface binding coverage changed")
    if len(read_jsonl(EN01 / "title-interface-use-after.jsonl")) != 287:
        raise ValueError("EN01 title interface use coverage changed")
    counts["title_interface_P_C_A_operations"] = 25
    counts["title_interface_P_A_bindings"] = 110

    en02_specs = [
        ("candidate/materialization/realms-A-after-operations-mirrors-uses.jsonl", "packages/0079/realm-operations-after.jsonl", 138, False),
        ("candidate/packages/0079/actual-use-after-realms-A.jsonl", "packages/0079/actual-use-after-combination.jsonl", 9666, True),
        ("candidate/packages/0079/effective-ap-projections-after-realms-A.jsonl", "packages/0079/effective-ap-projections-after-combination.jsonl", 94, True),
        ("candidate/packages/0079/effective-items-after-realms-A.jsonl", "packages/0079/effective-items-after-combination.jsonl", 94, True),
        ("candidate/packages/0079/realms-source-after-A/derived-use-routing-after-realms-A.jsonl", "packages/0079/derived-use-routing-after-realms-A.jsonl", 1638, False),
    ]
    for source_name, output_name, expected_count, attach_current_main in en02_specs:
        rows = read_jsonl(EN02 / source_name)
        if len(rows) != expected_count:
            raise ValueError(f"EN02 integrated after payload count changed for {source_name}: {len(rows)}")
        if attach_current_main:
            for row in rows:
                item_id = row.get("item_id", "")
                selection = selections.get(item_id, {})
                row["english_main_after_combination"] = selection.get("english_main", "")
                row["rendering_id_after_combination"] = selection.get("rendering_id", "")
        write_jsonl(OUT / output_name, rows)
        counts[output_name] = len(rows)
    for source_name, output_name, expected_count in (
        ("species-context-use-map.jsonl", "packages/species/context-use-map-after.jsonl", 501),
        ("species-linked-use-map-records.jsonl", "packages/species/linked-use-records-after.jsonl", 16231),
        ("species-supplement-use-map.jsonl", "packages/species/supplement-use-map-after.jsonl", 2810),
    ):
        source = EN02 / "candidate/use-payload" / source_name
        rows = read_jsonl(source)
        if len(rows) != expected_count:
            raise ValueError(f"EN02 species use payload count changed for {source_name}: {len(rows)}")
        target = OUT / output_name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        counts[output_name] = len(rows)

    nie_uses_path = EN04 / "candidate/effective-use-after/places/uses.jsonl"
    nie_uses = read_jsonl(nie_uses_path)
    if len(nie_uses) != 175:
        raise ValueError(f"EN04 Nie place-use payload count changed: {len(nie_uses)}")
    nie_forms = {
        "the Heavenly Venerable’s Nie Trials": "NOM-001389",
        "the grounds of the Heavenly Venerable’s Nie Trials": "NOM-001390",
    }
    joined_nie_uses = []
    for use in nie_uses:
        phrase = use["exact_P_binding"]["full_noun_construction"]
        item_id = nie_forms.get(phrase)
        if not item_id:
            raise ValueError(f"EN04 Nie-use construction lacks a locked 1389/1390 mapping: {phrase!r}")
        selection = selections[item_id]
        joined_nie_uses.append({
            "item_id": item_id,
            "english_main_after_combination": selection["english_main"],
            "rendering_id_after_combination": selection["rendering_id"],
            "exact_P_full_noun_construction": phrase,
            "source_use_record": use,
        })
    write_jsonl(OUT / "packages/places/nie-trial-uses-after-combination.jsonl", joined_nie_uses)
    counts["packages/places/nie-trial-uses-after-combination.jsonl"] = len(joined_nie_uses)
    counts["NOM-001389_place_uses"] = sum(row["item_id"] == "NOM-001389" for row in joined_nie_uses)
    counts["NOM-001390_place_uses"] = sum(row["item_id"] == "NOM-001390" for row in joined_nie_uses)
    return counts


def aggregate_actual_use_payloads(selections: dict[str, dict[str, Any]]) -> dict[str, int]:
    sources: list[tuple[str, Path]] = []
    en01_names = (
        "organizations-37-use-after.jsonl", "organizations-37-use-units-after.jsonl",
        "organizations-five-span-adoption.jsonl", "inherited-effective-use-payloads.jsonl",
        "title-inherited-delta-use-after.jsonl", "daomo-title-use-after.jsonl",
        "residual-title-organization-carriers-after.jsonl", "title-interface-use-after.jsonl",
        "0080-use-delta-adjudicated.jsonl", "0080-use-delta-inherited.jsonl", "0080-use-coverage-inherited.jsonl",
    )
    for name in en01_names:
        p = EN01 / name
        if p.exists():
            sources.append(("EN01", p))

    en02_patterns = (
        "candidate/materialization/local-A-after-values.jsonl",
        "candidate/materialization/realms-A-after-operations-mirrors-uses.jsonl",
        "candidate/packages/0079/actual-use-after-realms-A.jsonl",
        "candidate/packages/0079/effective-ap-projections-after-realms-A.jsonl",
        "candidate/packages/0079/realms-source-after-A/derived-use-routing-after-realms-A.jsonl",
        "candidate/use-payload/species-context-use-map.jsonl",
        "candidate/use-payload/species-linked-use-map-records.jsonl",
        "candidate/use-payload/species-supplement-use-map.jsonl",
    )
    for name in en02_patterns:
        p = EN02 / name
        if p.exists():
            sources.append(("EN02", p))

    for name in ("culture-local-afters.json", "current-source-anchor-bindings.jsonl", "other-local-afters.jsonl", "other-route-after.json", "selected-rendering-uses.jsonl", "techniques-root-afters.json"):
        p = EN03 / name
        if p.exists():
            sources.append(("EN03", p))

    for p in sorted((EN04 / "candidate/effective-use-after").rglob("*")):
        if p.is_file() and p.suffix.lower() in {".json", ".jsonl", ".tsv"}:
            if any(token in p.name.lower() for token in ("use", "surface", "override", "after")):
                sources.append(("EN04", p))

    output_rows: list[dict[str, Any]] = []
    counts: dict[str, int] = Counter()
    link_metrics: Counter[str] = Counter()
    seen_sources: set[Path] = set()
    source_digest_cache: dict[Path, str] = {}
    organization_local_items = {
        row["producer_local_key"]: row["item_id_reserved"]
        for row in read_jsonl(EN01 / "organizations-37-main-forms.jsonl")
    }
    exact_nie_construction_items = {
        "the Heavenly Venerable’s Nie Trials": "NOM-001389",
        "the Nie Trials": "NOM-001389",
        "the grounds of the Heavenly Venerable’s Nie Trials": "NOM-001390",
        "the grounds of the Nie Trials": "NOM-001390",
        "Heavenly Venerable’s Nie Trials": "NOM-001389",
    }

    def collect_associated_items(value: Any) -> list[str]:
        found: set[str] = set()

        def visit(node: Any) -> None:
            if isinstance(node, dict):
                for key, child in node.items():
                    if key in {"item_id", "reserved_item_id", "owner_item_id", "nom_id", "item_ids", "related_item_ids", "associated_item_ids"}:
                        if isinstance(child, str) and child in selections:
                            found.add(child)
                        elif isinstance(child, list):
                            found.update(str(item) for item in child if isinstance(item, str) and item in selections)
                    elif key in {"local_key", "producer_local_key"} and isinstance(child, str):
                        mapped = organization_local_items.get(child)
                        if mapped:
                            found.add(mapped)
                    elif key == "target" and isinstance(child, str) and child in selections:
                        found.add(child)
                    elif key in {"full_noun_construction", "contextual_short_form", "new_effective_head"} and isinstance(child, str):
                        mapped = exact_nie_construction_items.get(child)
                        if mapped:
                            found.add(mapped)
                    if isinstance(child, (dict, list)):
                        visit(child)
            elif isinstance(node, list):
                for child in node:
                    visit(child)

        visit(value)
        return sorted(found, key=item_number)

    def add_payload(route: str, path: Path, number: int, payload: Any) -> None:
        if not isinstance(payload, dict):
            payload = {"value": payload}
        item_id = ""
        for key in ("item_id", "reserved_item_id", "owner_item_id", "nom_id"):
            candidate = payload.get(key)
            if isinstance(candidate, str) and candidate in selections:
                item_id = candidate
                break
        if not item_id:
            def find_exact_nie_primary(node: Any) -> str:
                if isinstance(node, dict):
                    full = node.get("full_noun_construction")
                    if isinstance(full, str) and full in exact_nie_construction_items:
                        return exact_nie_construction_items[full]
                    short = node.get("contextual_short_form")
                    if isinstance(short, str) and short in exact_nie_construction_items:
                        return exact_nie_construction_items[short]
                    for child in node.values():
                        match = find_exact_nie_primary(child)
                        if match:
                            return match
                elif isinstance(node, list):
                    for child in node:
                        match = find_exact_nie_primary(child)
                        if match:
                            return match
                return ""
            item_id = find_exact_nie_primary(payload)
        associated_item_ids = collect_associated_items(payload)
        if not item_id and len(associated_item_ids) == 1:
            item_id = associated_item_ids[0]
        if not item_id:
            for key in ("local_key", "producer_local_key"):
                candidate = payload.get(key)
                if candidate in organization_local_items:
                    item_id = organization_local_items[candidate]
                    break
        selection = selections.get(item_id, {})
        if item_id:
            link_metrics["records_with_primary_item"] += 1
        else:
            link_metrics["records_without_single_primary_item"] += 1
        if len(associated_item_ids) > 1:
            link_metrics["records_with_multiple_associated_items"] += 1
        if not item_id:
            selection = {}
        if path not in source_digest_cache:
            source_digest_cache[path] = sha256(path)[0]
        digest = source_digest_cache[path]
        output_rows.append({
            "route": route,
            "source_path": relpath(path),
            "source_sha256": digest,
            "record_number": number,
            "item_id": item_id,
            "standard_rendering_id": selection.get("rendering_id", ""),
            "selected_english_main": selection.get("english_main", ""),
            "associated_item_ids": associated_item_ids,
            "associated_rendering_ids": [selections[value].get("rendering_id", "") for value in associated_item_ids],
            "associated_english_mains": [selections[value].get("english_main", "") for value in associated_item_ids],
            "payload": payload,
        })
        counts[route] += 1

    for route, path in sources:
        path = path.resolve()
        if path in seen_sources:
            continue
        seen_sources.add(path)
        suffix = path.suffix.lower()
        if suffix == ".jsonl":
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                if line.strip():
                    add_payload(route, path, number, json.loads(line))
        elif suffix == ".json":
            value = read_json(path)
            if isinstance(value, list):
                for number, row in enumerate(value, 1):
                    add_payload(route, path, number, row)
            else:
                add_payload(route, path, 1, value)
        elif suffix == ".tsv":
            _, rows = read_tsv(path)
            for number, row in enumerate(rows, 1):
                add_payload(route, path, number, row)
    write_jsonl(OUT / "materialization/actual-use-payloads.jsonl", output_rows)
    manifest = [{"route": route, "record_count": count} for route, count in sorted(counts.items())]
    write_tsv(OUT / "materialization/actual-use-payload-counts.tsv", ["route", "record_count"], manifest)
    return {"total_records": len(output_rows), **dict(counts), **dict(link_metrics)}


def build_pending_field_report(term_info: dict[str, Any], rendering_count: int) -> None:
    issues = [
        {
            "object_scope": "all newly allocated REND candidates",
            "fields": "strategy; register; semantic_review; ecological_review; phonology_review; morphology_review; false_association_review; derivatives",
            "current_state": "typed N3 values are blank where the exact locked P/A payload does not state the standard field; the complete source payload and locator are attached to each candidate ID map row",
            "required_action": "Literary P confirms exact fields from the locked P/C/A; do not infer from the English string or create repeated boilerplate reviews",
            "count": rendering_count,
        },
        {
            "object_scope": "new EN03 TERM owner candidates",
            "fields": "pinyin (521); category (132 blank in the locked P/A candidate)",
            "current_state": "candidate TERM IDs allocated; missing pinyin/category are blank and item owners are candidate-only",
            "required_action": "Confirm only from the precise Chinese/P/A evidence; do not infer owner class from English",
            "count": 521,
        },
        {
            "object_scope": "EN03 owner table/category routes outside the 521 exact TERM rows",
            "fields": "owner_table and owner_id",
            "current_state": "85 routes remain unresolved; local evidence and exact item are in item-owner-projection-after.tsv",
            "required_action": "Confirm whether the exact P/A supports an ENT or TERM owner; no ID assigned",
            "count": 85,
        },
        {
            "object_scope": "existing TERM-0761 through TERM-0788",
            "fields": "termbase.terms.status",
            "current_state": "source says proposed, which is not a termbase enum value",
            "required_action": "Candidate-side proposal changes only status to provisional; P confirmation required; no approval implied",
            "count": len(term_info["status_proposals"]),
        },
        {
            "object_scope": "SRC-M3-0079-FGS-GLOSSARY-2015",
            "fields": "research.sources.source_kind",
            "current_state": "tier institutional-terminology and source_kind dictionary are recorded; actual PDF page verification and screenshot were not received",
            "required_action": "Preserve existing metadata and source limits; no authority increase or speculative source_kind change",
            "count": 1,
        },
        {
            "object_scope": "current M2 binding for the inherited English P/C/A",
            "fields": "M2 subject/source version metadata",
            "current_state": "all old English decisions retain B571/D82B witness; current D9A4 M2 producer subject is pending independent review",
            "required_action": "Bind only after the root supplies the formally accepted M2 version; current candidate has no future M2 digest",
            "count": 1,
        },
    ]
    write_tsv(OUT / "materialization/standard-field-confirmations.tsv", ["object_scope", "fields", "current_state", "required_action", "count"], issues)


def write_version_and_report(lock_summary: dict[str, Any], totals: dict[str, Any], use_counts: dict[str, int], direct_after_counts: dict[str, Any], source_records: dict[str, list[dict[str, Any]]], term_info: dict[str, Any]) -> None:
    producer = read_json(M2_PRODUCER)
    write_json(OUT / "materialization/current-version-binding-pending.json", {
        "status": "not bound; M2 candidate has not passed independent review or formal acceptance",
        "current_M1": {"label": "D9A4", "sha256": EXPECTED["M1_D9A4"], "role": "current installed Chinese critical text"},
        "current_M2_producer_candidate": {
            "path": relpath(M2_PRODUCER),
            "sha256": EXPECTED["M2_PRODUCER"],
            "status": producer["status"],
            "candidate_subject_sha256": producer["subject_sha256"],
            "candidate_root": producer["candidate_root"],
            "formally_accepted": False,
        },
        "inherited_English_witness": {"critical_text_sha256": EXPECTED["OLD_M1_B571"], "M2_snapshot_sha256": EXPECTED["OLD_M2_D82B"]},
        "binding_rule": "Do not substitute the pending producer subject for a future M2 accepted snapshot. The English rows and actual uses retain their original witness, P/C/A chains, conditions, and limits.",
        "Chinese_payload_policy": "No M2 Chinese projection, NAME Chinese fields, FORM-000554 successor, or N0 content was merged or edited in this candidate.",
    })

    manifest = {
        "schema_version": 1,
        "artifact": "job-local M3 final English combination candidate",
        "status": "candidate for literary P confirmation; not accepted and not formally written",
        "generated_for": "2026-10-11",
        "reproducer": {"path": "build/combine_candidate.py", "sha256": sha256(SCRIPT)[0]},
        "input_lock_validation": lock_summary,
        "scope": {
            "ED03_existing_active_items": 3318,
            "reserved_new_NOM_items": 37,
            "combined_active_English_scope": 3355,
            "retired_destination_rows_preserved": 20,
            "single_field_expression_holds": 7,
            "new_REND_candidate_rows": totals["rendering_added"],
            "existing_REND_rows_retained": 3710,
            "new_TERM_owner_candidate_rows": totals["term_added"],
            "new_TERM_candidate_ID_range": "TERM-0789 through TERM-1309",
            "new_REND_candidate_ID_range": f"REND-{totals['rendering_first']:06d} through REND-{totals['rendering_last']:06d}",
            "candidate_item_table_rows": 3338,
            "candidate_item_table_new_Chinese_rows": 0,
            "candidate_membership_rows": 3355,
            "candidate_linked_main_items": totals["linked_active_items"],
            "main_value_deltas_from_ED03": totals["main_value_deltas"],
            "owner_category_holds": totals["term_pending_category"],
            "owner_table_holds": totals["term_unresolved_owner_routes"],
            "pinyin_holds": totals["term_pending_pinyin"],
            "term_status_representation_proposals": totals["status_proposals"],
            "actual_use_payload_records": use_counts,
            "direct_integrated_after_payloads": direct_after_counts,
        },
        "specific_reconciliations": {
            "NOM-001389": "Heavenly Venerable’s Nie Trials; REND-004319 remains unchanged as history, not current exact main; all seven retained BX fields are in packages/0079/cross-package-fields-after.jsonl.",
            "NOM-001390": "the grounds of the Heavenly Venerable’s Nie Trials; conditioned short form and bounded nineteen-level/spatial-metonymy use remain attached.",
            "NOM-003126": "the Temple of the Green Demon Scorpion from locked P line 441 and adopted places A; the Green Demon Temple is retained as local conditional short form.",
            "NOM-001452": "reuses existing REND-004264; REND-003252/003253 remain unchanged historical alternatives.",
            "NOM-001107": "Mirror of Deadly Thunder; the superseded candidate remains in the inherited table/history.",
            "NOM-000813": "keep current corrected item/owner interface and retired ENT-0348 history; NOM-000514/ENT-0199 remains the active destination.",
            "NOM-001344": "remains in persons as locked; not moved into allusions.",
        },
        "explicit_non_acceptance": [
            "No task identity, producer receipt, counter-review receipt, adjudication receipt, or formal acceptance is asserted.",
            "No m3-assemble command or pipeline write was run.",
            "EN04 independent verification was not in this task's handoff and remains outstanding at this candidate freeze.",
            "No new English research or English correspondence selection was performed.",
            "No M2 acceptance, future M2 digest, pilot, M4/TP5, or translation is asserted.",
        ],
    }
    write_json(OUT / "manifest.json", manifest)

    handoff = f"""# M3 final English candidate combination — job-02

Status: complete mechanical combination for literary P confirmation; not accepted, not a formal write, and no task identity or receipt is asserted.

## Scope and stable IDs

- Combined English scope: 3,318 ED03 active objects plus the 37 reserved NOM-003359–NOM-003395 organization additions; the 20 ED03 retired destinations are preserved.
- The candidate has {totals['rendering_added']:,} new local rendering rows with stable proposed IDs REND-{totals['rendering_first']:06d}–REND-{totals['rendering_last']:06d}. The seven single-field holds have no REND ID until P confirms exact forms.
- EN03 local owner keys map to {totals['term_added']} stable candidate TERM IDs TERM-0789–TERM-1309. The 85 unresolved owner-table routes remain without IDs; 132 of the 521 term categories and all 521 pinyin fields remain blank where the locked P/A handoff did not provide them.
- Existing ED03/REND/TERM/FORM/NAME/ENPR/ENT histories are retained. No ENPR rows were created from the 65 organization N2 source keys. No formal data/ row was written.

## Actual selected values and use payloads

`nomenclature/english-main-selections.tsv` gives every combined main value, current candidate REND link, owner link, exact source locator, and held/conditional state. `materialization/english-main-selection-deltas.jsonl` records every effective value that differs from ED03 or is newly reserved. `materialization/english-main-selections-with-source-payloads.jsonl` attaches the locked selection records. `materialization/actual-use-payloads.jsonl` carries full per-record payloads, while `evidence/streams/EN01` through `EN04` preserve the complete locked handoff outputs and natural package data. The ED03 base candidate is retained byte-for-byte under `evidence/ED03-base/candidate`.

The current EN01 after payloads are materialized directly under `packages/0080`, `packages/organizations`, and `packages/titles`. This includes 252 0080 NAME rows checked against their carried values, 487 adjudicated use deltas, 553 coverage rows, organization after maps and the five-span handoff, 425 inherited title-use deltas, 260 DaoMo title uses, and the title interface's 25 operations, 110 bindings and 287 uses.

The seven BX interface fields are connected to the 0079 package in `packages/0079/cross-package-fields-after.jsonl` and the actual 94-row `packages/0079/main-selections-after.tsv`. NOM-001389 uses `Heavenly Venerable’s Nie Trials`; the old REND-004319 row is retained but is no longer its exact selected main. NOM-001390 uses `the grounds of the Heavenly Venerable’s Nie Trials`, with `the grounds of the Nie Trials` retained as a local short form. The full 175-place use payload, the Nie/DaSi title records, 0079 realms/spirit operations, organization spans, DaoMo/title updates, 0080 NAME/use/coverage payloads, and the remaining package after-values are retained in their route outputs.

The 0079 realm operation/mirror records and 9,666 effective-use rows are exposed under `packages/0079`; use and item projections carry the post-combination English and REND ID where an item is explicit. The 175 places uses are linked by their locked full noun construction to 98 NOM-001389 and 77 NOM-001390 records in `packages/places/nie-trial-uses-after-combination.jsonl`. The 501 context, 16,231 linked and 2,810 supplemental species-use records are exposed under `packages/species` and remain attached to their exact anchors and conditions.

NOM-003126 is combined as `the Temple of the Green Demon Scorpion`, taken from the locked EN04 places P line 441 and explicitly adopted by places A. `the Green Demon Temple` remains a local, conditional short form. The EN04 projection without its articles is preserved only as input history. NOM-001452 links to REND-004264; NOM-001107 is `Mirror of Deadly Thunder`; the 383P77 结期 bound and four DaoMo bounded uncertainties remain unchanged.

## Pending representation and version limits

- The 28 inherited TERM rows with status `proposed` are represented as `provisional` only in this review candidate, with an exact status-only change list in `termbase/term-status-representation-proposal.tsv`. This is pending P confirmation and does not mark a term approved.
- `SRC-M3-0079-FGS-GLOSSARY-2015` metadata and limits are unchanged. The actual PDF page verification and screenshot were not received; see `materialization/source-representation-hold.jsonl`.
- The EN04 digest written in this dispatch is 63 hexadecimal characters and cannot be a SHA-256. The actual `handoff-locks.json` digest is `{EXPECTED['EN04']}`; the handoff's embedded base/input/output hashes and its separate handoff/focused-check hashes all verified.
- The candidate termbase owner rows preserve supplied Chinese/English/category/scope fields. Pinyin is not inferred; blank owner categories and pinyin are listed in `materialization/pending-term-fields.tsv` and `materialization/owner-category-holds.tsv`.
- Current M1 is D9A4. The Chinese M2 producer subject {producer['subject_sha256']} is still awaiting independent review. English P/C/A sources retain their historical B571/D82B witness; no future M2 digest is installed. No Chinese projection, NAME Chinese field, FORM-000554 successor, or N0 content was changed.
- The current task did not receive EN04's independent verification report. Its producer lock and focused check were verified; independent verification remains outstanding.

## Reproduction

From this job directory run `python build/combine_candidate.py`. It verifies the ED03, EN01–EN04, 37-ID reservation, and D9A4 M2 candidate locks before writing only under this job's `build/candidate-combination/`. `output-locks.json` hashes the generated candidate files except itself. This script does not run `m3-assemble`, the standard acceptance pipeline, tests, or any formal writer.
"""
    (BUILD / "handoff.md").write_text(handoff, encoding="utf-8")


def finalize_output_lock() -> None:
    files = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "output-locks.json":
            digest, size = sha256(path)
            files.append({"path": path.relative_to(OUT).as_posix(), "sha256": digest, "bytes": size})
    write_json(OUT / "output-locks.json", {
        "status": "candidate output lock; not an acceptance receipt",
        "candidate_root": "build/candidate-combination",
        "file_count": len(files),
        "files": files,
    })


def safe_reset_output() -> None:
    build_root = BUILD.resolve()
    output = OUT.resolve()
    if output.parent != build_root or output.name != "candidate-combination":
        raise ValueError(f"refusing to reset a path outside this job's build directory: {output}")
    if output.exists():
        shutil.rmtree(output)


def main() -> None:
    lock_summary = check_locks()
    safe_reset_output()
    OUT.mkdir(parents=True, exist_ok=True)
    base_counts = copy_base_tables()
    selections, source_records, held = make_main_selections()
    additions, base_render_rows = new_rendering_rows(selections, held)
    term_info = build_id_and_term_tables(selections, additions)
    totals = write_main_and_rendering_outputs(selections, source_records, held, additions, base_render_rows, term_info)
    direct_after_counts = copy_integrated_after_payloads(selections)
    use_counts = aggregate_actual_use_payloads(selections)
    build_pending_field_report(term_info, totals["rendering_added"])
    write_version_and_report(lock_summary, totals, use_counts, direct_after_counts, source_records, term_info)
    finalize_output_lock()
    print(json.dumps({
        "candidate_root": str(OUT),
        "input_locks": lock_summary,
        "counts": {k: v for k, v in totals.items() if k != "term_ids" and k != "new_rendering_rows"},
        "actual_use_payloads": use_counts,
        "direct_integrated_after_payloads": direct_after_counts,
        "ED03_table_counts": base_counts,
        "output_file_count": read_json(OUT / "output-locks.json")["file_count"],
        "output_lock_sha256": sha256(OUT / "output-locks.json")[0],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
