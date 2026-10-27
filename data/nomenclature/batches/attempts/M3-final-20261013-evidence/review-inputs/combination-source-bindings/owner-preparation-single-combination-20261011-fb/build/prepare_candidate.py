from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path


REPO = Path(__file__).resolve().parents[5]
BUILD = Path(__file__).resolve().parent
WORK = BUILD / ".owner-combination-building"
OUT = BUILD / "candidate-combination"
BASE_BUILD = REPO / "build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build"
BASE = BASE_BUILD / "candidate-combination"
EY_ROOT = REPO / "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey"
FA_BUILD = REPO / "build/cli-construction/m3-ordinary-transliteration-preparation-20261011-fa/job-01/build"
EZ_BUILD = REPO / "build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build"

EXPECTED = {
    "EX candidate lock": "201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182",
    "EX outer lock": "DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773",
    "EY01 lock": "0A9E95F1AE2FDBA2F1D84904138E8FFF2E3137D5BA1D02B182D4D0FE680AD574",
    "EY02 lock": "AF8319345656985DFD4480F4AA6FB148CB590A35C0D55528E77B6B381C0FBB7D",
    "EY03 lock": "FDF560E088121B0C7E11B17685A92E1A39D630C81440E0CE967EA2161FF5B16E",
    "EY04 lock": "B82698E5B39352D1CAA594FB66C640DD652E0B215F0D76FBDF81454734A51DD8",
    "FA lock": "2760A070D20AF26BBAD3A8FC97C5C2BF016778D590CCF9FB29076534E7993CA4",
    "EZ report": "1FED153ACA53B75068BCCEC9377CB3BFA37397189F392BD869E361966CAB0C39",
    "EZ groups": "8DD8DF1EA178E7B17D56DC0D5575D5FA148D7DA3D00D11B2ADD2516BFC9F21BE",
}

LOCK_SPECS = [
    ("EX candidate lock", BASE, BASE / "output-locks.json"),
    ("EX outer lock", BASE_BUILD, BASE_BUILD / "output-locks.json"),
    ("EY01 lock", EY_ROOT / "job-01/build", EY_ROOT / "job-01/build/output-locks.json"),
    ("EY02 lock", EY_ROOT / "job-02/build", EY_ROOT / "job-02/build/output-locks.json"),
    ("EY03 lock", EY_ROOT / "job-03/build", EY_ROOT / "job-03/build/output-locks.json"),
    ("EY04 lock", EY_ROOT / "job-04/build", EY_ROOT / "job-04/build/output-locks.json"),
    ("FA lock", FA_BUILD, FA_BUILD / "output-locks.json"),
]

SOURCE_COPIES = [
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/preparation.md", "EY01-preparation.md"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/owner-carriers.jsonl", "EY01-owner-carriers.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/local-row-map.tsv", "EY01-local-row-map.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/field-dispositions.tsv", "EY01-field-dispositions.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/field-conflicts.jsonl", "EY01-field-conflicts.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/owner-reuse-suggestions.jsonl", "EY01-owner-reuse-suggestions.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/conditional-constructions.jsonl", "EY01-conditional-constructions.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-01/build/retired-ENT-0348.proposal.json", "EY01-retired-ENT-0348.proposal.json"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/preparation-notes.md", "EY02-preparation-notes.md"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/owner-preparation.tsv", "EY02-owner-preparation.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/field-holds.jsonl", "EY02-field-holds.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/local-after-values.jsonl", "EY02-local-after-values.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/FGS-source-row.draft.tsv", "EY02-FGS-source-row.draft.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/FGS-source-representation.json", "EY02-FGS-source-representation.json"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-02/build/inherited-term-status-proposal.tsv", "EY02-inherited-term-status-proposal.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/other-local-owner-drafts.tsv", "EY03-other-local-owner-drafts.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/existing-term-field-drafts.tsv", "EY03-existing-term-field-drafts.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/existing-term-field-deltas.tsv", "EY03-existing-term-field-deltas.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/holds.tsv", "EY03-holds.tsv"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/item-source-locks.jsonl", "EY03-item-source-locks.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-03/build/category-decisions.txt", "EY03-category-decisions.txt"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/representation-report.md", "EY04-representation-report.md"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/item-representations.jsonl", "EY04-item-representations.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/source-anchors.jsonl", "EY04-source-anchors.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/field-conflicts-and-holds.jsonl", "EY04-field-conflicts-and-holds.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/four-multiple-expression-boundaries.jsonl", "EY04-four-multiple-expression-boundaries.jsonl"),
    ("m3-four-owner-representation-preparations-20261011-ey/job-04/build/boundary-interfaces.json", "EY04-boundary-interfaces.json"),
    ("m3-ordinary-transliteration-preparation-20261011-fa/job-01/build/preparation-notes.md", "FA-preparation-notes.md"),
    ("m3-ordinary-transliteration-preparation-20261011-fa/job-01/build/reading-limits.md", "FA-reading-limits.md"),
    ("m3-ordinary-transliteration-preparation-20261011-fa/job-01/build/pinyin-diff.tsv", "FA-pinyin-diff.tsv"),
    ("m3-ordinary-transliteration-preparation-20261011-fa/job-01/build/transliteration-values.tsv", "FA-transliteration-values.tsv"),
    ("m3-ordinary-transliteration-preparation-20261011-fa/job-01/build/pinyin-evidence.jsonl", "FA-pinyin-evidence.jsonl"),
]

EXPECTED_EN_HOLDS = {
    "NOM-001913", "NOM-001996", "NOM-002469", "NOM-002692",
    "NOM-002732", "NOM-002869", "NOM-003029", "NOM-003034",
    "NOM-002021", "NOM-002578", "NOM-003004",
    "NOM-001765", "NOM-002662",
    "NOM-000909", "NOM-001674", "NOM-002566", "NOM-002792",
    "NOM-003078", "NOM-003081", "NOM-003084", "NOM-003289",
    "NOM-003296", "NOM-003297", "NOM-003314",
}

HASH_CACHE: dict[str, str] = {}
CHECKED_INPUTS: dict[str, dict] = {}
LOCK_SUMMARIES: list[dict] = []


class CandidateError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CandidateError(message)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    resolved = path.resolve()
    key = str(resolved)
    if key not in HASH_CACHE:
        digest = hashlib.sha256()
        with resolved.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        HASH_CACHE[key] = digest.hexdigest().upper()
    return HASH_CACHE[key]


def rel(path: Path) -> str:
    return path.resolve().relative_to(REPO.resolve()).as_posix()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def read_tsv(path: Path) -> tuple[list[dict[str, str]], list[str], list[bytes]]:
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter="\t")
    require(reader.fieldnames is not None, f"TSV missing header: {rel(path)}")
    rows = list(reader)
    lines = raw.splitlines(keepends=True)
    require(
        len(lines) == len(rows) + 1,
        f"Expected one physical TSV line per record in {rel(path)}; got {len(lines)-1} lines for {len(rows)} rows",
    )
    headers = list(reader.fieldnames)
    require(all(None not in row for row in rows), f"Malformed TSV row in {rel(path)}")
    return rows, headers, lines


def row_digest(line: bytes) -> str:
    return sha_bytes(line.rstrip(b"\r\n"))


def indexed_jsonl(path: Path, key_field: str = "item_id") -> dict[str, tuple[dict, int, str]]:
    result = {}
    with path.open("rb") as handle:
        for line_no, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            item = json.loads(raw.decode("utf-8-sig"))
            key = item.get(key_field)
            if key:
                require(key not in result, f"Duplicate {key_field}={key} in {rel(path)}")
                result[key] = (item, line_no, row_digest(raw))
    return result


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("rb") as handle:
        for raw in handle:
            if raw.strip():
                rows.append(json.loads(raw.decode("utf-8-sig")))
    return rows


def verify_lock(name: str, root: Path, lock_path: Path) -> dict:
    expected = EXPECTED[name]
    actual_lock_hash = sha_file(lock_path)
    require(actual_lock_hash == expected, f"{name} digest mismatch: {actual_lock_hash}")
    data = read_json(lock_path)
    files = data.get("files")
    require(isinstance(files, list), f"{name} has no file list")
    root_resolved = root.resolve()
    checked = []
    seen = set()
    for record in files:
        relpath = Path(record["path"])
        path = (root / relpath).resolve()
        require(path.is_relative_to(root_resolved), f"Locked path escapes {name}: {record['path']}")
        require(path.is_file(), f"Missing locked input in {name}: {record['path']}")
        size = path.stat().st_size
        require(size == record["bytes"], f"Byte count mismatch in {name}: {record['path']}")
        digest = sha_file(path)
        require(digest == record["sha256"].upper(), f"File hash mismatch in {name}: {record['path']}")
        absolute_key = str(path)
        seen.add(absolute_key)
        CHECKED_INPUTS[absolute_key] = {
            "path": rel(path),
            "bytes": size,
            "sha256": digest,
            "locked_by": sorted(set(CHECKED_INPUTS.get(absolute_key, {}).get("locked_by", []) + [name])),
        }
        checked.append({"path": record["path"], "bytes": size, "sha256": digest})
    stated_count = data.get("file_count")
    if stated_count is not None:
        require(stated_count == len(files), f"file_count mismatch in {name}")
    summary = {
        "name": name,
        "lock_file": rel(lock_path),
        "lock_sha256": actual_lock_hash,
        "root": rel(root),
        "file_count": len(files),
        "status": data.get("status", ""),
        "checked_files": checked,
    }
    LOCK_SUMMARIES.append(summary)
    return summary


def validate_inputs() -> dict:
    LOCK_SUMMARIES.clear()
    CHECKED_INPUTS.clear()
    for name, root, lock in LOCK_SPECS:
        verify_lock(name, root, lock)

    ez_files = [
        (EZ_BUILD / "association-screen-report.md", EXPECTED["EZ report"]),
        (EZ_BUILD / "shared-producer-row-groups.jsonl", EXPECTED["EZ groups"]),
    ]
    for path, expected in ez_files:
        actual = sha_file(path)
        require(actual == expected, f"EZ locked file mismatch: {rel(path)}")
        CHECKED_INPUTS[str(path.resolve())] = {
            "path": rel(path), "bytes": path.stat().st_size, "sha256": actual, "locked_by": ["EZ direct lock"],
        }

    candidate_manifest = read_json(BASE / "manifest.json")
    scope = candidate_manifest["scope"]
    require(scope["new_TERM_candidate_ID_range"] == "TERM-0789 through TERM-1309", "Fixed TERM range changed")
    require(scope["new_REND_candidate_ID_range"] == "REND-004349 through REND-006969", "Fixed REND range changed")
    require(scope["reserved_new_NOM_items"] == 37, "Reserved NOM count changed")
    require(candidate_manifest["successor_reconciliation"]["status"] == "isolated candidate continuation; not accepted",
            "Base candidate status changed")
    require("no future digest prefilled" in candidate_manifest["successor_reconciliation"]["current_M2_status"],
            "Base M2 successor status changed")
    return candidate_manifest


def source_path(package: str, filename: str) -> Path:
    if package == "EY01":
        return EY_ROOT / "job-01/build" / filename
    if package == "EY02":
        return EY_ROOT / "job-02/build" / filename
    if package == "EY03":
        return EY_ROOT / "job-03/build" / filename
    if package == "EY04":
        return EY_ROOT / "job-04/build" / filename
    if package == "FA":
        return FA_BUILD / filename
    if package == "EZ":
        return EZ_BUILD / filename
    raise CandidateError(f"Unknown source package: {package}")


def input_lock_hash(package: str) -> str:
    name = f"{package} lock"
    if package == "EZ":
        return EXPECTED["EZ groups"]
    return EXPECTED[name]


def add_owner(owner_list: list[dict], *, package: str, local_key: str, item_id: str,
              table: str, category: str, row: dict[str, str],
              draft_path: Path, draft_line: int, draft_raw_line: bytes,
              companion_path: Path | None, companion_line: int | None,
              companion_raw_line: bytes | None, evidence_path: Path, evidence_record: tuple,
              item_source_lock_ref: str, english_hold: bool) -> None:
    require(table in {"entities", "terms"}, f"Unsupported table route for {item_id}: {table}")
    selection = SELECTIONS.get(item_id)
    require(selection is not None, f"No current main selection for {item_id}")
    source_lock_sha = input_lock_hash(package)
    record, evidence_line, evidence_sha = evidence_record
    owner = {
        "package": package,
        "local_owner_key": local_key,
        "item_id": item_id,
        "selection_package": selection["package"],
        "table": table,
        "category": category,
        "row": dict(row),
        "english_hold": english_hold,
        "local_source_path": rel(draft_path),
        "local_source_line": draft_line,
        "local_source_file_sha256": sha_file(draft_path),
        "local_source_row_sha256": row_digest(draft_raw_line),
        "companion_source_path": rel(companion_path) if companion_path else "",
        "companion_source_line": companion_line or "",
        "companion_source_file_sha256": sha_file(companion_path) if companion_path else "",
        "companion_source_row_sha256": row_digest(companion_raw_line) if companion_raw_line else "",
        "source_package_output_lock_sha256": source_lock_sha,
        "evidence_record_path": rel(evidence_path),
        "evidence_record_line": evidence_line,
        "evidence_record_sha256": evidence_sha,
        "evidence_record": record,
        "item_source_lock_ref": item_source_lock_ref,
        "pinyin_before_FA": row.get("pinyin", ""),
        "pinyin_state": "prepared in owner package",
        "pinyin_source_path": rel(draft_path),
        "pinyin_source_line": draft_line,
        "pinyin_source_file_sha256": sha_file(draft_path),
        "pinyin_source_row_sha256": row_digest(draft_raw_line),
        "pinyin_source_output_lock_sha256": source_lock_sha,
        "pinyin_evidence_record_path": "",
        "pinyin_evidence_record_line": "",
        "pinyin_evidence_record_sha256": "",
    }
    owner_list.append(owner)


def make_owner_inputs() -> tuple[list[dict], dict, dict, dict]:
    global SELECTIONS
    selections, _, _ = read_tsv(BASE / "nomenclature/english-main-selections.tsv")
    SELECTIONS = {row["item_id"]: row for row in selections}
    require(len(SELECTIONS) == 3355, f"Unexpected selection count: {len(SELECTIONS)}")

    owners: list[dict] = []
    category_holds: dict[str, dict] = {}
    en_hold_sources: dict[str, dict] = {}
    package_rows: dict[str, object] = {}

    # EY01: mapping rows point to exact line numbers in the frozen standard-header draft tables.
    e1 = source_path("EY01", "local-row-map.tsv")
    e1maps, _, e1lines = read_tsv(e1)
    e1disp_path = source_path("EY01", "field-dispositions.tsv")
    e1disp, _, _ = read_tsv(e1disp_path)
    disp_by_key = {r["local_owner_key"]: r for r in e1disp}
    e1conf = indexed_jsonl(source_path("EY01", "field-conflicts.jsonl"))
    e1cond = indexed_jsonl(source_path("EY01", "conditional-constructions.jsonl"))
    e1owners_path = source_path("EY01", "owner-carriers.jsonl")
    e1owners = indexed_jsonl(e1owners_path)
    e1tables = {
        "entities": read_tsv(source_path("EY01", "entities.preparation.tsv")),
        "terms": read_tsv(source_path("EY01", "terms.preparation.tsv")),
    }
    for map_index, mapping in enumerate(e1maps):
        key, item_id, table = mapping["local_owner_key"], mapping["item_id"], mapping["table"]
        disp = disp_by_key[key]
        line_no = int(mapping["tsv_line_including_header"])
        rows, headers, raw_lines = e1tables[table]
        row_index = line_no - 2
        require(0 <= row_index < len(rows), f"EY01 row locator out of range: {key}")
        row = dict(rows[row_index])
        raw_line = raw_lines[line_no - 1]
        require(key in row.get("notes", ""), f"EY01 local key mismatch at {key}")
        require(row.get("category", "") == disp.get("category", ""), f"EY01 category mismatch at {key}")
        require(row.get("pinyin", "") == disp.get("pinyin", ""), f"EY01 pinyin mismatch at {key}")
        require(not row.get("entity_id", row.get("term_id", "")), f"EY01 unexpectedly has a standard ID: {key}")
        state = disp["english_state"]
        held = state != "exact-current-selection-with-inherited-limits"
        require(not held or row.get("en_preferred", "") == "", f"EY01 held English field was populated: {item_id}")
        selection = SELECTIONS[item_id]
        if not held:
            require(row.get("en_preferred", "") == selection["english_main"],
                    f"EY01 prepared English differs from EX for {item_id}")
        evidence = e1owners.get(item_id)
        require(evidence is not None, f"EY01 owner carrier missing {item_id}")
        owner = {
            "package": "EY01", "local_owner_key": key, "item_id": item_id,
            "selection_package": selection["package"], "table": table,
            "category": row.get("category", ""), "row": row, "english_hold": held,
            "local_source_path": rel(source_path("EY01", f"{table}.preparation.tsv")),
            "local_source_line": line_no,
            "local_source_file_sha256": sha_file(source_path("EY01", f"{table}.preparation.tsv")),
            "local_source_row_sha256": row_digest(raw_line),
            "companion_source_path": rel(e1), "companion_source_line": map_index + 2,
            "companion_source_file_sha256": sha_file(e1),
            "companion_source_row_sha256": row_digest(e1lines[map_index + 1]),
            "source_package_output_lock_sha256": input_lock_hash("EY01"),
            "evidence_record_path": rel(e1owners_path),
            "evidence_record_line": evidence[1], "evidence_record_sha256": evidence[2],
            "evidence_record": evidence[0],
            "item_source_lock_ref": f"owner-carriers.jsonl:{evidence[1]}; local-row-map.tsv:{map_index+2}",
            "pinyin_before_FA": row.get("pinyin", ""),
            "pinyin_state": "EY01 exact carried pinyin" if row.get("pinyin", "") else "FA supplement pending",
            "pinyin_source_path": rel(source_path("EY01", f"{table}.preparation.tsv")),
            "pinyin_source_line": line_no,
            "pinyin_source_file_sha256": sha_file(source_path("EY01", f"{table}.preparation.tsv")),
            "pinyin_source_row_sha256": row_digest(raw_line),
            "pinyin_source_output_lock_sha256": input_lock_hash("EY01"),
            "pinyin_evidence_record_path": "", "pinyin_evidence_record_line": "",
            "pinyin_evidence_record_sha256": "",
            "category_source_record": disp,
        }
        owners.append(owner)
        if not row.get("category", ""):
            category_holds[item_id] = owner
        if held:
            en_hold_sources[item_id] = {"package": "EY01", "disposition": disp,
                                        "field_conflict": e1conf.get(item_id, (None,))[0],
                                        "conditional_construction": e1cond.get(item_id, (None,))[0]}

    # EY02: table rows carry the actual descriptions; owner-preparation binds the local key and category.
    e2prep_path = source_path("EY02", "owner-preparation.tsv")
    e2prep, _, e2prep_lines = read_tsv(e2prep_path)
    e2holds = {x["item_id"]: x for x in read_jsonl(source_path("EY02", "field-holds.jsonl"))}
    e2evidence_path = source_path("EY02", "literary-evidence.jsonl")
    e2evidence = indexed_jsonl(e2evidence_path)
    e2tables = {}
    for table, filename in (("entities", "entities.local.tsv"), ("terms", "terms.local.tsv")):
        rows, headers, lines = read_tsv(source_path("EY02", filename))
        e2tables[table] = ({r["local_owner_key"]: (r, idx + 2, lines[idx + 1])
                            for idx, r in enumerate(rows)}, headers, source_path("EY02", filename))
    for prep_index, prep in enumerate(e2prep):
        key, item_id, table = prep["local_owner_key"], prep["item_id"], prep["target_table_draft"]
        local_map, _, table_path = e2tables[table]
        require(key in local_map, f"EY02 local table row missing {key}")
        source_row, line_no, raw_line = local_map[key]
        row = {k: v for k, v in source_row.items() if k not in {"local_owner_key", "item_id"}}
        require(row.get("category", "") == prep["category_draft"], f"EY02 category mismatch for {item_id}")
        require(row.get("pinyin", "") == prep["pinyin_draft"], f"EY02 pinyin mismatch for {item_id}")
        held = "en_preferred" in e2holds.get(item_id, {}).get("fields", [])
        require(not held or row.get("en_preferred", "") == "", f"EY02 held English field was populated: {item_id}")
        if not held:
            require(row.get("en_preferred", "") == SELECTIONS[item_id]["english_main"],
                    f"EY02 prepared English differs from EX for {item_id}")
        ev = e2evidence.get(item_id)
        require(ev is not None, f"EY02 literary evidence missing {item_id}")
        owner = {
            "package": "EY02", "local_owner_key": key, "item_id": item_id,
            "selection_package": SELECTIONS[item_id]["package"], "table": table,
            "category": row.get("category", ""), "row": row, "english_hold": held,
            "local_source_path": rel(table_path), "local_source_line": line_no,
            "local_source_file_sha256": sha_file(table_path), "local_source_row_sha256": row_digest(raw_line),
            "companion_source_path": rel(e2prep_path), "companion_source_line": prep_index + 2,
            "companion_source_file_sha256": sha_file(e2prep_path),
            "companion_source_row_sha256": row_digest(e2prep_lines[prep_index + 1]),
            "source_package_output_lock_sha256": input_lock_hash("EY02"),
            "evidence_record_path": rel(e2evidence_path), "evidence_record_line": ev[1],
            "evidence_record_sha256": ev[2], "evidence_record": ev[0],
            "item_source_lock_ref": f"owner-preparation.tsv:{prep_index+2}; literary-evidence.jsonl:{ev[1]}",
            "pinyin_before_FA": row.get("pinyin", ""), "pinyin_state": "EY02 exact carried pinyin",
            "pinyin_source_path": rel(table_path), "pinyin_source_line": line_no,
            "pinyin_source_file_sha256": sha_file(table_path), "pinyin_source_row_sha256": row_digest(raw_line),
            "pinyin_source_output_lock_sha256": input_lock_hash("EY02"),
            "pinyin_evidence_record_path": "", "pinyin_evidence_record_line": "",
            "pinyin_evidence_record_sha256": "", "owner_preparation_record": prep,
        }
        owners.append(owner)
        if held:
            en_hold_sources[item_id] = {"package": "EY02", "field_hold": e2holds[item_id]}

    # EY03: 85 term/other rows; two English interfaces stay blank in this combined owner candidate.
    e3path = source_path("EY03", "other-local-owner-drafts.tsv")
    e3rows, _, e3lines = read_tsv(e3path)
    e3holds_rows, _, _ = read_tsv(source_path("EY03", "holds.tsv"))
    e3holds = {r["item_id"]: r for r in e3holds_rows}
    e3evidence_path = source_path("EY03", "item-source-locks.jsonl")
    e3evidence = indexed_jsonl(e3evidence_path)
    for idx, src in enumerate(e3rows):
        item_id, key = src["item_id"], src["local_owner_ref"]
        table = src["owner_table_draft"]
        require(table == "terms" and src["category_draft"] != "", f"EY03 unresolved owner route/category: {item_id}")
        english_hold = item_id in {"NOM-001765", "NOM-002662"}
        hold = e3holds.get(item_id)
        require((hold is not None) == english_hold, f"EY03 English hold ledger mismatch: {item_id}")
        row = {
            "term_id": "",
            "zh": src["zh"],
            "pinyin": src["pinyin_draft"],
            "category": src["category_draft"],
            "en_preferred": "" if english_hold else src["en_preferred_current_unchanged"],
            "en_forbidden": "",
            "status": "provisional",
            "first_source_unit": src["first_source_unit"],
            "definition_or_scope": src["definition_or_scope_draft"],
            "evidence": f"{src['source_lock']}; {src['context_anchor']}; frozen P/A references in the source record",
            "notes": "Preparation only; not accepted. local_owner_key=" + key
                     + "; inherited P/A representation=" + src["inherited_PA_representation_payload"]
                     + "; inherited payload limit=" + src["inherited_payload_limit"]
                     + "; route=" + src["route_reason"]
                     + "; transcription=" + src["transcription_note"]
                     + ("; English interface held for final P/C/A" if english_hold else ""),
        }
        if not english_hold:
            require(row["en_preferred"] == SELECTIONS[item_id]["english_main"],
                    f"EY03 prepared English differs from EX for {item_id}")
        ev = e3evidence.get(item_id)
        require(ev is not None, f"EY03 item source lock missing {item_id}")
        owner = {
            "package": "EY03", "local_owner_key": key, "item_id": item_id,
            "selection_package": SELECTIONS[item_id]["package"], "table": table,
            "category": row["category"], "row": row, "english_hold": english_hold,
            "local_source_path": rel(e3path), "local_source_line": idx + 2,
            "local_source_file_sha256": sha_file(e3path), "local_source_row_sha256": row_digest(e3lines[idx + 1]),
            "companion_source_path": rel(e3evidence_path), "companion_source_line": ev[1],
            "companion_source_file_sha256": sha_file(e3evidence_path),
            "companion_source_row_sha256": ev[2],
            "source_package_output_lock_sha256": input_lock_hash("EY03"),
            "evidence_record_path": rel(e3evidence_path), "evidence_record_line": ev[1],
            "evidence_record_sha256": ev[2], "evidence_record": ev[0],
            "item_source_lock_ref": src["source_lock"],
            "pinyin_before_FA": row["pinyin"], "pinyin_state": "EY03 exact carried pinyin",
            "pinyin_source_path": rel(e3path), "pinyin_source_line": idx + 2,
            "pinyin_source_file_sha256": sha_file(e3path), "pinyin_source_row_sha256": row_digest(e3lines[idx + 1]),
            "pinyin_source_output_lock_sha256": input_lock_hash("EY03"),
            "pinyin_evidence_record_path": "", "pinyin_evidence_record_line": "",
            "pinyin_evidence_record_sha256": "", "owner_preparation_record": src,
        }
        owners.append(owner)
        if english_hold:
            en_hold_sources[item_id] = {"package": "EY03", "field_hold": hold}

    # EY04: scope rows bind local table rows to each of 326 objects.
    e4scope_path = source_path("EY04", "scope-and-current-values.tsv")
    e4scope, _, e4scope_lines = read_tsv(e4scope_path)
    scope_by_key = {r["local_owner_key"]: (r, i + 2, e4scope_lines[i + 1]) for i, r in enumerate(e4scope)}
    e4holds_path = source_path("EY04", "field-conflicts-and-holds.jsonl")
    e4holds = {}
    for item in read_jsonl(e4holds_path):
        if "en_preferred" in item.get("fields", []):
            e4holds[item["item_id"]] = item
    e4evidence_path = source_path("EY04", "item-representations.jsonl")
    e4evidence = indexed_jsonl(e4evidence_path)
    for table, filename in (("entities", "local-entities.tsv"), ("terms", "local-terms.tsv")):
        table_path = source_path("EY04", filename)
        rows, _, raw_lines = read_tsv(table_path)
        for idx, src in enumerate(rows):
            key = src["local_owner_key"]
            require(key in scope_by_key, f"EY04 scope row missing {key}")
            scope, scope_line, scope_raw = scope_by_key[key]
            item_id = scope["item_id"]
            require(scope["carrier_table"] == table, f"EY04 carrier table mismatch: {item_id}")
            require(src.get("category", "") == scope["category"], f"EY04 category mismatch: {item_id}")
            row = {k: v for k, v in src.items() if k not in {"local_owner_key", "item_id"}}
            require(bool(row.get("category", "")), f"EY04 category is unresolved: {item_id}")
            held = item_id in e4holds
            require(not held or row.get("en_preferred", "") == "", f"EY04 held English field was populated: {item_id}")
            if not held:
                require(row.get("en_preferred", "") == SELECTIONS[item_id]["english_main"],
                        f"EY04 prepared English differs from EX for {item_id}")
            ev = e4evidence.get(item_id)
            require(ev is not None, f"EY04 item representation missing {item_id}")
            owner = {
                "package": "EY04", "local_owner_key": key, "item_id": item_id,
                "selection_package": SELECTIONS[item_id]["package"], "table": table,
                "category": row.get("category", ""), "row": row, "english_hold": held,
                "local_source_path": rel(table_path), "local_source_line": idx + 2,
                "local_source_file_sha256": sha_file(table_path), "local_source_row_sha256": row_digest(raw_lines[idx + 1]),
                "companion_source_path": rel(e4scope_path), "companion_source_line": scope_line,
                "companion_source_file_sha256": sha_file(e4scope_path),
                "companion_source_row_sha256": row_digest(scope_raw),
                "source_package_output_lock_sha256": input_lock_hash("EY04"),
                "evidence_record_path": rel(e4evidence_path), "evidence_record_line": ev[1],
                "evidence_record_sha256": ev[2], "evidence_record": ev[0],
                "item_source_lock_ref": f"item-representations.jsonl:{ev[1]}; scope-and-current-values.tsv:{scope_line}",
                "pinyin_before_FA": row.get("pinyin", ""),
                "pinyin_state": "EY04 exact same-item pinyin" if row.get("pinyin", "") else "FA supplement pending",
                "pinyin_source_path": rel(table_path), "pinyin_source_line": idx + 2,
                "pinyin_source_file_sha256": sha_file(table_path),
                "pinyin_source_row_sha256": row_digest(raw_lines[idx + 1]),
                "pinyin_source_output_lock_sha256": input_lock_hash("EY04"),
                "pinyin_evidence_record_path": "", "pinyin_evidence_record_line": "",
                "pinyin_evidence_record_sha256": "", "scope_record": scope,
            }
            owners.append(owner)
            if held:
                en_hold_sources[item_id] = {"package": "EY04", "field_hold": e4holds[item_id]}

    require(len(owners) == 1236, f"Expected 1236 owner rows; got {len(owners)}")
    require(len({x["item_id"] for x in owners}) == 1236, "Owner item scopes overlap")
    require(len({x["local_owner_key"] for x in owners}) == 1236, "Owner local keys overlap")
    require(set(en_hold_sources) == EXPECTED_EN_HOLDS, "English hold scope does not match the four frozen handoffs")
    require(len(en_hold_sources) == 24, "Expected 24 held English fields")
    package_rows["EY01"] = e1maps
    package_rows["EY02"] = e2prep
    package_rows["EY03"] = e3rows
    package_rows["EY04"] = e4scope
    return owners, category_holds, en_hold_sources, package_rows


def read_fa_supplement(owners: list[dict]) -> tuple[dict, dict]:
    diff_path = source_path("FA", "pinyin-diff.tsv")
    diff_rows, _, diff_lines = read_tsv(diff_path)
    values_path = source_path("FA", "transliteration-values.tsv")
    value_rows, _, _ = read_tsv(values_path)
    evidence_path = source_path("FA", "pinyin-evidence.jsonl")
    evidence = indexed_jsonl(evidence_path)
    diff = {}
    for idx, row in enumerate(diff_rows):
        item_id = row["item_id"]
        require(item_id not in diff, f"Duplicate FA pinyin item: {item_id}")
        require(row["pinyin_before"] == "", f"FA attempted to replace existing pinyin: {item_id}")
        require(row["pinyin_after"] != "", f"FA supplement is empty: {item_id}")
        require(item_id in evidence, f"FA evidence row missing: {item_id}")
        diff[item_id] = {
            "row": row, "line": idx + 2, "sha256": row_digest(diff_lines[idx + 1]),
            "evidence": evidence[item_id],
        }
    values = {row["item_id"]: row["pinyin"] for row in value_rows}
    require(len(diff) == 626 and len(values) == 626, "FA must contribute exactly 626 values")
    require({k: v["row"]["pinyin_after"] for k, v in diff.items()} == values,
            "FA diff and static values disagree")

    owners_by_item = {o["item_id"]: o for o in owners}
    blank_targets = {
        o["item_id"] for o in owners
        if o["package"] in {"EY01", "EY04"} and o["pinyin_before_FA"] == ""
    }
    require(blank_targets == set(diff), "FA values do not exactly cover EY01/EY04 original blank pinyin")
    original_nonempty = {
        o["item_id"]: o["pinyin_before_FA"] for o in owners
        if o["package"] in {"EY01", "EY04"} and o["pinyin_before_FA"] != ""
    }
    require(len(original_nonempty) == 126, "Expected 126 prefilled EY01/EY04 pinyin values")

    for item_id, record in diff.items():
        owner = owners_by_item[item_id]
        require(owner["row"].get("pinyin", "") == "", f"FA target ceased to be blank: {item_id}")
        owner["row"]["pinyin"] = record["row"]["pinyin_after"]
        owner["pinyin_state"] = "FA blank-field supplement; limited readings remain attached"
        owner["pinyin_source_path"] = rel(diff_path)
        owner["pinyin_source_line"] = record["line"]
        owner["pinyin_source_file_sha256"] = sha_file(diff_path)
        owner["pinyin_source_row_sha256"] = record["sha256"]
        owner["pinyin_source_output_lock_sha256"] = input_lock_hash("FA")
        owner["pinyin_evidence_record_path"] = rel(evidence_path)
        owner["pinyin_evidence_record_line"] = record["evidence"][1]
        owner["pinyin_evidence_record_sha256"] = record["evidence"][2]

    expected_limited = {
        "NOM-001598": "wu dong chan",
        "NOM-001913": "ca gu",
        "NOM-002050": "pu nan zi",
        "NOM-002869": "4876",
    }
    for item_id, value in expected_limited.items():
        require(owners_by_item[item_id]["row"]["pinyin"] == value, f"FA limited value changed: {item_id}")
    for item_id, value in original_nonempty.items():
        require(owners_by_item[item_id]["row"]["pinyin"] == value, f"Prefilled pinyin changed: {item_id}")
    return diff, original_nonempty


def allocate_ids(owners: list[dict]) -> tuple[dict[str, str], dict]:
    entity_rows, _, _ = read_tsv(BASE / "termbase/entities.tsv")
    term_rows, _, _ = read_tsv(BASE / "termbase/terms.tsv")
    entity_numbers = [int(r["entity_id"].removeprefix("ENT-")) for r in entity_rows]
    term_numbers = [int(r["term_id"].removeprefix("TERM-")) for r in term_rows]
    max_ent, max_term = max(entity_numbers), max(term_numbers)
    require(max_ent == 1011 and max_term == 1309, "Actual base max IDs differ from the locked candidate")

    eligible = [o for o in owners if o["table"] in {"entities", "terms"} and o["category"]]
    held = [o for o in owners if not o["category"]]
    require(len(eligible) == 1232 and len(held) == 4, "Unexpected category proposal/hold count")
    require(all(o["table"] in {"entities", "terms"} for o in owners), "Owner table route missing")
    ids = {}
    ent_order = sorted((o for o in eligible if o["table"] == "entities"), key=lambda o: int(o["item_id"].split("-")[1]))
    term_order = sorted((o for o in eligible if o["table"] == "terms"), key=lambda o: int(o["item_id"].split("-")[1]))
    for index, owner in enumerate(ent_order, start=max_ent + 1):
        ids[owner["item_id"]] = f"ENT-{index:04d}"
    for index, owner in enumerate(term_order, start=max_term + 1):
        ids[owner["item_id"]] = f"TERM-{index:04d}"
    require(len(set(ids.values())) == len(ids), "Allocated owner ID collision")
    require(set(ids) == {o["item_id"] for o in eligible}, "Allocation missed eligible owner rows")
    expected_ranges = {
        "entities": [ids[o["item_id"]] for o in ent_order],
        "terms": [ids[o["item_id"]] for o in term_order],
    }
    require(len(ent_order) == 546 and len(term_order) == 686, "Unexpected table allocation totals")
    return ids, {
        "base_max_ent": max_ent,
        "base_max_term": max_term,
        "entities_count": len(ent_order),
        "terms_count": len(term_order),
        "entities_first": expected_ranges["entities"][0],
        "entities_last": expected_ranges["entities"][-1],
        "terms_first": expected_ranges["terms"][0],
        "terms_last": expected_ranges["terms"][-1],
    }


def tsv_encode(value: str) -> bytes:
    output = io.StringIO(newline="")
    csv.writer(output, delimiter="\t", lineterminator="").writerow([value])
    return output.getvalue().encode("utf-8")


def field_spans(line: bytes) -> list[tuple[int, int]]:
    body = line.rstrip(b"\r\n")
    spans = []
    start = 0
    quoted = False
    index = 0
    while index < len(body):
        byte = body[index]
        if byte == 0x22:
            if quoted and index + 1 < len(body) and body[index + 1] == 0x22:
                index += 2
                continue
            quoted = not quoted
        elif byte == 0x09 and not quoted:
            spans.append((start, index))
            start = index + 1
        index += 1
    spans.append((start, len(body)))
    require(not quoted, "Malformed quoted TSV cell")
    return spans


def replace_tsv_cell(line: bytes, column_index: int, value: str) -> bytes:
    ending = line[len(line.rstrip(b"\r\n")):]
    body = line[:len(line.rstrip(b"\r\n"))]
    spans = field_spans(body)
    require(column_index < len(spans), "TSV column index out of range")
    start, end = spans[column_index]
    return body[:start] + tsv_encode(value) + body[end:] + ending


def patch_tsv(path: Path, key_field: str, updates: dict[str, dict[str, str]]) -> int:
    rows, headers, raw_lines = read_tsv(path)
    require(key_field in headers, f"Missing key {key_field} in {rel(path)}")
    column_indices = {h: i for i, h in enumerate(headers)}
    found = set()
    output = [raw_lines[0]]
    for idx, row in enumerate(rows):
        raw_line = raw_lines[idx + 1]
        key = row[key_field]
        changes = updates.get(key)
        if changes:
            found.add(key)
            for field, value in changes.items():
                require(field in column_indices, f"Missing field {field} in {rel(path)}")
                raw_line = replace_tsv_cell(raw_line, column_indices[field], value)
        output.append(raw_line)
    require(found == set(updates), f"TSV update keys not found in {rel(path)}: {sorted(set(updates)-found)[:8]}")
    path.write_bytes(b"".join(output))
    return len(found)


def append_tsv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    _, headers, _ = read_tsv(path)
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=headers, delimiter="\t", lineterminator="\n",
                            extrasaction="raise", restval="")
    for row in rows:
        writer.writerow({h: row.get(h, "") for h in headers})
    data = path.read_bytes()
    if data and not data.endswith((b"\n", b"\r")):
        data += b"\n"
    path.write_bytes(data + output.getvalue().encode("utf-8"))


def write_tsv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=headers, delimiter="\t", lineterminator="\n",
                            extrasaction="raise", restval="")
    writer.writeheader()
    for row in rows:
        writer.writerow({h: row.get(h, "") for h in headers})
    path.write_bytes(output.getvalue().encode("utf-8"))


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
            handle.write("\n")


def replace_root_json_string(raw_line: bytes, field: str, value: str) -> bytes:
    ending = raw_line[len(raw_line.rstrip(b"\r\n")):]
    text = raw_line[:len(raw_line.rstrip(b"\r\n"))].decode("utf-8")
    decoder = json.JSONDecoder()
    pos = 1
    while pos < len(text):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text) or text[pos] == "}":
            break
        key, key_end = decoder.raw_decode(text, pos)
        pos = key_end
        while pos < len(text) and text[pos].isspace():
            pos += 1
        require(pos < len(text) and text[pos] == ":", "Malformed JSON object")
        pos += 1
        while pos < len(text) and text[pos].isspace():
            pos += 1
        value_start = pos
        old_value, value_end = decoder.raw_decode(text, pos)
        if key == field:
            require(old_value == "", f"Existing top-level {field} is nonblank")
            replacement = json.dumps(value, ensure_ascii=False)
            return (text[:value_start] + replacement + text[value_end:]).encode("utf-8") + ending
        pos = value_end
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos < len(text) and text[pos] == ",":
            pos += 1
    raise CandidateError(f"Top-level JSON key not found: {field}")


def patch_selection_jsonl(path: Path, id_map: dict[str, str]) -> int:
    updated = 0
    output = []
    with path.open("rb") as handle:
        for raw in handle:
            if not raw.strip():
                output.append(raw)
                continue
            row = json.loads(raw.decode("utf-8-sig"))
            item_id = row.get("item_id")
            if item_id in id_map and id_map[item_id]:
                require(row.get("standard_owner_id", "") == "", f"Selection owner already set: {item_id}")
                output.append(replace_root_json_string(raw, "standard_owner_id", id_map[item_id]))
                updated += 1
            else:
                output.append(raw)
    path.write_bytes(b"".join(output))
    return updated


def preserve_parent_file(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def copy_source_inputs(candidate: Path) -> list[dict]:
    target = candidate / "materialization/owner-preparation-sources"
    copied = []
    for source_rel, dest_name in SOURCE_COPIES:
        src = REPO / "build/cli-construction" / source_rel
        # The source table entries above omit only the shared build/cli-construction prefix.
        require(src.is_file(), f"Missing frozen source input: {source_rel}")
        digest = sha_file(src)
        dest = target / dest_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        require(sha_file(dest) == digest, f"Copied source input differs: {dest_name}")
        copied.append({"source": rel(src), "destination": dest.relative_to(candidate).as_posix(),
                       "bytes": src.stat().st_size, "sha256": digest})

    for source_name, destination in (
        ("association-screen-report.md", "materialization/producer-row-association-screen/association-screen-report.md"),
        ("shared-producer-row-groups.jsonl", "materialization/producer-row-association-screen/shared-producer-row-groups.jsonl"),
    ):
        src = EZ_BUILD / source_name
        dest = candidate / destination
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        require(sha_file(dest) == EXPECTED["EZ report" if source_name.endswith(".md") else "EZ groups"],
                f"EZ screen copy differs: {source_name}")
        copied.append({"source": rel(src), "destination": destination, "bytes": src.stat().st_size,
                       "sha256": sha_file(src)})
    return copied


def make_english_holds(owners: list[dict], hold_sources: dict[str, dict]) -> list[dict]:
    result = []
    for item_id in sorted(hold_sources, key=lambda x: int(x.split("-")[1])):
        owner = next(o for o in owners if o["item_id"] == item_id)
        selection = SELECTIONS[item_id]
        result.append({
            "item_id": item_id,
            "field": "en_preferred",
            "source_package": hold_sources[item_id]["package"],
            "current_EX_english_main": selection["english_main"],
            "prepared_en_preferred": "",
            "disposition": "held for true literary P; no value copied from EX into the blank owner field",
            "source_record": hold_sources[item_id],
            "local_owner_key": owner["local_owner_key"],
            "local_owner_table": owner["table"],
            "local_owner_category": owner["category"],
        })
    require(len(result) == 24 and {r["item_id"] for r in result} == EXPECTED_EN_HOLDS,
            "Combined English hold list is incomplete")
    return result


def make_owner_map(owners: list[dict], id_map: dict[str, str]) -> list[dict[str, str]]:
    result = []
    for owner in sorted(owners, key=lambda o: (o["package"], int(o["item_id"].split("-")[1]))):
        item_id = owner["item_id"]
        candidate_id = id_map.get(item_id, "")
        state = "provisional candidate ID; pending final P and M2 version binding" if candidate_id else \
                "category interface held; no standard ID allocated"
        if owner["english_hold"]:
            en_state = "held blank; exact EX and inherited values are attached in owner-english-field-holds.jsonl"
        else:
            en_state = "exact prepared value carried; no English selection"
        row = owner["row"]
        result.append({
            "local_owner_key": owner["local_owner_key"],
            "item_id": item_id,
            "package": owner["selection_package"],
            "source_package": owner["package"],
            "owner_table": owner["table"],
            "category_candidate": owner["category"],
            "candidate_standard_id": candidate_id,
            "allocation_state": state,
            "en_preferred_candidate": row.get("en_preferred", ""),
            "english_field_state": en_state,
            "pinyin_candidate": row.get("pinyin", ""),
            "pinyin_state": owner["pinyin_state"],
            "local_source_path": owner["local_source_path"],
            "local_source_line": str(owner["local_source_line"]),
            "local_source_file_sha256": owner["local_source_file_sha256"],
            "local_source_row_sha256": owner["local_source_row_sha256"],
            "companion_source_path": owner["companion_source_path"],
            "companion_source_line": str(owner["companion_source_line"]),
            "companion_source_file_sha256": owner["companion_source_file_sha256"],
            "companion_source_row_sha256": owner["companion_source_row_sha256"],
            "source_package_output_lock_sha256": owner["source_package_output_lock_sha256"],
            "item_source_lock_ref": owner["item_source_lock_ref"],
            "evidence_record_path": owner["evidence_record_path"],
            "evidence_record_line": str(owner["evidence_record_line"]),
            "evidence_record_sha256": owner["evidence_record_sha256"],
            "pinyin_source_path": owner["pinyin_source_path"],
            "pinyin_source_line": str(owner["pinyin_source_line"]),
            "pinyin_source_file_sha256": owner["pinyin_source_file_sha256"],
            "pinyin_source_row_sha256": owner["pinyin_source_row_sha256"],
            "pinyin_source_output_lock_sha256": owner["pinyin_source_output_lock_sha256"],
            "pinyin_evidence_record_path": owner["pinyin_evidence_record_path"],
            "pinyin_evidence_record_line": str(owner["pinyin_evidence_record_line"]),
            "pinyin_evidence_record_sha256": owner["pinyin_evidence_record_sha256"],
        })
    return result


def append_owner_tables(candidate: Path, owners: list[dict], id_map: dict[str, str]) -> dict:
    assigned = [o for o in owners if id_map.get(o["item_id"])]
    by_table = {
        "entities": sorted((o for o in assigned if o["table"] == "entities"), key=lambda o: int(id_map[o["item_id"]].split("-")[1])),
        "terms": sorted((o for o in assigned if o["table"] == "terms"), key=lambda o: int(id_map[o["item_id"]].split("-")[1])),
    }
    counts = {}
    for table, filename, id_column in (
        ("entities", "termbase/entities.tsv", "entity_id"),
        ("terms", "termbase/terms.tsv", "term_id"),
    ):
        path = candidate / filename
        _, headers, _ = read_tsv(path)
        new_rows = []
        for owner in by_table[table]:
            row = dict(owner["row"])
            require(row.get(id_column, "") == "", f"Local owner row already has a standard ID: {owner['item_id']}")
            row[id_column] = id_map[owner["item_id"]]
            require(row.get("status") == "provisional", f"New owner must remain provisional: {owner['item_id']}")
            require(row.get("category", "") == owner["category"], f"Category changed during ID allocation: {owner['item_id']}")
            require(set(row) == set(headers), f"Candidate row schema mismatch for {owner['item_id']}: {table}")
            new_rows.append(row)
        append_tsv(path, new_rows)
        counts[table] = len(new_rows)
    return counts


def add_ey03_field_deltas(candidate: Path) -> dict:
    deltas_path = source_path("EY03", "existing-term-field-deltas.tsv")
    deltas, _, _ = read_tsv(deltas_path)
    require(len(deltas) == 652, f"Expected 652 EY03 existing TERM field deltas, got {len(deltas)}")
    counts = Counter(row["field"] for row in deltas)
    require(counts == Counter({"pinyin": 520, "category": 132}), f"Unexpected EY03 delta counts: {counts}")
    term_path = candidate / "termbase/terms.tsv"
    base_terms, _, _ = read_tsv(BASE / "termbase/terms.tsv")
    base_by_id = {row["term_id"]: row for row in base_terms}
    updates: dict[str, dict[str, str]] = {}
    before_after = {}
    for delta in deltas:
        term_id, field = delta["term_id"], delta["field"]
        require(term_id in base_by_id, f"EY03 delta term missing from base: {term_id}")
        require(field in {"pinyin", "category"}, f"Unexpected existing field delta: {field}")
        base_value = base_by_id[term_id][field]
        require(base_value == delta["before"], f"EY03 before-value mismatch for {term_id}.{field}")
        draft_value = delta["after_draft"]
        updates.setdefault(term_id, {})[field] = draft_value
        before_after[(term_id, field)] = draft_value
    patched = patch_tsv(term_path, "term_id", updates)
    require(patched == len(updates), "Not all existing TERM rows were patched")
    updated_terms, _, _ = read_tsv(term_path)
    updated_by_id = {row["term_id"]: row for row in updated_terms}
    for (term_id, field), value in before_after.items():
        require(updated_by_id[term_id][field] == value, f"EY03 after-value mismatch for {term_id}.{field}")
        require(updated_by_id[term_id]["status"] == base_by_id[term_id]["status"],
                f"Existing TERM status changed: {term_id}")
    return {"rows": len(updates), "field_deltas": len(deltas), "by_field": dict(counts)}


def patch_existing_term_pending(candidate: Path) -> None:
    material = candidate / "materialization"
    old_holds = material / "owner-category-holds.tsv"
    old_pending = material / "pending-term-fields.tsv"
    parent = material / "parent-field-states"
    preserve_parent_file(old_holds, parent / "owner-category-holds.tsv")
    preserve_parent_file(old_pending, parent / "pending-term-fields.tsv")

    pending, headers, _ = read_tsv(old_pending)
    remain = [row for row in pending if row["item_id"] == "NOM-003284" and row["term_id"] == "TERM-1284"]
    require(len(remain) == 1, "TERM-1284 pinyin hold missing")
    write_tsv(old_pending, headers, remain)

    _, category_headers, _ = read_tsv(old_holds)
    write_tsv(old_holds, category_headers, [])


def make_local_id_map(candidate: Path, owners: list[dict], id_map: dict[str, str]) -> int:
    path = candidate / "materialization/local-to-standard-id-map.tsv"
    rows, headers, _ = read_tsv(path)
    by_key = {}
    for row in rows:
        key_value = row["local_key"]
        if not key_value.strip():
            continue
        require(key_value not in by_key, f"Base local-to-standard-id map has duplicate nonblank key: {key_value}")
        by_key[key_value] = row
    target_keys = {owner["local_owner_key"] for owner in owners}
    existing_target = target_keys & set(by_key)
    require(len(existing_target) == 85, f"Expected only EY03's 85 unresolved local map entries; got {len(existing_target)}")
    updates = {}
    append_rows = []
    owners_by_key = {o["local_owner_key"]: o for o in owners}
    for owner in owners:
        key, item_id = owner["local_owner_key"], owner["item_id"]
        candidate_id = id_map.get(item_id, "")
        local_type = ("entity-owner-candidate" if owner["table"] == "entities" else "term-owner-candidate") \
            if candidate_id else "owner-category unresolved"
        disposition = ("candidate ID only; provisional; pending final P and M2 version binding" if candidate_id
                       else "retain exact local draft; category interface unresolved; no standard ID allocated")
        new_values = {
            "key_type": local_type,
            "item_id": item_id,
            "standard_id": candidate_id,
            "package": owner["selection_package"],
            "english_value": "" if owner["english_hold"] else owner["row"].get("en_preferred", ""),
            "disposition": disposition,
            "source_route": f"{owner['local_source_path']}:{owner['local_source_line']}",
        }
        if key in by_key:
            old = by_key[key]
            require(old["item_id"] == item_id, f"Existing local key points to another item: {key}")
            require(old["key_type"] == "owner-table/category unresolved", f"Unexpected pre-existing owner mapping: {key}")
            require(old["standard_id"] == "", f"Existing local owner map already has an ID: {key}")
            updates[key] = new_values
        else:
            append_rows.append({"local_key": key, **new_values})
    patched = patch_tsv(path, "local_key", updates)
    require(patched == 85, "Expected 85 existing owner-map routes to be upgraded")
    append_tsv(path, append_rows)
    return len(append_rows)


def make_owner_projection(candidate: Path, owners: list[dict], id_map: dict[str, str]) -> tuple[int, int]:
    path = candidate / "materialization/item-owner-projection-after.tsv"
    rows, headers, _ = read_tsv(path)
    by_item = {row["item_id"]: row for row in rows}
    require(len(by_item) == len(rows), "Base owner projection has duplicate item IDs")
    owners_by_item = {owner["item_id"]: owner for owner in owners}
    existing_target = set(owners_by_item) & set(by_item)
    require(len(existing_target) == 85, f"Expected 85 inherited EY03 owner projections; got {len(existing_target)}")
    items, _, _ = read_tsv(candidate / "nomenclature/items.tsv")
    item_rows = {row["item_id"]: row for row in items}
    updates, append_rows = {}, []
    for owner in owners:
        item_id = owner["item_id"]
        candidate_id = id_map.get(item_id, "")
        old_item = item_rows.get(item_id, {})
        canonical = old_item.get("canonical_owner_id", "")
        require(canonical == "", f"Local owner target already has a canonical accepted owner: {item_id}")
        row = {
            "item_id": item_id,
            "package": owner["selection_package"],
            "local_or_existing_owner_ref": owner["local_owner_key"],
            "owner_table": owner["table"],
            "owner_category": owner["category"],
            "current_canonical_owner_id": canonical,
            "candidate_standard_owner_id": candidate_id,
            "selected_english_after": "" if owner["english_hold"] else owner["row"].get("en_preferred", ""),
            "projection_state": "provisional local owner candidate; not accepted; final P and M2 version binding pending"
                               if candidate_id else "category interface held; no candidate standard ID",
            "source_locator": SELECTIONS[item_id].get("selection_locator", ""),
            "effective_A_path": SELECTIONS[item_id].get("effective_A_path", ""),
            "effective_A_sha256": SELECTIONS[item_id].get("effective_A_sha256", ""),
        }
        if item_id in by_item:
            old = by_item[item_id]
            require(old["candidate_standard_owner_id"] == "", f"Existing candidate owner projection already populated: {item_id}")
            require(old["current_canonical_owner_id"] == "", f"Existing canonical owner found: {item_id}")
            require(old["local_or_existing_owner_ref"] == owner["local_owner_key"],
                    f"Existing projection local key mismatch for {item_id}")
            updates[item_id] = {
                "owner_table": row["owner_table"],
                "owner_category": row["owner_category"],
                "candidate_standard_owner_id": row["candidate_standard_owner_id"],
                "selected_english_after": row["selected_english_after"],
                "projection_state": row["projection_state"],
            }
        else:
            append_rows.append(row)
    patched = patch_tsv(path, "item_id", updates)
    require(patched == 85, "Expected 85 existing owner projections to be updated")
    append_tsv(path, append_rows)
    return patched, len(append_rows)


def patch_main_selection_owner_ids(candidate: Path, id_map: dict[str, str]) -> int:
    assigned = {k: v for k, v in id_map.items() if v}
    path = candidate / "nomenclature/english-main-selections.tsv"
    rows, _, _ = read_tsv(path)
    by_id = {r["item_id"]: r for r in rows}
    require(set(id_map) <= set(by_id), "Owner item missing from main selections")
    updates = {}
    for item_id, candidate_id in id_map.items():
        require(by_id[item_id]["standard_owner_id"] == "", f"Base main selection owner already set: {item_id}")
        if candidate_id:
            updates[item_id] = {"standard_owner_id": candidate_id}
    patched = patch_tsv(path, "item_id", updates)
    count1 = patch_selection_jsonl(candidate / "materialization/english-main-selections.jsonl", id_map)
    count2 = patch_selection_jsonl(candidate / "materialization/english-main-selections-with-source-payloads.jsonl", id_map)
    require(patched == 1232 and count1 == 1232 and count2 == 1232,
            f"Expected 1232 main owner links in all three current selection surfaces: {patched}/{count1}/{count2}")
    return patched


def apply_allocation(candidate: Path, owners: list[dict], id_map: dict[str, str],
                     fa_diff: dict, original_nonempty: dict, term_delta_summary: dict,
                     allocation_summary: dict, en_hold_sources: dict) -> dict:
    parent_manifest = candidate / "manifest.json"
    parent_lock = candidate / "output-locks.json"
    preserve_parent_file(parent_manifest, candidate / "materialization/parent-manifest.json")
    preserve_parent_file(parent_lock, candidate / "materialization/parent-candidate-output-locks.json")

    # Retain the older candidate field state before replacing its active missing-field lists.
    patch_existing_term_pending(candidate)
    table_counts = append_owner_tables(candidate, owners, id_map)
    local_new = make_local_id_map(candidate, owners, id_map)
    projection_counts = make_owner_projection(candidate, owners, id_map)
    selection_count = patch_main_selection_owner_ids(candidate, id_map)

    # Preserve the raw, item-specific held value and its existing P/A route beside each blank draft field.
    id_map_rows = make_owner_map(owners, id_map)
    write_tsv(candidate / "materialization/owner-id-map.tsv", list(id_map_rows[0].keys()), id_map_rows)
    unallocated = []
    for owner in sorted((o for o in owners if not id_map.get(o["item_id"])), key=lambda o: int(o["item_id"].split("-")[1])):
        unallocated.append({
            "item_id": owner["item_id"],
            "local_owner_key": owner["local_owner_key"],
            "owner_table": owner["table"],
            "category_candidate": owner["category"],
            "candidate_standard_id": "",
            "allocation_state": "category unresolved; no table ID allocated",
            "prepared_row": owner["row"],
            "english_field_hold": owner["english_hold"],
            "local_source_path": owner["local_source_path"],
            "local_source_line": owner["local_source_line"],
            "local_source_file_sha256": owner["local_source_file_sha256"],
            "local_source_row_sha256": owner["local_source_row_sha256"],
            "source_package_output_lock_sha256": owner["source_package_output_lock_sha256"],
            "evidence_record_path": owner["evidence_record_path"],
            "evidence_record_line": owner["evidence_record_line"],
            "evidence_record_sha256": owner["evidence_record_sha256"],
            "item_source_lock_ref": owner["item_source_lock_ref"],
        })
    require(len(unallocated) == 4, "Expected four category interface holds")
    write_jsonl(candidate / "materialization/unallocated-owner-drafts.jsonl", unallocated)

    en_holds = make_english_holds(owners, en_hold_sources)
    write_jsonl(candidate / "materialization/owner-english-field-holds.jsonl", en_holds)

    # Keep the exact input 652-field proposal available; the live TERM rows now carry those provisional values.
    source_deltas = source_path("EY03", "existing-term-field-deltas.tsv")
    preserve_parent_file(source_deltas, candidate / "materialization/owner-existing-term-field-deltas.tsv")
    source_term_drafts = source_path("EY03", "existing-term-field-drafts.tsv")
    preserve_parent_file(source_term_drafts, candidate / "materialization/owner-existing-term-field-drafts.tsv")

    source_copy_records = copy_source_inputs(candidate)

    manifest = read_json(parent_manifest)
    manifest["owner_preparation_combination"] = {
        "status": "single provisional combination candidate; not accepted or formally written",
        "parent_candidate_output_lock_sha256": EXPECTED["EX candidate lock"],
        "owner_scope_rows": 1236,
        "unique_item_ids": 1236,
        "allocated_provisional_owner_ids": 1232,
        "unallocated_category_interfaces": 4,
        "entity_rows_added": table_counts["entities"],
        "term_rows_added": table_counts["terms"],
        "entity_id_range": f"{allocation_summary['entities_first']} through {allocation_summary['entities_last']}",
        "term_id_range": f"{allocation_summary['terms_first']} through {allocation_summary['terms_last']}",
        "entity_base_max_read_from_locked_table": allocation_summary["base_max_ent"],
        "term_base_max_read_from_locked_table": allocation_summary["base_max_term"],
        "new_owner_rows_status": "provisional",
        "English_field_holds": 24,
        "pinyin_supplements": len(fa_diff),
        "pinyin_prefilled_values_unchanged": len(original_nonempty),
        "existing_term_field_deltas": term_delta_summary,
        "fixed_TERM_mapping": "TERM-0789 through TERM-1309 retained",
        "fixed_REND_mapping": "REND-004349 through REND-006969 retained",
        "reserved_new_organization_items": "NOM-003359 through NOM-003395 retain local owner carriers only; no Chinese items.tsv rows created",
        "current_M2_binding": "pending; no future digest or summary filled",
        "selection_owner_links_updated": selection_count,
        "owner_projection_rows_updated": projection_counts[0],
        "owner_projection_rows_added": projection_counts[1],
        "local_to_standard_owner_map_rows_added": local_new,
        "source_copies": [r["destination"] for r in source_copy_records],
        "grouped_producer_row_association_screen": {
            "report": "materialization/producer-row-association-screen/association-screen-report.md",
            "groups": "materialization/producer-row-association-screen/shared-producer-row-groups.jsonl",
            "objects": 20,
            "English_values_changed": 0,
            "disposition": "attached verbatim for true P; row occurrence is not treated as object association",
        },
        "non_acceptance": [
            "No literary P confirmation, C, adjudication, formal acceptance, standard write, receipt, or m3-assemble was performed.",
            "No new English selection, external research, owner reuse, category inference, or status approval was made.",
            "Current M2 successor remains pending independent acceptance; no future summary was filled.",
        ],
    }
    write_json(parent_manifest, manifest)

    return {
        "table_counts": table_counts,
        "local_map_rows_added": local_new,
        "projection_rows_updated": projection_counts[0],
        "projection_rows_added": projection_counts[1],
        "selection_owner_links": selection_count,
        "unallocated": len(unallocated),
        "english_holds": len(en_holds),
        "source_copies": source_copy_records,
    }


def build_owner_mapping_file(candidate: Path, owners: list[dict], id_map: dict[str, str]) -> None:
    # Table append has already used these IDs. This map is the row-level allocation/source lock.
    records = make_owner_map(owners, id_map)
    write_tsv(candidate / "materialization/owner-id-map.tsv", list(records[0].keys()), records)


def validate_candidate(candidate: Path, owners: list[dict], id_map: dict[str, str],
                       fa_diff: dict, original_nonempty: dict, term_delta_summary: dict,
                       en_hold_sources: dict) -> dict:
    target = {o["item_id"]: o for o in owners}
    # Stable ID ranges, one-to-one mappings, and the four undecided category interfaces.
    require(len(id_map) == 1232 and len(set(id_map.values())) == 1232, "Owner IDs are not unique")
    require({o["item_id"] for o in owners} - set(id_map) == {"NOM-000929", "NOM-001934", "NOM-002134", "NOM-002989"},
            "Unexpected unallocated owner scope")

    base_entities, _, _ = read_tsv(BASE / "termbase/entities.tsv")
    out_entities, _, _ = read_tsv(candidate / "termbase/entities.tsv")
    base_terms, _, _ = read_tsv(BASE / "termbase/terms.tsv")
    out_terms, _, _ = read_tsv(candidate / "termbase/terms.tsv")
    require(len(out_entities) == len(base_entities) + 546, "Entity table row count mismatch")
    require(len(out_terms) == len(base_terms) + 686, "Term table row count mismatch")
    old_ent_ids = {r["entity_id"] for r in base_entities}
    old_term_ids = {r["term_id"] for r in base_terms}
    require(old_ent_ids <= {r["entity_id"] for r in out_entities}, "Existing ENT rows were removed")
    require(old_term_ids <= {r["term_id"] for r in out_terms}, "Existing TERM rows were removed")
    require(len({r["entity_id"] for r in out_entities}) == len(out_entities), "Duplicate ENT IDs")
    require(len({r["term_id"] for r in out_terms}) == len(out_terms), "Duplicate TERM IDs")

    out_ent_by_id = {r["entity_id"]: r for r in out_entities}
    out_term_by_id = {r["term_id"]: r for r in out_terms}
    for owner in owners:
        candidate_id = id_map.get(owner["item_id"], "")
        if not candidate_id:
            continue
        row = (out_ent_by_id if owner["table"] == "entities" else out_term_by_id)[candidate_id]
        expected_row = dict(owner["row"])
        expected_row["entity_id" if owner["table"] == "entities" else "term_id"] = candidate_id
        require(row == {k: expected_row.get(k, "") for k in row},
                f"Output owner row differs from exact local candidate: {owner['item_id']}")
        require(row["status"] == "provisional", f"Owner status was promoted: {owner['item_id']}")
    require(max(int(r["entity_id"].split("-")[1]) for r in out_entities) == 1557, "Unexpected max ENT candidate ID")
    require(max(int(r["term_id"].split("-")[1]) for r in out_terms) == 1995, "Unexpected max TERM candidate ID")

    # Fixed 521 TERM associations survive; only their proposed pinyin/category fields change.
    base_term_by_id = {r["term_id"]: r for r in base_terms}
    output_term_by_id = {r["term_id"]: r for r in out_terms}
    delta_rows, _, _ = read_tsv(source_path("EY03", "existing-term-field-deltas.tsv"))
    expected_delta = {(r["term_id"], r["field"]): r for r in delta_rows}
    for term_id, old in base_term_by_id.items():
        new = output_term_by_id[term_id]
        for field in old:
            if (term_id, field) in expected_delta:
                require(new[field] == expected_delta[(term_id, field)]["after_draft"],
                        f"TERM field delta mismatch: {term_id}.{field}")
            else:
                require(new[field] == old[field], f"Unlisted existing TERM field changed: {term_id}.{field}")
    require(term_delta_summary["field_deltas"] == 652, "Existing TERM delta count mismatch")

    base_owner_map, _, _ = read_tsv(BASE / "materialization/local-to-standard-id-map.tsv")
    output_owner_map, _, _ = read_tsv(candidate / "materialization/local-to-standard-id-map.tsv")
    fixed_term_ids = {f"TERM-{n:04d}" for n in range(789, 1310)}
    base_fixed_terms = {r["local_key"]: r for r in base_owner_map
                        if r["key_type"] == "term-owner-candidate" and r["standard_id"] in fixed_term_ids}
    output_fixed_terms = {r["local_key"]: r for r in output_owner_map
                          if r["key_type"] == "term-owner-candidate" and r["standard_id"] in fixed_term_ids}
    require(len(base_fixed_terms) == 521 and output_fixed_terms == base_fixed_terms,
            "Fixed TERM-0789—1309 local/item/ID mappings changed")

    # Exact selection strings and existing raw source payloads stay intact; only candidate owner links change.
    out_selections, _, _ = read_tsv(candidate / "nomenclature/english-main-selections.tsv")
    out_sel = {r["item_id"]: r for r in out_selections}
    base_selections, _, _ = read_tsv(BASE / "nomenclature/english-main-selections.tsv")
    for old in base_selections:
        new = out_sel[old["item_id"]]
        require(new["english_main"] == old["english_main"], f"English main changed: {old['item_id']}")
        require(new["rendering_id"] == old["rendering_id"], f"REND selection changed: {old['item_id']}")
        require(new["standard_owner_id"] == id_map.get(old["item_id"], old["standard_owner_id"]),
                f"Selection owner ID mismatch: {old['item_id']}")

    for filename in ("materialization/english-main-selections.jsonl",
                     "materialization/english-main-selections-with-source-payloads.jsonl"):
        base_rows = indexed_jsonl(BASE / filename)
        out_rows = indexed_jsonl(candidate / filename)
        for item_id, (old, _, _) in base_rows.items():
            new, _, _ = out_rows[item_id]
            expected = id_map.get(item_id, "")
            if expected:
                old = dict(old)
                old["standard_owner_id"] = expected
            require(new == old, f"Unexpected JSON selection payload edit: {filename} {item_id}")

    # The existing English holds remain blank in their owner rows, while current EX strings remain in selection tables.
    require(set(en_hold_sources) == EXPECTED_EN_HOLDS, "Hold list changed")
    owners_by_item = target
    for item_id in EXPECTED_EN_HOLDS:
        require(owners_by_item[item_id]["row"].get("en_preferred", "") == "",
                f"Held en_preferred was filled: {item_id}")
    for owner in owners:
        if not owner["english_hold"]:
            require(owner["row"].get("en_preferred", "") == SELECTIONS[owner["item_id"]]["english_main"],
                    f"Non-held main value changed: {owner['item_id']}")

    # FA applies only the 626 original blanks; the 126 prefilled values and special limits are preserved.
    for item_id, record in fa_diff.items():
        require(target[item_id]["row"]["pinyin"] == record["row"]["pinyin_after"], f"FA value missing: {item_id}")
        require(record["row"]["pinyin_before"] == "", f"FA before value is nonblank: {item_id}")
    for item_id, value in original_nonempty.items():
        require(target[item_id]["row"]["pinyin"] == value, f"Prefilled pinyin changed: {item_id}")

    # Core source evidence, old IDs, aliases/variants, and the EX 357 current-field repairs stay byte-identical.
    preserved = [
        "nomenclature/items.tsv", "nomenclature/rendering-candidates.tsv", "nomenclature/forms.tsv",
        "termbase/aliases.tsv", "termbase/term-variants.tsv", "termbase/relations.tsv",
        "termbase/term-status-representation-proposal.tsv",
        "materialization/actual-use-payloads.jsonl",
        "materialization/english-main-selection-deltas.jsonl",
        "materialization/conditional-forms-and-local-limits.jsonl",
        "materialization/current-version-binding-pending.json",
        "materialization/source-representation-hold.jsonl",
        "packages/0079/effective-items-after-combination.jsonl",
        "packages/0079/effective-ap-projections-after-combination.jsonl",
        "packages/0079/actual-use-after-combination.jsonl",
    ]
    for relative in preserved:
        require(sha_file(BASE / relative) == sha_file(candidate / relative), f"Protected base artifact changed: {relative}")

    # Every original locked file outside the explicit editable table surfaces remains byte-identical.
    base_lock = read_json(candidate / "materialization/parent-candidate-output-locks.json")
    changed_allowed = {
        "manifest.json",
        "nomenclature/english-main-selections.tsv",
        "termbase/entities.tsv",
        "termbase/terms.tsv",
        "materialization/english-main-selections.jsonl",
        "materialization/english-main-selections-with-source-payloads.jsonl",
        "materialization/local-to-standard-id-map.tsv",
        "materialization/item-owner-projection-after.tsv",
        "materialization/owner-category-holds.tsv",
        "materialization/pending-term-fields.tsv",
    }
    for record in base_lock["files"]:
        relative = record["path"]
        if relative in changed_allowed:
            continue
        require(sha_file(BASE / relative) == sha_file(candidate / relative),
                f"Locked base file changed outside allowed current fields: {relative}")

    # Preserve the 37 reserved NOM IDs as local carriers only; do not create Chinese item records.
    base_items = (BASE / "nomenclature/items.tsv").read_bytes()
    out_items = (candidate / "nomenclature/items.tsv").read_bytes()
    require(base_items == out_items, "Chinese items table changed")
    out_item_ids = {r["item_id"] for r in read_tsv(candidate / "nomenclature/items.tsv")[0]}
    for item_id in (f"NOM-{n:06d}" for n in range(3359, 3396)):
        require(item_id in SELECTIONS, f"Reserved NOM selection missing: {item_id}")
        require(item_id not in out_item_ids,
                f"Reserved NOM received a Chinese item row: {item_id}")

    # REND candidates and their 2,621 fixed mappings are never reallocated here.
    base_render_map, _, _ = read_tsv(BASE / "materialization/rendering-id-allocation.tsv")
    out_render_map, _, _ = read_tsv(candidate / "materialization/rendering-id-allocation.tsv")
    require(base_render_map == out_render_map, "Fixed REND allocation changed")
    for path in ("termbase/aliases.tsv", "termbase/term-variants.tsv"):
        require((BASE / path).read_bytes() == (candidate / path).read_bytes(), f"Alias/variant history changed: {path}")

    owner_map_rows, _, _ = read_tsv(candidate / "materialization/owner-id-map.tsv")
    require(len(owner_map_rows) == 1236, "Owner ID map row count mismatch")
    require(len({r["local_owner_key"] for r in owner_map_rows}) == 1236, "Duplicate local owner keys in map")
    hold_rows = [r for r in owner_map_rows if not r["candidate_standard_id"]]
    require({r["item_id"] for r in hold_rows} == {"NOM-000929", "NOM-001934", "NOM-002134", "NOM-002989"},
            "Unallocated owner map differs from the four held category interfaces")
    return {
        "owner_rows": len(owners),
        "allocated_ids": len(id_map),
        "entity_rows": 546,
        "term_rows": 686,
        "english_holds": 24,
        "category_holds": 4,
        "FA_pinyin": len(fa_diff),
        "prefilled_pinyin_unchanged": len(original_nonempty),
        "existing_TERM_field_deltas": term_delta_summary["field_deltas"],
        "fixed_rendering_rows": len(base_render_map),
        "protected_EX_current_consumer_files": 3,
        "status": "targeted checks passed; candidate remains provisional and unaccepted",
    }


def copy_base_to_work() -> Path:
    require(not OUT.exists(), "candidate-combination already exists without a completed outer output lock")
    require(not WORK.exists(), "Temporary candidate directory already exists; inspect it before rerunning")
    WORK.mkdir()
    target = WORK / "candidate-combination"
    shutil.copytree(BASE, target, copy_function=shutil.copyfile)
    return target


def make_input_lock_file() -> dict:
    lock_data = {
        "schema_version": 1,
        "status": "locked input verification for one isolated M3 owner-preparation candidate; not acceptance",
        "expected_lock_digests": {name: digest for name, digest in EXPECTED.items()},
        "verified_lock_files": [
            {k: v for k, v in summary.items() if k != "checked_files"} for summary in LOCK_SUMMARIES
        ],
        "verified_unique_files": sorted(CHECKED_INPUTS.values(), key=lambda x: x["path"]),
        "hash_cache_entries": len(HASH_CACHE),
        "notes": [
            "Each input file is hashed once per run and reused across overlapping EX candidate and outer locks.",
            "The base candidate's fixed TERM/REND maps and source evidence are read from the exact locked EX successor.",
            "EY and FA outputs are consumed only from the exact frozen output locks listed here.",
            "The EZ association screen is attached from its two exact supplied file hashes.",
        ],
    }
    write_json(BUILD / "input-locks.json", lock_data)
    return lock_data


def make_report(lock_data: dict, allocation: dict, summary: dict, verify: dict) -> tuple[str, str]:
    term_delta_summary = summary["term_delta_summary"]
    checked_lock_text = "\n".join(
        f"- {x['name']}: {x['lock_sha256']} ({x['file_count']} files)"
        for x in lock_data["verified_lock_files"]
    )
    report = f"""# Single M3 owner-preparation combination

Status: isolated mechanical candidate for later literary P confirmation; not accepted and not formally written.

## Locked inputs

{checked_lock_text}

EZ association screen:
- report SHA-256: {EXPECTED["EZ report"]}
- shared object groups SHA-256: {EXPECTED["EZ groups"]}

## Combined owner preparation

- 1,236 unique local owner rows: EY01 426, EY02 399, EY03 85, EY04 326.
- 1,232 rows have an explicit table and proposed category. Four EY01 category interfaces remain unallocated: NOM-000929, 001934, 002134, and 002989.
- Actual maxima read from the locked base tables were ENT-{allocation["base_max_ent"]:04d} and TERM-{allocation["base_max_term"]:04d}. Deterministic provisional IDs: {allocation["entities_first"]}–{allocation["entities_last"]} for 546 entities; {allocation["terms_first"]}–{allocation["terms_last"]} for 686 terms.
- Every newly appended owner row remains status provisional. Existing canonical owner fields in nomenclature/items.tsv remain untouched.
- The 37 reserved organization items NOM-003359–NOM-003395 keep their reserved item IDs and owner carriers. No rows were added to nomenclature/items.tsv.

## Existing TERM and pinyin fields

- EY03's 652 exact field deltas are applied to the 521 already-fixed TERM-0789–TERM-1309 rows: {term_delta_summary["by_field"].get("pinyin", 0)} pinyin values and {term_delta_summary["by_field"].get("category", 0)} category values. TERM-1284 pinyin remains blank. Existing status values and item-to-TERM mappings are unchanged.
- FA supplies 626 exact pinyin fills for original blanks in EY01 and EY04. The 126 prefilled EY01/EY04 values remain exact. The finite readings wu dong chan, ca gu, and pu nan zi retain their ambiguity and surname-boundary limits; 4876 stays the numeric string. FA evidence and reading limits are attached in materialization/owner-preparation-sources.
- Fixed TERM-0789–TERM-1309 and REND-004349–REND-006969 mappings were not reassigned.

## Holds and current consumers

- All 24 English fields held by EY01–EY04 stay blank in the combined owner rows. The exact EX values, conflicting locked values, reasons, and conditions are attached in materialization/owner-english-field-holds.jsonl and the copied source hold records. In particular, NOM-002021, 002578, and 003004 remain held; the EY03 NOM-001765 and NOM-002662 interfaces remain held.
- The four EY01 category interfaces remain full local draft rows with blank standard IDs. No identity, class, pronunciation, owner reuse, or table decision was inferred.
- Candidate standard owner IDs were added only to the existing standard_owner_id fields in the three current main-selection surfaces: nomenclature/english-main-selections.tsv and the two materialization selection JSONL files. The 357 EX current-field repairs and all nested raw source records remain unchanged.
- The EZ report and all 20 object-level records are attached verbatim under materialization/producer-row-association-screen. No screened English value was changed; a shared producer row is not used to infer object mapping.

## Preserved proposals and limits

- FGS source_kind, 28 TERM lifecycle changes, and the two-field ENT-0348 retirement proposal remain pending source records; no old source, approved row, alias, or term variant was rewritten.
- EY01's four owner-reuse interfaces and three conditional constructions, EY02's 11 field holds and local A after-values, EY04's 11 English holds and four multiple-expression boundaries, and FA's 626 pinyin evidence are attached from the locked inputs.
- The current M2 successor remains pending independent acceptance. No future M2 digest or summary was entered.

## Targeted validation

{chr(10).join(f"- {k}: {v}" for k, v in verify.items())}

No m3-assemble, formal acceptance pipeline, formal writer, receipt, or independent P/C/A was run. This is a preparation candidate only.
"""
    handoff = f"""# Handoff

Delivered: one isolated, reproducible M3 owner-preparation candidate at candidate-combination/ and the standard-library reproducer prepare_candidate.py.

The locked base is the EX successor candidate SHA-256 {EXPECTED["EX candidate lock"]}. All seven supplied output-lock digests and both EZ screen hashes were verified. The four EY scopes combine to 1,236 unique item/local-key pairs. The candidate allocates 546 provisional ENT IDs and 686 provisional TERM IDs from the actual locked maxima, leaving the four EY01 category interfaces without IDs. Existing TERM field deltas, 626 FA pinyin supplements, exact holds, row-source hashes, and the EZ 20-object association screen are attached.

The 37 reserved organization item rows were not created in nomenclature/items.tsv. Fixed TERM and REND ranges, aliases, term variants, source evidence, and EX's 357 current-field repairs remain intact. Current M2 successor binding is still pending; no future digest was filled. No literary acceptance, receipt, formal write, or m3-assemble is asserted.

Reproduce from this job with python -B build/prepare_candidate.py. Once locked, the command verifies inputs and outputs without rewriting them. Targeted details and remaining scope are in reconciliation-report.md.
"""
    return report, handoff


def write_lock(root: Path, lock_file: Path, status: str, root_label: str) -> dict:
    files = []
    for path in sorted((p for p in root.rglob("*") if p.is_file() and p.resolve() != lock_file.resolve()),
                       key=lambda p: p.relative_to(root).as_posix()):
        files.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha_file(path),
            "bytes": path.stat().st_size,
        })
    data = {"status": status, "candidate_root": root_label, "file_count": len(files), "files": files}
    write_json(lock_file, data)
    return data


def verify_output_lock(root: Path, lock_path: Path) -> dict:
    data = read_json(lock_path)
    require(data.get("file_count") == len(data.get("files", [])), f"Output lock count mismatch: {rel(lock_path)}")
    root_resolved = root.resolve()
    for record in data["files"]:
        path = (root / record["path"]).resolve()
        require(path.is_relative_to(root_resolved), f"Output lock path escapes its root: {record['path']}")
        require(path.is_file(), f"Missing output file: {record['path']}")
        require(path.stat().st_size == record["bytes"], f"Output byte count mismatch: {record['path']}")
        require(sha_file(path) == record["sha256"].upper(), f"Output SHA mismatch: {record['path']}")
    return data


def verify_existing() -> None:
    validate_inputs()
    require((BUILD / "output-locks.json").is_file(), "No completed output lock exists")
    outer = verify_output_lock(BUILD, BUILD / "output-locks.json")
    inner = verify_output_lock(OUT, OUT / "output-locks.json")
    require((OUT / "materialization/producer-row-association-screen/shared-producer-row-groups.jsonl").is_file(),
            "Association screen handoff missing")
    print(json.dumps({
        "status": "verified; no files rewritten",
        "outer_file_count": outer["file_count"],
        "candidate_file_count": inner["file_count"],
        "verified_input_hash_cache_entries": len(HASH_CACHE),
    }, ensure_ascii=False))


def build() -> None:
    validate_inputs()
    base_manifest = read_json(BASE / "manifest.json")
    selection_rows, _, _ = read_tsv(BASE / "nomenclature/english-main-selections.tsv")
    global SELECTIONS
    SELECTIONS = {row["item_id"]: row for row in selection_rows}
    require(len(SELECTIONS) == 3355, "Unexpected base selection scope")

    owners, category_holds, en_hold_sources, _ = make_owner_inputs()
    require(len(category_holds) == 4, "Expected four category holds")
    fa_diff, original_nonempty = read_fa_supplement(owners)
    id_map, allocation = allocate_ids(owners)

    # Confirm base owner projections/local map expose only the inherited EY03 unresolved route.
    base_projection, _, _ = read_tsv(BASE / "materialization/item-owner-projection-after.tsv")
    base_map, _, _ = read_tsv(BASE / "materialization/local-to-standard-id-map.tsv")
    target_ids = {o["item_id"] for o in owners}
    require(sum(r["item_id"] in target_ids for r in base_projection) == 85,
            "Base projection overlap differs from the 85 EY03 local rows")
    require(sum(r["local_key"] in {o["local_owner_key"] for o in owners} for r in base_map) == 85,
            "Base local map overlap differs from the 85 EY03 rows")

    # The exact 652-field diff is checked and applied on an isolated copy only.
    term_delta_source = source_path("EY03", "existing-term-field-deltas.tsv")
    term_delta_rows, _, _ = read_tsv(term_delta_source)
    delta_counts = Counter(r["field"] for r in term_delta_rows)
    term_delta_summary = {"rows": 521, "field_deltas": len(term_delta_rows),
                          "by_field": dict(delta_counts)}

    candidate = copy_base_to_work()
    source_lock_copy = candidate / "materialization/parent-candidate-output-locks.json"
    preserve_parent_file(BASE / "output-locks.json", source_lock_copy)
    preserve_parent_file(BASE / "manifest.json", candidate / "materialization/parent-manifest.json")

    # Store the exact prior field hold lists before updating their live missing-value projections.
    parent_state_dir = candidate / "materialization/parent-field-states"
    preserve_parent_file(BASE / "materialization/owner-category-holds.tsv",
                         parent_state_dir / "owner-category-holds.tsv")
    preserve_parent_file(BASE / "materialization/pending-term-fields.tsv",
                         parent_state_dir / "pending-term-fields.tsv")

    apply_term_deltas = add_ey03_field_deltas(candidate)
    result = apply_allocation(candidate, owners, id_map, fa_diff, original_nonempty,
                              apply_term_deltas, allocation, en_hold_sources)

    # Add local row-to-ID and source lock mapping after the allocation has been fixed.
    # apply_allocation already wrote it; this call is intentionally omitted to avoid a second write.

    # Keep source copies of the two EZ files in addition to their exact locked originals.
    candidate_manifest = read_json(candidate / "manifest.json")
    candidate_manifest["owner_preparation_combination"]["targeted_validation"] = {
        "owner_scopes_unique": True,
        "selection_scope_covered": True,
        "all_assigned_ids_unique": True,
        "held_en_preferred_fields_blank": True,
        "FA_only_filled_original_pinyin_blanks": True,
        "existing_TERM_before_after_values_match_locked_deltas": True,
        "no_new_chinese_item_rows": True,
        "no_REND_reallocation": True,
        "source_evidence_and_357_EX_repairs_unchanged": True,
    }
    write_json(candidate / "manifest.json", candidate_manifest)

    verify = validate_candidate(candidate, owners, id_map, fa_diff, original_nonempty,
                                apply_term_deltas, en_hold_sources)
    result["term_delta_summary"] = apply_term_deltas
    input_lock_data = make_input_lock_file()
    report, handoff = make_report(input_lock_data, allocation, result, verify)
    (BUILD / "reconciliation-report.md").write_text(report, encoding="utf-8", newline="")
    (BUILD / "handoff.md").write_text(handoff, encoding="utf-8", newline="")

    inner_lock = write_lock(candidate, candidate / "output-locks.json",
                            "isolated single combination candidate; not acceptance", "candidate-combination")
    # Move only the completed candidate into its final job-local path.
    WORK.mkdir(exist_ok=True)
    shutil.move(str(candidate), str(OUT))
    shutil.rmtree(WORK)
    outer_lock = write_lock(BUILD, BUILD / "output-locks.json",
                            "job output lock; candidate only, not acceptance", "build")
    verify_output_lock(OUT, OUT / "output-locks.json")
    verify_output_lock(BUILD, BUILD / "output-locks.json")
    print(json.dumps({
        "status": "candidate generated; not accepted",
        "owners": verify["owner_rows"],
        "allocated": verify["allocated_ids"],
        "entity_ids": f"{allocation['entities_first']}..{allocation['entities_last']}",
        "term_ids": f"{allocation['terms_first']}..{allocation['terms_last']}",
        "inner_locked_files": inner_lock["file_count"],
        "outer_locked_files": outer_lock["file_count"],
        "input_hash_cache_entries": len(HASH_CACHE),
        "targeted_validation": verify,
    }, ensure_ascii=False))


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        verify_existing()
        return
    if len(sys.argv) > 1:
        raise CandidateError("Usage: python -B build/prepare_candidate.py [--verify]")
    if (BUILD / "output-locks.json").exists():
        verify_existing()
        return
    try:
        build()
    except Exception:
        # Only remove the explicitly named temporary directory created by this script.
        if WORK.exists() and WORK.resolve().parent == BUILD.resolve():
            shutil.rmtree(WORK)
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise
