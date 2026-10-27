#!/usr/bin/env python3
"""Prepare the techniques/culture/allusions/other M3 materialization stream.

This is a read-only projection over the locked ED03 candidate and the named
P/A artifacts. It writes only this job's build/candidate-delivery directory.
No standard nomenclature IDs, receipts, acceptance states, or literary choices
are created here.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parents[3]
ED = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"
CAT = ED / "candidate"
OUT = JOB / "build/candidate-delivery"
READ_INPUTS: dict[str, dict[str, Any]] = {}

EXPECTED_HASHES = {
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/handoff.md": "894274D28EA482D7E913612A67C625B6E81847A75F97CC269A033915B9F077B9",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/materialization/m3-materialization-manifest.json": "059E932C53F1F4C5F43774BFA235548605A26CF9B7401DA0DAFEB4A98E55AB79",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/nomenclature/english-selection-projection.tsv": "F8F680D8C9FB65E39BD5D89375E04FF237600A9524007A3FF7A505014B7776D5",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/materialization/rendering-linkage-gaps.tsv": "FC4FEFFE381AA965991FB3183C14D39777FDF8AC941B192836A6AF69BFAA0165",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/materialize_candidate.py": "1759D2BCAE836FAF8EC82F87A07543D3C3E4153E47ECE7C049866F170BBEE1EC",
    "build/zh-critical.txt": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A",
    "build/manifests/paragraphs.jsonl": "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204",
    "build/manifests/source-units.jsonl": "EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64",
    "build/manifests/paratext.jsonl": "2F4F0903AF2A8308A7E7A96248DFC41B52C4304E703CF436B609CCFACCF157F6",
    "build/manifests/volumes.jsonl": "7AF50FDDF0B3C4DC26473CA1BD4D2BC1EBA2B66218B885553C27046AD4DE3180",
    "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md": "0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3",
    "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md": "F9EEE54B005A2979A503BBD2A11283FC8965E9FD69BB06C8F93C7DEC70090E81",
    "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/P-overlay.json": "E8A8CB3310587D9B53AEAFF433CE98C0A0BF0D72C47EE93CE9612FE63BF917CD",
    "data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/adjudication.md": "7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6",
    "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adjudication.md": "BF13956D1CCA8383815EF58F208715303062473162ECAD573F12921CBFDC999E",
    "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/P-DP-english-span-successor.json": "54E1B4E62FC1A999ABE19124B48D772FD7F655C46F98F88EA73801071B82E57D",
    "data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/adjudication.md": "3A75912A1AB36DCAE529406F4B02A1772487B5520D5C8DDDD3ABB82AFEF7D8E9",
    "data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md": "7CDD4CB9E9B85475E0CAC84068ED56C320A02723E9147861150F400B33E3EFFB",
    "data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json": "70C68366828BE9D16607CB499B03B8ED4BA6C3311A07022FE066F2911524DFF0",
    "data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-delta.json": "B5ADDE3A1C6729666D8E91990210AB0D88793DFFCEB6D111B60F810AA5C34113",
}

PACKAGES = ("techniques", "culture", "allusions", "other")
KNOWN_TERM_KINDS = {
    "technique": "technique",
    "cultural-concept": "",
    "allusion": "allusion",
    "poetic-compound": "poetic-compound",
    "scripture-or-text": "scripture-or-text",
    "ordinary-noun": "ordinary-noun",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_sha(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def record_input(path: Path) -> dict[str, Any]:
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"read input missing: {path}")
    data = path.read_bytes()
    record = {"path": rel(path), "sha256": sha256_bytes(data), "bytes": len(data)}
    previous = READ_INPUTS.get(record["path"])
    if previous and previous != record:
        raise ValueError(f"input changed during materialization: {record['path']}")
    READ_INPUTS[record["path"]] = record
    return record


def rel(path: Path) -> str:
    return path.resolve().relative_to(REPO.resolve()).as_posix()


def load_json(path: Path) -> Any:
    record_input(path)
    return json.loads(path.read_text(encoding="utf-8"))


def load_tsv(path: Path) -> list[dict[str, str]]:
    record_input(path)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            count += 1
    return count


def clean_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def write_tsv(path: Path, fields: list[str], rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow({k: clean_cell(row.get(k, "")) for k in fields})
            count += 1
    return count


def exact_line(path: Path, line_number: int) -> str:
    record_input(path)
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if line_number < 1 or line_number > len(lines):
        raise ValueError(f"line out of range: {rel(path)}:{line_number}")
    return lines[line_number - 1]


def recursive_records(node: Any, target_id: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        ids = []
        if isinstance(node.get("item_id"), str):
            ids.append(node["item_id"])
        if isinstance(node.get("item_ids"), list):
            ids.extend(x for x in node["item_ids"] if isinstance(x, str))
        if target_id in ids:
            found.append(node)
        for value in node.values():
            found.extend(recursive_records(value, target_id))
    elif isinstance(node, list):
        for value in node:
            found.extend(recursive_records(value, target_id))
    # Keep first occurrence of each exact JSON object, preserving source order.
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in found:
        key = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if key not in seen:
            seen.add(key)
            out.append(row)
    return out


def source_ref(path_text: str, expected_hash: str = "", line_number: int | None = None) -> dict[str, Any]:
    path = REPO / Path(path_text.replace("\\", "/"))
    out: dict[str, Any] = {"path": path_text.replace("\\", "/"), "exists": path.is_file()}
    if not path.is_file():
        return out
    actual_hash = record_input(path)["sha256"]
    out["sha256"] = actual_hash
    if expected_hash:
        out["expected_sha256"] = expected_hash.upper()
        out["hash_matches_declared"] = actual_hash == expected_hash.upper()
        if actual_hash != expected_hash.upper():
            raise ValueError(f"source hash mismatch: {path_text}: expected {expected_hash}, got {actual_hash}")
    if line_number is not None:
        out["line"] = line_number
        out["line_text"] = exact_line(path, line_number)
    return out


def load_input_locks() -> list[dict[str, Any]]:
    locks = []
    for relpath, expected in EXPECTED_HASHES.items():
        path = REPO / Path(relpath)
        if not path.is_file():
            raise FileNotFoundError(f"locked input missing: {relpath}")
        actual = record_input(path)["sha256"]
        if actual != expected:
            raise ValueError(f"locked input hash mismatch: {relpath}: expected {expected}, got {actual}")
        locks.append({"path": relpath, "sha256": actual, "bytes": path.stat().st_size, "verification": "matched task lock"})
    return locks


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    input_locks = load_input_locks()

    manifest = load_json(CAT / "materialization/m3-materialization-manifest.json")
    selected = load_tsv(CAT / "nomenclature/english-selection-projection.tsv")
    gaps_rows = load_tsv(CAT / "materialization/rendering-linkage-gaps.tsv")
    links_rows = load_tsv(CAT / "materialization/rendering-linkage.tsv")
    membership_rows = load_tsv(CAT / "materialization/m3-package-membership.tsv")
    items = load_tsv(CAT / "nomenclature/items.tsv")
    forms = load_tsv(CAT / "nomenclature/forms.tsv")
    renderings = load_tsv(CAT / "nomenclature/rendering-candidates.tsv")
    precedents = load_tsv(CAT / "nomenclature/english-precedents.tsv")
    terms = load_tsv(CAT / "termbase/terms.tsv")
    entities = load_tsv(CAT / "termbase/entities.tsv")
    sources = load_tsv(CAT / "research/sources.tsv")
    use_index = load_tsv(CAT / "materialization/effective-use-source-index.tsv")
    single_limits = load_tsv(CAT / "materialization/single-field-limits.tsv")

    package_by_item = {r["item_id"]: r["package"] for r in membership_rows}
    target_selections = [r for r in selected if r["package"] in PACKAGES]
    if len(target_selections) != 954:
        raise ValueError(f"expected 954 selected items in assigned packages; got {len(target_selections)}")
    package_counts = Counter(r["package"] for r in target_selections)
    if package_counts != Counter({"techniques": 445, "culture": 206, "allusions": 174, "other": 129}):
        raise ValueError(f"package membership mismatch: {dict(package_counts)}")
    target_ids = {r["item_id"] for r in target_selections}
    if len(target_ids) != 954:
        raise ValueError("duplicate selected item IDs in assigned packages")

    gap_ids = {r["item_id"] for r in gaps_rows}
    target_gap_ids = target_ids & gap_ids
    gap_counts = Counter(package_by_item[i] for i in target_gap_ids)
    if len(target_gap_ids) != 898 or gap_counts != Counter({"techniques": 414, "culture": 196, "allusions": 161, "other": 127}):
        raise ValueError(f"rendering gap mismatch: {len(target_gap_ids)} / {dict(gap_counts)}")
    inherited_link_rows = [r for r in links_rows if r["item_id"] in target_ids and r["item_id"] not in gap_ids]
    if len(inherited_link_rows) != 56:
        raise ValueError(f"expected 56 inherited rendering links in scope; got {len(inherited_link_rows)}")

    item_by_id = {r["item_id"]: r for r in items}
    selected_by_id = {r["item_id"]: dict(r) for r in target_selections}
    if set(item_by_id) & target_ids != target_ids:
        raise ValueError("one or more selected items are missing from candidate items.tsv")

    use_index_by_id = {r["item_id"]: r for r in use_index if r["item_id"] in target_ids}
    if set(use_index_by_id) != target_ids:
        raise ValueError("effective-use-source-index does not cover the assigned package")
    for item_id, row in use_index_by_id.items():
        source_ref(row["effective_A_path"], row["effective_A_sha256"])

    # Load the direct per-package P/A payloads used to carry complete, readable
    # selection and usage limits into this stream.
    tech_disp_path = REPO / "data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv"
    tech_disp = {r["key"]: r for r in load_tsv(tech_disp_path) if r.get("kind") == "item"}
    tech_p_rows: dict[str, dict[str, Any]] = {}
    for item_id, row in tech_disp.items():
        ppath = REPO / Path(row["source_path"].replace("\\", "/"))
        ref = source_ref(row["source_path"])
        line_text = exact_line(ppath, int(row["line_1based"]))
        if sha256_bytes(line_text.encode("utf-8")) != row["source_row_sha256"].upper():
            raise ValueError(f"techniques P source row hash mismatch: {item_id}")
        if row["zh"] not in line_text:
            raise ValueError(f"techniques P source line does not carry the locked Chinese form: {item_id}")
        tech_p_rows[item_id] = {"source": ref, "source_row": line_text}

    culture_index_path = REPO / "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-item-index.tsv"
    culture_index = {r["item_id"]: r for r in load_tsv(culture_index_path)}
    culture_p_rows: dict[str, dict[str, Any]] = {}
    for item_id, row in culture_index.items():
        ppath = REPO / Path(row["source_path"].replace("\\", "/"))
        source_row = exact_line(ppath, int(row["source_line"]))
        if row["choice_text"] not in source_row:
            raise ValueError(f"culture P source line differs from locked index: {item_id}")
        culture_p_rows[item_id] = {
            "source": {"path": row["source_path"], "line": int(row["source_line"]), "sha256": file_sha(ppath)},
            "source_row": source_row,
            "effective_P_index_row": row,
        }

    allusion_scope_path = REPO / "data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/scope-dispositions.json"
    allusion_scope = load_json(allusion_scope_path)
    allusion_scope_by_id = {i: recursive_records(allusion_scope, i) for i in target_ids if package_by_item[i] == "allusions"}
    allusion_item_file = REPO / "data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/item-adjudication.md"
    record_input(allusion_item_file)
    allusion_a_rows = {}
    allusion_a_lines = allusion_item_file.read_text(encoding="utf-8").splitlines()
    for row in target_selections:
        if row["package"] != "allusions":
            continue
        p = REPO / Path(row["source_path"].replace("\\", "/"))
        line_text = exact_line(p, int(row["source_line"]))
        allusion_a_rows[row["item_id"]] = {"line_text": line_text, "path": row["source_path"], "line": int(row["source_line"]), "sha256": file_sha(p)}
        if not line_text:
            raise ValueError(f"empty allusion A decision line: {row['item_id']}")

    # The effective 'other' local A adopts D001-D056 and the exact route 138
    # successor. Preserve every exact changed line in this copy only.
    other_delta_path = REPO / "data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json"
    other_delta = load_json(other_delta_path)
    other_ops = [op for op in other_delta["operations"] if op["operation_id"] in {f"D{i:03d}" for i in range(1, 57)}]
    if len(other_ops) != 56:
        raise ValueError(f"expected adopted D001-D056 only, got {len(other_ops)}")
    grouped_ops: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for op in other_ops:
        selector = op["selector"]
        grouped_ops[(op["path"], int(selector["line_number"]))].append(op)
    other_after_rows: list[dict[str, Any]] = []
    other_ops_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for (source_path, line_number), ops in grouped_ops.items():
        first = ops[0]
        selector = first["selector"]
        original_line = selector["line_text"]
        actual_ref = source_ref(source_path, first["file_sha256"], line_number)
        if actual_ref.get("line_text") != original_line:
            raise ValueError(f"other A delta line does not match locked source: {source_path}:{line_number}")
        actual_line_sha = sha256_bytes(original_line.encode("utf-8"))
        if selector.get("line_sha256") and actual_line_sha != selector["line_sha256"].upper():
            raise ValueError(f"other A delta line hash does not match locked selector: {source_path}:{line_number}")
        full_source = (REPO / Path(source_path.replace("\\", "/"))).read_text(encoding="utf-8-sig")
        if full_source.count(original_line) != int(selector.get("line_exact_count_in_file", 1)):
            raise ValueError(f"other A delta whole-file exact-line count mismatch: {source_path}:{line_number}")
        if original_line.count(first["old"]) != int(selector.get("old_span_count_in_line", 1)):
            raise ValueError(f"other A delta old-span count mismatch: {source_path}:{line_number}")
        after_line = original_line
        for op in ops:
            old = op["old"]
            if original_line.count(old) != 1:
                raise ValueError(f"other A old span count is not one: {op['operation_id']}")
            if after_line.count(old) != 1:
                raise ValueError(f"other A operations overlap or drift: {op['operation_id']}")
            after_line = after_line.replace(old, op["new"], 1)
            item_match = re.search(r"NOM-\d{6}", original_line)
            if item_match:
                other_ops_by_item[item_match.group(0)].append(op)
        after = {
            "source_path": source_path,
            "source_sha256": first["file_sha256"],
            "line_number": line_number,
            "before_line": original_line,
            "before_line_sha256": actual_line_sha,
            "after_line": after_line,
            "operation_ids": [op["operation_id"] for op in ops],
            "after_sha256": sha256_bytes(after_line.encode("utf-8")),
            "effective_A": "data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md",
            "effective_A_sha256": EXPECTED_HASHES["data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md"],
        }
        other_after_rows.append(after)

    route_path = REPO / "data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-delta.json"
    route_successor = load_json(route_path)
    route_after = {
        "effective_A": "data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md",
        "effective_A_sha256": EXPECTED_HASHES["data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md"],
        "delta_source": rel(route_path),
        "delta_source_sha256": file_sha(route_path),
        "item_id": route_successor.get("new", {}).get("item_id"),
        "authority_status": "adopted in the locked local A; P/C proposal status is preserved as source history",
        "field_after_values": route_successor.get("new", {}),
        "exact_field_changes": route_successor.get("exact_field_changes_including_attribution", []),
    }

    # Apply only the three other-package local A changes that exactly replace
    # the full selected main value. All other A after-values stay in the
    # actual-use payload; no substring-wide rendering substitution is made.
    direct_main_updates = {}
    direct_main_update_ops = {}
    for item_id, ops in other_ops_by_item.items():
        if item_id not in selected_by_id or package_by_item.get(item_id) != "other":
            continue
        current = selected_by_id[item_id]["english_main"]
        exact_ops = [op for op in ops if op["old"] == current]
        partial_ops = [op for op in ops if op["old"] != current and op["old"] in current]
        if partial_ops:
            raise ValueError(f"partial selected-main match requires local A-specific mapping: {item_id}")
        if len(exact_ops) > 1:
            raise ValueError(f"multiple exact selected-main replacements for {item_id}")
        if exact_ops:
            selected_by_id[item_id]["english_main"] = exact_ops[0]["new"]
            direct_main_updates[item_id] = {"before": current, "after": exact_ops[0]["new"], "operation_id": exact_ops[0]["operation_id"]}
            direct_main_update_ops[item_id] = exact_ops[0]

    # Build target actual-use payloads. Each record contains the exact locked
    # A/P row or clause, not just the ED source-index path.
    effective_use_by_id = {r["item_id"]: r for r in use_index if r["item_id"] in target_ids}
    actual_use_rows: list[dict[str, Any]] = []
    for selection in target_selections:
        item_id = selection["item_id"]
        package = selection["package"]
        item = item_by_id[item_id]
        a_ref = effective_use_by_id[item_id]
        decision_path = REPO / Path(selection["source_path"].replace("\\", "/"))
        decision_line = exact_line(decision_path, int(selection["source_line"]))
        if selection["english_main"] not in decision_line:
            raise ValueError(f"locked English selection not present at source locator: {item_id}")
        if decision_path and file_sha(decision_path) != selection["source_sha256"].upper():
            raise ValueError(f"selection source file hash drift: {selection['source_path']}")

        payload: dict[str, Any] = {}
        if package == "techniques":
            if item_id not in tech_disp:
                raise ValueError(f"missing techniques A disposition payload: {item_id}")
            payload["effective_A_disposition_row"] = tech_disp[item_id]
            payload["effective_P_selection_row"] = tech_p_rows.get(item_id)
        elif package == "culture":
            if item_id not in culture_index:
                raise ValueError(f"missing culture P use/index payload: {item_id}")
            payload["P_item_index_and_use_payload"] = culture_p_rows[item_id]["effective_P_index_row"]
            payload["P_source_row"] = culture_p_rows[item_id]["source_row"]
        elif package == "allusions":
            payload["A_item_decision_row"] = allusion_a_rows[item_id]
            payload["A_scope_and_use_dispositions"] = allusion_scope_by_id.get(item_id, [])
            if not payload["A_scope_and_use_dispositions"]:
                raise ValueError(f"missing allusions effective scope/use disposition: {item_id}")
        else:
            payload["P_selection_row"] = decision_line
            payload["source_file"] = {"path": selection["source_path"], "sha256": selection["source_sha256"], "line": int(selection["source_line"])}
            payload["adopted_local_A_deltas"] = other_ops_by_item.get(item_id, [])

        current_limit = a_ref.get("reader_status_limit", "")
        local_after_refs = []
        if package == "techniques" and item_id in {"NOM-002954", "NOM-001388", "NOM-003218"}:
            local_after_refs.append("techniques-root-afters.json#four_necessary_English_use_constructs_after")
        if package == "culture" and item_id in {"NOM-001224", "NOM-001388", "NOM-000015", "NOM-000409"}:
            local_after_refs.append("culture-local-afters.json")
        if package == "other" and item_id in other_ops_by_item:
            local_after_refs.append("other-local-afters.jsonl")
        actual_use_rows.append({
            "item_id": item_id,
            "package": package,
            "english_main_after_exact_A_operations": selected_by_id[item_id]["english_main"],
            "selected_english_before_local_A_operations": selection["english_main"],
            "direct_selected_main_after": direct_main_updates.get(item_id),
            "selection_locator": selection["source_locator"],
            "selection_source": {"path": selection["source_path"], "line": int(selection["source_line"]), "sha256": selection["source_sha256"], "line_text": decision_line},
            "effective_A": {"id": a_ref["effective_A_id"], "path": a_ref["effective_A_path"], "sha256": a_ref["effective_A_sha256"]},
            "effective_use_index_limit_retained": current_limit,
            "package_specific_actual_use_payload": payload,
            "applicable_local_after_payloads": local_after_refs,
            "source_anchor": {"first_source_unit": item["first_source_unit"], "context_anchor": item["context_anchor"]},
        })

    # Bind each existing anchor to its correct current D9A4 manifest: ordinary
    # paragraphs, paratext paragraphs, source-unit headings, or volume headings.
    # This does not replace or reinterpret any A/P usage judgment.
    anchor_ids = {item_by_id[i]["context_anchor"] for i in target_ids if item_by_id[i]["context_anchor"]}
    paragraph_records: dict[str, dict[str, Any]] = {}
    paragraph_manifest_path = REPO / "build/manifests/paragraphs.jsonl"
    record_input(paragraph_manifest_path)
    with paragraph_manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            pid = d.get("paragraph_id")
            if pid in anchor_ids:
                paragraph_records[pid] = d
    paratext_records: dict[str, dict[str, Any]] = {}
    paratext_manifest_path = REPO / "build/manifests/paratext.jsonl"
    record_input(paratext_manifest_path)
    with paratext_manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            pid = d.get("paragraph_id")
            if pid in anchor_ids:
                paratext_records[pid] = d
    source_unit_records: dict[str, dict[str, Any]] = {}
    source_unit_manifest_path = REPO / "build/manifests/source-units.jsonl"
    record_input(source_unit_manifest_path)
    with source_unit_manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            anchor = d.get("source_unit_id", "") + "#heading"
            if anchor in anchor_ids:
                source_unit_records[anchor] = d
    volume_records: dict[str, dict[str, Any]] = {}
    volume_manifest_path = REPO / "build/manifests/volumes.jsonl"
    record_input(volume_manifest_path)
    with volume_manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            anchor = d.get("volume_id", "") + "#heading"
            if anchor in anchor_ids:
                volume_records[anchor] = d
    anchor_record_ids = set(paragraph_records) | set(paratext_records) | set(source_unit_records) | set(volume_records)
    if anchor_ids - anchor_record_ids:
        raise ValueError(f"current D9A4 source manifests lack anchors: {sorted(anchor_ids-anchor_record_ids)[:10]}")
    source_anchor_rows = []
    for item_id in sorted(target_ids):
        item = item_by_id[item_id]
        anchor = item["context_anchor"]
        if anchor in paragraph_records:
            d = paragraph_records[anchor]
            anchor_type = "novel-paragraph"
            text = d["zh_critical"]
            content_hash = d["critical_sha256"]
            source_unit_id = d["source_unit_id"]
            manifest_path = "build/manifests/paragraphs.jsonl"
            manifest_hash = EXPECTED_HASHES[manifest_path]
        elif anchor in paratext_records:
            d = paratext_records[anchor]
            anchor_type = "paratext-paragraph"
            text = d["zh_critical"]
            content_hash = d["critical_sha256"]
            source_unit_id = d["source_unit_id"]
            manifest_path = "build/manifests/paratext.jsonl"
            manifest_hash = EXPECTED_HASHES[manifest_path]
        elif anchor in source_unit_records:
            d = source_unit_records[anchor]
            anchor_type = "source-unit-heading"
            text = d["heading_critical"]
            content_hash = sha256_bytes(text.encode("utf-8"))
            source_unit_id = d["source_unit_id"]
            manifest_path = "build/manifests/source-units.jsonl"
            manifest_hash = EXPECTED_HASHES[manifest_path]
        else:
            d = volume_records[anchor]
            anchor_type = "volume-heading"
            text = d["heading_critical"]
            content_hash = sha256_bytes(text.encode("utf-8"))
            source_unit_id = d["volume_id"]
            manifest_path = "build/manifests/volumes.jsonl"
            manifest_hash = EXPECTED_HASHES[manifest_path]
        if source_unit_id != item["first_source_unit"]:
            raise ValueError(f"current first-source unit/paragraph mismatch: {item_id}")
        source_anchor_rows.append({
            "item_id": item_id,
            "package": package_by_item[item_id],
            "context_anchor": anchor,
            "anchor_type": anchor_type,
            "source_unit_id": source_unit_id,
            "critical_text_sha256": content_hash,
            "zh_critical": text,
            "anchor_manifest_path": manifest_path,
            "anchor_manifest_sha256": manifest_hash,
            "critical_source_version_sha256": EXPECTED_HASHES["build/zh-critical.txt"],
        })

    # Existing Chinese form rows are carried through unchanged. New English
    # forms remain in their A/P use payloads; no FORM IDs are allocated.
    carried_forms = [r for r in forms if r["item_id"] in target_ids]
    carried_limits = [r for r in single_limits if r["item_id"] in target_ids]
    write_tsv(OUT / "forms-carryover.tsv", list(forms[0].keys()) if forms else [], carried_forms)
    write_tsv(OUT / "single-field-limits.tsv", list(single_limits[0].keys()) if single_limits else [], carried_limits)
    write_tsv(OUT / "rendering-linkage-inherited.tsv", list(links_rows[0].keys()) if links_rows else [], inherited_link_rows)

    # Create only local-reference rendering rows for the actual 898 gaps.
    rendering_fields = [
        "local_rendering_ref", "item_id", "english_form", "status", "notes",
        "decision_source_path", "decision_source_line", "decision_source_sha256",
        "effective_A_id", "effective_A_path", "effective_A_sha256",
    ]
    rendering_rows = []
    for selection in target_selections:
        item_id = selection["item_id"]
        if item_id not in target_gap_ids:
            continue
        a_ref = effective_use_by_id[item_id]
        update = direct_main_updates.get(item_id)
        rendering_rows.append({
            "local_rendering_ref": f"LOCAL-REND-{item_id}",
            "item_id": item_id,
            "english_form": selected_by_id[item_id]["english_main"],
            "status": "proposed",
            "review_receipt_id": "",
            "notes": "Exact locked A selection projected mechanically; this row does not assert N3 strategy, register, evaluation, derivatives, or approval. Consult its exact linked P/A use payload."
                     + (f" Accepted local A after: {update['operation_id']}." if update else ""),
            "decision_source_path": selection["source_path"],
            "decision_source_line": selection["source_line"],
            "decision_source_sha256": selection["source_sha256"],
            "effective_A_id": a_ref["effective_A_id"],
            "effective_A_path": a_ref["effective_A_path"],
            "effective_A_sha256": a_ref["effective_A_sha256"],
        })
    write_tsv(OUT / "rendering-candidates.tsv", rendering_fields, rendering_rows)

    # Project already assigned owners by their current stable IDs. Missing
    # owners get non-standard local references only; table/category are filled
    # only where the locked M2 item kind itself supports that schema route.
    term_by_id = {r["term_id"]: r for r in terms}
    entity_by_id = {r["entity_id"]: r for r in entities}
    same_surface = defaultdict(list)
    for r in terms:
        same_surface[r["zh"]].append({"owner_id": r["term_id"], "owner_table": "terms", "category": r["category"], "english": r["en_preferred"]})
    for r in entities:
        same_surface[r["zh_canonical"]].append({"owner_id": r["entity_id"], "owner_table": "entities", "category": r["category"], "english": r["en_preferred"]})
    owner_projection_rows = []
    local_term_rows = []
    for selection in target_selections:
        item = item_by_id[selection["item_id"]]
        item_id = item["item_id"]
        owner_id = item["canonical_owner_id"]
        if owner_id:
            table = "terms" if owner_id.startswith("TERM-") else "entities" if owner_id.startswith("ENT-") else "unresolved"
            owner_row = term_by_id.get(owner_id) if table == "terms" else entity_by_id.get(owner_id) if table == "entities" else None
            if owner_row is None:
                raise ValueError(f"candidate item owner pointer does not resolve: {item_id} -> {owner_id}")
            local_ref = owner_id
            state = "existing owner pointer carried unchanged"
            category = owner_row.get("category", "")
        else:
            local_ref = f"LOCAL-OWNER-{item_id}"
            table = "terms" if item["kind"] in KNOWN_TERM_KINDS else "unresolved"
            category = KNOWN_TERM_KINDS.get(item["kind"], "")
            state = "local reference only; standard ID allocation and any unresolved table/category choice remain pending"
            if table == "terms":
                local_term_rows.append({
                    "local_owner_ref": local_ref,
                    "item_id": item_id,
                    "owner_table": "terms",
                    "zh": item["zh_form"],
                    "category": category,
                    "en_preferred": selected_by_id[item_id]["english_main"],
                    "first_source_unit": item["first_source_unit"],
                    "definition_or_scope": item["notes"],
                    "source_locator": selection["source_locator"],
                    "effective_A_path": effective_use_by_id[item_id]["effective_A_path"],
                    "effective_A_sha256": effective_use_by_id[item_id]["effective_A_sha256"],
                    "notes": (
                        f"Based on existing M2 item {item_id}; local reference only; no TERM ID allocated."
                        + (" Term category remains unassigned; do not infer it from the English main." if not category else "")
                    ),
                })
        owner_projection_rows.append({
            "item_id": item_id,
            "package": selection["package"],
            "local_or_existing_owner_ref": local_ref,
            "owner_table": table,
            "owner_category": category,
            "selected_english_after": selected_by_id[item_id]["english_main"],
            "current_canonical_owner_id": owner_id,
            "candidate_exact_surface_matches": same_surface[item["zh_form"]] if not owner_id else [],
            "projection_state": state,
            "source_locator": selection["source_locator"],
            "effective_A_path": effective_use_by_id[item_id]["effective_A_path"],
            "effective_A_sha256": effective_use_by_id[item_id]["effective_A_sha256"],
        })
    write_jsonl(OUT / "owner-projection.jsonl", owner_projection_rows)
    local_term_fields = ["local_owner_ref", "item_id", "owner_table", "zh", "category", "en_preferred", "first_source_unit", "definition_or_scope", "source_locator", "effective_A_path", "effective_A_sha256", "notes"]
    write_tsv(OUT / "local-term-owner-candidates.tsv", local_term_fields, local_term_rows)

    # Link only existing verified English-precedent rows that occur literally
    # in the exact selected main or the item's recorded P/A use payload. This
    # is an association candidate, not a new claim of applicability.
    precedent_by_item = defaultdict(list)
    for r in precedents:
        if r["status"] == "verified" and r["source_id"]:
            precedent_by_item[r["item_id"]].append(r)
    source_by_id = {r["source_id"]: r for r in sources}
    use_by_id = {r["item_id"]: r for r in actual_use_rows}
    precedent_link_rows = []
    precedent_fields = ["local_rendering_ref", "item_id", "precedent_id", "english_form", "sense_scope", "source_id", "source_title", "source_kind", "source_language", "source_url", "source_accessed_at", "locator", "evidence_type", "status", "match_basis", "association_limit"]
    for selection in target_selections:
        item_id = selection["item_id"]
        main_value = selected_by_id[item_id]["english_main"]
        use_blob = json.dumps(use_by_id[item_id], ensure_ascii=False).casefold()
        matched = []
        for p in precedent_by_item.get(item_id, []):
            form = p["english_form"].strip()
            if not form or len(form) < 4:
                continue
            main_hit = form.casefold() == main_value.casefold()
            literal_hit = re.search(r"(?<![\w])" + re.escape(form.casefold()) + r"(?![\w])", use_blob) is not None
            if main_hit or literal_hit:
                matched.append((p, "selected-main-exact" if main_hit else "exact-string-in-locked-P-A-use-payload"))
        local_render_ref = f"LOCAL-REND-{item_id}" if item_id in target_gap_ids else ""
        if not matched:
            precedent_link_rows.append({
                "local_rendering_ref": local_render_ref,
                "item_id": item_id,
                "association_limit": "No literal verified-record match found by this mechanical pass; this does not assert absence or irrelevance of professional correspondence.",
                "match_basis": "no-literal-match-only",
            })
        for p, basis in matched:
            s = source_by_id.get(p["source_id"], {})
            precedent_link_rows.append({
                "local_rendering_ref": local_render_ref,
                "item_id": item_id,
                "precedent_id": p["precedent_id"],
                "english_form": p["english_form"],
                "sense_scope": p["sense_scope"],
                "source_id": p["source_id"],
                "source_title": s.get("title", ""),
                "source_kind": s.get("source_kind", ""),
                "source_language": s.get("language", ""),
                "source_url": s.get("url", ""),
                "source_accessed_at": s.get("accessed_at", ""),
                "locator": p["locator"],
                "evidence_type": p["evidence_type"],
                "status": p["status"],
                "match_basis": basis,
                "association_limit": "Existing same-item verified record; literal overlap only. Applicability and limits remain exactly those in locked P/A and source records; no precedent or ID was created.",
            })
    write_tsv(OUT / "english-precedent-links.tsv", precedent_fields, precedent_link_rows)

    # Local after-values from late, already adjudicated work.
    tech_p_path = REPO / "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/P-DP-english-span-successor.json"
    tech_a_path = REPO / "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adjudication.md"
    tech_index_path = REPO / "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adoption-index.json"
    tech_p = load_json(tech_p_path)
    tech_index = load_json(tech_index_path)
    adopted_by_id = {r["id"]: r for r in tech_index["shared_root_dispositions"]}
    tech_span_afters = []
    tech_line_groups: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for op in tech_p["operations"]:
        adoption = adopted_by_id.get(op["operation_id"], {})
        action = adoption.get("action", "")
        if action not in {"replace-effective-span", "annotate-effective-root-preserving-source-history"}:
            continue
        tech_line_groups[(op["input_path"], int(op["line_1based"]))].append(op)
        tech_span_afters.append({
            "operation_id": op["operation_id"],
            "source_path": op.get("input_path", ""),
            "source_sha256": op.get("input_sha256", ""),
            "source_line": op.get("line_1based", ""),
            "topic": op.get("topic", ""),
            "before_span": op.get("old_span", ""),
            "after_span": op.get("new_span", ""),
            "A_disposition": action,
            "A_pointer": adoption.get("pointer", ""),
            "A_source_path": rel(tech_a_path),
            "A_source_sha256": file_sha(tech_a_path),
        })
    if len(tech_span_afters) != 6:
        raise ValueError(f"expected six adopted technique English span after-values; got {len(tech_span_afters)}")
    other_ops_by_id = {op["operation_id"]: op for op in other_ops}
    upstream_metadata = {op["operation_id"]: op for op in tech_p["upstream_same_line_overlays"]}
    tech_effective_lines = []
    for (source_path, line_number), ops in sorted(tech_line_groups.items()):
        first = ops[0]
        input_path = REPO / Path(source_path.replace("\\", "/"))
        actual_input_hash = file_sha(input_path)
        if actual_input_hash != first["input_sha256"].upper():
            raise ValueError(f"technique successor input hash mismatch: {source_path}")
        original_line = exact_line(input_path, line_number)
        original_line_hash = sha256_bytes(original_line.encode("utf-8"))
        if original_line_hash != first["original_line_sha256"].upper():
            raise ValueError(f"technique successor original line hash mismatch: {source_path}:{line_number}")
        upstream_ids = first.get("upstream_same_line_operations", [])
        if any(op.get("upstream_same_line_operations", []) != upstream_ids for op in ops):
            raise ValueError(f"technique operations on one line disagree on upstream overlays: {source_path}:{line_number}")
        before_successor = original_line
        applied_upstream = []
        for upstream_id in upstream_ids:
            upstream = other_ops_by_id.get(upstream_id)
            metadata = upstream_metadata.get(upstream_id)
            if upstream is None or metadata is None:
                raise ValueError(f"missing locked upstream A operation for {upstream_id}")
            selector = upstream["selector"]
            if upstream["path"] != source_path or int(selector["line_number"]) != line_number:
                raise ValueError(f"upstream A operation points to a different line: {upstream_id}")
            if upstream["file_sha256"].upper() != actual_input_hash:
                raise ValueError(f"upstream A operation file hash differs: {upstream_id}")
            if before_successor.count(upstream["old"]) != 1:
                raise ValueError(f"upstream A old span is not unique on effective line: {upstream_id}")
            before_successor = before_successor.replace(upstream["old"], upstream["new"], 1)
            applied_upstream.append({
                "operation_id": upstream_id,
                "before_span": upstream["old"],
                "after_span": upstream["new"],
                "effective_A_path": metadata["authority"],
                "effective_A_sha256": metadata["authority_sha256"],
                "delta_path": metadata["payload"],
                "delta_sha256": metadata["payload_sha256"],
                "disposition": metadata["disposition"],
            })
        if before_successor != first.get("effective_line_before_new_successor", before_successor):
            raise ValueError(f"technique line differs from locked effective-before value: {source_path}:{line_number}")
        after_line = before_successor
        applied_successors = []
        for op in ops:
            if op.get("effective_line_before_new_successor", before_successor) != before_successor:
                raise ValueError(f"technique operations disagree on effective-before line: {op['operation_id']}")
            old_span = op["old_span"]
            new_span = op["new_span"]
            if sha256_bytes(old_span.encode("utf-8")) != op["old_span_sha256"].upper():
                raise ValueError(f"technique old-span hash mismatch: {op['operation_id']}")
            if sha256_bytes(new_span.encode("utf-8")) != op["new_span_sha256"].upper():
                raise ValueError(f"technique new-span hash mismatch: {op['operation_id']}")
            if after_line.count(old_span) != 1:
                raise ValueError(f"technique old span is not unique on effective line: {op['operation_id']}")
            after_line = after_line.replace(old_span, new_span, 1)
            applied_successors.append(op["operation_id"])
        tech_effective_lines.append({
            "source_path": source_path,
            "source_file_sha256": actual_input_hash,
            "line_1based": line_number,
            "original_line_sha256": original_line_hash,
            "original_line": original_line,
            "upstream_A_after_line": before_successor,
            "upstream_operations": applied_upstream,
            "successor_operation_ids": applied_successors,
            "effective_after_line": after_line,
            "effective_after_line_sha256": sha256_bytes(after_line.encode("utf-8")),
        })
    tech_root_payload = {
        "effective_A": rel(tech_a_path),
        "effective_A_sha256": file_sha(tech_a_path),
        "P_successor": rel(tech_p_path),
        "P_successor_sha256": file_sha(tech_p_path),
        "A_adoption_index": rel(tech_index_path),
        "A_adoption_index_sha256": file_sha(tech_index_path),
        "scope": tech_index["scope"],
        "preceding_same_line_overlays": tech_p["upstream_same_line_overlays"],
        "six_adopted_English_span_after_values": tech_span_afters,
        "effective_line_after_values": tech_effective_lines,
        "four_necessary_English_use_constructs_after": tech_p["necessary_usage"],
        "eight_combination_preview_after_values": [
            {"preview_number": i + 1, "input_path": r.get("input_path"), "line_1based": r.get("line_1based"), "effective_before": r.get("effective_before"), "successor_operations": r.get("successor_operations", []), "combined_preview_after": r.get("combined_preview"), "consumption_limit": r.get("consumption")}
            for i, r in enumerate(tech_p["combination_previews"])
        ],
        "unchanged_exceptions": tech_p["unchanged_exceptions"],
        "other_protected_interfaces": tech_p["other_protected_interfaces"],
        "application_limit": "Only exact adopted spans and listed use constructs are materialized on these local effective lines. Upstream D044/D045/D051/D052 are applied first where named. No blanket Ancient Demon/魔 replacement; source records and old files remain unchanged.",
    }
    write_json(OUT / "techniques-root-afters.json", tech_root_payload)

    culture_overlay_path = REPO / "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/P-overlay.json"
    culture_a_path = REPO / "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md"
    culture_overlay = load_json(culture_overlay_path)
    culture_after = {
        "effective_A": rel(culture_a_path),
        "effective_A_sha256": file_sha(culture_a_path),
        "P_overlay": rel(culture_overlay_path),
        "P_overlay_sha256": file_sha(culture_overlay_path),
        "application_limit": "Only the exact four A-adopted replacements are materialized on a local effective copy; source P/C/A bytes remain unchanged.",
        "replacements_after": [],
    }
    for r in culture_overlay.get("replacements", []):
        target_path = REPO / Path(r["target_path"].replace("\\", "/"))
        actual_target_hash = file_sha(target_path)
        if actual_target_hash != r["target_sha256"].upper():
            raise ValueError(f"culture P overlay target file hash mismatch: {r['id']}")
        before_line = exact_line(target_path, int(r["line_number"]))
        if before_line.count(r["old_fragment"]) != 1:
            raise ValueError(f"culture P overlay old fragment is not unique: {r['id']}")
        after_line = before_line.replace(r["old_fragment"], r["new_fragment"], 1)
        culture_after["replacements_after"].append({
            "replacement_id": r.get("id"),
            "item_id": r.get("item_id"),
            "target_path": r.get("target_path"),
            "target_line": r.get("line_number"),
            "target_file_sha256": actual_target_hash,
            "before_line": before_line,
            "before_line_sha256": sha256_bytes(before_line.encode("utf-8")),
            "after_line": after_line,
            "after_line_sha256": sha256_bytes(after_line.encode("utf-8")),
            "old_fragment": r.get("old_fragment"),
            "after_fragment": r.get("new_fragment"),
            "P_source_sha256": r.get("target_sha256"),
            "A_disposition": "adopted in M3-cultural-20261011-local-final/adjudication.md",
        })
    if len(culture_after["replacements_after"]) != 4:
        raise ValueError("expected four cultural local after-values")
    write_json(OUT / "culture-local-afters.json", culture_after)

    write_jsonl(OUT / "other-local-afters.jsonl", other_after_rows)
    write_json(OUT / "other-route-after.json", route_after)
    write_jsonl(OUT / "selected-rendering-uses.jsonl", actual_use_rows)
    write_jsonl(OUT / "current-source-anchor-bindings.jsonl", source_anchor_rows)

    # Materialize the full package projection for handoff, keeping local refs
    # separate from the inherited 56 exact rendering links.
    single_field_ids = {r["item_id"] for r in carried_limits}
    no_standard_id_refs = [r["local_rendering_ref"] for r in rendering_rows if re.fullmatch(r"REND-\d+", r["local_rendering_ref"])]
    a_line_checks = 0
    for selection in target_selections:
        path = REPO / Path(selection["source_path"].replace("\\", "/"))
        line = exact_line(path, int(selection["source_line"]))
        if selection["english_main"] not in line:
            raise ValueError(f"selected value/source-locator discrepancy at final check: {selection['item_id']}")
        a_line_checks += 1
    direct_main_counts = Counter(d["operation_id"] for d in direct_main_updates.values())
    owner_counts = Counter(r["projection_state"] for r in owner_projection_rows)
    source_anchor_counts = Counter(r["anchor_type"] for r in source_anchor_rows)
    local_term_category_gaps = sum(1 for r in local_term_rows if not r["category"])
    unresolved_owner_table_routes = sum(1 for r in owner_projection_rows if r["owner_table"] == "unresolved")
    precedent_count = sum(1 for r in precedent_link_rows if r.get("precedent_id"))
    exact_precedent_count = sum(1 for r in precedent_link_rows if r.get("match_basis") == "selected-main-exact")
    if no_standard_id_refs:
        raise ValueError(f"local rendering refs must not allocate standard REND IDs: {no_standard_id_refs[:3]}")
    if set(r["item_id"] for r in actual_use_rows) != target_ids:
        raise ValueError("actual-use payload does not cover all 954 items")
    if len({r["local_rendering_ref"] for r in rendering_rows}) != 898:
        raise ValueError("local rendering refs are not unique")

    # Scope mismatch explicitly retained for the root: NOM-001344 is not in
    # this stream; ED03 assigns it to persons and anchors it at SU-001836-P0026.
    scope_note = {
        "item_id": "NOM-001344",
        "ED03_package": package_by_item.get("NOM-001344"),
        "first_source_unit": item_by_id.get("NOM-001344", {}).get("first_source_unit"),
        "context_anchor": item_by_id.get("NOM-001344", {}).get("context_anchor"),
        "assignment_scope": list(PACKAGES),
        "disposition": "not consumed in this stream; root to reconcile the task phrase '1344 with installed 670 text' against the locked item/package and route any required work to its owning stream",
    }
    write_json(OUT / "scope-discrepancy.json", scope_note)

    early_check = {
        "status": "targeted mechanical early check completed; candidate remains unaccepted",
        "scope": list(PACKAGES),
        "selected_items": len(target_selections),
        "selected_counts": dict(sorted(package_counts.items())),
        "gap_items": len(target_gap_ids),
        "gap_counts": dict(sorted(gap_counts.items())),
        "inherited_rendering_links": len(inherited_link_rows),
        "selection_source_file_hash_and_line_checks": a_line_checks,
        "actual_use_payload_rows": len(actual_use_rows),
        "current_D9A4_context_anchors": len(source_anchor_rows),
        "current_source_anchor_types": dict(sorted(source_anchor_counts.items())),
        "existing_forms_carried": len(carried_forms),
        "single_field_limits_carried": len(carried_limits),
        "local_term_owner_candidates": len(local_term_rows),
        "local_term_owner_category_gaps": local_term_category_gaps,
        "unresolved_owner_table_routes": unresolved_owner_table_routes,
        "owner_projection_counts": dict(owner_counts),
        "exact_existing_verified_precedent_links": precedent_count,
        "selected_main_exact_precedent_links": exact_precedent_count,
        "technique_span_after_values": len(tech_span_afters),
        "technique_effective_lines_after_upstream_and_successors": len(tech_effective_lines),
        "technique_use_constructs_after": len(tech_p["necessary_usage"]),
        "technique_combination_previews_after": len(tech_p["combination_previews"]),
        "culture_local_A_replacements_after": len(culture_after["replacements_after"]),
        "culture_local_A_effective_line_after_values": len(culture_after["replacements_after"]),
        "rendering_design_fields_deferred_to_literary_producer": ["strategy", "register", "semantic_review", "ecological_review", "phonology_review", "morphology_review", "false_association_review", "derivatives"],
        "other_local_A_adopted_delta_operations": len(other_ops),
        "other_local_A_adopted_delta_after_lines": len(other_after_rows),
        "other_local_A_direct_main_values_updated": direct_main_updates,
        "official_ids_allocated": {"REND": 0, "ENPR": 0, "TERM": 0, "ENT": 0, "FORM": 0, "NAME": 0, "ALIAS": 0, "TERMVAR": 0},
        "formal_acceptance_or_receipts_written": False,
        "whole_pipeline_validation": "not run; final P confirmation, independent verification, standard QA and formal acceptance remain downstream",
        "scope_discrepancy": scope_note,
    }
    write_json(OUT / "early-check.json", early_check)

    source_files = {}
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name not in {"input-output-locks.json", "handoff.md"}:
            source_files[rel(path)] = {"sha256": file_sha(path), "bytes": path.stat().st_size}

    handoff = f"""# Job 03 English materialization handoff

Status: mechanically prepared partial M3 candidate; not formally accepted. This job made no P/C/A claim and wrote no receipt.

## Scope and completed payload

- Exclusive packages: techniques, culture, allusions, other. The locked ED03 scope has {len(target_selections)} selected items: {package_counts['techniques']} techniques, {package_counts['culture']} culture, {package_counts['allusions']} allusions, {package_counts['other']} other.
- {len(target_gap_ids)} local-reference rendering rows carry the exact selected English values for the observed gaps: 414 techniques, 196 culture, 161 allusions, 127 other. The existing {len(inherited_link_rows)} linked rows are carried separately. Each row points to its locked selection source line and effective A. This local projection omits N3 strategy, register, review, derivative, and receipt columns rather than creating empty evaluation slots; the literary producer can fill them from the cited full P/A payload where warranted.
- Actual P/A usage payloads are materialized as {len(actual_use_rows)} per-item records in `selected-rendering-uses.jsonl`, including each exact source decision row, usage restrictions, conditions, speaker/time limits where recorded, and effective-A linkage. This is payload, not a source-path index.
- The 954 first/context anchors are rebound to installed D9A4 paragraph, paratext, source-unit-heading, or volume-heading records. Their exact current Chinese passage/heading and hash are in `current-source-anchor-bindings.jsonl`.
- Existing Chinese forms and single-field limits are carried unchanged. No new FORM values were inferred.
- Owner projection carries {sum(1 for r in owner_projection_rows if r['current_canonical_owner_id'])} existing owner pointers and {len(local_term_rows)} term-table local candidates. {unresolved_owner_table_routes} items still lack an A-explicit term/entity-table route, and {local_term_category_gaps} local term candidates lack an explicit category. Their exact item, selection locator, and effective-A source are retained row by row; no missing route or category was inferred from English. The partial term rows omit TERM IDs, pinyin, forbidden alternatives, evidence fields, and lifecycle state unless a locked source supplies a value. All generated owner references are local keys; no canonical IDs were allocated.
- `english-precedent-links.tsv` contains only same-item verified records with a literal overlap in the selected main or exact recorded P/A use text; it does not claim broader applicability. No English precedent was researched or created.

## Applied locked after-values

- Techniques: `techniques-root-afters.json` carries the six adopted English span after-values on five complete effective lines, four necessary-use constructs and eight combination previews. Named upstream D044/D045/D051/D052 overlays are applied first; D045 precedes SR-05. The late A's limits keep Ancient Demon/demon local to its named chain and preserve all protected unrelated roots.
- Culture: `culture-local-afters.json` materializes the four A-adopted local replacements. The exact interpretation keeps the present nine arts distinct from the conditional thirty-six arts, keeps the 2007/2056 Silver-Eye sound and phase layers, and retains the 1908 body-speed evidence without projecting later examples backward.
- Allusions: the per-item A scope payload preserves NOM-001457's *A Fury to Lift the Crown* I–XI through 2023, with (XI), not (Conclusion), and its conditional prose uses.
- Other: `other-local-afters.jsonl` contains 56 adopted D001–D056 operations on {len(other_after_rows)} complete changed lines; `other-route-after.json` preserves the adopted route successor. The only direct selected-main updates are the exact A values for NOM-003033, NOM-003042 and NOM-000936. Ancient Demon changes are tied to their exact source spans; no global 魔 substitution was made.

## Checks and remaining work

- Targeted early check: {a_line_checks} of 954 selected values matched their locked source line and file hash; 898 gap IDs and 56 inherited links form the 954-item package scope without overlap; 954 actual-use payloads and 954 D9A4 passage/heading anchors are present. The four culture replacements and six technique spans were applied to complete local effective lines after checking their locked file/line/span hashes and exact occurrences. Other A line hashes and exact-line counts were checked where the delta supplies them.
- No standard REND/ENPR/TERM/ENT/FORM/NAME/ALIAS/TERMVAR IDs, acceptance states, or receipts were created. The standard validators and whole-candidate QA have not been run.
- Rendering strategy, register, review, derivative, and receipt fields were not mechanically asserted. The literary producer must confirm each from the exact cited P/A payload where warranted or leave unsupported fields pending. Local owner references need the sole assembler's standard ID allocation; unresolved owner-table and category cases are identified row by row. Precedent links are literal-match candidates and remain subject to the existing A/P application limits.
- The two techniques Chinese-note successors remain EM's work and are not written here. English-after payloads are preserved independently of that M2 version binding.
- Scope discrepancy: ED03 assigns NOM-001344 to `persons` (`SU-001836-P0026`), outside this four-package stream. `scope-discrepancy.json` records the root handoff needed for the phrase “1344 with installed 670 text”; this job did not reassign or alter that item.
- `build/prepare_delivery.py` reproduces the job-local projection. The lock captures {len(READ_INPUTS)} distinct files actually read, including {len(input_locks)} explicit task hash locks, and every job-local output except the lock itself.

## Locked basis

The four ED03 handoff/projection/gap inputs and named A outputs were hash-checked against their task locks. Current source bindings use installed D9A4 `{EXPECTED_HASHES['build/zh-critical.txt']}` and the paragraph `{EXPECTED_HASHES['build/manifests/paragraphs.jsonl']}`, paratext `{EXPECTED_HASHES['build/manifests/paratext.jsonl']}`, source-unit `{EXPECTED_HASHES['build/manifests/source-units.jsonl']}`, and volume `{EXPECTED_HASHES['build/manifests/volumes.jsonl']}` manifests. Historical B571/D82B witness declarations were not rewritten.
"""
    (OUT / "handoff.md").write_text(handoff, encoding="utf-8")
    source_files[rel(OUT / "handoff.md")] = {"sha256": file_sha(OUT / "handoff.md"), "bytes": (OUT / "handoff.md").stat().st_size}
    task_locked_by_path = {row["path"]: row["sha256"] for row in input_locks}
    all_input_records = []
    for input_path, record in sorted(READ_INPUTS.items()):
        exact_task_lock = task_locked_by_path.get(input_path)
        all_input_records.append({
            **record,
            "verification": (
                "matched explicit task hash lock"
                if exact_task_lock == record["sha256"]
                else "read-time SHA-256 capture; no separate task hash declared"
            ),
        })
    generator_path = Path(__file__).resolve()
    lock = {
        "status": "job-local mechanical candidate; not accepted",
        "scope": list(PACKAGES),
        "inputs": all_input_records,
        "explicit_task_hash_locks": input_locks,
        "reproducer": {"path": rel(generator_path), "sha256": file_sha(generator_path), "bytes": generator_path.stat().st_size},
        "outputs_excluding_this_lock": source_files,
        "counts": early_check,
        "identity": "No producer/reviewer/adjudicator identity declared by this mechanical job; no receipt written.",
    }
    write_json(OUT / "input-output-locks.json", lock)

    print(json.dumps({"handoff": rel(OUT / "handoff.md"), "lock": rel(OUT / "input-output-locks.json"), "early_check": early_check}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"prepare_delivery.py: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
