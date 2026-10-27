from __future__ import annotations

import csv
import copy
import hashlib
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


JOB = Path(__file__).resolve().parent.parent
ROOT = Path(r".")
EO = ROOT / "build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01"
A_JOB = ROOT / "build/cli-construction/m2-d9a4-chinese-successor-adjudicator-20261011-eu/job-01"
C_JOB = ROOT / "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01"
CAND = JOB / "build/candidate-root"
BASE = EO / "build/candidate-root"
TASK_ID = "01a12a9b-1680-7eb2-b05b-7d85aee9cdc5"
P_RECEIPT = "RCP-20261011-5004"
C_RECEIPT = "RCP-20261011-5005"
A_RECEIPT = "RCP-20261011-5006"
P_CANONICAL = "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.json"
P_MD_CANONICAL = "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.md"
INPUT_LOCK_CANONICAL = "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/input-locks.json"
OUTPUT_LOCK_CANONICAL = "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/output-locks.json"
CHECK_CANONICAL = "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/standard-check.json"
HANDOFF_CANONICAL = "build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build/handoff-locks.json"
EXPECTED_BASE_INPUT = "61C17CC189AF5992A00DF75745EBA3EBADA1A085C32A14E635F8D94DDB8032A7"
EXPECTED_BASE_OUTPUT = "BF84ABD49E334B405CF77A3D6FC30F5372E324607A782DCC51FBA7EA74F2E575"
EXPECTED_BASE_TREE = "DDAC1AA21CB18EE10D64735702370A5E6C150B992FD9D4B81175B39D3D2CADA6"
CRITICAL_SHA = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
PRIOR_SHA = "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC"
A_JSON_REL = "build/cli-construction/m2-d9a4-chinese-successor-adjudicator-20261011-eu/job-01/data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.json"
A_MD_REL = "build/cli-construction/m2-d9a4-chinese-successor-adjudicator-20261011-eu/job-01/data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.md"
C_HANDOFF_REL = "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01/build/handoff-locks.json"
C_FIELDS_REL = "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01/build/chinese-field-reviews.json"
C_LIFECYCLE_REL = "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01/build/old-project-lifecycle-audit.json"
C_GROUPS_REL = "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01/build/screening-group-deltas.json"
C_EXTERNAL_REL = "build/cli-construction/m2-d9a4-chinese-successor-counter-20261011-es/job-01/build/external-source-checks.json"
OLD_P_JSON = "0C8AA6C367C75E16A5026E2D4EA02DA5989FC474B5F06AF64C9727A78BF3A6A6"
OLD_C_JSON = "00CE3A2686D3B6A750E78AAEE45A56AF8236DE18BCEFA2760B1E003B83D978DA"
OLD_A_JSON = "72CA3B68849C0675E7EBC3C3F2407F4CCB3765CE65DBCBDF2446AEA83101A66D"
A_MD_SHA = "8951F7EDC0401AE4A612979BA79799663279CD3F2AD8519E88668707F4EF642C"
A_HANDOFF_SHA = "DA50288411509C6F237F3286091EEB55A4F50C7C9B878023E04B6652F0DDB1F4"
C_HANDOFF_SHA = "A4E331DF2DDB594E3939AFCF2F0D4D45E61A47895C927A364565F326E49DC9E6"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def root_rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def job_write(path: Path, data: bytes) -> None:
    resolved = path.resolve()
    if not resolved.is_relative_to(JOB.resolve()):
        raise RuntimeError(f"write escaped current job: {resolved}")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_bytes(data)


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    job_write(path, ("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n").encode("utf-8"))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def parse_line(line: str) -> list[str]:
    return next(csv.reader([line], delimiter="\t"))


def serialize_line(values: list[str], ending: str) -> str:
    buffer = io.StringIO(newline="")
    csv.writer(buffer, delimiter="\t", lineterminator="").writerow(values)
    return buffer.getvalue() + ending


def update_tsv(path: Path, key_column: str, mutator) -> list[dict]:
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    lines = text.splitlines(keepends=True)
    if not lines:
        raise RuntimeError(f"empty TSV: {path}")
    header = parse_line(lines[0].rstrip("\r\n"))
    if key_column not in header:
        raise RuntimeError(f"missing TSV key {key_column}: {path}")
    key_index = header.index(key_column)
    changed: list[dict] = []
    seen: dict[str, int] = {}
    for i in range(1, len(lines)):
        line = lines[i]
        ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else "\r" if line.endswith("\r") else ""
        body = line[:-len(ending)] if ending else line
        values = parse_line(body)
        if len(values) != len(header):
            raise RuntimeError(f"non-record TSV line {i + 1} in {path}: {len(values)} != {len(header)}")
        row = dict(zip(header, values))
        key = row[key_column]
        seen[key] = seen.get(key, 0) + 1
        before = dict(row)
        mutator(row)
        if row != before:
            for field in header:
                if before[field] != row[field]:
                    if path.resolve().is_relative_to(CAND.resolve()):
                        table_name = path.resolve().relative_to(CAND.resolve()).as_posix()
                    elif path.resolve().is_relative_to(JOB.resolve()):
                        table_name = path.resolve().relative_to(JOB.resolve()).as_posix()
                    else:
                        table_name = root_rel(path)
                    changed.append({"table": table_name, "row_key": key, "field": field, "old": before[field], "new": row[field]})
            lines[i] = serialize_line([row[field] for field in header], ending)
    out = ("\ufeff" if bom else "") + "".join(lines)
    job_write(path, out.encode("utf-8"))
    return changed


def candidate_tree(root: Path) -> tuple[list[dict], str]:
    files = []
    for path in sorted((p for p in root.rglob("*") if p.is_file()), key=lambda p: p.relative_to(root).as_posix().casefold()):
        data = path.read_bytes()
        files.append({"path": path.relative_to(root).as_posix(), "sha256": sha_bytes(data), "bytes": len(data)})
    return files, sha_bytes(canonical_json_bytes(files))


def evidence_ref(path_rel: str, digest: str | None = None) -> dict:
    path = ROOT / Path(path_rel)
    actual = sha_file(path)
    if digest and actual != digest:
        raise RuntimeError(f"input hash mismatch for {path_rel}: {actual} != {digest}")
    return {"path": path_rel, "sha256": actual}


def add_evidence(group: dict, refs: list[dict]) -> None:
    seen = {(x.get("path"), x.get("sha256")) for x in group.get("evidence", [])}
    for ref in refs:
        key = (ref["path"], ref["sha256"])
        if key not in seen:
            group.setdefault("evidence", []).append(dict(ref))
            seen.add(key)


def append_once(current: str, addition: str) -> str:
    if addition in current:
        return current
    if not current:
        return addition
    return current.rstrip() + "；" + addition


def add_diff_record(rows: list[dict], change: dict, source_a: dict) -> None:
    old = change["old"]
    new = change["new"]
    old_data = old.encode("utf-8") if isinstance(old, str) else canonical_json_bytes(old)
    new_data = new.encode("utf-8") if isinstance(new, str) else canonical_json_bytes(new)
    rows.append({
        "table": change["table"],
        "row_key": change["row_key"],
        "field": change["field"],
        "old": old,
        "new": new,
        "old_sha256_utf8": sha_bytes(old_data) if old is not None else None,
        "new_sha256_utf8": sha_bytes(new_data),
        "producer_payload": {"path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json", "sha256": OLD_P_JSON},
        "adjudication": source_a,
        "candidate_operation": "applied-to-current-job-candidate",
        "scope_note": "仅记录本次限域返修的候选载荷变化；非正式写入或接受。",
        "formal_acceptance": False,
        "M2_subject_binding": "unbound",
    })


def insert_receipts_preserving(path: Path, new_rows: list[dict], updates: dict[str, dict[str, str]] | None = None) -> None:
    """Insert chronological receipt rows while preserving every untouched source line."""
    updates = updates or {}
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    lines = text.splitlines(keepends=True)
    if not lines:
        raise RuntimeError("empty receipt registry")
    header = parse_line(lines[0].rstrip("\r\n"))
    if header != ["receipt_id", "task_id", "role", "stage", "scope_id", "input_sha256", "output_path", "output_sha256", "review_of_receipt_id", "context_policy", "status", "created_at", "notes"]:
        raise RuntimeError("task receipt registry header differs from the governance contract")
    records = []
    seen = set()
    for line in lines[1:]:
        if not line.strip():
            continue
        ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else "\r" if line.endswith("\r") else ""
        values = parse_line(line[:-len(ending)] if ending else line)
        row = dict(zip(header, values))
        rid = row["receipt_id"]
        if rid in seen:
            raise RuntimeError(f"duplicate receipt already in candidate registry: {rid}")
        seen.add(rid)
        if rid in updates:
            for field, value in updates[rid].items():
                row[field] = value
            records.append({"row": row, "raw": serialize_line([row[x] for x in header], ending)})
        else:
            records.append({"row": row, "raw": line})
    if set(updates) - seen:
        raise RuntimeError(f"missing receipt rows for lifecycle changes: {sorted(set(updates)-seen)}")
    for item in new_rows:
        rid = item["receipt_id"]
        if rid in seen:
            raise RuntimeError(f"receipt ID already exists: {rid}")
        seen.add(rid)
        stamp = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
        pos = len(records)
        for i, existing in enumerate(records):
            other = datetime.fromisoformat(existing["row"]["created_at"].replace("Z", "+00:00"))
            if other > stamp:
                pos = i
                break
        records.insert(pos, {"row": item, "raw": serialize_line([item[x] for x in header], "\n")})
    out = ("\ufeff" if bom else "") + lines[0] + "".join(x["raw"] for x in records)
    job_write(path, out.encode("utf-8"))


def append_ref(group: dict, ref: dict) -> None:
    if ref not in group.setdefault("evidence", []):
        group["evidence"].append(dict(ref))


def main() -> None:
    if not CAND.is_dir() or not BASE.is_dir():
        raise RuntimeError("candidate root or precise EO base is missing")
    base_input = EO / "build/input-locks.json"
    base_output = EO / "build/output-locks.json"
    if sha_file(base_input) != EXPECTED_BASE_INPUT or sha_file(base_output) != EXPECTED_BASE_OUTPUT:
        raise RuntimeError("EO input/output lock differs from the dispatched base")
    base_lock = read_json(base_output)
    if base_lock["candidate_tree_sha256"] != EXPECTED_BASE_TREE:
        raise RuntimeError("EO base candidate tree lock differs")
    for locked in base_lock["files"]:
        path = CAND / locked["path"]
        if not path.is_file() or sha_file(path) != locked["sha256"] or path.stat().st_size != locked["bytes"]:
            raise RuntimeError(f"job candidate is not the exact locked base at {locked['path']}")
    base_files = {x["path"]: x["sha256"] for x in base_lock["files"]}
    base_tree_files, base_tree_hash = candidate_tree(CAND)
    if len(base_tree_files) != 68 or base_tree_hash != EXPECTED_BASE_TREE:
        raise RuntimeError("job candidate baseline tree count/hash differs")

    a_json_path = A_JOB / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.json"
    a_md_path = A_JOB / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.md"
    a_handoff_path = A_JOB / "build/handoff-locks.json"
    c_handoff_path = C_JOB / "build/handoff-locks.json"
    a = read_json(a_json_path)
    if sha_file(a_json_path) != OLD_A_JSON or sha_file(a_md_path) != A_MD_SHA or sha_file(a_handoff_path) != A_HANDOFF_SHA or sha_file(c_handoff_path) != C_HANDOFF_SHA:
        raise RuntimeError("locked current A/C chain differs from dispatched hashes")
    if a["overall_disposition"] != "rework-required" or a["stage_accepted"] is not False:
        raise RuntimeError("the locked A disposition must remain rework-required")
    stdout_path = JOB / "stdout.jsonl"
    first_event = stdout_path.read_bytes().splitlines()[0]
    event_sha = sha_bytes(first_event)
    if TASK_ID.encode("ascii") not in first_event or event_sha != "CB8A08F63769B2B3A498376D097298BADF8A5122685D4C993F2EE0D2C776BEBB":
        raise RuntimeError("current task identity no longer matches the host thread.started event")

    paragraph_rows = {}
    for line in (ROOT / "build/manifests/paragraphs.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        paragraph_rows[row["paragraph_id"]] = row
    for anchor, digest in {
        "SU-000247-P0038": "2B4FB33FC7F42EA0B9E593BE37CF8979510AB85EE5D4B18C5C7FB0BC91036C81",
        "SU-000655-P0019": "B03824FF3A3FA88AE36D9854BCAD123CBE40C324FB88EF6C0F4482F4DBC8711C",
        "SU-000655-P0022": "735413D2B000A553D5EA09FA7593A1F728CF8B0D0DD51DB41EFCD65237365163",
        "SU-000645-P0035": "F159DEB611ADF38854537127CEE6C3CD5658F24C4BE3556294CFB72A3F8EAA81",
        "SU-001603-P0071": "85E450D45E06C28E077137B2B96F724CD8331FFC16C3C96011657CE10343F56E",
    }.items():
        if paragraph_rows[anchor]["critical_sha256"] != digest:
            raise RuntimeError(f"paragraph lock mismatch: {anchor}")

    A_REF = {"path": root_rel(a_json_path), "sha256": OLD_A_JSON}
    A_MD_REF = {"path": root_rel(a_md_path), "sha256": A_MD_SHA}
    C_FIELDS_REF = evidence_ref(C_FIELDS_REL)
    C_GROUPS_REF = evidence_ref(C_GROUPS_REL)
    C_EXTERNAL_REF = evidence_ref(C_EXTERNAL_REL)
    C_LIFECYCLE_REF = evidence_ref(C_LIFECYCLE_REL)
    group_refs = [A_REF, A_MD_REF, C_FIELDS_REF, C_GROUPS_REF]

    field_diffs: list[dict] = []
    item_path = CAND / "nomenclature/items.tsv"
    origin_path = CAND / "nomenclature/chinese-origins.tsv"
    group_path = CAND / "nomenclature/input-dispositions.json"
    map_path = CAND / "chinese-successors/organizations-37-reserved-map.jsonl"
    additions_path = CAND / "chinese-successors/m2-screening-additions-37.jsonl"
    seven_path = CAND / "chinese-successors/organizations-seven-bounded-dispositions.tsv"
    source_disp_path = CAND / "chinese-successors/organizations-source-dispositions.tsv"
    field_diff_path = CAND / "chinese-successors/field-diff.jsonl"
    dossier_successors_path = CAND / "chinese-successors/dossier-successors.jsonl"
    reservation_sidecar_path = CAND / "chinese-successors/origin-id-reservations.jsonl"
    sidecar_only_path = CAND / "chinese-successors/origin-successors-sidecar-only.jsonl"

    def anchor_quote(anchor: str) -> str:
        return paragraph_rows[anchor]["zh_critical"].strip()

    expected_anchors = {
        "NOM-003362": ["SU-000247-P0038", "SU-000250-P0027", "SU-000250-P0034", "SU-000259-P0006"],
        "NOM-003381": ["SU-000655-P0019", "SU-000655-P0020", "SU-000655-P0021", "SU-000655-P0022", "SU-001472-P0024", "SU-001472-P0025", "SU-001472-P0028", "SU-001474-P0001", "SU-001474-P0011", "SU-001474-P0046"],
        "NOM-003382": ["SU-001472-P0026", "SU-001472-P0028", "SU-001475-P0010", "SU-001475-P0016", "SU-001475-P0025", "SU-001475-P0026", "SU-000655-P0022"],
        "NOM-003386": ["SU-000645-P0035", "SU-000647-P0001", "SU-000647-P0017", "SU-000647-P0019", "SU-000647-P0031", "SU-000650-P0034", "SU-000650-P0053", "SU-000651-P0031"],
    }
    for anchors in expected_anchors.values():
        for anchor in anchors:
            if anchor not in paragraph_rows:
                raise RuntimeError(f"required anchor missing from current paragraph manifest: {anchor}")

    # C02: repair first literal anchors, exact cited words, and actual recurrence scopes.
    c02_notes = {
        "NOM-003362": ("D9A4首个字面锚：SU-000250-P0027", "D9A4首个字面锚：SU-000247-P0038"),
        "NOM-003381": ("D9A4首个字面锚：SU-001472-P0024", "D9A4首个字面锚：SU-000655-P0019"),
        "NOM-003386": ("D9A4首个字面锚：SU-000647-P0017", "D9A4首个字面锚：SU-000645-P0035"),
    }
    c02_suffix = {
        "NOM-003381": "实际原字为“杂役”（SU-000655-P0019），不以反审概述的“家奴”替代引文；P0022仅并列许、吕、刘姓氏线索。",
        "NOM-003382": "SU-000655-P0022只作许、吕、刘并列姓氏线索；完整“刘家”称名首锚仍为SU-001472-P0026。",
    }
    item_changes = {}
    for item_id, (old_anchor, new_anchor) in c02_notes.items():
        source_anchor = new_anchor.rsplit("：", 1)[-1]
        item_changes[item_id] = {
            "first_source_unit": "-".join(source_anchor.split("-")[:2]),
            "context_anchor": source_anchor,
            "recurrence_scope": "cross-volume" if item_id == "NOM-003381" else "volume",
        }
    item_changes["NOM-003362"]["notes"] = None
    item_changes["NOM-003381"]["notes"] = None
    item_changes["NOM-003382"] = {"notes": None}
    item_changes["NOM-003386"]["notes"] = None

    def mutate_items(row: dict[str, str]) -> None:
        item_id = row["item_id"]
        if item_id not in item_changes:
            return
        if item_id in c02_notes:
            old_anchor, new_anchor = c02_notes[item_id]
            if old_anchor in row["notes"]:
                row["notes"] = row["notes"].replace(old_anchor, new_anchor, 1)
            elif new_anchor not in row["notes"]:
                raise RuntimeError(f"expected current first-anchor note not found for {item_id}")
        if item_id in c02_suffix:
            row["notes"] = append_once(row["notes"], c02_suffix[item_id])
        for field, value in item_changes[item_id].items():
            if field != "notes" and value is not None:
                row[field] = value
    field_diffs.extend(update_tsv(item_path, "item_id", mutate_items))

    def ordered_locator(row: dict[str, str], anchors: list[str], clue_only: list[str] = []) -> None:
        current = [x.strip() for x in row["locator"].split("；") if x.strip()]
        ordered = []
        for a in anchors:
            if a not in ordered:
                ordered.append(a)
        for x in current:
            if x not in ordered:
                ordered.append(x)
        for a in clue_only:
            if a not in ordered:
                ordered.append(a)
        row["locator"] = "；".join(ordered)

    c02_quote_additions = {
        "ZHOR-020266": [("SU-000247-P0038", "开头首见")],
        "ZHOR-020285": [(f"SU-000655-P00{i}", "吕家跨段称名线索") for i in (19, 20, 21, 22)],
        "ZHOR-020286": [("SU-000655-P0022", "并列姓氏线索；完整称名首锚仍SU-001472-P0026")],
        "ZHOR-020290": [("SU-000645-P0035", "首见自报冉云星孙家族人")],
    }

    def mutate_origins(row: dict[str, str]) -> None:
        claim = row["claim_id"]
        if claim not in c02_quote_additions:
            return
        entries = c02_quote_additions[claim]
        prepended = []
        if claim == "ZHOR-020266":
            ordered_locator(row, ["SU-000247-P0038", "SU-000250-P0027", "SU-000250-P0034", "SU-000259-P0006"])
        elif claim == "ZHOR-020285":
            ordered_locator(row, [x[0] for x in entries] + ["SU-001472-P0024", "SU-001472-P0025", "SU-001472-P0028", "SU-001474-P0001", "SU-001474-P0011", "SU-001474-P0046"])
        elif claim == "ZHOR-020286":
            ordered_locator(row, ["SU-001472-P0026", "SU-001472-P0028", "SU-001475-P0010", "SU-001475-P0016", "SU-001475-P0025", "SU-001475-P0026"], ["SU-000655-P0022"])
            row["claim_text"] = append_once(row["claim_text"], "SU-000655-P0022仅为许、吕、刘并列姓氏线索，不替代完整称名首锚SU-001472-P0026")
        elif claim == "ZHOR-020290":
            ordered_locator(row, ["SU-000645-P0035", "SU-000647-P0001", "SU-000647-P0017", "SU-000647-P0019", "SU-000647-P0031", "SU-000650-P0034", "SU-000650-P0053", "SU-000651-P0031"])
        for anchor, label in entries:
            text = f"{anchor}：{anchor_quote(anchor)}"
            if text not in row["evidence_excerpt_or_fact"]:
                prepended.append(text)
        if prepended:
            row["evidence_excerpt_or_fact"] = "；".join(prepended + [row["evidence_excerpt_or_fact"]])
    field_diffs.extend(update_tsv(origin_path, "claim_id", mutate_origins))

    # Read current candidate rows for synchronized sidecar projections.
    item_rows = {x["item_id"]: x for x in read_tsv(item_path)[1]}
    anchors_hash = {a: paragraph_rows[a]["critical_sha256"] for vals in expected_anchors.values() for a in vals}
    groups_doc = read_json(group_path)
    if not isinstance(groups_doc, dict) or len(groups_doc.get("dispositions", [])) != 2155:
        raise RuntimeError("unexpected base screening group count")
    groups_before = copy.deepcopy(groups_doc["dispositions"])
    groups = {g["group_id"]: g for g in groups_doc["dispositions"]}
    group_ids_for_items = {x["item_id"]: x["group_id"] for x in a["changed_notes_adjudications"]}
    notes_by_item = {x["item_id"]: x for x in a["changed_notes_adjudications"]}

    # Install all A-exact note payloads before binding their current screen routes.
    exact_note_map = {x["item_id"]: x["current_exact_notes"] for x in a["changed_notes_adjudications"]}
    def install_exact_note(row: dict[str, str]) -> None:
        if row["item_id"] in exact_note_map:
            row["notes"] = exact_note_map[row["item_id"]]
    field_diffs.extend(update_tsv(item_path, "item_id", install_exact_note))
    item_rows = {x["item_id"]: x for x in read_tsv(item_path)[1]}

    # C02 first-anchor groups; keep later uses and add only the ordered source anchors.
    c02_group_order = {
        "NOM-003362": expected_anchors["NOM-003362"],
        "NOM-003381": expected_anchors["NOM-003381"],
        "NOM-003382": expected_anchors["NOM-003382"],
        "NOM-003386": expected_anchors["NOM-003386"],
    }
    c02_group_text = {
        "NOM-003362": "首个字面称名锚改为SU-000247-P0038；250P27/34与259P06均保留作后出实际用法。",
        "NOM-003381": "首锚改为SU-000655-P0019；P19—P22的原文与后出1472/1474用法并存。P19精确原字“杂役”；P22只给许、吕、刘并列姓氏，不能冒引“家奴”。",
        "NOM-003382": "完整“刘家”称名首锚仍为SU-001472-P0026；SU-000655-P0022仅是许、吕、刘并列姓氏线索。",
        "NOM-003386": "首锚改为SU-000645-P0035“在下冉云星孙家族人”；647/650/651后出用法保留。",
    }
    for item_id, anchor_ids in c02_group_order.items():
        gid = f"M2-SCREEN-ORG-NEW-{item_id[-6:]}"
        group = groups[gid]
        group["local_anchors"] = [{"anchor": a_id, "sha256": anchors_hash.get(a_id, paragraph_rows[a_id]["critical_sha256"])} for a_id in anchor_ids]
        group["rationale"] = append_once(group.get("rationale", ""), c02_group_text[item_id])
        if item_id in {"NOM-003381", "NOM-003382"}:
            group["in_book_interpretation"] = append_once(group.get("in_book_interpretation", ""), c02_group_text[item_id])
        add_evidence(group, group_refs)

    # C03: one bounded statement everywhere; never decide either identity.
    C03_NEW = "SU-000196-P0080与SU-000866-P0059同指未证，不自动合并；现有证据不判断两处是同一对象或不同对象。"
    OLD_C03_PHRASES = [
        "不并早段同形但不同身份的公孙家",
        "两处同名不自动判定为同一支。",
    ]

    def normalize_c03_text(value: str) -> str:
        for old in OLD_C03_PHRASES:
            value = value.replace(old, C03_NEW)
        return value

    def mutate_c03_item(row: dict[str, str]) -> None:
        if row["item_id"] == "NOM-003390":
            row["notes"] = normalize_c03_text(row["notes"])
    field_diffs.extend(update_tsv(item_path, "item_id", mutate_c03_item))
    item_rows = {x["item_id"]: x for x in read_tsv(item_path)[1]}
    c03_group = groups["M2-SCREEN-ORG-NEW-003390"]
    for field in ("rationale", "in_book_interpretation", "limits"):
        c03_group[field] = normalize_c03_text(c03_group.get(field, ""))
    c03_group["rationale"] = append_once(c03_group["rationale"], C03_NEW)
    c03_group["in_book_interpretation"] = append_once(c03_group["in_book_interpretation"], C03_NEW)
    c03_group["limits"] = append_once(c03_group["limits"], "不形成同一或不同对象的肯定断言。")
    add_evidence(c03_group, group_refs)

    # C04: install A's exact 26 notes and item-specific current application in screening prose.
    for change in a["changed_notes_adjudications"]:
        item_id = change["item_id"]
        if item_id == "NOM-000463":
            continue  # Qianfeng is governed by A's exact three-field N02 operation below.
        current = item_rows[item_id]["notes"]
        if current != change["current_exact_notes"]:
            raise RuntimeError(f"A exact note was not installed in candidate for {item_id}")
        if item_id == "NOM-000058":
            continue  # Hualing is handled by its exact single-member split below.
        gid = change["group_id"]
        group = groups[gid]
        reason = change.get("A_reason", "")
        source = change.get("effective_adjudication", {})
        application = (
            f"【本次P返修／A限域，仅适用于{item_id}】当前逐项解释与实际采用值：{current}；"
            f"A应用理由：{reason}；有效裁定来源：{source.get('path','')}（SHA-256 {source.get('sha256','')}）。"
            "不把该条目说明扩作同组其它输入的共同义。"
        )
        if item_id in {"NOM-003087", "NOM-003250", "NOM-000117"}:
            application += " 原先披露顺序、声源与条件依A原值继承。"
        group["rationale"] = append_once(group.get("rationale", ""), application)
        add_evidence(group, group_refs)

    successor_by_item = {
        "NOM-003122": ("ZHOR-020255", "ZHOR-005113", "SU-001857-P0023—P0029"),
        "NOM-002314": ("ZHOR-020256", "ZHOR-004197", "SU-001098-P0040—P0042；SU-001112-P0003—P0011；SU-001114-P0013—P0018"),
        "NOM-001434": ("ZHOR-020257", "ZHOR-005562", "SU-001981-P0050；SU-001982-P0016—P0026；SU-001984身份揭示"),
        "NOM-002719": ("ZHOR-020258", "ZHOR-004649", "SU-001291-P0020—P0025；SU-001305-P0001—P0011"),
        "NOM-000373": ("ZHOR-020259", "ZHOR-016758", "仅NOM-000373的小说应用；原辞书事实与旧来源日期保留"),
        "NOM-001224": ("ZHOR-020260", "ZHOR-003495", "SU-001528-P0036及后出九曲三相分段揭示"),
        "NOM-001388": ("ZHOR-020261", "ZHOR-005515", "SU-001858；SU-001908—1910；SU-001924；SU-002010"),
        "NOM-001980": ("ZHOR-020262", "ZHOR-006049", "仅SU-001603-P0071；不确立拓扑"),
    }
    for item_id, (successor, predecessor, use_scope) in successor_by_item.items():
        change = notes_by_item[item_id]
        group = groups[change["group_id"]]
        priority = (
            f"当前本书义采用优先级：{successor}是{predecessor}的中文小说义后继提案，状态proposed、当前收据留空；"
            f"在{use_scope}范围限制旧claim的当前适用，旧claim原值、来源事实、日期与签名历史保留，不并列作相冲的现行解释。"
        )
        group["rationale"] = append_once(group.get("rationale", ""), priority)
        add_evidence(group, group_refs)

    # Hualing: remove only NOM-000058 from its former shared group and install A's exact single-member semantics.
    old_hualing_gid = "M2-SCREEN-NEG-FIRST-N07"
    old_hualing = groups[old_hualing_gid]
    old_hualing["input_ids"] = [x for x in old_hualing["input_ids"] if x != "item:NOM-000058"]
    old_hualing["item_ids"] = [x for x in old_hualing["item_ids"] if x != "NOM-000058"]
    old_hualing["local_anchors"] = [x for x in old_hualing["local_anchors"] if x["anchor"] != "SU-000019-P0023"]
    old_hualing["rationale"] = append_once(old_hualing.get("rationale", ""), "仅移出NOM-000058与其首锚SU-000019-P0023；原组剩余10项、模式、证据与其未逐项复读限度保持。")
    single = copy.deepcopy(a["bounded_repair_evidence"]["C04_hualing"]["required_single_member_semantics"])
    single["evidence"] = list(single["evidence"]) + [A_REF, A_MD_REF]
    groups_doc["dispositions"].append(single)

    # Qianfeng: exactly A's three field changes (interpretation, full 47-anchor list, 12 evidence refs).
    qf = a["bounded_repair_evidence"]["C04_qianfeng"]["exact_three_field_changes"]
    qf_group = groups["M2-SCREEN-NEG-FIRST-N02"]
    qf_group["in_book_interpretation"] = qf["in_book_interpretation"]["new"]
    qf_group["local_anchors"] = copy.deepcopy(qf["local_anchors"]["new"])
    qf_group["evidence"] = copy.deepcopy(qf["evidence"]["new"])

    # C05: restore the original DOS target and successor-03 payload; FORM-000241 successor-04 remains separate.
    selected_dos = copy.deepcopy(a["bounded_repair_evidence"]["C05_correct_DOS"]["selected_payload"])
    dossier_rows = read_tsv(CAND / "nomenclature/dossiers.tsv")[1]
    dos_row = next(x for x in dossier_rows if x["dossier_id"] == "DOS-008004")
    dos_old_notes = dos_row["notes"]
    dos_new_notes = selected_dos["new"]
    field_diffs.extend(update_tsv(CAND / "nomenclature/dossiers.tsv", "dossier_id", lambda row: row.update(notes=dos_new_notes) if row["dossier_id"] == "DOS-008004" else None))
    ds_rows = read_jsonl(dossier_successors_path)
    dos_matches = [x for x in ds_rows if x.get("item_id") == "NOM-001980"]
    if len(dos_matches) != 1:
        raise RuntimeError("expected exactly one DOS-008004 successor sidecar row")
    dos_wrapper = dos_matches[0]
    dos_sidecar_old = copy.deepcopy(dos_wrapper["payload"])
    dos_wrapper["payload"] = selected_dos
    # Existing wrapper source and adjudication pointers remain historical provenance.
    write_jsonl(dossier_successors_path, ds_rows)
    field_diffs.append({"table": "chinese-successors/dossier-successors.jsonl", "row_key": "NOM-001980/DOS-008004", "field": "payload", "old": dos_sidecar_old, "new": selected_dos})

    # C06: restore the exact locked paragraph citation; the predecessor row stays untouched.
    dos_262 = next(x for x in a["origin_successor_adjudications"] if x["claim_id"] == "ZHOR-020262")["actual_chinese_row"]
    old_262 = next(x for x in read_tsv(origin_path)[1] if x["claim_id"] == "ZHOR-020262")
    new_262 = copy.deepcopy(dos_262)
    new_262["locator"] = "SU-001603-P0071"
    new_262["evidence_excerpt_or_fact"] = f"SU-001603-P0071：{anchor_quote('SU-001603-P0071')}"
    new_262["accessed_at"] = "2026-10-11"
    new_262["evidence_receipt_id"] = ""
    def mutate_262(row: dict[str, str]) -> None:
        if row["claim_id"] == "ZHOR-020262":
            for k,v in new_262.items():
                row[k] = v
    field_diffs.extend(update_tsv(origin_path, "claim_id", mutate_262))
    reservation_rows = read_jsonl(reservation_sidecar_path)
    for row in reservation_rows:
        if row.get("reserved_claim_id") == "ZHOR-020262":
            row["accessed_at"] = "2026-10-11"
    write_jsonl(reservation_sidecar_path, reservation_rows)
    id_res_path = CAND / "id-reservations.json"
    id_res = read_json(id_res_path)
    for row in id_res.get("candidate_assignments", []):
        if row.get("reserved_claim_id") == "ZHOR-020262":
            row["accessed_at"] = "2026-10-11"
    job_write(id_res_path, json_bytes(id_res))
    # Preserve the special 020256 sidecar payload exactly as already A-adopted.
    sidecar_rows = read_jsonl(sidecar_only_path)
    for row in sidecar_rows:
        if row.get("candidate_row", {}).get("claim_id") == "ZHOR-020256":
            expected = next(x["actual_chinese_row"] for x in a["origin_successor_adjudications"] if x["claim_id"] == "ZHOR-020256")
            if row["candidate_row"] != expected:
                row["candidate_row"] = copy.deepcopy(expected)
    write_jsonl(sidecar_only_path, sidecar_rows)
    field_diffs.append({"table": "nomenclature/chinese-origins.tsv", "row_key": "ZHOR-020262", "field": "current locator and exact quotation", "old": {k: old_262[k] for k in ("locator", "evidence_excerpt_or_fact", "accessed_at")}, "new": {k: new_262[k] for k in ("locator", "evidence_excerpt_or_fact", "accessed_at")}})

    # C07: retain no-additional-external; attach only useful existing family/name-form background.
    c07_notes = {
        "NOM-003392": "词族背景仅作朱雀名称形式说明，沿SRC-M2-L499A-011；不把ZHOR-004303从既有朱雀一脉移到朱雀圣族。",
        "NOM-003393": "词族背景仅作玄武名称／并列背景，沿继承的SRC-M2-L499A-014（FB-C07）；不由四象名称补现实族史、肉身或圣皇身份。",
        "NOM-003394": "词族背景仅限已裁词条适用：SRC-M2-L499A-013（白虎西方、七宿，辞书转引）与009（四星古籍为辞书转引）可说明名称构件；SU-001633-P0021的西方、七宿、金是白虎战将本人口吻。老朱雀1392P43反事实、战将大术及其显化、虎灵P44先祖心绪分层；不证明同族、血缘、术效、直接借用或最早出处，不冒称直读四星古籍。",
        "NOM-003395": "词族背景仅作青龙名称／并列背景，沿继承的SRC-M2-L499A-012（FB-C04）；遵守BEAST81边界，不以苍龙替青龙、不扩成青龙族源流。",
    }
    group_ids = {"NOM-003392": "M2-SCREEN-ORG-NEW-003392", "NOM-003393": "M2-SCREEN-ORG-NEW-003393", "NOM-003394": "M2-SCREEN-ORG-NEW-003394", "NOM-003395": "M2-SCREEN-ORG-NEW-003395"}
    for item_id, note in c07_notes.items():
        gid = group_ids[item_id]
        group = groups[gid]
        group["rationale"] = append_once(group.get("rationale", ""), f"【当前词族背景实际用途／限度，仅{item_id}】{note}")
        add_evidence(group, group_refs + [C_EXTERNAL_REF])
        def mutate_item_note(row: dict[str, str]) -> None:
            if row["item_id"] == item_id:
                row["notes"] = append_once(row["notes"], note)
        field_diffs.extend(update_tsv(item_path, "item_id", mutate_item_note))

    # Keep the eight A-adopted origin successors proposed with empty new receipts; synchronize the table values.
    for decision in a["origin_successor_adjudications"]:
        claim_id = decision["claim_id"]
        actual = copy.deepcopy(decision["actual_chinese_row"])
        if claim_id == "ZHOR-020262":
            actual.update(locator="SU-001603-P0071", evidence_excerpt_or_fact=f"SU-001603-P0071：{anchor_quote('SU-001603-P0071')}", accessed_at="2026-10-11", evidence_receipt_id="")
        def sync_claim(row: dict[str, str]) -> None:
            if row["claim_id"] == claim_id:
                for k,v in actual.items():
                    row[k] = v
        field_diffs.extend(update_tsv(origin_path, "claim_id", sync_claim))
        # Ensure no successor is made an accepted or receipt-signed claim by P.
        existing = next(x for x in read_tsv(origin_path)[1] if x["claim_id"] == claim_id)
        if existing["status"] != "proposed" or existing["evidence_receipt_id"]:
            raise RuntimeError(f"successor {claim_id} must remain proposed with blank receipt")

    # Update the two complete R005/R025/R026/R030/R034/R038-R041 current disposition tables.
    organization_anchor_ids = {
        "R005": expected_anchors["NOM-003362"],
        "R025": expected_anchors["NOM-003381"],
        "R026": expected_anchors["NOM-003382"],
        "R030": expected_anchors["NOM-003386"],
    }
    rkey_to_item = {"R005":"NOM-003362", "R025":"NOM-003381", "R026":"NOM-003382", "R030":"NOM-003386", "R034":"NOM-003390", "R038":"NOM-003392", "R039":"NOM-003393", "R040":"NOM-003394", "R041":"NOM-003395"}
    def org_table_mutator(row: dict[str, str]) -> None:
        key = row["行键（仅本job）"]
        if key in organization_anchor_ids:
            anchors = organization_anchor_ids[key]
            row["稳定锚"] = "；".join(anchors)
            if key == "R025":
                row["P既有报告与理由"] = append_once(row["P既有报告与理由"], "首见称名SU-000655-P0019；原字为“杂役”，P0022另为并列姓氏线索。")
                row["声源／条件／同指限制"] = append_once(row["声源／条件／同指限制"], "SU-000655-P0019—P0022的先出局部线索不替代1472/1474后出组织用法；精确原字“杂役”。")
                row["可复用证据"] = append_once(row["可复用证据"], "SU-000655-P0019（首见，原字“杂役”）；SU-000655-P0022仅并列姓氏线索。")
            elif key == "R026":
                row["声源／条件／同指限制"] = append_once(row["声源／条件／同指限制"], "SU-000655-P0022仅并列许、吕、刘姓氏；完整“刘家”称名首锚仍SU-001472-P0026。")
                row["可复用证据"] = append_once(row["可复用证据"], "SU-000655-P0022仅并列姓氏；完整称名首锚SU-001472-P0026。")
            elif key == "R030":
                row["P既有报告与理由"] = append_once(row["P既有报告与理由"], "首见称名SU-000645-P0035，孙雪山自报“在下冉云星孙家族人”；后出治理与支系用法照存。")
                row["可复用证据"] = append_once(row["可复用证据"], "SU-000645-P0035（首见自报）")
            elif key == "R005":
                row["可复用证据"] = append_once(row["可复用证据"], "SU-000247-P0038（首见称名）")
        if key == "R034":
            for col in row:
                row[col] = normalize_c03_text(row[col])
            row["固定表对照"] = normalize_c03_text(row["固定表对照"])
        if key in {"R038", "R039", "R040", "R041"}:
            item_id = rkey_to_item[key]
            row["可复用证据"] = append_once(row["可复用证据"], c07_notes[item_id])
            if key == "R040":
                row["声源／条件／同指限制"] = append_once(row["声源／条件／同指限制"], c07_notes[item_id])
    for path in (seven_path, source_disp_path):
        field_diffs.extend(update_tsv(path, "行键（仅本job）", org_table_mutator))

    # Keep every new item payload/map joined to the corrected local tables.
    seven_rows = {x["行键（仅本job）"]: x for x in read_tsv(seven_path)[1]}
    map_rows = read_jsonl(map_path)
    add_rows = read_jsonl(additions_path)
    map_rows_before = copy.deepcopy(map_rows)
    add_rows_before = copy.deepcopy(add_rows)
    map_by_nom = {x["reserved_NOM_id"]: x for x in map_rows}
    add_by_id = {x["input_id"]: x for x in add_rows}
    r_for_item = {v:k for k,v in rkey_to_item.items()}
    def anchors_for_payload(item_id: str) -> list[str]:
        return expected_anchors.get(item_id, [])
    for item_id in ["NOM-003362", "NOM-003381", "NOM-003382", "NOM-003386", "NOM-003390", "NOM-003392", "NOM-003393", "NOM-003394", "NOM-003395"]:
        rowkey = r_for_item[item_id]
        table_row = seven_rows[rowkey]
        map_row = map_by_nom[item_id]
        payload = map_row["payload"]
        if item_id in organization_anchor_ids.values():
            payload["稳定锚"] = anchors_for_payload(item_id)
        if item_id == "NOM-003362":
            payload["可复用证据"] = append_once(payload["可复用证据"], "SU-000247-P0038为首见称名；SU-000250-P0034与SU-000259-P0006保留作后出实际用法。")
        if item_id == "NOM-003381":
            payload["声源与适用边界"] = append_once(payload["声源与适用边界"], "首见SU-000655-P0019确字“杂役”；655P22只提供并列姓氏线索，后出完整组织称名锚在1472P26。")
            payload["可复用证据"] = append_once(payload["可复用证据"], "SU-000655-P0019/P0020/P0021/P0022；SU-001472/1474后出组织用法。")
        if item_id == "NOM-003382":
            payload["必要关系"] = append_once(payload["必要关系"], "SU-000655-P0022仅为许、吕、刘并列姓氏线索；完整“刘家”首锚保持SU-001472-P0026。")
            payload["可复用证据"] = append_once(payload["可复用证据"], "SU-000655-P0022仅并列姓氏线索；完整称名首锚SU-001472-P0026。")
        if item_id == "NOM-003386":
            payload["可复用证据"] = append_once(payload["可复用证据"], "SU-000645-P0035为首见自报名；后续647/650/651用法保留。")
        if item_id == "NOM-003390":
            for k,v in list(payload.items()):
                if isinstance(v, str): payload[k] = normalize_c03_text(v)
        if item_id in c07_notes:
            for col in ("声源与适用边界", "必要关系", "可复用证据"):
                payload[col] = append_once(payload.get(col, ""), c07_notes[item_id])
        addition = add_by_id.get(f"item:{item_id}")
        if addition:
            adopted = addition["A_adopted_chinese_payload"]
            if item_id in organization_anchor_ids.values():
                adopted["稳定锚"] = anchors_for_payload(item_id)
            if item_id == "NOM-003362":
                adopted["可复用证据"] = append_once(adopted["可复用证据"], "SU-000247-P0038为首见称名；250P34与259P06为后出实际用法。")
            if item_id == "NOM-003381":
                adopted["声源与适用边界"] = append_once(adopted["声源与适用边界"], "首见SU-000655-P0019确字“杂役”；655P22只提供并列姓氏线索，后出完整组织称名锚在1472P26。")
                adopted["可复用证据"] = append_once(adopted["可复用证据"], "SU-000655-P0019/P0020/P0021/P0022；1472/1474后出组织用法。")
            if item_id == "NOM-003382":
                adopted["必要关系"] = append_once(adopted["必要关系"], "SU-000655-P0022仅为并列姓氏线索；完整称名首锚仍SU-001472-P0026。")
                adopted["可复用证据"] = append_once(adopted["可复用证据"], "SU-000655-P0022仅并列姓氏线索；完整称名首锚SU-001472-P0026。")
            if item_id == "NOM-003386":
                adopted["可复用证据"] = append_once(adopted["可复用证据"], "SU-000645-P0035为首见自报名；后续647/650/651用法保留。")
            if item_id == "NOM-003390":
                for k,v in list(adopted.items()):
                    if isinstance(v, str): adopted[k] = normalize_c03_text(v)
            if item_id in c07_notes:
                adopted["可复用证据"] = append_once(adopted.get("可复用证据", ""), c07_notes[item_id])
            addition["candidate_source_dispositions"] = [copy.deepcopy(table_row)]
            addition["source_disposition_artifact"] = {"path": root_rel(seven_path), "sha256": sha_file(seven_path)}
    write_jsonl(map_path, map_rows)
    write_jsonl(additions_path, add_rows)
    for before, after in zip(map_rows_before, map_rows, strict=True):
        if before != after:
            for field in sorted(set(before) | set(after)):
                if before.get(field) != after.get(field):
                    field_diffs.append({"table": "chinese-successors/organizations-37-reserved-map.jsonl", "row_key": before.get("reserved_NOM_id", ""), "field": field, "old": before.get(field), "new": after.get(field)})
    for before, after in zip(add_rows_before, add_rows, strict=True):
        if before != after:
            for field in sorted(set(before) | set(after)):
                if before.get(field) != after.get(field):
                    field_diffs.append({"table": "chinese-successors/m2-screening-additions-37.jsonl", "row_key": before.get("input_id", ""), "field": field, "old": before.get(field), "new": after.get(field)})

    # Apply the one C03 rule to the current single-item screen record.
    c03_group["rationale"] = append_once(c03_group["rationale"], "当前使用严格限SU866奖励语境；SU196P80仅为同形世袭宝物线索，身份关系未证。")

    # Current screen evidence and the 26 note applications, without adding schema fields or broadening group scope.
    for item_id, change in notes_by_item.items():
        if item_id in {"NOM-000058", "NOM-000463"}:
            continue
        group = groups[change["group_id"]]
        if item_id not in successor_by_item:
            add_evidence(group, group_refs)

    # Update the D9A4 screening pointer only after the exact input disposition payload is frozen.
    group_count = len(groups_doc["dispositions"])
    if group_count != 2156:
        raise RuntimeError(f"expected exactly 2156 screening groups after the single-member split, got {group_count}")
    before_by_gid = {x["group_id"]: x for x in groups_before}
    after_by_gid = {x["group_id"]: x for x in groups_doc["dispositions"]}
    for gid, after in after_by_gid.items():
        before = before_by_gid.get(gid)
        if before is None:
            field_diffs.append({"table": "nomenclature/input-dispositions.json", "row_key": gid, "field": "candidate group addition", "old": None, "new": after})
            continue
        for field in sorted(set(before) | set(after)):
            if before.get(field) != after.get(field):
                field_diffs.append({"table": "nomenclature/input-dispositions.json", "row_key": gid, "field": field, "old": before.get(field), "new": after.get(field)})
    job_write(group_path, json_bytes(groups_doc))
    manifest_path = CAND / "nomenclature/manifest.json"
    manifest = read_json(manifest_path)
    old_screen_ref = copy.deepcopy(manifest["screening_evidence"])
    manifest["screening_evidence"] = {"path": root_rel(group_path), "sha256": sha_file(group_path)}
    manifest["notes"] = "D9A4 M2 PROJECT candidate after A-bounded seven repairs; 3,802 inputs and current screening groups are bound to this job-local disposition file. P only; no M2 acceptance or English naming."
    job_write(manifest_path, json_bytes(manifest))

    # Update candidate source-version provenance to this real P attempt; preserve stale BFBA prior and M1 installation.
    svb_path = CAND / "source-version-binding.json"
    svb = read_json(svb_path)
    svb["status"] = "D9A4 M1 formally installed; this is a new M2 PROJECT P candidate only, without formal M2 acceptance."
    svb["current_m2_project_candidate"] = {
        "producer_task_id": TASK_ID,
        "producer_receipt_id_reserved": P_RECEIPT,
        "producer_artifact_path": P_CANONICAL,
        "source_critical_sha256": CRITICAL_SHA,
        "prior_snapshot": {"path": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json", "sha256": PRIOR_SHA},
        "independent_counter_review": "reserved receipt RCP-20261011-5005 only; no C artifact yet",
        "adjudication": "reserved receipt RCP-20261011-5006 only; no A artifact yet",
        "formal_acceptance": False,
    }
    job_write(svb_path, json_bytes(svb))

    # Preserve the old 18 producer inputs; append the exact current A/C repair evidence.
    prod_lock_path = CAND / "producer-input-locks.json"
    producer_locks = read_json(prod_lock_path)
    known_input_paths = {x["path"] for x in producer_locks["inputs"]}
    for label, rel, use in [
        ("current final A JSON", A_JSON_REL, "complete locked adjudication and exact repair values"),
        ("current final A readable adjudication", A_MD_REL, "readable full-scope final reasoning"),
        ("current C field reviews", C_FIELDS_REL, "complete independent review observations"),
        ("current C handoff lock", C_HANDOFF_REL, "complete locked counter-review input/output chain"),
        ("current C lifecycle audit", C_LIFECYCLE_REL, "old PROJECT receipt lifecycle and active dependencies"),
        ("current C screening deltas", C_GROUPS_REL, "exact screening repair scope and group differences"),
        ("current C source checks", C_EXTERNAL_REL, "independent source support and applicability checks"),
    ]:
        if rel not in known_input_paths:
            ref = evidence_ref(rel)
            producer_locks["inputs"].append({"label": label, "path": rel, "sha256": ref["sha256"], "use": use})
    producer_locks["count"] = len(producer_locks["inputs"])
    job_write(prod_lock_path, json_bytes(producer_locks))

    # Recheck the remaining 25 exact A notes in the item table; new NAME structure values remain only proposals.
    final_item_rows = {x["item_id"]: x for x in read_tsv(item_path)[1]}
    for change in a["changed_notes_adjudications"]:
        if final_item_rows[change["item_id"]]["notes"] != change["current_exact_notes"]:
            raise RuntimeError(f"current candidate notes differ from A for {change['item_id']}")
    for item_id, expected_anchor in {
        "NOM-003362": "SU-000247-P0038",
        "NOM-003381": "SU-000655-P0019",
        "NOM-003386": "SU-000645-P0035",
    }.items():
        unit = "-".join(expected_anchor.split("-")[:2])
        row = final_item_rows[item_id]
        if row["context_anchor"] != expected_anchor or row["first_source_unit"] != unit:
            raise RuntimeError(f"current item anchor fields are not exact for {item_id}")
    name_rows = {x["name_analysis_id"]: x for x in read_tsv(CAND / "nomenclature/name-analysis.tsv")[1]}
    for n in a["name_structure_adjudications"]:
        row = name_rows[n["name_analysis_id"]]
        for field in ("item_id", "structure_type", "surname_zh", "given_name_zh", "literal_elements", "allusion_or_resonance", "relationship_scope", "disclosure_constraint", "status", "review_receipt_id"):
            expected = n.get("p_status") if field == "status" else "" if field == "review_receipt_id" else n.get(field)
            if field in row and row[field] != (expected or ""):
                raise RuntimeError(f"NAME proposal differs from locked A for {n['name_analysis_id']}.{field}")

    # A's 13 active old origins and 106 reviewed NAME rows are inherited as exact rows.
    base_origin_rows = {x["claim_id"]: x for x in read_tsv(BASE / "nomenclature/chinese-origins.tsv")[1]}
    current_origin_rows = {x["claim_id"]: x for x in read_tsv(origin_path)[1]}
    active_origin_ids = a["active_old_project_dependencies"]["chinese-origins.tsv"]
    if len(active_origin_ids) != 13:
        raise RuntimeError(f"A active origin dependency count changed: {len(active_origin_ids)}")
    for claim_id in active_origin_ids:
        if current_origin_rows.get(claim_id) != base_origin_rows.get(claim_id):
            raise RuntimeError(f"A-retained old origin row changed: {claim_id}")
    base_name_rows = {x["name_analysis_id"]: x for x in read_tsv(BASE / "nomenclature/name-analysis.tsv")[1]}
    current_name_rows = {x["name_analysis_id"]: x for x in read_tsv(CAND / "nomenclature/name-analysis.tsv")[1]}
    active_name_ids = a["active_old_project_dependencies"]["name-analysis.tsv"]
    if len(active_name_ids) != 106:
        raise RuntimeError(f"A active NAME dependency count changed: {len(active_name_ids)}")
    for name_id in active_name_ids:
        if current_name_rows.get(name_id) != base_name_rows.get(name_id):
            raise RuntimeError(f"A-retained old NAME row changed: {name_id}")

    # Ensure the two prior old rows remain byte-identical while the new P restores the exact anchor.
    old_claims = {x["claim_id"]: x for x in read_tsv(origin_path)[1]}
    base_claims = {x["claim_id"]: x for x in read_tsv(BASE / "nomenclature/chinese-origins.tsv")[1]}
    if old_claims["ZHOR-006049"] != base_claims["ZHOR-006049"]:
        raise RuntimeError("predecessor ZHOR-006049 was changed")
    if old_claims["ZHOR-020262"]["locator"] != "SU-001603-P0071" or old_claims["ZHOR-020262"]["evidence_excerpt_or_fact"] != f"SU-001603-P0071：{anchor_quote('SU-001603-P0071')}":
        raise RuntimeError("ZHOR-020262 exact anchor/quotation not restored")
    if "家奴" in old_claims["ZHOR-020285"]["evidence_excerpt_or_fact"]:
        raise RuntimeError("C概述“家奴” leaked into the Chinese citation")
    if "杂役" not in old_claims["ZHOR-020285"]["evidence_excerpt_or_fact"]:
        raise RuntimeError("exact source word 杂役 missing from the current citation")

    # Historical old-attempt receipts, with only status/notes changed on the 4001-4003 rows.
    receipt_path = CAND / "task-receipts.tsv"
    lifecycle_notes = {
        "RCP-20261007-4001": "历史P任务仍为completed；其B571输入不绑定当前D9A4及37新增输入。原稿、任务身份与收据链不改。",
        "RCP-20261007-4002": "历史C任务仍为completed；其反审对象是旧B571 P稿。原稿、任务身份与收据链不改。",
        "RCP-20261007-4003": "历史A仍accepted于旧B571／D82 subject；该裁定不覆盖当前D9A4及37新增输入。当前候选不能继承其subject接受；原裁定输出、任务身份、输入hash与链边不改。",
    }
    lifecycle_updates = {rid: {"status": "stale", "notes": note} for rid, note in lifecycle_notes.items()}
    # Existing 5001-5003 chain is an archived, closed rework attempt; add its exact real rows once.
    old_rows = [
        {"receipt_id":"RCP-20261011-5001","task_id":"01a12a2f-6a30-7fd1-84e6-309c3f1cf4b5","role":"producer","stage":"M2","scope_id":"PROJECT","input_sha256":EXPECTED_BASE_INPUT,"output_path":"data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json","output_sha256":OLD_P_JSON,"review_of_receipt_id":"","context_policy":"full-context","status":"completed","created_at":"2026-10-11T09:44:45Z","notes":"真实归档旧尝试；本链后由A以rework-required关闭，不继承为本P/C/A。"},
        {"receipt_id":"RCP-20261011-5002","task_id":"01a12a68-23f4-7892-b453-9f4f4d255d46","role":"counter-reviewer","stage":"M2","scope_id":"PROJECT","input_sha256":OLD_P_JSON,"output_path":"data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.json","output_sha256":OLD_C_JSON,"review_of_receipt_id":"RCP-20261011-5001","context_policy":"isolated-context","status":"completed","created_at":"2026-10-11T10:26:26Z","notes":"真实归档旧反审；仅链接5001，不能续接为本轮C。"},
        {"receipt_id":"RCP-20261011-5003","task_id":"01a12a82-53e7-7261-9534-c5a32045480d","role":"adjudicator","stage":"M2","scope_id":"PROJECT","input_sha256":OLD_C_JSON,"output_path":"data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.json","output_sha256":OLD_A_JSON,"review_of_receipt_id":"RCP-20261011-5002","context_policy":"full-context","status":"rework-required","created_at":"2026-10-11T10:49:00Z","notes":"真实归档终裁关闭旧attempt为rework-required；不覆盖或续接旧C。"},
    ]
    formal_archive_checks = {
        "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json": OLD_P_JSON,
        "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.json": OLD_C_JSON,
        "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.json": OLD_A_JSON,
    }
    for rel, digest in formal_archive_checks.items():
        if not (ROOT / rel).is_file() or sha_file(ROOT / rel) != digest:
            raise RuntimeError(f"old archived receipt output differs: {rel}")
    insert_receipts_preserving(receipt_path, old_rows, lifecycle_updates)

    # Record precise candidate edits in the existing field-diff index; never rewrite old review history.
    diff_rows = read_jsonl(field_diff_path)
    for change in field_diffs:
        add_diff_record(diff_rows, change, A_REF)
    write_jsonl(field_diff_path, diff_rows)

    # Build a complete new input manifest from EO's exact production inputs plus current locked A/C evidence.
    base_inputs = read_json(base_input)
    inputs = copy.deepcopy(base_inputs["inputs"])
    path_index = {x["path"]: x for x in inputs}
    extra_inputs = [
        ("EO exact input manifest", root_rel(base_input), "61C17CC189AF5992A00DF75745EBA3EBADA1A085C32A14E635F8D94DDB8032A7", "exact predecessor production inputs"),
        ("EO exact candidate output locks", root_rel(base_output), EXPECTED_BASE_OUTPUT, "precise candidate-root base lock"),
        ("EO readable producer", "build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01/data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md", "BFCF17530D4BBFC506B8E559061EA4B1B1DDE5791ACB6F388E094418F9F80E88", "inherited complete P candidate and bounded judgments"),
        ("old P JSON", "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json", OLD_P_JSON, "locked producer output under review by current A"),
        ("old P readable", "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md", "BFCF17530D4BBFC506B8E559061EA4B1B1DDE5791ACB6F388E094418F9F80E88", "locked readable producer output"),
        ("old C JSON", "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.json", OLD_C_JSON, "locked counter-review output under review by current A"),
        ("old C readable", "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.md", "5F07C0A40DC33DD955F57AE3E61A9C2B0748B6634C4FFAB368279B7620418DC6", "locked readable counter-review output"),
        ("current A JSON", A_JSON_REL, OLD_A_JSON, "complete final adjudication; disposition rework-required"),
        ("current A readable", A_MD_REL, A_MD_SHA, "complete readable final adjudication"),
        ("current A handoff", root_rel(a_handoff_path), A_HANDOFF_SHA, "A output and input chain lock"),
        ("current C handoff", C_HANDOFF_REL, C_HANDOFF_SHA, "C complete input/output lock"),
        ("C field reviews", C_FIELDS_REL, None, "all substantive C reviews required by A"),
        ("C old project lifecycle audit", C_LIFECYCLE_REL, None, "old receipt lifecycle and 13/106 active dependency audit"),
        ("C screening group deltas", C_GROUPS_REL, None, "exact current screening changes and C04 scope"),
        ("C external source checks", C_EXTERNAL_REL, None, "external source applicability checks for C07"),
    ]
    for label, rel, digest, use in extra_inputs:
        ref = evidence_ref(rel, digest)
        if rel not in path_index:
            entry = {"label": label, "path": rel, "sha256": ref["sha256"], "use": use}
            inputs.append(entry)
            path_index[rel] = entry
    input_doc = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "scope_id": "M2/PROJECT",
        "purpose": "D9A4 Chinese M2 PROJECT bounded seven-fix repair and complete candidate lock",
        "inputs": inputs,
        "boundary": "Read-only repository inputs; all mutations are limited to this job's candidate-root and handoff artifacts. No source, formal table, canonical receipt registry, accepted historical artifact, or pipeline code was written.",
    }
    input_path = JOB / "build/input-locks.json"
    job_write(input_path, json_bytes(input_doc))
    input_sha = sha_file(input_path)

    # Recompute the full current Chinese candidate subject through the standard read-only pipeline.
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline
    from scripts import pipeline_governance as governance

    prior_path = ROOT / "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json"
    config, source_text, source_lines, source_records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    if critical_sha != CRITICAL_SHA:
        raise RuntimeError(f"standard pipeline resolved unexpected source version: {critical_sha}")

    def validate_now():
        report = pipeline.validate_nomenclature(
            corpus,
            critical_sha,
            nomenclature_dir=CAND / "nomenclature",
            manifest_path=CAND / "nomenclature/manifest.json",
            research_sources_path=CAND / "research/sources.tsv",
            receipt_path=CAND / "task-receipts.tsv",
            coverage_path=CAND / "nomenclature/n0-inventory-coverage.tsv",
            m2_seed_path=CAND / "nomenclature/m2-seed-obligations.tsv",
            m2_snapshot_path=prior_path,
            _chinese_only=True,
        )
        subject = pipeline.m2_nomenclature_snapshot_subject_sha256(report, critical_sha)
        screening = report.get("external_screening") or {}
        receipts = governance.validate_task_receipts(CAND / "task-receipts.tsv", workspace_root=ROOT)
        return report, subject, screening, receipts

    report0, subject, screening0, receipts0 = validate_now()
    if screening0.get("input_total") != 3802 or len(screening0.get("groups", [])) != 2156:
        raise RuntimeError(f"screening census mismatch: {screening0.get('input_total')} inputs / {len(screening0.get('groups', []))} groups")
    if sha_file(CAND / "research/sources.tsv") != "BC698099FC9AED4E8542CE54A0CABEEE89404852DF096FC16C6345489628EBD7":
        raise RuntimeError("research/sources.tsv changed; this task has no new source row")
    for rel, digest in {
        "nomenclature/english-precedents.tsv": "B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424",
        "nomenclature/rendering-candidates.tsv": "8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00",
    }.items():
        if sha_file(CAND / rel) != digest:
            raise RuntimeError(f"protected English candidate changed: {rel}")
    formal_item_rows = read_tsv(CAND / "nomenclature/items.tsv")[1]
    formal_item_ids = {row["item_id"] for row in formal_item_rows}
    formal_active_count = sum(row["research_status"] != "deprecated" for row in formal_item_rows)
    if (len(formal_item_ids), formal_active_count) != (report0.get("item_count"), report0.get("active_item_count")):
        raise RuntimeError(
            "standard item census differs from the complete candidate items table: "
            f"table={len(formal_item_ids)}/{formal_active_count}, "
            f"pipeline={report0.get('item_count')}/{report0.get('active_item_count')}"
        )

    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    repair_ledger = [
        {"fix": 1, "scope": "RCP-20261007-4001—4003 only become stale; only status/notes changed. Actual closed 5001—5003 rows are retained in the local registry. Active 13 origin/106 NAME dependencies, values, old evidence, dates and signatures are preserved. Current P is 5004; 5005/5006 are reserved receipt IDs only."},
        {"fix": 2, "scope": "NOM-003362 first anchor SU-000247-P0038; NOM-003381 SU-000655-P0019 (exact source word 杂役); NOM-003386 SU-000645-P0035. Later uses remain. NOM-003382 complete 刘家 first anchor remains SU-001472-P0026; SU-000655-P0022 is only a parallel-surname clue. All candidate rows, quotes, anchor locks, and recurrence scopes are synchronized."},
        {"fix": 3, "scope": "NOM-003390 uniformly states 同指未证、不自动合并; prior different-identity assertion removed from current carriers. No same-object or different-object identity conclusion is added."},
        {"fix": 4, "scope": "A exact 26 changed notes and current applications are present in screening. ZHOR-020255—020262 each limits its named predecessor only within the specified use; all remain proposed with blank new receipt. NOM-000058 alone leaves the former group and is attached to the exact A single-member Hualing group with identity_change=true; the other 10 former members remain. NOM-000463 uses exactly A's three N02 fields; the other 39 group members retain their existing content."},
        {"fix": 5, "scope": "DOS-008004 is restored to the exact A-selected successor-03 payload and DOS target. FORM-000241 successor-04 remains on forms.tsv. Preserve component-of→NOM-001248 and the spatial-layer/full cave realm distinction; no exact topology is inferred."},
        {"fix": 6, "scope": "ZHOR-020262 now has SU-001603-P0071 and the complete exact local quotation, with local access dated 2026-10-11. Predecessor ZHOR-006049 retains its original row, lock, evidence and 2026-08-28 access history."},
        {"fix": 7, "scope": "NOM-003392—003395 add only useful, bounded name-family background. White Tiger west/seven lodges/metal at SU-001633-P0021 is explicitly the speaker's wording. Four-star material remains dictionary relay; no ancient original-text reading, genealogy, direct borrowing, technique effect or earliest-source claim. Existing source table rows are unchanged; no new positive claim or mode change."},
    ]
    dossier = {
        "schema_version": 2,
        "stage": "M2",
        "scope_id": "PROJECT",
        "task_id": TASK_ID,
        "title": "D9A4 bounded seven-fix Chinese M2 PROJECT producer dossier",
        "status": "completed-producer-candidate; not accepted",
        "created_at": created_at,
        "producer_receipt_id": P_RECEIPT,
        "subject_sha256": subject,
        "screening_sha256": screening0.get("screening_sha256"),
        "source_critical_sha256": critical_sha,
        "chinese_projection_sha256": report0.get("chinese_projection_sha256"),
        "input_census_sha256": screening0.get("input_census_sha256"),
        "input_manifest": {"path": INPUT_LOCK_CANONICAL, "sha256": input_sha},
        "candidate_root": root_rel(CAND),
        "candidate_output_locks": {"path": OUTPUT_LOCK_CANONICAL, "candidate_file_count": len(base_files)},
        "readable_producer": {"path": P_MD_CANONICAL},
        "identity_source": {"path": root_rel(stdout_path), "event_type": "thread.started", "task_id": TASK_ID, "first_event_sha256": event_sha, "host_owned": True},
        "locked_final_adjudication": {"json": A_REF, "readable": A_MD_REF, "handoff": {"path": root_rel(a_handoff_path), "sha256": A_HANDOFF_SHA}, "task_id": a["task_id"], "disposition": "rework-required", "scope_receipt": "RCP-20261011-5003"},
        "locked_counter_review": {"path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.json", "sha256": OLD_C_JSON, "readable_path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review.md", "readable_sha256": "5F07C0A40DC33DD955F57AE3E61A9C2B0748B6634C4FFAB368279B7620418DC6", "handoff": {"path": C_HANDOFF_REL, "sha256": C_HANDOFF_SHA}},
        "previous_producer": {"path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json", "sha256": OLD_P_JSON, "readable_path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md", "readable_sha256": "BFCF17530D4BBFC506B8E559061EA4B1B1DDE5791ACB6F388E094418F9F80E88"},
        "inherited_project_chain": {"old_receipt_ids": ["RCP-20261011-5001", "RCP-20261011-5002", "RCP-20261011-5003"], "disposition": "rework-required; closed and not continued", "scope": "same old D9A4 attempt; not current producer/reviewer/adjudicator identities"},
        "repair_ledger": repair_ledger,
        "inherited_scope": {
            "A_complete_inputs_reviewed": 284,
            "A_outputs_reviewed": 3,
            "new_inputs": 37,
            "current_note_successors": 26,
            "NAME_proposals": 3,
            "FORM_successors": 5,
            "origin_successors": 8,
            "artifact_use_cases": 7,
            "claim_support_supplements": 2,
            "active_old_supported_origin_dependencies_preserved": 13,
            "active_old_reviewed_NAME_dependencies_preserved": 106,
            "unchanged_unproblematic_additions_reopened": 0,
            "bounded_closure_warnings_reopened": 0,
            "1457_reuse_research_reopened": False,
            "exclusion_pool_exhaustively_reopened": False,
        },
        "current_candidate_counts": {"inputs": screening0.get("input_total"), "groups": len(screening0.get("groups", [])), "items": report0.get("item_count"), "active_items": report0.get("active_item_count")},
        "name_structure_status": "All three Chinese structure rows retain the A-adopted structure, proposed status and blank review receipt; no English name or rendering is selected.",
        "source_and_prior_limits": {"M1_critical_sha256": critical_sha, "prior_snapshot_sha256": PRIOR_SHA, "prior_snapshot_status": "stale predecessor only", "source_registry_changed": False, "new_external_claims": 0},
        "review_chain": {"producer_receipt_id": P_RECEIPT, "counter_review_receipt_id_reserved_only": C_RECEIPT, "adjudication_receipt_id_reserved_only": A_RECEIPT, "future_task_ids_or_outputs_created": False, "next_review": "A distinct real C reviews this locked P output; a third distinct real A reads full locked P/C and explicitly disposes each required conclusion."},
        "standard_check": {"path": CHECK_CANONICAL, "read_only_standard_pipeline": True, "formal_assembly_run": False},
        "formal_acceptance": False,
        "english_work_started": False,
        "english_work_authorized": False,
        "formal_assembly_run": False,
        "production_conclusion": "This artifact freezes the exact job-local D9A4 Chinese M2 PROJECT candidate and the seven adjudicated repairs. It does not accept M2 or replace the required new independent C5005/A5006 chain and formal root write.",
    }
    p_json_path = JOB / "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.json"
    job_write(p_json_path, json_bytes(dossier))
    p_json_sha = sha_file(p_json_path)

    # Register the actual new producer output locally using its canonical future archive path.
    p_receipt_row = {
        "receipt_id": P_RECEIPT,
        "task_id": TASK_ID,
        "role": "producer",
        "stage": "M2",
        "scope_id": "PROJECT",
        "input_sha256": input_sha,
        "output_path": P_CANONICAL,
        "output_sha256": p_json_sha,
        "review_of_receipt_id": "",
        "context_policy": "full-context",
        "status": "completed",
        "created_at": created_at,
        "notes": "本job已完成并锁定七项限域返修与完整候选；canonical归档由根正式写入。",
    }
    # task-receipts.tsv is a complete local candidate registry; its canonical output artifact is intentionally pending root archive.
    insert_receipts_preserving(receipt_path, [p_receipt_row])

    report1, final_subject, screening1, receipt_report = validate_now()
    if final_subject != subject or screening1.get("screening_sha256") != screening0.get("screening_sha256"):
        raise RuntimeError("inserting the P receipt changed the governed Chinese subject/screening digest")
    check = {
        "checked_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "validator": "scripts.novel_pipeline.validate_nomenclature(_chinese_only=True); direct current corpus from _current_corpus_for_assembly",
        "source_critical_sha256": critical_sha,
        "prior_snapshot": {"path": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json", "sha256": PRIOR_SHA, "status": "stale", "used_as": "stale predecessor witness only; no current snapshot capture"},
        "project_subject_sha256": final_subject,
        "nomenclature": {"valid": report1.get("valid"), "chinese_research_complete": report1.get("chinese_research_complete"), "acceptance_profile": report1.get("acceptance_profile"), "item_count": report1.get("item_count"), "active_item_count": report1.get("active_item_count"), "chinese_projection_sha256": report1.get("chinese_projection_sha256"), "supported_chinese_origin_claims": report1.get("supported_chinese_origin_claims"), "supported_novel_usage_claims": report1.get("supported_novel_usage_claims"), "supported_upstream_origin_claims": report1.get("supported_upstream_origin_claims"), "accepted_m2_dossiers": report1.get("accepted_m2_dossiers"), "reviewed_name_analyses": report1.get("reviewed_name_analyses"), "error_count": len(report1.get("errors", [])), "errors": report1.get("errors", []), "warning_count": len(report1.get("warnings", [])), "warnings": report1.get("warnings", [])},
        "screening": {"valid": screening1.get("valid"), "complete": screening1.get("complete"), "input_total": screening1.get("input_total"), "disposed_inputs": screening1.get("disposed_inputs"), "group_count": len(screening1.get("groups", [])), "external_required_inputs": screening1.get("external_required_inputs"), "external_satisfied_inputs": screening1.get("external_satisfied_inputs"), "identity_review_group_count": len(screening1.get("identity_review_group_ids", [])), "identity_review_group_ids": screening1.get("identity_review_group_ids", []), "inherited_item_count": len(screening1.get("inherited_item_ids", [])), "inherited_group_count": len(screening1.get("inherited_group_ids", [])), "input_census_sha256": screening1.get("input_census_sha256"), "screening_sha256": screening1.get("screening_sha256"), "error_count": len(screening1.get("errors", [])), "errors": screening1.get("errors", [])},
        "local_receipts": {"valid": receipt_report.get("valid"), "receipt_count": receipt_report.get("receipt_count"), "accepted_chains": receipt_report.get("accepted_chains"), "error_count": len(receipt_report.get("errors", [])), "errors": receipt_report.get("errors", [])},
        "acceptance": {"current_project_p_receipt": P_RECEIPT, "current_project_c_or_a_created": False, "formal_m2_accepted": False, "formal_m2_assembly_run": False, "pending_archive": P_CANONICAL, "expected_next": "root formally archives exact P; distinct real C5005 reviews its locked subject; distinct eligible A5006 adjudicates full locked P/C; root performs controlled formal write and final QA"},
    }
    check_path = JOB / "build/standard-check.json"
    job_write(check_path, json_bytes(check))

    files, tree_sha = candidate_tree(CAND)
    output_lock = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "scope_id": "M2/PROJECT",
        "subject_sha256": final_subject,
        "candidate_root": root_rel(CAND),
        "candidate_file_count": len(files),
        "candidate_tree_sha256": tree_sha,
        "files": files,
    }
    output_path = JOB / "build/output-locks.json"
    job_write(output_path, json_bytes(output_lock))
    output_sha = sha_file(output_path)

    # Readable P confirms exact repairs, limits, subject, and the observed standard check.
    screen_errs = check["screening"]["errors"]
    receipt_errs = check["local_receipts"]["errors"]
    nom_errs = check["nomenclature"]["errors"]
    md = f'''# D9A4中文M2 PROJECT限域返修生产稿

producer_task_id: {TASK_ID}  
producer_receipt_id: {P_RECEIPT}  
subject_sha256: {final_subject}

## 输入、锁稿与继承

本稿只生产当前job的候选副本。输入清单 `{INPUT_LOCK_CANONICAL}`，SHA-256 `{input_sha}`；候选完整输出锁 `{OUTPUT_LOCK_CANONICAL}`，SHA-256 `{output_sha}`；标准只读检查 `{CHECK_CANONICAL}`。候选根为 `{root_rel(CAND)}`，共{len(files)}个文件，tree SHA-256 `{tree_sha}`。真实task身份取自本job宿主 `thread.started` 首事件，SHA-256 `{event_sha}`。

完整继承并按A锁定裁定生产：`{A_JSON_REL}`（{OLD_A_JSON}，真实A task `{a['task_id']}`，handoff `{A_HANDOFF_SHA}`）；完整P/C/A对象及全部实质意见已在本任务范围读取。A审理284个输入与3个输出并以`rework-required`关闭旧尝试。本稿不是重做终裁，也不覆盖旧P/C/A。

旧P/C/A真实收据5001—5003保留为已完成／已完成／`rework-required`的旧闭合尝试，不续接；旧4001—4003仅改`status`与`notes`为stale，原task、输出、输入hash和边不动。A列出的13条旧supported origin和106条已审NAME依赖保留原值、原证据、日期与签名。当前P5004对应本真实task；C5005、A5006仅保留receipt预留值，没有伪造未来task、输出或审裁。

## 七项修复

1. **旧生命周期和依赖。** 4001—4003全部转stale，且只改状态及说明。5001—5003按真实归档凭据纳入job候选registry；5003的`rework-required`关闭旧链。本次没有把旧接受倒灌到新subject，也没有重签或撤销13条origin与106条NAME。
2. **首锚、引文与复现范围。** NOM-003362首锚为SU-000247-P0038，后续250P27/P34、259P06保留；NOM-003381首锚为SU-000655-P0019，实际原字“杂役”，P19—P22与1472/1474后出用法保留；NOM-003386首锚为SU-000645-P0035，原句“在下冉云星孙家族人”，后续647/650/651保留。NOM-003382完整“刘家”称名仍首见1472P26；655P22只作并列姓氏线索。对应条目、claim引文、输入锚锁、两份组织处置表、37项payload和recurrence_scope均已同步。
3. **公孙家。** 当前所有重复载体统一为“SU-196P80与866P59同指未证，不自动合并”；现有证据既不判断为同一对象，也不判断为不同对象。只保封仙奖励语境用法和早段世袭宝物线索，不制造身份关系。
4. **26项当前解释与实际优先级。** A的26条`current_exact_notes`逐项落入items表；各当前筛查组的既有`rationale`按条目ID写明实际采用说明、有效A路径及局部边界，避免把大组中一个条目的解释扩给其它成员。ZHOR-020255→005113、020256→004197、020257→005562、020258→004649、020259→016758、020260→003495、020261→005515、020262→006049；各新行均保持proposed且新receipt为空，只在对应小说用法限制旧claim，不并列冲突义。化灵草仅从原组移出058与19P23，按A精确语义新建单项组并标`identity_change=true`；原组其余10项不变。乾风对N02只采用A裁定的三个字段：当前解释、完整锚数组及证据附件，新增8锚、2附件；其余39项保持原字段。
5. **府壁DOS。** DOS-008004接回A锁定的successor-03完整载荷和正确DOS目标；FORM-000241的successor-04仍保留在forms表。保持`component-of→NOM-001248`及“空间层／整个洞府界”区别，不从“界内界外之中”推出确定拓扑。
6. **府壁原锚。** ZHOR-020262现定位SU-001603-P0071，完整引文为：“{anchor_quote('SU-001603-P0071')}” 新局部访问日为2026-10-11；006049旧行、旧锁与2026-08-28日期未改。
7. **四象词族背景。** NOM-003392只用现有朱雀背景解释名形，不迁004303；003393只用FB-C07作玄武名形／并列背景；003395只用FB-C04作青龙名形／并列背景，遵守BEAST81限制，不用苍龙替青龙。003394明确区分：SU-001633-P0021“西方／七宿／金”是白虎战将的自述；老朱雀反事实、战将大术及显化、虎灵P44祖先心绪各自有界。白虎与四星古籍内容只按辞书转引，不声称直读原典。上述四项维持no-additional-external，不新建正面claim或把004303/011312/011313/011332旧签名迁给新族群。

## 保留的候选值与边界

当前候选完整覆盖3,802项、{len(screening1.get('groups', []))}组；仍含37个中文新增对象、26条说明后继、3条NAME结构提案、5个FORM、8条origin后继、7条器物实际用法和2条support补件。三条NAME仍为proposed、review receipt为空；未选择英语名或译法。`research/sources.tsv`及英文正式表、N0基底和FORM-000241未被改写；没有新增外部来源行。旧D82不代替D9A4；BFBA prior仍为stale，只作为历史前驱。未重开29个无问题对象、10个有界关闭警告、1457复用研究或排除池。

## 只读标准检查与状态

标准管道在{check['checked_at']}运行。屏查：valid={check['screening']['valid']}，complete={check['screening']['complete']}，{check['screening']['input_total']}输入／{check['screening']['group_count']}组，错误{check['screening']['error_count']}。Nomenclature：valid={check['nomenclature']['valid']}，中文研究complete={check['nomenclature']['chinese_research_complete']}，错误{check['nomenclature']['error_count']}。本地registry：valid={check['local_receipts']['valid']}，错误{check['local_receipts']['error_count']}。

标准检查报告为准；屏查错误：{json.dumps(screen_errs, ensure_ascii=False)}。Nomenclature错误：{json.dumps(nom_errs, ensure_ascii=False)}。Registry错误：{json.dumps(receipt_errs, ensure_ascii=False)}。若本job本地registry指出P5004 canonical输出尚未归档，这是根正式写入前的路径状态；没有据此伪报接受。

本产物仅为真实P生产并冻结完整候选。未进行正式装配，M2未接受，M4/TP5、试译、全文翻译与发布均未开展。下一步由真实独立C按锁定P反审，再由第三真实A完整读取P/C链裁定；主任务只核范围、版本与接口并作正式受控写入。
'''
    p_md_path = JOB / "data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.producer.md"
    job_write(p_md_path, md.encode("utf-8"))

    # Final evidence locks for the next independent task; no future C/A artifact is fabricated.
    p_md_sha = sha_file(p_md_path)
    final_registry_sha = sha_file(receipt_path)
    handoff = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "stage": "M2",
        "scope_id": "PROJECT",
        "producer_receipt_id": P_RECEIPT,
        "producer_output_path": P_CANONICAL,
        "producer_output_sha256": p_json_sha,
        "producer_readable_path": root_rel(p_md_path),
        "producer_readable_sha256": p_md_sha,
        "input_manifest_path": root_rel(input_path),
        "input_manifest_sha256": input_sha,
        "output_locks_path": root_rel(output_path),
        "output_locks_sha256": output_sha,
        "candidate_root": root_rel(CAND),
        "candidate_file_count": len(files),
        "candidate_tree_sha256": tree_sha,
        "standard_check_path": root_rel(check_path),
        "standard_check_sha256": sha_file(check_path),
        "candidate_registry_path": root_rel(receipt_path),
        "candidate_registry_sha256": final_registry_sha,
        "subject_sha256": final_subject,
        "screening_sha256": screening1.get("screening_sha256"),
        "next_receipts_reserved_only": {"counter_review": C_RECEIPT, "adjudication": A_RECEIPT},
        "future_task_ids_or_outputs_created": False,
        "formal_acceptance": False,
    }
    handoff_path = JOB / "build/handoff-locks.json"
    job_write(handoff_path, json_bytes(handoff))

    # Ensure all original candidate files outside the explicit repair surfaces stayed byte-identical.
    allowed_changed = {
        "task-receipts.tsv", "id-reservations.json", "producer-input-locks.json", "source-version-binding.json",
        "nomenclature/items.tsv", "nomenclature/chinese-origins.tsv", "nomenclature/dossiers.tsv",
        "nomenclature/input-dispositions.json", "nomenclature/manifest.json",
        "chinese-successors/field-diff.jsonl", "chinese-successors/dossier-successors.jsonl",
        "chinese-successors/origin-id-reservations.jsonl", "chinese-successors/origin-successors-sidecar-only.jsonl",
        "chinese-successors/organizations-seven-bounded-dispositions.tsv", "chinese-successors/organizations-source-dispositions.tsv",
        "chinese-successors/organizations-37-reserved-map.jsonl", "chinese-successors/m2-screening-additions-37.jsonl",
    }
    for rel, digest in base_files.items():
        if rel not in allowed_changed and sha_file(CAND / rel) != digest:
            raise RuntimeError(f"unexpected candidate file modified: {rel}")
    if len(files) != 68:
        raise RuntimeError(f"candidate file count changed unexpectedly: {len(files)}")
    print(json.dumps({
        "task_id": TASK_ID,
        "producer_receipt_id": P_RECEIPT,
        "producer_json_sha256": p_json_sha,
        "producer_md_sha256": p_md_sha,
        "subject_sha256": final_subject,
        "screening_sha256": screening1.get("screening_sha256"),
        "input_count": screening1.get("input_total"),
        "group_count": len(screening1.get("groups", [])),
        "candidate_file_count": len(files),
        "candidate_tree_sha256": tree_sha,
        "screening_valid": check["screening"]["valid"],
        "screening_errors": check["screening"]["error_count"],
        "nomenclature_valid": check["nomenclature"]["valid"],
        "nomenclature_errors": check["nomenclature"]["error_count"],
        "local_receipts_valid": check["local_receipts"]["valid"],
        "local_receipt_errors": check["local_receipts"]["error_count"],
        "formal_acceptance": False,
        "formal_assembly_run": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
