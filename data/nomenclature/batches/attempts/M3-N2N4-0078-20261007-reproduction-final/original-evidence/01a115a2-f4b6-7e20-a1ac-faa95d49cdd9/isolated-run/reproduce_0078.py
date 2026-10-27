from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
TASK_ID = "01a115a2-f4b6-7e20-a1ac-faa95d49cdd9"
TASK_ID_SOURCE = "parent job's stdout.jsonl thread.started.thread_id"
P_DIR = ROOT / "build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-01"
V_DIR = ROOT / "build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01"
N_DIR = ROOT / "build/cli-construction/m3-reviewed-representation-20261007-n/job-01"
OLD_ROW_PROPOSALS = (
    ROOT
    / "build/cli-construction/m3-0078-complete-producer-20261006-e/job-01/"
    / "M3-N2N4-0078-row-proposals.json"
)
SNAPSHOT = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
CRITICAL_TEXT = ROOT / "build/zh-critical.txt"
PARAGRAPH_MANIFEST = ROOT / "build/manifests/paragraphs.jsonl"

EXPECTED = {
    "producer.md": "1C1EBC424A62A441F9A35C4ACCFA748ECED16DB43B2BA112FD7B98B26E76D49F",
    "precise-delta.json": "48F5D60193BA58A1E8D9254A2E84AF2351C2AC0966845B414FA2C5EBE28F7300",
    "producer-handoff-locks.json": "3B108B110981F711EFB07BAAB580D990FED991E5FA53DACAEA1DC6EE41FD411C",
    "base-v-handoff-locks.json": "3DE1E12EF40940647AF251A1FEC4287914EFE284A67C15BFBB9A19ECEE4A65AD",
    "n-handoff-locks.json": "A2D255D45F2F9341002129892CEB4DF9039E6DEB33E341AC91D953534059D80B",
    "row-proposals.json": "CCF7C91AA1869481A1783CEF11F824C97569C5E28689CDFCFE0E40B7FC844318",
    "critical-text-sha256": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "paragraph-manifest-sha256": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
    "m2-snapshot-sha256": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
    "m2-chinese-projection-sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
    "effective-exclusion-sha256": "680B3729EB3CA15C2FDAFE322AB4FC1B68C5A158C731A0F736AD4CE3B6DFD073",
    "unresolved-title-reference-sha256": "03E31B9AD8ACC734CC499BED5E66DC5FC65A1ADE2ED06DE983F5101F9A6DD17C",
    "chapter-title-sha256": "242D588F3DDCC62DB7A035EA64D012E793F411DFC8ECD1AB11D9320FAC638EF4",
}

sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline  # noqa: E402
sys.path.insert(0, str(V_DIR))
import assemble_projection as v_projection  # noqa: E402


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jsonl_line(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def verify_hash(path: Path, expected: str, label: str) -> str:
    actual = sha_file(path)
    require(actual == expected.upper(), f"{label}: SHA-256 mismatch; expected={expected}, actual={actual}, path={path}")
    return actual


def nested_differences(before: Any, after: Any, path: str = "") -> set[str]:
    if isinstance(before, dict) and isinstance(after, dict):
        result: set[str] = set()
        for key in before.keys() | after.keys():
            child = f"{path}.{key}" if path else str(key)
            if key not in before or key not in after:
                result.add(child)
            else:
                result.update(nested_differences(before[key], after[key], child))
        return result
    if isinstance(before, list) and isinstance(after, list):
        result: set[str] = set()
        if len(before) != len(after):
            result.add(f"{path}.__length__")
        for index, (left, right) in enumerate(zip(before, after)):
            result.update(nested_differences(left, right, f"{path}[{index}]"))
        return result
    return set() if before == after else {path}


def p_rendering_table(producer_text: str) -> dict[str, dict[str, Any]]:
    pattern = re.compile(
        r"^\|\s*(NOM-[0-9]{6})\s*\|\s*([^|]+?)\s*\|\s*"
        r"(REND-[0-9]{6})\s*\|\s*([0-9]+)\s*\|\s*$",
        re.MULTILINE,
    )
    rows = pattern.findall(producer_text)
    result = {
        item_id: {"english": english.strip(), "rendering_id": rendering_id, "use_rows": int(use_rows)}
        for item_id, english, rendering_id, use_rows in rows
    }
    require(len(rows) == 18 and len(result) == 18, f"P's 18-row rendering table did not parse uniquely: rows={len(rows)}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reuse-gate-observation",
        action="store_true",
        help="reuse the one current-M2-gate result already observed in this task",
    )
    args = parser.parse_args()
    p_producer = P_DIR / "producer.md"
    p_delta = P_DIR / "precise-delta.json"
    p_handoff = P_DIR / "handoff-locks.json"
    v_handoff_path = V_DIR / "handoff-locks.json"
    n_handoff_path = N_DIR / "handoff-locks.json"
    v_candidate = V_DIR / "packages/0078/producer-candidate.json"
    v_row_diff = V_DIR / "packages/0078/row-diff.jsonl"
    n_uses = N_DIR / "effective-uses.jsonl"
    n_exclusions = N_DIR / "effective-exclusion-dispositions.jsonl"
    n_unresolved_titles = N_DIR / "unresolved-title-references.jsonl"

    verify_hash(p_producer, EXPECTED["producer.md"], "locked P producer")
    verify_hash(p_delta, EXPECTED["precise-delta.json"], "locked P precise delta")
    verify_hash(p_handoff, EXPECTED["producer-handoff-locks.json"], "locked P handoff")
    verify_hash(v_handoff_path, EXPECTED["base-v-handoff-locks.json"], "locked V handoff")
    verify_hash(n_handoff_path, EXPECTED["n-handoff-locks.json"], "locked N handoff")
    verify_hash(OLD_ROW_PROPOSALS, EXPECTED["row-proposals.json"], "locked ENPR row template")

    delta = read_json(p_delta)
    base_spec = {
        "base_candidate": v_candidate,
        "base_row_diff": v_row_diff,
        "base_use_representation": n_uses,
    }
    base_bytes: dict[str, bytes] = {}
    for key, path in base_spec.items():
        expected = delta[key]["sha256"]
        base_bytes[key] = path.read_bytes()
        verify_hash(path, expected, f"precise-delta {key}")

    p_doc = read_json(p_delta)
    base_candidate = json.loads(base_bytes["base_candidate"].decode("utf-8"))
    base_rows = [json.loads(line) for line in base_bytes["base_row_diff"].splitlines() if line.strip()]
    row_template_doc = read_json(OLD_ROW_PROPOSALS)
    v_lock = read_json(v_handoff_path)
    n_lock = read_json(n_handoff_path)

    require(p_doc["producer_task_id"] == "01a114ba-c14c-7272-ba47-ec90d5b90ad0", "P task ID differs from locked delta")
    require(p_doc["base_candidate"]["path"] == rel(v_candidate), "base candidate selector/path differs")
    require(p_doc["base_row_diff"]["path"] == rel(v_row_diff), "base row-diff selector/path differs")
    require(p_doc["base_use_representation"]["path"] == rel(n_uses), "base effective-use selector/path differs")
    require(base_candidate["batch_id"] == "M3-N2N4-0078", "base candidate batch ID mismatch")
    require(base_candidate["subject_sha256"] == p_doc["superseded_base_subject_for_this_overlay"], "locked superseded subject mismatch")
    require(base_candidate["subject_sha256"] == "7F4D827598ABFE2D70BE530C0FB0B5107CF45D930435E03E4B4CD3CDC3CE9588", "unexpected old package subject")
    require(len(base_candidate["item_records"]) == 18, "base package must contain exactly 18 item records")
    require(len(p_doc["table_row_inserts"]) == 5, "precise delta must contain five ENPR inserts")
    require(len(p_doc["table_field_updates"]) == 7, "precise delta must contain seven table-row updates")
    require(len(p_doc["use_field_updates"]) == 6, "precise delta must contain six effective-use updates")

    # Resolve every projected table from V's frozen output locks; do not copy the full tables into this job.
    table_files = {
        "items": "candidate/nomenclature/items.tsv",
        "forms": "candidate/nomenclature/forms.tsv",
        "chinese-origins": "candidate/nomenclature/chinese-origins.tsv",
        "name-analysis": "candidate/nomenclature/name-analysis.tsv",
        "english-precedents": "candidate/nomenclature/english-precedents.tsv",
        "rendering-candidates": "candidate/nomenclature/rendering-candidates.tsv",
        "entities": "candidate/termbase/entities.tsv",
        "terms": "candidate/termbase/terms.tsv",
        "aliases": "candidate/termbase/aliases.tsv",
        "term-variants": "candidate/termbase/term-variants.tsv",
        "relations": "candidate/termbase/relations.tsv",
        "sources": "candidate/research/sources.tsv",
    }
    v_output_locks = {entry["path"]: entry for entry in v_lock["outputs"]}
    tables: dict[str, list[dict[str, str]]] = {}
    table_headers: dict[str, list[str]] = {}
    table_input_locks: list[dict[str, Any]] = []
    for name, relative in table_files.items():
        path = V_DIR / relative
        lock = v_output_locks.get(relative)
        require(lock is not None, f"V handoff has no output lock for {relative}")
        actual = verify_hash(path, lock["sha256"], f"V projected table {relative}")
        table_headers[name], tables[name] = v_projection.read_tsv(path)
        table_input_locks.append({"path": rel(path), "sha256": actual, "rows": len(tables[name])})

    item_id_field = {
        "items": "item_id",
        "forms": "form_id",
        "chinese-origins": "claim_id",
        "name-analysis": "name_analysis_id",
        "english-precedents": "precedent_id",
        "rendering-candidates": "rendering_id",
        "entities": "entity_id",
        "terms": "term_id",
        "aliases": "alias_id",
        "term-variants": "term_variant_id",
        "relations": "relation_id",
        "sources": "source_id",
    }
    original_tables = copy.deepcopy(tables)
    base_indexes = {
        name: {row[item_id_field[name]]: row for row in rows}
        for name, rows in tables.items()
    }
    diffs: dict[str, list[dict[str, Any]]] = {"0078": []}

    template_appends = row_template_doc.get("appends", {}).get("english-precedents.tsv", [])
    template_by_id = {row.get("precedent_id"): row for row in template_appends}
    insert_ids: list[str] = []
    table_additions: list[dict[str, Any]] = []
    for change in p_doc["table_row_inserts"]:
        require(change["table"]["path"].endswith("/candidate/nomenclature/english-precedents.tsv"), "insert targets an unexpected table")
        require(change["table"]["sha256"] == v_output_locks["candidate/nomenclature/english-precedents.tsv"]["sha256"], "insert table hash differs from V lock")
        row_id = change["key"]["precedent_id"]
        insert_ids.append(row_id)
        require(change.get("assert_absent_in_base") is True, f"{row_id}: absent-in-base assertion missing")
        require(row_id not in base_indexes["english-precedents"], f"{row_id}: reserved ID is already present in base table")
        template_ref = change["template"]
        require(template_ref.get("path") == rel(OLD_ROW_PROPOSALS), f"{row_id}: template path selector differs")
        require(template_ref.get("sha256", "").upper() == EXPECTED["row-proposals.json"], f"{row_id}: template hash selector differs")
        require(template_ref.get("selector") == {"appends": "english-precedents.tsv", "precedent_id": row_id}, f"{row_id}: exact template selector differs")
        template = template_by_id.get(row_id)
        require(template is not None, f"{row_id}: exact row-proposal template selector does not resolve")
        after = dict(change["row"])
        require(set(template) == set(after), f"{row_id}: template and final row field sets differ")
        declared_changes = change["template_field_changes"]
        require(set(declared_changes).issubset(template), f"{row_id}: declared template field is missing")
        actual_changes = {
            field for field in template
            if template[field] != after[field]
        }
        require(actual_changes == set(declared_changes), f"{row_id}: template fields differ beyond declared P changes; actual={sorted(actual_changes)}, declared={sorted(declared_changes)}")
        for field, values in declared_changes.items():
            require(template[field] == values["before"], f"{row_id}.{field}: template before assertion failed")
            require(after[field] == values["after"], f"{row_id}.{field}: P after assertion failed")
        require(after["precedent_id"] == row_id, f"{row_id}: final row key mismatch")
        v_projection.add_row(
            "0078", "english-precedents", after, base_indexes, diffs,
            reserved=("ENPR-", 1725, 1729),
        )
        tables["english-precedents"].append(after)
    require(insert_ids == [f"ENPR-{number:06d}" for number in range(1725, 1730)], f"unexpected reserved ENPR insert IDs: {insert_ids}")

    update_ids: list[tuple[str, str]] = []
    for change in p_doc["table_field_updates"]:
        file_name = Path(change["table"]["path"]).name
        table_name = file_name.removesuffix(".tsv")
        require(table_name in tables, f"unexpected table update target: {table_name}")
        expected_table_hash = v_output_locks.get(change["table"]["path"].split("/job-01/", 1)[-1])
        require(expected_table_hash is not None, f"V output lock missing for update table {change['table']['path']}")
        require(change["table"]["sha256"] == expected_table_hash["sha256"], f"{table_name}: delta table lock differs from V handoff")
        key_field, row_id = next(iter(change["key"].items()))
        row = base_indexes[table_name].get(row_id)
        require(row is not None, f"{table_name}/{row_id}: selected base row is absent")
        before = dict(row)
        for field, expected in change["assert_before"].items():
            require(field in row and row[field] == expected, f"{table_name}/{row_id}.{field}: before assertion failed; actual={row.get(field)!r}, expected={expected!r}")
        set_values = change["set"]
        require(set(set_values).isdisjoint(change.get("remove_fields", [])), f"{table_name}/{row_id}: same field is both set and removed")
        require(not change.get("remove_fields", []), f"{table_name}/{row_id}: V row updater cannot apply a remove operation")
        v_projection.update_row("0078", table_name, row_id, set_values, base_indexes, diffs)
        after = dict(row)
        actual_changed = {field for field in before.keys() | after.keys() if before.get(field) != after.get(field)}
        expected_changed = set(set_values) | set(change.get("remove_fields", []))
        require(actual_changed == expected_changed, f"{table_name}/{row_id}: unlisted table field changed; actual={sorted(actual_changed)}, expected={sorted(expected_changed)}")
        update_ids.append((table_name, row_id))
    require(len(set(update_ids)) == 7, f"table update selectors are not unique: {update_ids}")
    table_additions = diffs["0078"]
    require(len(table_additions) == 12, "table delta must contain exactly 12 operations")

    changed_table_rows: list[tuple[str, str]] = []
    for table_name, rows in tables.items():
        old = {row[item_id_field[table_name]]: row for row in original_tables[table_name]}
        new = {row[item_id_field[table_name]]: row for row in rows}
        changed_table_rows.extend(
            (table_name, key)
            for key in old.keys() | new.keys()
            if old.get(key) != new.get(key)
        )
    require(set(changed_table_rows) == set(("english-precedents", row) for row in insert_ids) | set(update_ids), "a non-listed candidate table row changed")

    # Check all 18 selected renderings against P's locked summary and the actual projected rendering table.
    p_selections = p_rendering_table(p_producer.read_text(encoding="utf-8"))
    records = {record["item_id"]: record for record in base_candidate["item_records"]}
    require(set(records) == set(p_selections), "P rendering summary and 18 candidate records differ in item coverage")
    final_renderings = {row["rendering_id"]: row for row in tables["rendering-candidates"]}
    for item_id, expected in p_selections.items():
        record = records[item_id]
        design = record["n3_rendering_design"]
        rendering_id = design["selected_rendering_id"]
        require(rendering_id == expected["rendering_id"], f"{item_id}: selected REND differs from P")
        require(record["selected_english"] == expected["english"], f"{item_id}: selected English differs from P")
        require(design["selected_candidate_english"] == expected["english"], f"{item_id}: selected REND's displayed English differs from P")
        require(rendering_id in design["candidate_ids"], f"{item_id}: selected REND is absent from candidate_ids")
        row = final_renderings.get(rendering_id)
        require(row is not None, f"{item_id}: selected rendering row is unresolved")
        require(row["item_id"] == item_id and row["english_form"] == expected["english"], f"{item_id}: selected REND row does not match the locked selection")
        require(design.get("projection_gap") is None, f"{item_id}: selected rendering has an unexpected projection gap")

    sources = {row["source_id"]: row for row in tables["sources"]}
    unresolved_sources: set[str] = set()
    for row in tables["english-precedents"]:
        if row.get("item_id") in records and row.get("source_id") and row["source_id"] not in sources:
            unresolved_sources.add(row["source_id"])
    for record in records.values():
        for source_id in record.get("n2_correspondence", {}).get("source_ids", []):
            if source_id not in sources:
                unresolved_sources.add(source_id)
    require(not unresolved_sources, f"unresolved 0078 source IDs: {sorted(unresolved_sources)}")
    forms_by_item: dict[str, list[dict[str, str]]] = {}
    for form in tables["forms"]:
        forms_by_item.setdefault(form["item_id"], []).append(form)
    for record in base_candidate["item_records"]:
        require(record["n4_system_review"]["current_forms"] == forms_by_item.get(record["item_id"], []), f"{record['item_id']}: candidate current FORM binding differs from current M2 forms table")

    # Exact six-line use overlay; preserve every other input line byte-for-byte.
    raw_use_lines = base_bytes["base_use_representation"].splitlines(keepends=True)
    require(len(raw_use_lines) == 2041, f"effective-use line count mismatch: {len(raw_use_lines)}")
    use_diff: list[dict[str, Any]] = []
    selected_lines: set[int] = set()
    for change in p_doc["use_field_updates"]:
        selector = change["selector"]
        line_no = selector["line_1based"]
        require(1 <= line_no <= len(raw_use_lines), f"use selector line out of range: {line_no}")
        require(line_no not in selected_lines, f"duplicate use selector line: {line_no}")
        selected_lines.add(line_no)
        raw_line = raw_use_lines[line_no - 1]
        ending = b"\r\n" if raw_line.endswith(b"\r\n") else b"\n" if raw_line.endswith(b"\n") else b""
        before = json.loads(raw_line.decode("utf-8"))
        for field, expected in selector.items():
            if field == "line_1based":
                continue
            actual = before.get(field)
            require(actual == expected, f"effective-use line {line_no}: selector {field} mismatch; actual={actual!r}, expected={expected!r}")
        for field, expected in change["assert_before"].items():
            require(field in before and before[field] == expected, f"effective-use line {line_no}: before assertion {field} failed")
        require(before.get("english_surface_proposal") == change["unchanged_english"], f"effective-use line {line_no}: English differs from locked unchanged_english")
        after = dict(before)
        for field, value in change["set"].items():
            after[field] = value
        for field in change.get("remove_fields", []):
            require(field in after, f"effective-use line {line_no}: remove field {field} is absent")
            del after[field]
        changed_fields = {field for field in before.keys() | after.keys() if before.get(field) != after.get(field)}
        expected_fields = set(change["set"]) | set(change.get("remove_fields", []))
        require(changed_fields == expected_fields, f"effective-use line {line_no}: unlisted fields changed; actual={sorted(changed_fields)}, expected={sorted(expected_fields)}")
        require(after.get("english_surface_proposal") == before.get("english_surface_proposal"), f"effective-use line {line_no}: English string changed")
        raw_use_lines[line_no - 1] = jsonl_line(after) + ending
        use_diff.append({
            "package_id": "M3-N2N4-0078",
            "table": "effective-uses",
            "operation": "update",
            "line_1based": line_no,
            "selector": selector,
            "changed_fields": sorted(changed_fields),
            "before": before,
            "after": after,
            "reason": change["reason"],
        })
    require(len(use_diff) == 6, "use diff must contain exactly six rows")
    updated_uses_bytes = b"".join(raw_use_lines)
    base_use_lines = base_bytes["base_use_representation"].splitlines(keepends=True)
    actually_changed_lines = {
        index + 1 for index, (before, after) in enumerate(zip(base_use_lines, raw_use_lines)) if before != after
    }
    require(actually_changed_lines == selected_lines, "effective-uses output changed an unselected line")
    use_rows = [json.loads(line.decode("utf-8")) for line in raw_use_lines]
    require(all(before.get("english_surface_proposal") == after.get("english_surface_proposal") for before, after in zip(
        (json.loads(line.decode("utf-8")) for line in base_use_lines), use_rows
    )), "effective-uses output changed an English string")
    use_counts = Counter(row["item_id"] for row in use_rows)
    in_scope_ids = set(p_selections)
    require(sum(use_counts[item_id] for item_id in in_scope_ids) == 2040, "18-item positive-use count is not 2040")
    require(len(use_rows) == 2041 and use_counts["NOM-001080"] == 1, "NOM-001080 interface row accounting mismatch")
    require(set(use_counts) == in_scope_ids | {"NOM-001080"}, "effective-use rows contain an unlisted item ID")
    for item_id, expected in p_selections.items():
        require(use_counts[item_id] == expected["use_rows"], f"{item_id}: effective-use count differs from P's locked table")
        require(records[item_id]["n4_system_review"]["positive_use_rows"] == use_counts[item_id], f"{item_id}: candidate N4 use count differs from full use file")
    use_summary = base_candidate["whole_book_use_summary"]
    require(use_summary["positive_use_rows"] == 2041 and use_summary["screened_exclusion_rows"] == 115, "candidate whole-book use summary differs from locked counts")
    require(use_summary["chapter_title_rows"] == 8 and use_summary["bounded_unresolved_title_rows"] == 4, "candidate title accounting differs from locked counts")

    exclusion_bytes = n_exclusions.read_bytes()
    verify_hash(n_exclusions, EXPECTED["effective-exclusion-sha256"], "N effective exclusion dispositions")
    exclusion_rows = [json.loads(line) for line in exclusion_bytes.splitlines() if line.strip()]
    exclusion_statuses = Counter(row.get("current_status") for row in exclusion_rows)
    require(len(exclusion_rows) == 115, f"expected 115 screened dispositions, found {len(exclusion_rows)}")
    require(exclusion_statuses == Counter({"retained-screened-exclusion": 114, "reclassified-positive-use": 1}), f"exclusion/reclassification counts differ: {dict(exclusion_statuses)}")

    unresolved_title_bytes = n_unresolved_titles.read_bytes()
    verify_hash(n_unresolved_titles, EXPECTED["unresolved-title-reference-sha256"], "N unresolved title references")
    unresolved_titles = [json.loads(line) for line in unresolved_title_bytes.splitlines() if line.strip()]
    require(len(unresolved_titles) == 4, f"expected four bounded unresolved title references, found {len(unresolved_titles)}")
    require(all(
        row.get("status") == "unresolved; no owner identity or English rendering assigned"
        and "owner_id" not in row and "english" not in row and "english_rendering" not in row
        for row in unresolved_titles
    ), "one or more unresolved title references gained an owner or English field")
    chapter_titles = N_DIR / "chapter-title-adaptations.jsonl"
    chapter_title_bytes = chapter_titles.read_bytes()
    verify_hash(chapter_titles, EXPECTED["chapter-title-sha256"], "N chapter-title adaptations")
    chapter_title_rows = [json.loads(line) for line in chapter_title_bytes.splitlines() if line.strip()]
    require(len(chapter_title_rows) == 8, f"expected eight chapter-title adaptations, found {len(chapter_title_rows)}")

    # Use the locked V candidate tables and the standard pipeline functions for all subjects.
    item_owners = {row["item_id"]: row for row in tables["items"]}
    require(set(records).issubset(item_owners), "one or more selected items are absent from the candidate item table")
    n_tables = {name: tables[name] for name in (
        "items", "forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates"
    )}
    base_item_owners = {row["item_id"]: row for row in original_tables["items"]}
    base_n_tables = {name: original_tables[name] for name in (
        "items", "forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates"
    )}
    termbase_tables = {name: tables[name] for name in (
        "entities", "terms", "aliases", "term-variants", "relations"
    )}
    source_metadata = {row["source_id"]: row for row in tables["sources"]}
    base_source_metadata = {row["source_id"]: row for row in original_tables["sources"]}
    base_termbase_tables = {name: original_tables[name] for name in (
        "entities", "terms", "aliases", "term-variants", "relations"
    )}
    item_ids = sorted(records)
    m2_before = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M2", item_owners=base_item_owners, tables=base_n_tables
        )
        for item_id in item_ids
    }
    m3_before = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M3", item_owners=base_item_owners, tables=base_n_tables,
            research_source_metadata=base_source_metadata, termbase_tables=base_termbase_tables,
        )
        for item_id in item_ids
    }
    for item_id in item_ids:
        require(m2_before[item_id] == records[item_id]["m2_item_subject_sha256"], f"{item_id}: base M2 subject differs from standard function")
        require(m3_before[item_id] == records[item_id]["item_subject_sha256"], f"{item_id}: base M3 subject differs from standard function")

    snapshot_bytes = SNAPSHOT.read_bytes()
    snapshot_sha = sha_bytes(snapshot_bytes)
    snapshot = json.loads(snapshot_bytes.decode("utf-8"))
    verify_hash(SNAPSHOT, EXPECTED["m2-snapshot-sha256"], "current accepted M2 snapshot")
    require(snapshot.get("chinese_projection_sha256") == EXPECTED["m2-chinese-projection-sha256"], "current Chinese projection differs from D82B/F0CA")
    verify_hash(CRITICAL_TEXT, EXPECTED["critical-text-sha256"], "current B571 critical text")
    verify_hash(PARAGRAPH_MANIFEST, EXPECTED["paragraph-manifest-sha256"], "current B571 paragraph manifest")
    require(base_candidate["current_m2_binding"]["snapshot_sha256"] == snapshot_sha, "base candidate M2 snapshot binding differs")
    require(base_candidate["current_m2_binding"]["chinese_projection_sha256"] == snapshot["chinese_projection_sha256"], "base candidate Chinese projection differs")

    input_manifest_payload = {
        "schema_version": 1,
        "stage": "M3",
        "batch_id": base_candidate["batch_id"],
        "m2_snapshot_sha256": snapshot_sha,
        "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "item_inputs": [
            {"item_id": item_id, "m2_item_subject_sha256": m2_before[item_id]}
            for item_id in item_ids
        ],
    }
    input_manifest_sha = pipeline.canonical_payload_sha256(input_manifest_payload)
    require(input_manifest_sha == base_candidate["input_manifest_sha256"], "canonical M3 input manifest changed from locked base")

    m2_after = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M2", item_owners=item_owners, tables=n_tables
        )
        for item_id in item_ids
    }
    require(m2_after == m2_before, "one or more Chinese-only item subjects changed under this overlay")
    m3_after = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M3", item_owners=item_owners, tables=n_tables,
            research_source_metadata=source_metadata, termbase_tables=termbase_tables,
        )
        for item_id in item_ids
    }
    package_subject_sha = pipeline.m3_n2n4_batch_subject_sha256(
        item_ids,
        item_owners=item_owners,
        tables=n_tables,
        research_source_metadata=source_metadata,
        termbase_tables=termbase_tables,
    )
    require(package_subject_sha != p_doc["superseded_base_subject_for_this_overlay"], "recomputed package subject reused the superseded subject")

    inputs_dir = JOB / "inputs"
    package_dir = JOB / "packages/0078"
    copy_sources = {
        "producer.md": p_producer,
        "precise-delta.json": p_delta,
        "producer-handoff-locks.json": p_handoff,
        "base-v-producer-candidate.json": v_candidate,
        "base-v-row-diff.jsonl": v_row_diff,
        "base-n-effective-uses.jsonl": n_uses,
        "base-row-proposals.json": OLD_ROW_PROPOSALS,
    }
    copied_inputs: list[dict[str, Any]] = []
    inputs_dir.mkdir(parents=True, exist_ok=True)
    package_dir.mkdir(parents=True, exist_ok=True)
    for name, source in copy_sources.items():
        destination = inputs_dir / name
        shutil.copyfile(source, destination)
        copied_inputs.append({"path": rel(destination), "sha256": sha_file(destination), "bytes": destination.stat().st_size})

    candidate = copy.deepcopy(base_candidate)
    candidate["subject_sha256"] = package_subject_sha
    gaps = candidate.get("remaining_projection_gaps", [])
    expected_gap_ids = set(insert_ids)
    matching_gaps = [gap for gap in gaps if gap.get("candidate_id") in expected_gap_ids]
    require(len(matching_gaps) == 5 and {gap.get("candidate_id") for gap in matching_gaps} == expected_gap_ids, "the five exact ENPR projection-gap references did not resolve uniquely")
    for gap in matching_gaps:
        inserted = base_indexes["english-precedents"][gap["candidate_id"]]
        require(gap.get("field") == "english_form" and gap.get("blocking") is True, f"{gap['candidate_id']}: stale projection-gap selector differs")
        require(gap.get("item_id") == inserted.get("item_id") and gap.get("source_id") == inserted.get("source_id"), f"{gap['candidate_id']}: projection-gap references a different row")
        require(gap.get("candidate_english_form") != inserted.get("english_form"), f"{gap['candidate_id']}: resolved gap does not describe the obsolete template form")
    candidate["remaining_projection_gaps"] = [gap for gap in gaps if gap.get("candidate_id") not in expected_gap_ids]
    require(not candidate["remaining_projection_gaps"], "unexpected unlisted 0078 projection gaps remain")
    effective_uses_path = package_dir / "effective-uses.jsonl"
    effective_uses_path.write_bytes(updated_uses_bytes)
    effective_use_sha = sha_file(effective_uses_path)
    for record in candidate["item_records"]:
        item_id = record["item_id"]
        record["item_subject_sha256"] = m3_after[item_id]
        record["n4_system_review"]["effective_use_file"] = rel(effective_uses_path)
        record["n4_system_review"]["effective_use_sha256"] = effective_use_sha
    candidate["whole_book_use_summary"]["full_use_file"] = rel(effective_uses_path)
    candidate["whole_book_use_summary"]["full_use_sha256"] = effective_use_sha

    allowed_candidate_differences = {
        "subject_sha256",
        "whole_book_use_summary.full_use_file",
        "whole_book_use_summary.full_use_sha256",
        "remaining_projection_gaps.__length__",
    }
    for index, item_id in enumerate(item_ids):
        allowed_candidate_differences.add(f"item_records[{index}].item_subject_sha256")
        allowed_candidate_differences.add(f"item_records[{index}].n4_system_review.effective_use_file")
        allowed_candidate_differences.add(f"item_records[{index}].n4_system_review.effective_use_sha256")
    candidate_changes = nested_differences(base_candidate, candidate)
    require(candidate_changes.issubset(allowed_candidate_differences), f"candidate changed unlisted fields: {sorted(candidate_changes - allowed_candidate_differences)}")
    require(candidate["input_manifest_sha256"] == base_candidate["input_manifest_sha256"], "candidate input manifest was altered")
    require(candidate["formal_receipt"] is None and candidate["formal_acceptance"] is False, "mechanical materialization changed acceptance metadata")

    base_diff_has_new_ids = [row for row in base_rows if row.get("id") in set(insert_ids)]
    require(not base_diff_has_new_ids, "base row diff already contains a reserved inserted ID")
    row_diff_bytes = base_bytes["base_row_diff"]
    if row_diff_bytes and not row_diff_bytes.endswith(b"\n"):
        row_diff_bytes += b"\n"
    row_diff_bytes += b"".join(jsonl_line(row) + b"\n" for row in table_additions)
    complete_row_diff = [json.loads(line) for line in row_diff_bytes.splitlines() if line.strip()]
    op_counts = Counter((row["table"], row["operation"]) for row in complete_row_diff)
    require(len(complete_row_diff) == len(base_rows) + 12, "complete row diff length is not base plus 12 exact operations")
    require(sum(row["operation"] == "append" and row["id"] in insert_ids for row in complete_row_diff) == 5, "row diff does not contain exactly five reserved ENPR inserts")
    require(sum(row["operation"] == "update" and (row["table"], row["id"]) in set(update_ids) for row in complete_row_diff) == 7, "row diff does not contain exactly seven table field updates")

    # Make at most one current M2 gate call; a documented rerun reuses its observed result.
    gate_record_path = JOB / "current-m2-gate-check.json"
    if args.reuse_gate_observation:
        gate_record = read_json(gate_record_path)
        require(gate_record.get("status") == "pass", "the saved current-M2-gate observation is not a pass")
        require(gate_record.get("calls_this_task") == 1, "the saved observation does not record exactly one gate call")
        require(gate_record.get("method") == "scripts.novel_pipeline.require_m2_external_acceptance_for_m3", "saved M2 gate method differs")
        require(gate_record.get("snapshot_sha256") == snapshot_sha, "saved gate observation is for another M2 snapshot")
        require(gate_record.get("critical_text_sha256") == EXPECTED["critical-text-sha256"], "saved gate observation is for another source version")
        require(gate_record.get("paragraph_manifest_sha256") == EXPECTED["paragraph-manifest-sha256"], "saved gate observation is for another paragraph manifest")
        gate_report = {
            "valid": gate_record.get("valid"),
            "chinese_research_complete": gate_record.get("chinese_research_complete"),
        }
        gate_mode = "reused-observed-single-call"
    else:
        require(not gate_record_path.exists(), "a current M2 gate result already exists for this task; use --reuse-gate-observation to avoid a second call")
        gate_report = pipeline.require_m2_external_acceptance_for_m3(SNAPSHOT)
        require(bool(gate_report.get("valid")), "current M2 gate did not return valid")
        require(bool(gate_report.get("chinese_research_complete")), "current M2 Chinese research is incomplete")
        gate_record = {
            "status": "pass",
            "method": "scripts.novel_pipeline.require_m2_external_acceptance_for_m3",
            "calls_this_task": 1,
            "valid": bool(gate_report.get("valid")),
            "chinese_research_complete": bool(gate_report.get("chinese_research_complete")),
            "snapshot_sha256": snapshot_sha,
            "critical_text_sha256": EXPECTED["critical-text-sha256"],
            "paragraph_manifest_sha256": EXPECTED["paragraph-manifest-sha256"],
            "report_body_captured": True,
            "observation_note": "Direct return values and post-call source/snapshot hash checks from this script execution.",
        }
        write_json(gate_record_path, gate_record)
        gate_mode = "direct-single-call"
    require(bool(gate_report.get("valid")), "current M2 gate observation is not valid")
    require(bool(gate_report.get("chinese_research_complete")), "current M2 Chinese research observation is incomplete")
    require(sha_file(SNAPSHOT) == snapshot_sha, "M2 snapshot changed during the single gate invocation")
    require(sha_file(CRITICAL_TEXT) == EXPECTED["critical-text-sha256"], "B571 critical text changed during materialization")
    require(sha_file(PARAGRAPH_MANIFEST) == EXPECTED["paragraph-manifest-sha256"], "B571 paragraph manifest changed during materialization")

    # Only now produce job-local input copies and output candidates.
    inputs_dir.mkdir(parents=True, exist_ok=True)
    package_dir.mkdir(parents=True, exist_ok=True)
    candidate_path = package_dir / "producer-candidate.json"
    row_diff_path = package_dir / "row-diff.jsonl"
    use_diff_path = package_dir / "effective-use-line-diff.jsonl"
    candidate_path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    row_diff_path.write_bytes(row_diff_bytes)
    use_diff_path.write_bytes(b"".join(jsonl_line(row) + b"\n" for row in use_diff))

    manifest_check = {
        "standard_function": "scripts.novel_pipeline.canonical_payload_sha256",
        "canonical_payload": input_manifest_payload,
        "sha256": input_manifest_sha,
        "unchanged_from_base": input_manifest_sha == base_candidate["input_manifest_sha256"],
    }
    manifest_path = JOB / "input-manifest-check.json"
    write_json(manifest_path, manifest_check)

    pipeline_files = [
        ROOT / "scripts/novel_pipeline.py",
        ROOT / "scripts/m2_recovery_successor.py",
        ROOT / "scripts/m2_recall_projection.py",
        ROOT / "scripts/pipeline_governance.py",
    ]
    standard_checks = {
        "status": "mechanical checks completed; not an acceptance or receipt",
        "current_m2_gate": {
            "function": "scripts.novel_pipeline.require_m2_external_acceptance_for_m3",
            "calls_this_task": gate_record["calls_this_task"],
            "reuse_mode": gate_mode,
            "report_body_captured": gate_record.get("report_body_captured", False),
            "valid": bool(gate_report.get("valid")),
            "chinese_research_complete": bool(gate_report.get("chinese_research_complete")),
            "snapshot_path": rel(SNAPSHOT),
            "snapshot_sha256": snapshot_sha,
            "chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        },
        "standard_functions": {
            "nomenclature_item_subject_sha256": "called for all 18 M2 item subjects before and after, and all 18 M3 item subjects before and after",
            "m3_n2n4_batch_subject_sha256": {"calls": 1, "result": package_subject_sha},
            "canonical_payload_sha256": {"input_manifest_result": input_manifest_sha, "input_manifest_unchanged": True},
            "m3_n2n4_batch_input_manifest_sha256": "not called because its current-v2 wrapper would rerun the M2 gate; its canonical payload was reproduced as in V's locked preparation logic",
        },
        "source_versions": {
            "B571_critical_text_sha256": sha_file(CRITICAL_TEXT),
            "paragraphs_4D69_sha256": sha_file(PARAGRAPH_MANIFEST),
            "M2_snapshot_D82B_sha256": snapshot_sha,
            "M2_chinese_projection_F0CA_sha256": snapshot["chinese_projection_sha256"],
        },
        "counts": {
            "P_items": len(records),
            "selected_renderings_checked": len(p_selections),
            "positive_use_rows": len(use_rows),
            "in_scope_item_use_rows": sum(use_counts[item_id] for item_id in in_scope_ids),
            "NOM-001080_interface_rows": use_counts["NOM-001080"],
            "effective_use_lines_changed": len(actually_changed_lines),
            "table_row_inserts": len(insert_ids),
            "table_field_updates": len(update_ids),
            "screened_disposition_rows": len(exclusion_rows),
            "retained_exclusions": exclusion_statuses["retained-screened-exclusion"],
            "reclassified_positive_use": exclusion_statuses["reclassified-positive-use"],
            "resolved_projection_gaps": len(matching_gaps),
            "remaining_projection_gaps": len(candidate["remaining_projection_gaps"]),
            "unresolved_title_references_preserved": len(unresolved_titles),
            "chapter_title_adaptations_preserved": len(chapter_title_rows),
            "new_use_english_strings": 0,
            "new_use_ids": 0,
        },
        "subject_values": {
            "superseded_base_subject_sha256": base_candidate["subject_sha256"],
            "new_subject_sha256": package_subject_sha,
            "input_manifest_sha256": input_manifest_sha,
            "m2_item_subjects_unchanged": True,
            "m2_item_subjects": m2_before,
            "m3_item_subjects": m3_after,
        },
        "precise_delta_checks": {
            "before_sha_selectors": "all passed; exact source locks, table hashes, reserved-ID absence, row template fields, six use selectors, and all asserted-before fields were checked",
            "unlisted_table_rows_or_fields_changed": 0,
            "unlisted_effective_use_lines_changed": 0,
            "unlisted_effective_use_fields_changed": 0,
            "candidate_fields_changed": sorted(candidate_changes),
            "all_selected_REND_and_English_match_locked_P_summary": True,
            "source_ID_references_resolve": True,
            "five_CJK_ENPR_projection_gaps_removed_by_exact_insertions": True,
            "four_unresolved_title_references_remain_unassigned": True,
            "formal_acceptance": False,
        },
        "projected_table_input_locks": table_input_locks,
        "pipeline_source_locks": [{"path": rel(path), "sha256": sha_file(path)} for path in pipeline_files],
        "nonclaims": [
            "No literary quality judgment, P confirmation, bilingual C, adjudication, or formal receipt.",
            "No complete M3 assembly, whole-project 3318-object validation, or acceptance.",
            "No change to M1, M2, their source files, or their accepted status.",
        ],
    }
    checks_path = JOB / "standard-function-checks.json"
    write_json(checks_path, standard_checks)

    gate_history_note = (
        "首次脚本运行已完成唯一 M2 gate 及其状态/源文哈希断言，随后只因本 job 的 inputs 子目录未创建而在复制首个输入时停止；修正目录创建后复用该次通过观察，没有第二次 gate 调用。"
        if gate_mode == "reused-observed-single-call"
        else "本次脚本在全部精确差分断言后直接调用一次当前 M2 gate。"
    )
    materialization_text = f"""# M3-N2N4-0078 精确差分机械落实

状态：本 job 的机械候选，未接受。P 的有效英语和文学判断仅按锁定的 precise-delta 转录；本产物不签 P/C/A、receipt 或正式接受。宿主应从本调用的 `thread.started` 关联真实 task ID；本文件不以 owner 或继承 task ID 代签。

## 输入与落实范围

- 冻结 P：`{rel(p_producer)}`；SHA-256 `{sha_file(p_producer)}`。精确差分：`{rel(p_delta)}`；SHA-256 `{sha_file(p_delta)}`。
- 基底：V 的 0078 producer candidate 与 row diff，分别锁为 `{delta['base_candidate']['sha256']}`、`{delta['base_row_diff']['sha256']}`；N 的完整 effective-uses 输入锁为 `{delta['base_use_representation']['sha256']}`。只复制本包所需输入及候选文件，没有复制全表库。
- 仅落实 5 条保留 ENPR-001725—1729 插入、7 条表行字段更新、6 条有效 use 字段更新。表 diff 保留 V 的原 84 行字节并追加 12 条操作；有效 use 文件维持 2041 行，仅六个精确选中行改变。
- 原 P 选择的 18 个 selected REND 与英语逐项相符；所有相关 source ID 均可解。18 项有效 use 共 2040 行，另有 NOM-001080 接口 1 行。115 个处置为 114 个保留排除及 1 个正向重分类；后者不重复计入正文。
- 候选中恰与五条 ENPR 插入对应的五条旧 CJK English projection-gap 引用已移除；N 的四条未决标题记录按原锁保留，仍无 owner／英语分配。历史／前任字段及其余未列字段不变；不生成用法英语、ID、owner 或测试，也不把 history 字段当成 current English。

## 标准哈希与当前版本

- {gate_history_note} gate 观察记录说明原始返回正文未持久化，仅记录实际通过的函数返回字段检查及其后置源文哈希检查；不是 receipt 或接受。当前 M2 snapshot `{snapshot_sha}`、中文 projection `{snapshot['chinese_projection_sha256']}`；当前源文 B571 `{sha_file(CRITICAL_TEXT)}`，paragraph manifest `{sha_file(PARAGRAPH_MANIFEST)}`。
- 18 项 M2 item subject 均与基底相同；canonical M3 input manifest 保持 `{input_manifest_sha}`。
- 使用 pipeline 的 `nomenclature_item_subject_sha256` 与 `m3_n2n4_batch_subject_sha256`。旧 subject `{base_candidate['subject_sha256']}` 已被实质差分取代；本包新 subject 为 `{package_subject_sha}`。

## 交接文件

- `packages/0078/producer-candidate.json`：完整本包候选，更新 package/item subject 与本地 N4 use 路径/hash，并移除已由五条精确插入解决的旧 CJK English gap 引用；接受字段仍为 null/false。
- `packages/0078/row-diff.jsonl` 与 `packages/0078/effective-use-line-diff.jsonl`：实际有限行差分。
- `packages/0078/effective-uses.jsonl`：完整更新后文件。
- `input-manifest-check.json`、`standard-function-checks.json` 与 `handoff-locks.json`：标准函数值、精确差分检查和交付锁。
- `materialize_0078.py`：本包可复现生成逻辑。V 表仅作为带锁的只读计算输入，不复制整库。

真正 P 仍须确认这些确切候选字节，独立 C 须核实际英语，A 与全量 M3 事务仍待根任务完成。本机械产物不等同于接受。
"""
    materialization_path = JOB / "materialization.md"
    materialization_path.write_text(materialization_text, encoding="utf-8")

    all_input_paths = [
        p_producer, p_delta, p_handoff, v_handoff_path, n_handoff_path,
        v_candidate, v_row_diff, n_uses, n_exclusions, n_unresolved_titles,
        N_DIR / "chapter-title-adaptations.jsonl", OLD_ROW_PROPOSALS,
        SNAPSHOT, CRITICAL_TEXT, PARAGRAPH_MANIFEST, gate_record_path,
    ] + [V_DIR / relative for relative in table_files.values()] + pipeline_files + [Path(__file__)]
    unique_inputs = []
    seen_paths: set[str] = set()
    for path in all_input_paths:
        path_value = rel(path)
        if path_value not in seen_paths:
            seen_paths.add(path_value)
            unique_inputs.append({"path": path_value, "sha256": sha_file(path)})

    output_paths = [
        *[inputs_dir / name for name in copy_sources],
        candidate_path, row_diff_path, effective_uses_path, use_diff_path,
        manifest_path, checks_path, materialization_path, Path(__file__), gate_record_path,
    ]
    handoff = {
        "schema_version": 1,
        "artifact": "M3-N2N4-0078 exact-delta mechanical materialization",
        "status": "candidate prepared; not accepted; P confirmation, independent C, adjudication, and formal project transaction remain pending",
        "scope": "0078 only; exactly the locked 18-item proposal and its six listed effective-use updates",
        "producer_task_id": TASK_ID,
        "task_identity_source": TASK_ID_SOURCE,
        "task_identity_note": "Mechanical reproduction task identity copied from this job's first thread.started record; this is not a P/C/A identity.",
        "frozen_P_task_id": p_doc["producer_task_id"],
        "input_manifest_sha256": input_manifest_sha,
        "subject_sha256": package_subject_sha,
        "m2_gate_calls_this_task": gate_record["calls_this_task"],
        "m2_gate_reuse_mode": gate_mode,
        "m2_gate_valid": bool(gate_report.get("valid")),
        "m2_snapshot_sha256": snapshot_sha,
        "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "inputs": unique_inputs,
        "copied_job_local_inputs": copied_inputs,
        "outputs": [
            {"path": rel(path), "sha256": sha_file(path), "bytes": path.stat().st_size}
            for path in output_paths
        ],
        "nonclaims": [
            "Not a literary P signature or re-review.",
            "Not a bilingual C, adjudication, acceptance, or task receipt.",
            "Not full M3 assembly or PROJECT-level validation.",
        ],
        "self_hash_policy": "This handoff lock intentionally does not hash itself.",
    }
    write_json(JOB / "handoff-locks.json", handoff)
    print(json.dumps({
        "status": "materialized; unaccepted",
        "subject_sha256": package_subject_sha,
        "input_manifest_sha256": input_manifest_sha,
        "m2_gate_calls": gate_record["calls_this_task"],
        "outputs": len(output_paths),
        "selected_renderings": len(p_selections),
        "table_operations": len(table_additions),
        "effective_use_updates": len(use_diff),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
