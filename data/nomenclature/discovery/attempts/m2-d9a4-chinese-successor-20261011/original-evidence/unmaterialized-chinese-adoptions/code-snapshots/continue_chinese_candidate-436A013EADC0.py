#!/usr/bin/env python3
"""Continue the ED02 Chinese candidate with this job's authorized materialization.

This is a mechanical, reproducible continuation. It does not adjudicate, bind a
source version, write formal tables, issue receipts, or claim acceptance.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Iterable


ED_JOB = Path("build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-02")
ED_PACKAGE = ED_JOB / "build/chinese-successor-candidate"
ED_CANDIDATE = ED_PACKAGE / "candidate"
RESERVATION = Path("data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json")
M1_D9A4_MANIFEST = Path(
    "build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/"
    "candidate-reproduction-01/candidate-build/manifests/paragraphs.jsonl"
)
CURRENT_MANIFEST = Path("build/manifests/paragraphs.jsonl")
CURRENT_CRITICAL = Path("build/zh-critical.txt")
ORG_A_DIR = Path("data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final")
SEVEN_A_DIR = Path("data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final")

EXPECTED = {
    "ed_handoff": "43EBE3A1A98375A85C59DC0C48D4BEC507B515A5ACFA4D6B73838FAEC40EB586",
    "ed_delivery": "8DD87FEA0340BDF40CCDDB4ADA1568CC795F24EA7BA0856A0831228419018B27",
    "ed_output_locks": "50C0E0613C65EA7AF6D33040BC248BE87D7D16706131747AEEED4B7B02A9D613",
    "ed_producer_input_locks": "71F5F5CD75F247CD791FB4CB2FB940CD09BCCBFFB42DA01DB427E1F06E52E233",
    "reservation": "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01",
    "org_a": "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3",
    "org_payload": "6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1",
    "old_dispositions": "CA0B6D991836D457EA662F0D29DDB8BDD0A4907B65AA1D9614B480974279C75B",
    "final_dispositions": "9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23",
    "seven_a": "C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427",
    "current_critical": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "current_manifest": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
    "d9a4_manifest": "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204",
    "d9a4_critical": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A",
}


def fail(message: str) -> None:
    raise RuntimeError(message)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def relpath(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            fail(f"invalid JSONL at {path}:{line_no}: {exc}")
        if not isinstance(row, dict):
            fail(f"expected JSON object at {path}:{line_no}")
        rows.append(row)
    return rows


def jsonl_bytes(rows: Iterable[dict[str, Any]]) -> bytes:
    return ("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)).encode("utf-8")


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames is None:
            fail(f"missing TSV header: {path}")
        rows = list(reader)
        return list(reader.fieldnames), rows


def canonical_value_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def field_change(
    *, table: str, row_key: str, field: str, old: Any, new: Any,
    producer: dict[str, str], adjudication: dict[str, str], operation: str,
    scope: str, formal_acceptance: bool = False, subject_binding: str = "unbound",
) -> dict[str, Any]:
    def digest(value: Any) -> str:
        raw = value.encode("utf-8") if isinstance(value, str) else canonical_value_bytes(value)
        return sha_bytes(raw)

    return {
        "table": table,
        "row_key": row_key,
        "field": field,
        "old": old,
        "new": new,
        "old_sha256_utf8": digest(old),
        "new_sha256_utf8": digest(new),
        "producer_payload": producer,
        "adjudication": adjudication,
        "candidate_operation": operation,
        "scope_note": scope,
        "formal_acceptance": formal_acceptance,
        "M2_subject_binding": subject_binding,
    }


def paragraph_refs(anchor_text: str) -> list[str]:
    """Expand SU paragraph ranges and slash continuations without inventing IDs."""
    result: list[str] = []
    base_pattern = re.compile(r"SU-(\d{6})-P(\d{4})")
    for base in base_pattern.finditer(anchor_text):
        unit, first = base.group(1), int(base.group(2))
        p = base.end()
        numbers = [first]
        range_match = re.match(r"[—–-]P?(\d{4})", anchor_text[p:])
        if range_match:
            last = int(range_match.group(1))
            if last < first or last - first > 100:
                fail(f"invalid paragraph range in anchor: {anchor_text}")
            numbers = list(range(first, last + 1))
            p += range_match.end()
        while True:
            slash = re.match(r"/P(\d{4})", anchor_text[p:])
            if not slash:
                break
            number = int(slash.group(1))
            p += slash.end()
            end = re.match(r"[—–-]P?(\d{4})", anchor_text[p:])
            if end:
                last = int(end.group(1))
                if last < number or last - number > 100:
                    fail(f"invalid slash paragraph range in anchor: {anchor_text}")
                numbers.extend(range(number, last + 1))
                p += end.end()
            else:
                numbers.append(number)
        result.extend(f"SU-{unit}-P{n:04d}" for n in numbers)
    return list(dict.fromkeys(result))


def load_manifest(path: Path, needed_ids: set[str]) -> dict[str, dict[str, Any]]:
    # The paragraph manifests are large. Retain only explicitly needed anchors.
    data: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            pid = row.get("paragraph_id")
            if not pid:
                fail(f"manifest row lacks paragraph_id: {path}:{line_no}")
            if pid in needed_ids:
                data[pid] = {
                    "source_unit_id": row.get("source_unit_id"),
                    "source_line": row.get("source_line"),
                    "zh_critical": row.get("zh_critical", ""),
                }
    return data


def parse_stdout_identity(path: Path) -> tuple[str, int]:
    with path.open("r", encoding="utf-8") as f:
        first = f.readline()
    if not first:
        fail(f"stdout.jsonl has no thread.started record: {path}")
    record = json.loads(first)
    if record.get("type") != "thread.started" or not record.get("thread_id"):
        fail(f"stdout.jsonl first line is not this invocation's thread.started: {path}")
    return str(record["thread_id"]), 1


def input_lock(path: Path, root: Path, label: str) -> dict[str, Any]:
    return {"label": label, "path": relpath(path, root), "sha256": sha_file(path), "bytes": path.stat().st_size}


def update_candidate(out_root: Path, repo: Path, job: Path, task_id: str) -> dict[str, Any]:
    candidate = out_root / "candidate"
    src = repo / ED_CANDIDATE
    if not src.is_dir():
        fail(f"ED02 candidate missing: {src}")

    base_lock_path = repo / ED_PACKAGE / "output-locks.json"
    base_lock = read_json(base_lock_path)
    if base_lock.get("count") != 80 or len(base_lock.get("files", [])) != 80:
        fail("ED02 candidate output lock no longer has the declared 80 files")
    for entry in base_lock["files"]:
        p = repo / ED_PACKAGE / entry["path"]
        if not p.is_file() or sha_file(p) != entry["sha256"] or p.stat().st_size != entry["bytes"]:
            fail(f"ED02 candidate input lock mismatch: {entry['path']}")

    if out_root.exists():
        own_marker = out_root / "handoff-locks.json"
        if own_marker.exists():
            marker = read_json(own_marker)
            if marker.get("preparation_task", {}).get("task_id") != task_id:
                fail("refusing to replace an output not created by this invocation")
        else:
            # A prior interrupted run may have copied the pristine ED02 tree and
            # stopped before writing its handoff. Only remove it if it is still an
            # exact copy and contains no other output.
            if {p.name for p in out_root.iterdir()} != {"candidate"}:
                fail(f"output exists without this job's handoff marker: {out_root}")
            copied = out_root / "candidate"
            for entry in base_lock["files"]:
                if not entry["path"].startswith("candidate/"):
                    continue
                p = copied / Path(entry["path"]).relative_to("candidate")
                if not p.is_file() or sha_file(p) != entry["sha256"] or p.stat().st_size != entry["bytes"]:
                    fail("refusing to replace a partial or modified unmarked output")
        resolved_root = out_root.resolve()
        resolved_build = out_root.parent.resolve()
        if resolved_root.parent != resolved_build:
            fail("refusing recursive removal outside this job's build directory")
        shutil.rmtree(resolved_root)

    out_root.mkdir(parents=True)
    shutil.copytree(src, candidate)
    # Create the identity marker before any candidate mutation so an interrupted
    # run can be safely recognized and rebuilt on the next invocation.
    write_json(out_root / "handoff-locks.json", {
        "status": "this invocation's job-local candidate is being rebuilt",
        "preparation_task": {"task_id": task_id},
    })
    return base_lock


def main() -> int:
    script = Path(__file__).resolve()
    job = script.parent.parent.resolve()
    build = script.parent.resolve()
    repo = None
    for parent in script.parents:
        if (parent / "AGENTS.md").is_file() and (parent / "scripts" / "novel_pipeline.py").is_file():
            repo = parent
            break
    if repo is None:
        fail("could not locate repository root from this job")
    repo = repo.resolve()
    if build != (job / "build").resolve():
        fail("script must remain in this job's build directory")

    stdout = job / "stdout.jsonl"
    task_id, task_line = parse_stdout_identity(stdout)
    out_root = build / "chinese-successor-candidate"
    if out_root.resolve().parent != build:
        fail("candidate output must remain directly under this job's build directory")

    # Verify the inherited package handoff before copying candidate files.
    for rel, expected in (
        (ED_PACKAGE / "handoff-locks.json", EXPECTED["ed_handoff"]),
        (ED_PACKAGE / "delivery.md", EXPECTED["ed_delivery"]),
        (ED_PACKAGE / "output-locks.json", EXPECTED["ed_output_locks"]),
        (ED_CANDIDATE / "producer-input-locks.json", EXPECTED["ed_producer_input_locks"]),
    ):
        p = repo / rel
        if sha_file(p) != expected:
            fail(f"ED02 inherited lock mismatch: {rel}")

    base_lock = update_candidate(out_root, repo, job, task_id)
    c = out_root / "candidate"

    # Preserve exact upstream candidate bytes except for the additions expressly
    # authorized in this handover.
    items_path = c / "nomenclature/items.tsv"
    origins_path = c / "nomenclature/chinese-origins.tsv"
    source_table_path = c / "chinese-successors/organizations-seven-bounded-dispositions.tsv"
    old_source_table_path = c / "chinese-successors/organizations-source-dispositions.tsv"
    map_path = c / "chinese-successors/organizations-37-reserved-map.jsonl"
    inputs_path = c / "chinese-successors/m2-screening-additions-37.jsonl"
    field_diff_path = c / "chinese-successors/field-diff.jsonl"

    original_items_bytes = items_path.read_bytes()
    original_origins_bytes = origins_path.read_bytes()
    original_dispositions_bytes = source_table_path.read_bytes()
    original_old_dispositions_bytes = old_source_table_path.read_bytes()
    original_sources_bytes = (c / "research/sources.tsv").read_bytes()
    original_forms_bytes = (c / "nomenclature/forms.tsv").read_bytes()
    original_names_bytes = (c / "nomenclature/name-analysis.tsv").read_bytes()
    original_dossiers_bytes = (c / "nomenclature/dossiers.tsv").read_bytes()
    original_input_dispositions_bytes = (c / "nomenclature/input-dispositions.json").read_bytes()
    original_sidecar_bytes = (c / "chinese-successors/origin-successors-sidecar-only.jsonl").read_bytes()

    reservation_path = repo / RESERVATION
    if sha_file(reservation_path) != EXPECTED["reservation"]:
        fail("37-object identifier reservation hash changed")
    reservation = read_json(reservation_path)
    reserved = {row["local_key"]: row for row in reservation.get("items", [])}
    if len(reserved) != 37 or {row["item_id"] for row in reserved.values()} != {
        f"NOM-{n:06d}" for n in range(3359, 3396)
    }:
        fail("37-object reservation no longer maps exactly NOM-003359 through NOM-003395")

    map_rows = read_jsonl(map_path)
    map_by_key = {row["candidate_local_key"]: row for row in map_rows}
    if len(map_by_key) != 37 or set(map_by_key) != set(reserved):
        fail("37 adjudicated payload map and root reservation keys differ")
    if any(row.get("payload", {}).get("外部正面源流主张") is not None for row in map_rows):
        fail("37 payload unexpectedly contains a positive external-origin claim")

    current_critical_path = repo / CURRENT_CRITICAL
    current_manifest_path = repo / CURRENT_MANIFEST
    d9a4_manifest_path = repo / M1_D9A4_MANIFEST
    if sha_file(current_critical_path) != EXPECTED["current_critical"]:
        fail("formal B571 critical text hash changed")
    if sha_file(current_manifest_path) != EXPECTED["current_manifest"]:
        fail("formal B571 paragraph manifest hash changed")
    if sha_file(d9a4_manifest_path) != EXPECTED["d9a4_manifest"]:
        fail("locked D9A4 candidate paragraph manifest hash changed")
    required_anchors: set[str] = set()
    for map_row in map_rows:
        for raw_anchor in map_row.get("payload", {}).get("稳定锚", []):
            required_anchors.update(paragraph_refs(raw_anchor))
    current_manifest = load_manifest(current_manifest_path, required_anchors)
    d9a4_manifest = load_manifest(d9a4_manifest_path, required_anchors)

    source_ids = {row["source_id"] for row in read_tsv(c / "research/sources.tsv")[1]}
    old_disposition_rows = read_tsv(old_source_table_path)[1]
    final_disposition_rows = read_tsv(source_table_path)[1]
    key_col = "行键（仅本job）"
    old_by_key = {row[key_col]: row for row in old_disposition_rows}
    final_by_key = {row[key_col]: row for row in final_disposition_rows}
    if len(old_by_key) != 69 or len(final_by_key) != 69:
        fail("the inherited and final seven-bounded disposition tables must each have 69 rows")
    if sha_file(old_source_table_path) != EXPECTED["old_dispositions"]:
        fail("inherited 69-row disposition table hash changed")
    if sha_file(source_table_path) != EXPECTED["final_dispositions"]:
        fail("final 69-row disposition table hash changed")

    changed_disposition_fields: list[tuple[str, str, str]] = []
    for key in sorted(old_by_key):
        for field in old_by_key[key]:
            if old_by_key[key][field] != final_by_key[key][field]:
                changed_disposition_fields.append((key, field, old_by_key[key][field]))
    expected_changed = {
        ("E006", "最小中文义与词界"),
        ("E018", "处分"), ("E018", "P既有报告与理由"), ("E018", "声源／条件／同指限制"),
        ("R006", "声源／条件／同指限制"), ("R009", "本案挂接提案"),
        ("R016", "P既有报告与理由"), ("R016", "声源／条件／同指限制"),
        ("R037", "固定表对照"), ("R037", "本案挂接提案"),
        ("R043", "固定表对照"), ("R043", "最小中文义与词界"),
    }
    if {(key, field) for key, field, _ in changed_disposition_fields} != expected_changed:
        fail("the final disposition successor no longer has the expected seven rows / twelve fields")

    item_fields, item_rows = read_tsv(items_path)
    item_by_id = {row["item_id"]: row for row in item_rows}
    if len(item_by_id) != len(item_rows) or len(item_rows) != 3338:
        fail("ED02 inherited candidate must contain 3,338 unique NOM rows before additions")

    # Build exact 37 row additions from the adjudicated payload, root-reserved IDs,
    # and literal source occurrences at the already locked anchors.
    source_choices: dict[str, dict[str, Any]] = {}
    new_item_rows: list[dict[str, str]] = []
    anchors_checked: dict[str, list[str]] = {}
    verified_source_ids: set[str] = set()
    for local_key in sorted(map_by_key, key=lambda k: reserved[k]["item_id"]):
        map_row = map_by_key[local_key]
        payload = map_row["payload"]
        item_id = reserved[local_key]["item_id"]
        if item_id in item_by_id:
            fail(f"reserved NOM ID already exists in ED02 candidate: {item_id}")

        anchors: list[str] = []
        for raw_anchor in payload.get("稳定锚", []):
            expanded = paragraph_refs(raw_anchor)
            if not expanded:
                fail(f"adopted source anchor did not resolve to SU paragraph IDs: {local_key}: {raw_anchor}")
            anchors.extend(expanded)
        anchors = list(dict.fromkeys(anchors))
        for anchor in anchors:
            if anchor not in current_manifest:
                fail(f"A anchor missing from current B571 manifest: {local_key} {anchor}")
            if anchor not in d9a4_manifest:
                fail(f"A anchor missing from pending D9A4 manifest: {local_key} {anchor}")

        input_label = reserved[local_key]["input_label"]
        adopted_surface = payload["中文表层名"]
        # A slash label can bundle context plus the actual surface, or two literal
        # forms. Use only a form explicitly present in A's adopted payload and in
        # its stable source anchors; do not create an alias/form record here.
        surface_options = [part.strip() for part in re.split(r"[／/]​?", adopted_surface) if part.strip()]
        if not surface_options:
            surface_options = [adopted_surface.strip()]
        literal_hits: list[tuple[int, str, str]] = []
        for surface in surface_options:
            for anchor in anchors:
                para = current_manifest[anchor]
                if surface and surface in para["zh_critical"]:
                    d9_para = d9a4_manifest[anchor]
                    if surface not in d9_para["zh_critical"]:
                        fail(f"selected surface differs between B571 and D9A4 at {anchor}: {surface}")
                    literal_hits.append((int(para["source_line"]), surface, anchor))
        if not literal_hits:
            fail(f"no A-adopted surface is literal at its stable anchor: {local_key} {adopted_surface}")
        literal_hits.sort(key=lambda hit: (hit[0], hit[2], hit[1]))
        first_line, chosen_surface, chosen_anchor = literal_hits[0]
        if input_label != adopted_surface:
            # Labels are provenance, but an unexpected discrepancy needs human
            # interpretation; this job does not reconcile it by guessing.
            fail(f"root input label differs from A-adopted surface for {local_key}")
        source_unit = current_manifest[chosen_anchor]["source_unit_id"]
        if not source_unit:
            fail(f"manifest anchor has no source_unit_id: {chosen_anchor}")

        disposition = final_by_key.get(local_key)
        if not disposition:
            fail(f"final seven-bounded disposition table lacks {local_key}")
        cited_sources = re.findall(r"SRC-[A-Z0-9]+(?:-[A-Z0-9]+)*", disposition["可复用证据"])
        cited_sources.extend(re.findall(r"SRC-[A-Z0-9]+(?:-[A-Z0-9]+)*", payload["可复用证据"]))
        missing_sources = sorted(set(cited_sources) - source_ids)
        if missing_sources:
            fail(f"unresolved existing evidence source IDs for {local_key}: {missing_sources}")
        verified_source_ids.update(cited_sources)

        notes_parts = [
            f"本书义：{payload['最小本书义']}",
            f"裁定类别建议（待适用后续确认）：{payload['建议类别']}",
            f"登记对照：{payload['登记对照']}",
            f"声源与适用边界：{payload['声源与适用边界']}",
            f"必要关系：{payload['必要关系']}",
            f"可复用证据：{payload['可复用证据']}",
            f"锚点核对：{chosen_anchor}（B571与未安装D9A4候选均有该字面；本行暂取最早命中字面 {chosen_surface}）。",
            f"筛查输入：item:{item_id}／{local_key}；仍待独立M2 P/C/A与subject binding。",
        ]
        if len(surface_options) > 1:
            notes_parts.append(
                f"输入标签保留原形“{adopted_surface}”；候选表层仅为锚中可核的字面选择，canonical form及别名关系仍待真实M2 P确认。"
            )
        notes = "；".join(notes_parts) + "。"
        row = {
            "item_id": item_id,
            "zh_form": chosen_surface,
            "kind": "organization",
            "first_source_unit": source_unit,
            "context_anchor": chosen_anchor,
            "depth": "",
            "cultural_density": "",
            "recurrence_scope": "",
            "mistranslation_risk": "",
            "source_status": "clean",
            "alignment_issue_ids": "",
            "research_status": "inventoried",
            "canonical_owner_id": "",
            "notes": notes,
        }
        if list(row) != item_fields:
            fail("NOM row field order differs from candidate items.tsv schema")
        for field, value in row.items():
            if any(ch in value for ch in "\t\r\n"):
                fail(f"TSV unsafe character in {item_id}.{field}")
        new_item_rows.append(row)
        source_choices[local_key] = {
            "item_id": item_id,
            "input_label": input_label,
            "adopted_surface": adopted_surface,
            "selected_surface": chosen_surface,
            "source_line": first_line,
            "first_source_unit": source_unit,
            "context_anchor": chosen_anchor,
            "all_verified_anchors": anchors,
        }

    # Append without reserializing any inherited TSV bytes.
    with items_path.open("ab") as f:
        if original_items_bytes and not original_items_bytes.endswith((b"\n", b"\r")):
            f.write(b"\n")
        for row in new_item_rows:
            f.write("\t".join(row[field] for field in item_fields).encode("utf-8") + b"\n")

    # Attach every screening input to the complete final 69-row disposition table
    # and exact matching row. Keep screening and subject acceptance pending.
    screening_rows = read_jsonl(inputs_path)
    if len(screening_rows) != 37 or {row["candidate_local_key"] for row in screening_rows} != set(map_by_key):
        fail("ED02 screening additions no longer contain the exact 37 organization inputs")
    source_table_sha = sha_file(source_table_path)
    local_source_table_path = (
        Path(relpath(job, repo)) / "build/chinese-successor-candidate/candidate/"
        "chinese-successors/organizations-seven-bounded-dispositions.tsv"
    ).as_posix()
    input_changes: list[dict[str, Any]] = []
    producer_ref = {"path": "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/P-CX-payload-proposals.jsonl", "sha256": EXPECTED["org_payload"]}
    org_a_ref = {"path": "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md", "sha256": EXPECTED["org_a"]}
    for screening in screening_rows:
        local_key = screening["candidate_local_key"]
        matching = dict(final_by_key[local_key])
        old_pointer = screening.get("source_disposition_artifact")
        old_disposition = screening.get("candidate_source_dispositions")
        new_pointer = {"path": local_source_table_path, "sha256": source_table_sha}
        if old_pointer != new_pointer:
            input_changes.append(field_change(
                table="m2-screening-additions-37.jsonl", row_key=screening["input_id"],
                field="source_disposition_artifact", old=old_pointer, new=new_pointer,
                producer=producer_ref, adjudication=org_a_ref,
                operation="attach-complete-final-69-row-P-A-disposition-table",
                scope="Pointer only; no screening or subject status change.",
            ))
        if old_disposition != [matching]:
            input_changes.append(field_change(
                table="m2-screening-additions-37.jsonl", row_key=screening["input_id"],
                field="candidate_source_dispositions", old=old_disposition, new=[matching],
                producer=producer_ref, adjudication=org_a_ref,
                operation="replace-inherited-old-69-table-row-with-exact-final-row",
                scope="Use the final adjudicated row; preserve the input's pending M2 screening state.",
            ))
        screening["source_disposition_artifact"] = new_pointer
        screening["candidate_source_dispositions"] = [matching]
        if screening.get("M2_screening_status") != "pending separate M2 P/C/A and subject binding":
            fail(f"screening input is not pending as expected: {screening['input_id']}")
    inputs_path.write_bytes(jsonl_bytes(screening_rows))

    # The 12 changed cells are explicitly recorded against the inherited old table
    # and already-present final table; neither locked source table is rewritten.
    for key, field, old_value in changed_disposition_fields:
        new_value = final_by_key[key][field]
        input_changes.append(field_change(
            table="organizations-seven-bounded-dispositions.tsv", row_key=key,
            field=field, old=old_value, new=new_value,
            producer={"path": "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/P-candidate-dispositions.tsv", "sha256": EXPECTED["final_dispositions"]},
            adjudication={"path": "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/adjudication.md", "sha256": EXPECTED["seven_a"]},
            operation="consume-existing-final-successor-cell; retain-old-table-as-provenance",
            scope="One of the exact seven rows / twelve field changes between inherited ED source table and final A table.",
        ))

    # Project ZHOR-020256 into the existing TSV while reversibly escaping only its
    # multiline evidence cell. The original JSONL and predecessor remain untouched.
    sidecars = read_jsonl(c / "chinese-successors/origin-successors-sidecar-only.jsonl")
    sidecar_matches = [x for x in sidecars if x.get("candidate_row", {}).get("claim_id") == "ZHOR-020256"]
    if len(sidecar_matches) != 1:
        fail("expected one ZHOR-020256 sidecar payload")
    claim = dict(sidecar_matches[0]["candidate_row"])
    raw_evidence = claim["evidence_excerpt_or_fact"]
    escaped_evidence = json.dumps(raw_evidence, ensure_ascii=False)[1:-1]
    if json.loads('"' + escaped_evidence + '"') != raw_evidence:
        fail("ZHOR-020256 evidence serialization is not exactly reversible")
    if any(ch in escaped_evidence for ch in "\t\r\n"):
        fail("serialized ZHOR-020256 evidence still contains TSV control characters")
    claim["evidence_excerpt_or_fact"] = escaped_evidence
    origins_header, origins_before = read_tsv(origins_path)
    if origins_header != list(read_tsv(c / "nomenclature/chinese-origins.tsv")[0]):
        fail("unexpected origins table header")
    origin_by_id = {row["claim_id"]: row for row in origins_before}
    if "ZHOR-020256" in origin_by_id:
        fail("ZHOR-020256 is already in the copied TSV; refusing a duplicate")
    predecessor = origin_by_id.get("ZHOR-004197")
    if not predecessor or predecessor["accessed_at"] != "2026-08-28":
        fail("ZHOR-004197 predecessor or original access date changed")
    reserved_claims = {f"ZHOR-{n:06d}" for n in [20255, 20256, 20257, 20258, 20259, 20260, 20261, 20262]}
    existing_claims = set(origin_by_id)
    if "ZHOR-020256" in existing_claims or any(
        claim_id not in existing_claims for claim_id in reserved_claims if claim_id != "ZHOR-020256"
    ):
        fail("the eight held ZHOR reservations do not match the seven inherited table rows plus sidecar-only 20256")
    row_bytes_buffer = []
    from io import StringIO
    sio = StringIO(newline="")
    writer = csv.DictWriter(sio, fieldnames=origins_header, delimiter="\t", lineterminator="\n", extrasaction="raise")
    writer.writerow(claim)
    serialized_row = sio.getvalue().encode("utf-8")
    raw_table = origins_path.read_bytes()
    newline = b"\r\n" if b"\r\n" in raw_table else b"\n"
    target = b"ZHOR-020257\t"
    insertion = raw_table.find(target)
    if insertion < 0 or raw_table.find(target, insertion + 1) >= 0:
        fail("cannot find the unique ZHOR-020257 insertion point")
    if insertion > 0 and raw_table[insertion - 1:insertion] != newline[-1:]:
        fail("ZHOR insertion point is not at a TSV row boundary")
    if not serialized_row.endswith(newline):
        serialized_row = serialized_row.rstrip(b"\n") + newline
    origins_path.write_bytes(raw_table[:insertion] + serialized_row + raw_table[insertion:])

    # Update the pre-existing ZHOR field-diff row in place; preserve the original
    # multiline value in the diff and identify the lossless TSV encoding.
    field_diffs = read_jsonl(field_diff_path)
    zhor_diffs = [d for d in field_diffs if d.get("row_key") == "ZHOR-020256"]
    if len(zhor_diffs) != 1:
        fail("expected exactly one inherited field-diff entry for ZHOR-020256")
    zhor_diff = zhor_diffs[0]
    if zhor_diff.get("new_candidate_row", {}).get("evidence_excerpt_or_fact") != raw_evidence:
        fail("inherited ZHOR field diff does not preserve the exact sidecar evidence")
    zhor_diff["new_candidate_row"]["evidence_excerpt_or_fact"] = escaped_evidence
    zhor_diff["candidate_operation"] = "append-proposed-row-with-reversible-JSON-string-TSV-escape"
    zhor_diff["scope_note"] = "Only evidence cell serialization changes; claim, locator, source, date, predecessor and uncertainty remain exact; real P confirmation remains required."
    zhor_diff["tsv_serialization"] = {
        "field": "evidence_excerpt_or_fact",
        "method": "JSON string content without surrounding quote characters, stored as one TSV cell",
        "original_value": raw_evidence,
        "candidate_value": escaped_evidence,
        "original_sha256_utf8": sha_bytes(raw_evidence.encode("utf-8")),
        "candidate_sha256_utf8": sha_bytes(escaped_evidence.encode("utf-8")),
        "round_trip_verified": True,
        "claim_meaning_changed": False,
    }

    # Add exact NOM row, input-link, 69-row disposition, and final-table cell diffs.
    for row in new_item_rows:
        key = next(k for k, v in source_choices.items() if v["item_id"] == row["item_id"])
        input_changes.append(field_change(
            table="items.tsv", row_key=row["item_id"], field="candidate row addition",
            old=None, new=row, producer=producer_ref, adjudication=org_a_ref,
            operation="append-A-bounded-Chinese-object-with-reserved-NOM-ID",
            scope=f"Local key {key}; no FORM, owner, English field, positive cultural claim, or acceptance state added.",
        ))
    field_diffs.extend(input_changes)
    field_diff_path.write_bytes(jsonl_bytes(field_diffs))

    # Focused verification of exact values, linkages, anchors and preservation.
    item_header_after, item_rows_after = read_tsv(items_path)
    new_by_id = {row["item_id"]: row for row in item_rows_after}
    if len(item_rows_after) != 3375 or len(new_by_id) != 3375:
        fail("candidate NOM row count is not the expected 3,375 after 37 additions")
    if item_header_after != item_fields:
        fail("items.tsv header changed")
    if items_path.read_bytes()[:len(original_items_bytes)] != original_items_bytes:
        fail("inherited items.tsv bytes changed before appended rows")
    for row in new_item_rows:
        current = new_by_id.get(row["item_id"])
        if current != row:
            fail(f"candidate NOM row does not match the prepared value: {row['item_id']}")
        if current["canonical_owner_id"] or any(current[k] for k in ("depth", "cultural_density", "recurrence_scope", "mistranslation_risk")):
            fail(f"unadjudicated metadata or owner was invented for {row['item_id']}")
    if sha_file(source_table_path) != EXPECTED["final_dispositions"] or source_table_path.read_bytes() != original_dispositions_bytes:
        fail("final 69-row disposition table was modified")
    if old_source_table_path.read_bytes() != original_old_dispositions_bytes:
        fail("inherited old 69-row disposition table was modified")
    if len(read_jsonl(inputs_path)) != 37:
        fail("screening input count changed")
    final_inputs = read_jsonl(inputs_path)
    for screening in final_inputs:
        local_key = screening["candidate_local_key"]
        if screening["source_disposition_artifact"] != {"path": local_source_table_path, "sha256": EXPECTED["final_dispositions"]}:
            fail(f"final 69-row table pointer missing from {local_key}")
        if screening["candidate_source_dispositions"] != [final_by_key[local_key]]:
            fail(f"final disposition row not attached exactly for {local_key}")
        if screening["external_positive_claims"]:
            fail(f"positive external claim was introduced for {local_key}")
        if screening["M2_screening_status"] != "pending separate M2 P/C/A and subject binding":
            fail(f"M2 state changed for {local_key}")

    origins_header_after, origins_after = read_tsv(origins_path)
    after_by_id = {row["claim_id"]: row for row in origins_after}
    if len(origins_after) != len(origins_before) + 1 or "ZHOR-020256" not in after_by_id:
        fail("ZHOR-020256 was not added exactly once")
    if origins_header_after != origins_header:
        fail("chinese-origins.tsv header changed")
    if after_by_id["ZHOR-020256"] != claim:
        fail("serialized ZHOR candidate row does not round-trip as a TSV row")
    if json.loads('"' + after_by_id["ZHOR-020256"]["evidence_excerpt_or_fact"] + '"') != raw_evidence:
        fail("ZHOR candidate TSV evidence failed exact reverse decoding")
    if after_by_id["ZHOR-004197"] != predecessor:
        fail("ZHOR-004197 predecessor changed")
    for claim_id, old_row in origin_by_id.items():
        if after_by_id.get(claim_id) != old_row:
            fail(f"inherited Chinese-origin row changed: {claim_id}")

    # Confirm inherited ED02 consumers already contain the exact frozen values.
    def item_note(item_id: str) -> str:
        if item_id not in new_by_id:
            fail(f"inherited consumer item is missing: {item_id}")
        return new_by_id[item_id]["notes"]

    existing_input_successors = read_jsonl(c / "chinese-successors/m2-existing-input-successors.jsonl")
    hualing_map = [x for x in existing_input_successors if x.get("kind") == "Hualing superseded-consumption map"]
    hualing_delta = [x for x in existing_input_successors if x.get("kind") == "Hualing screening delta"]
    if len(hualing_map) != 1 or len(hualing_delta) != 1 or len(hualing_map[0].get("payload", [])) != 7:
        fail("expected the seven inherited Hualing downstream-consumption references and N07 delta")
    hualing_values = [x["new_meaning"] for x in hualing_map[0]["payload"]]
    if any(value not in item_note("NOM-000058") for value in hualing_values):
        fail("NOM-000058 current notes do not consume every Hualing successor value")

    qianfeng_records = [x for x in existing_input_successors if x.get("kind") == "Qianfeng N02 screening attachment successor"]
    if len(qianfeng_records) != 1:
        fail("expected one inherited Qianfeng N02 input successor")
    qianfeng = qianfeng_records[0]["payload"]
    name_by_id = {row["name_analysis_id"]: row for row in read_tsv(c / "nomenclature/name-analysis.tsv")[1]}
    name_1299 = name_by_id.get("NAME-001299")
    if (
        not name_1299
        or name_1299["item_id"] != "NOM-000463"
        or name_1299["surname_zh"] != "乾"
        or name_1299["given_name_zh"] != "风"
        or "[乾（姓）]＋[风（单字名）]" not in item_note("NOM-000463")
    ):
        fail("Qianfeng's existing NAME-001299 and Chinese item consumer do not match")

    ds_rows = read_jsonl(c / "chinese-successors/artifact-pending-mask-resolution.jsonl")
    ds_values = {
        row["inherited_pending_marker"]["item_id"]: row["final_payload"]["new_value"]
        for row in ds_rows if row.get("final_disposition") == "superseded by the complete DS adopted value"
    }
    for item_id in ("NOM-001793", "NOM-002290"):
        if item_note(item_id) != ds_values[item_id]:
            fail(f"complete DS value not consumed exactly for {item_id}")

    dossier_successors = read_jsonl(c / "chinese-successors/dossier-successors.jsonl")
    dossier_consumed: list[dict[str, str]] = []
    forms_after = {row["form_id"]: row for row in read_tsv(c / "nomenclature/forms.tsv")[1]}
    for successor in dossier_successors:
        item_id = successor["item_id"]
        payload = successor.get("payload", {})
        if "novel_sense" in payload:
            expected_value = payload["novel_sense"]["new"]
            if expected_value not in item_note(item_id):
                fail(f"dossier successor novel sense not consumed for {item_id}")
            dossier_consumed.append({"item_id": item_id, "field": "novel_sense"})
        elif "uncertainty_confidence" in payload:
            expected_value = payload["uncertainty_confidence"]["new"]
            if expected_value not in item_note(item_id):
                fail(f"dossier successor uncertainty not consumed for {item_id}")
            dossier_consumed.append({"item_id": item_id, "field": "uncertainty_confidence"})
        elif payload.get("field") == "notes" and payload.get("row_key", {}).get("form_id"):
            form_id = payload["row_key"]["form_id"]
            form = forms_after.get(form_id)
            if not form or form.get("notes") != payload.get("new"):
                fail(f"FORM dossier successor not consumed exactly: {form_id}")
            dossier_consumed.append({"item_id": item_id, "field": f"{form_id}.notes"})

    attachments = read_jsonl(c / "chinese-successors/artifact-use-attachments.jsonl")
    if len(attachments) != 7:
        fail("expected the seven inherited artifact use attachments")
    attachment_constraints = {
        "CJ-ATTACH-01": ["不据此全局宣布禁幡与魂幡同义"],
        "CJ-ATTACH-02": ["不据此全局合并禁幡与魂幡"],
        "CJ-ATTACH-03": ["亿级数量指魂魄规模", "不是若干独立幡器的件数"],
        "CJ-ATTACH-04": ["P0016再用“上亿魂幡”简称该幕", "不是若干独立幡器的件数"],
        "CJ-ATTACH-05": ["不设全局自由别名", "跨段转手仍有限"],
        "CJ-ATTACH-06": ["不得把这两句归给清水"],
        "CJ-ATTACH-07": ["两处声源、叙述时点及是否同一实例不强行调和"],
    }
    for attachment in attachments:
        notes = item_note(attachment["target_item_id"])
        if (
            attachment["surface"] not in notes
            or attachment["anchor"] not in paragraph_refs(notes)
            or any(token not in notes for token in attachment_constraints[attachment["candidate_local_key"]])
        ):
            fail(f"inherited use attachment not present in notes: {attachment['candidate_local_key']}")

    supports = read_jsonl(c / "chinese-successors/artifact-claim-support-supplements.jsonl")
    if len(supports) != 2 or any(x["payload"].get("new_m2_version") is not False for x in supports):
        fail("claim support supplements must remain exactly two non-new-M2 attachments")
    for supplement in supports:
        if supplement["payload"]["claim_id"] not in after_by_id:
            fail(f"claim support points to missing historical claim: {supplement['payload']['claim_id']}")

    # Read-only inherited screening / dossier / identity structures remain unchanged.
    input_dispositions = read_json(c / "nomenclature/input-dispositions.json")
    groups = input_dispositions.get("dispositions", [])
    unique_input_ids: set[str] = set()
    for group in groups:
        unique_input_ids.update(group.get("input_ids", []))
    if len(groups) != 2118 or len(unique_input_ids) != 3765:
        fail(f"inherited screening scope changed: groups={len(groups)} inputs={len(unique_input_ids)}")
    groups_by_id = {group["group_id"]: group for group in groups}
    if groups_by_id.get("M2-SCREEN-NEG-FIRST-N07") != hualing_delta[0]["payload"].get("before"):
        fail("Hualing N07 inherited input group changed")
    if groups_by_id.get("M2-SCREEN-NEG-FIRST-N02") != qianfeng.get("old_group_assertion"):
        fail("Qianfeng N02 inherited input group changed")
    if (c / "nomenclature/input-dispositions.json").read_bytes() != original_input_dispositions_bytes:
        fail("formal inherited input-dispositions file was modified")
    if len(read_tsv(c / "nomenclature/dossiers.tsv")[1]) != 8008:
        fail("inherited dossier count changed")
    if (c / "nomenclature/dossiers.tsv").read_bytes() != original_dossiers_bytes:
        fail("inherited dossier file was modified")
    if (c / "research/sources.tsv").read_bytes() != original_sources_bytes:
        fail("source registry changed; this job adds no source registry rows")
    if (c / "nomenclature/forms.tsv").read_bytes() != original_forms_bytes:
        fail("no new FORM should be allocated by this mechanical task")
    if (c / "nomenclature/name-analysis.tsv").read_bytes() != original_names_bytes:
        fail("no NAME or English rendering allocation is in this task")
    if (c / "chinese-successors/origin-successors-sidecar-only.jsonl").read_bytes() != original_sidecar_bytes:
        fail("the locked ZHOR JSONL source payload was modified")
    inherited_forms = read_tsv(c / "nomenclature/forms.tsv")[1]
    if len(inherited_forms) != 550 or "FORM-000553" not in {r["form_id"] for r in inherited_forms}:
        fail("inherited candidate must retain 550 FORM rows including FORM-000553")
    names_rows = read_tsv(c / "nomenclature/name-analysis.tsv")[1]
    if not {"NAME-001297", "NAME-001298", "NAME-001299"}.issubset({r["name_analysis_id"] for r in names_rows}):
        fail("inherited NAME reservations 1297-1299 changed")
    if len(origins_after) != 8896:
        fail(f"expected 8,896 Chinese-origin rows after the one ZHOR addition, got {len(origins_after)}")

    if "朱雀圣族／朱雀一族" in reservation["items"][[x["local_key"] for x in reservation["items"]].index("R038")]["input_label"]:
        if source_choices["R038"]["selected_surface"] != "朱雀圣族":
            fail("R038 surface selection changed from the earliest literal A-adopted form")
    if source_choices["R025"]["selected_surface"] != "吕家":
        fail("R025 must use the literal anchored surface 吕家, not its contextual prefix")

    if len(new_item_rows) != 37 or len(source_choices) != 37:
        fail("not all 37 organization objects were materialized")

    # Persist focused verification before writing the package locks.
    verification = {
        "status": "focused materialization checks passed; not accepted; no P/C/A performed",
        "preparation_task_id": task_id,
        "identity_source": {"path": relpath(stdout, repo), "line": task_line, "record_type": "thread.started"},
        "base_candidate": {
            "path": (ED_PACKAGE / "candidate").as_posix(),
            "ED02_output_lock_sha256": EXPECTED["ed_output_locks"],
            "ED02_package_files_verified": base_lock["count"],
            "inherited_candidate_files": sum(1 for entry in base_lock["files"] if entry["path"].startswith("candidate/")),
        },
        "organization_additions": {
            "count": 37,
            "NOM_id_range": ["NOM-003359", "NOM-003395"],
            "source_disposition_rows": 69,
            "source_disposition_pointer_updates": 37,
            "adopted_final_disposition_row_attachments": 37,
            "old_to_final_changed_fields": 12,
            "changed_local_keys": sorted({key for key, _, _ in changed_disposition_fields}),
            "positive_external_claims_added": 0,
            "resolved_existing_source_ids": sorted(verified_source_ids),
            "new_FORM_or_owner_ids": 0,
            "surface_and_anchor_checks": source_choices,
            "metadata_left_unassigned_for_real_M2_P": ["depth", "cultural_density", "recurrence_scope", "mistranslation_risk"],
        },
        "ZHOR_020256": {
            "candidate_added_to_tsv": True,
            "predecessor": "ZHOR-004197",
            "evidence_serialization_round_trip": True,
            "source_payload_jsonl_unchanged": True,
            "other_inherited_origin_rows_unchanged": True,
        },
        "inherited_consumers_checked": {
            "DS_complete_notes": sorted(ds_values),
            "dossier_successor_fields": dossier_consumed,
            "Hualing_old_summary_consumers": len(hualing_values),
            "Hualing_NOM_000058_notes_consume_all_values": True,
            "Hualing_N07_input_group_unchanged": True,
            "Qianfeng_N02_successor_retained": True,
            "Qianfeng_NAME_001299_chinese_structure": [name_1299["surname_zh"], name_1299["given_name_zh"]],
            "artifact_use_attachments": len(attachments),
            "claim_support_supplements": len(supports),
            "formal_screening_groups": len(groups),
            "formal_screening_unique_inputs": len(unique_input_ids),
            "dossiers": 8008,
            "candidate_items_before_after": [3338, 3375],
            "candidate_ZHOR_before_after": [len(origins_before), len(origins_after)],
            "FORM_rows": 550,
            "reserved_FORM_id_retained": "FORM-000553",
            "reserved_NAME_ids_retained": ["NAME-001297", "NAME-001298", "NAME-001299"],
            "source_registry_unchanged": True,
            "input_dispositions_unchanged": True,
            "old_ZHOR_004197_unchanged": True,
        },
        "source_versions": {
            "formal_current": {"critical_sha256": EXPECTED["current_critical"], "paragraph_manifest_sha256": EXPECTED["current_manifest"]},
            "pending_D9A4_layer": {"critical_sha256": EXPECTED["d9a4_critical"], "paragraph_manifest_sha256": EXPECTED["d9a4_manifest"], "bound_or_installed": False},
            "binding_or_acceptance_claimed": False,
        },
        "not_run": ["formal M2/M3 assembly", "full candidate validator", "formal installation", "acceptance or receipts"],
    }
    write_json(out_root / "verification.json", verification)

    # Lock the complete candidate tree (including inherited files) after the
    # additions, using the same relative-path/hash/byte contract as ED02.
    locked_files = []
    for path in sorted(c.rglob("*")):
        if path.is_file():
            locked_files.append({
                "path": path.relative_to(out_root).as_posix(),
                "sha256": sha_file(path),
                "bytes": path.stat().st_size,
            })
    if len(locked_files) != 67:
        fail(f"expected the inherited 67 candidate files, got {len(locked_files)}")
    output_locks = {"count": len(locked_files), "files": locked_files}
    output_lock_path = out_root / "output-locks.json"
    write_json(output_lock_path, output_locks)

    # Explicit source/input lock for this continuation; ED02's producer-input
    # lock remains byte-for-byte inherited in candidate/.
    inputs = [
        ("ED02 handoff", repo / ED_PACKAGE / "handoff-locks.json"),
        ("ED02 delivery", repo / ED_PACKAGE / "delivery.md"),
        ("ED02 candidate output locks", repo / ED_PACKAGE / "output-locks.json"),
        ("ED02 producer input locks", repo / ED_CANDIDATE / "producer-input-locks.json"),
        ("37 NOM reservation", repo / RESERVATION),
        ("37 organization A payload", repo / ORG_A_DIR / "P-CX-payload-proposals.jsonl"),
        ("37 organization A adjudication", repo / ORG_A_DIR / "adjudication.md"),
        ("old 69-row source dispositions", repo / ED_CANDIDATE / "chinese-successors/organizations-source-dispositions.tsv"),
        ("final seven-bounded 69-row dispositions", repo / ED_CANDIDATE / "chinese-successors/organizations-seven-bounded-dispositions.tsv"),
        ("seven-row final P dispositions", repo / SEVEN_A_DIR / "P-candidate-dispositions.tsv"),
        ("seven-row final adjudication", repo / SEVEN_A_DIR / "adjudication.md"),
        ("formal B571 critical text", repo / CURRENT_CRITICAL),
        ("formal B571 paragraph manifest", repo / CURRENT_MANIFEST),
        ("pending D9A4 paragraph manifest", repo / M1_D9A4_MANIFEST),
        ("locked source version binding", repo / ED_CANDIDATE / "source-version-binding.json"),
        ("locked 37 screening additions", repo / ED_CANDIDATE / "chinese-successors/m2-screening-additions-37.jsonl"),
        ("ZHOR-020256 locked sidecar", repo / ED_CANDIDATE / "chinese-successors/origin-successors-sidecar-only.jsonl"),
    ]
    input_lock_obj = {
        "schema_version": 1,
        "role": "inputs for this job-local mechanical continuation",
        "inputs": [input_lock(path, repo, label) for label, path in inputs],
    }
    input_lock_path = build / "input-locks.json"
    write_json(input_lock_path, input_lock_obj)

    output_lock_sha = sha_file(output_lock_path)
    verification_path = out_root / "verification.json"
    delivery_text = f"""# 中文已裁内容接续交付

本候选由本 job 以 ED02 冻结候选为基底作机械续接，**未接受、未安装、没有新的 P/C/A 或正式收据**。本轮真实准备身份取本 job 首条 `thread.started`：`{task_id}`（`stdout.jsonl` 第 {task_line} 行）。

## 已落实

- 在候选 `items.tsv` 实际追加 37 个组织对象，使用根保留的 NOM-003359—NOM-003395。每个对象保留已裁最小本书义、声源／条件／关系边界及可复用证据，并与 37 条真实 M2 筛查输入一一相连。表层选择仅取 A 载荷所列且在稳定锚中可逐字核对的字面；R025 取锚中实际出现的“吕家”，R038 取较早锚中实际出现的“朱雀圣族”。这两项及全部 canonical form 仍待真实 M2 P 确认。未增 FORM、owner、外部正面源流主张或新含义。
- 37 条筛查输入现都挂接最终 69 行组织处分表及其对应完整行。消费了七条最终裁定记录的实际差分：E006、E018、R006、R009、R016、R037、R043 共 12 个字段变化；旧表保留为历史输入。R040 的白虎族两处受限用法跟随最终完整处分行；保字接口及白虎用法不增加对象。
- 在候选 `chinese-origins.tsv` 实际加入 ZHOR-020256，放在 20255 与 20257 之间。只对 `evidence_excerpt_or_fact` 使用可逆 JSON 字符串转义以适配 TSV；逐字回解通过。claim 内容、锚、声源、日期、前驱 ZHOR-004197 与其旧收据均保留，原始多段 JSONL sidecar 不变。其真实 P 确认仍待完成。
- 沿用 ED02 已正确落表的 dossier successors、七条器物用法附记、两条 claim-support，并逐项核对化灵草七条旧摘要消费值已进入 NOM-000058 当前 notes；N07、乾风 N02 筛查组及 NAME-001299 保持原锁定内容。回鼎与封印之漩使用完整 DS 新值，未先写入被替代的 CJ pending 值。旧筛查 2,118 组／3,765 inputs、8,008 dossiers、旧源表、source registry、FORM／NAME 表均未重写。

## 锚点与状态

37 个对象的每个已裁稳定锚都在正式 B571 与未安装 D9A4 候选段落清单中核实；选定表层字面在两层对应锚中均存在。此项是候选锚检查，不绑定 D9A4，也不签 M2 subject 或接受状态。

字段、行数、ID、防碰撞、源指针、最终处分内容、ZHOR 序列化回环以及继承消费者均完成针对性核验，详见 [`verification.json`](verification.json)。继承 ED02 的 `D9BEFA…` 预检只覆盖其旧 80 文件基底；本接续改变候选后该预检不代表当前树的状态。本轮未跑正式装配或全量 validator，也未放宽接受标准。

## 待接续

- 37 个新增对象仍待真实 M2 P/C/A、subject binding 和适用的字段补全；depth、cultural_density、recurrence_scope、mistranslation_risk 及 canonical owner 留空，不由机械准备者推定。
- ZHOR-020256 仅完成无损 TSV 表示，含义及状态未改；仍待既定真实 P/C/A 与版本绑定。
- 候选的 M1/M2 最终版本绑定及之后的独立接受、正式合并均未完成。本交付不产生新文化源流主张；如既有 A 链没有给出对应外部正面证据，不在本轮补造。

复现：在仓库根运行 `python {relpath(script, repo).replace('/', '/')}`。脚本只写本 job 的 `build/`，验证输入锁后从 ED02 候选重建本候选。
"""
    delivery_path = out_root / "delivery.md"
    delivery_path.write_text(delivery_text, encoding="utf-8", newline="\n")

    handoff = {
        "schema_version": 1,
        "artifact": "Chinese M3 candidate continuation: unmaterialized adjudicated content",
        "status": "job-local candidate prepared; not accepted, not installed; no P/C/A receipt",
        "role": "mechanical candidate materialization and focused verification only",
        "preparation_task": {"task_id": task_id, "identity_source": "stdout.jsonl first thread.started", "path": relpath(stdout, repo), "line": task_line},
        "base_ED02": {
            "path": ED_PACKAGE.as_posix(),
            "handoff_sha256": EXPECTED["ed_handoff"],
            "delivery_sha256": EXPECTED["ed_delivery"],
            "output_locks_sha256": EXPECTED["ed_output_locks"],
            "producer_input_locks_sha256": EXPECTED["ed_producer_input_locks"],
            "package_files_verified": 80,
            "candidate_files_inherited_and_checked": 67,
        },
        "versions": {
            "formal_current": {"critical_sha256": EXPECTED["current_critical"], "m2_snapshot_sha256": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA", "chinese_projection_sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"},
            "pending_M1_candidate": {"critical_sha256": EXPECTED["d9a4_critical"], "paragraph_manifest_sha256": EXPECTED["d9a4_manifest"], "installed": False, "binding_claimed": False},
        },
        "materialization": {
            "new_NOM_rows": 37,
            "reserved_NOM_ids": ["NOM-003359", "NOM-003395"],
            "new_FORM_rows": 0,
            "new_OWNER_rows": 0,
            "final_disposition_inputs_attached": 37,
            "old_to_final_disposition_changed_fields": 12,
            "ZHOR_rows_added": ["ZHOR-020256"],
            "formal_input_dispositions_changed": False,
            "source_registry_changed": False,
        },
        "input_locks": {"path": relpath(input_lock_path, repo), "sha256": sha_file(input_lock_path)},
        "output_locks": {"path": relpath(output_lock_path, repo), "sha256": output_lock_sha, "count": len(locked_files)},
        "delivery": {"path": relpath(delivery_path, repo), "sha256": sha_file(delivery_path)},
        "verification": {"path": relpath(verification_path, repo), "sha256": sha_file(verification_path)},
        "reproduction": {"path": relpath(script, repo), "sha256": sha_file(script), "command_from_repo_root": f"python {relpath(script, repo)}"},
        "acceptance": {"formal_writes": False, "accepted": False, "receipts_created": False, "formal_assembly_run": False},
        "inherited_ED02_precheck": {"path": (ED_PACKAGE / "precheck/summary.json").as_posix(), "sha256": "D9BEFA1A2604B118F4515976ACBCF15DB2AEE06DC0A498EC75FDAB7BD396F938", "scope": "ED02 base candidate only; stale for this extended candidate"},
    }
    write_json(out_root / "handoff-locks.json", handoff)

    # Re-open and validate the written output lock and handoff references.
    written_lock = read_json(output_lock_path)
    for entry in written_lock["files"]:
        p = out_root / entry["path"]
        if not p.is_file() or sha_file(p) != entry["sha256"] or p.stat().st_size != entry["bytes"]:
            fail(f"written candidate output lock mismatch: {entry['path']}")
    if sha_file(out_root / "delivery.md") != handoff["delivery"]["sha256"]:
        fail("delivery handoff hash mismatch")
    if sha_file(verification_path) != handoff["verification"]["sha256"]:
        fail("verification handoff hash mismatch")

    print(json.dumps({
        "status": "prepared",
        "task_id": task_id,
        "candidate": relpath(out_root / "candidate", repo),
        "NOM_rows_added": len(new_item_rows),
        "ZHOR_rows_added": 1,
        "candidate_files_locked": len(locked_files),
        "output_locks_sha256": output_lock_sha,
        "handoff_sha256": sha_file(out_root / "handoff-locks.json"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
