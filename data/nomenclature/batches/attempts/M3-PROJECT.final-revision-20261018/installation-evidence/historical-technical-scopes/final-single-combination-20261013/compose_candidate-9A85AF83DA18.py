#!/usr/bin/env python3
"""Reproducibly prepare the M3 final candidate and strategy-gap handoff.

This script is deliberately a candidate-only materializer. It never writes to
formal data/, docs/, scripts/, or the locked source builds. Its first safe
output is the four-scope strategy ledger requested during P completion.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
BASE = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination"
ENUM_STRATEGIES = {
    "pinyin",
    "established-term",
    "semantic-calque",
    "descriptive-compound",
    "hybrid",
    "literary-neologism",
}
FROZEN_LEDGER_SHA256 = "F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323"
FROZEN_ID_MAP_SHA256 = "53EC1D9607360641BE31D72C2995A9C76A7F1234C8C193B9FE47A306BC9E4868"

GROUP_SOURCES = {
    "names-titles": "build/native-construction/m3-p-names-titles-20261013/build/scope-inheritance-index.tsv",
    "species-artifacts": "build/native-construction/m3-p-species-artifacts-20261013/owner-representation-confirmations.tsv",
    "culture-techniques": "build/native-construction/m3-p-culture-techniques-20261013/scope-inheritance.jsonl",
    "places-materials": "build/native-construction/m3-p-places-materials-20261013/member-inheritance.jsonl",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_tsv(path: Path, columns: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in columns})


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    result = []
    with path.open("r", encoding="utf-8-sig") as stream:
        for line_no, line in enumerate(stream, 1):
            if line.strip():
                obj = json.loads(line)
                obj["_line_1_based"] = line_no
                result.append(obj)
    return result


def p_scope_ids(group: str) -> tuple[set[str], dict[str, str]]:
    rel = GROUP_SOURCES[group]
    path = ROOT / rel
    locators: dict[str, str] = {}
    if group == "species-artifacts":
        # The P scope is the exact union of these four locked package members;
        # the owner-confirmation TSV is retained as the P input locator.
        packages = ("species", "abilities", "artifacts", "0079")
        for package in packages:
            member_path = BASE / "packages" / package / "members.jsonl"
            for record in read_jsonl(member_path):
                item_id = record["item_id"]
                locators[item_id] = f"{member_path.relative_to(ROOT).as_posix()}:{record['_line_1_based']}"
        return set(locators), locators
    if path.suffix == ".tsv":
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            for line_no, row in enumerate(reader, 2):
                item_id = row.get("item_id", "")
                if item_id:
                    locators[item_id] = f"{rel}:{line_no}"
    else:
        for record in read_jsonl(path):
            item_id = record.get("item_id", "")
            if item_id:
                locators[item_id] = f"{rel}:{record['_line_1_based']}"
    return set(locators), locators


def find_enum_fields(value: Any, parent_key: str = "") -> list[tuple[str, str]]:
    """Find explicit typed strategy fields, never prose or inferred English."""
    found: list[tuple[str, str]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = key.strip().lower()
            if normalized in {"strategy", "recommended_strategy", "rendering_strategy"}:
                if isinstance(child, str) and child.strip() in ENUM_STRATEGIES:
                    found.append((f"{parent_key}.{key}".strip("."), child.strip()))
            found.extend(find_enum_fields(child, f"{parent_key}.{key}".strip(".")))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(find_enum_fields(child, f"{parent_key}[{index}]"))
    return found


def explicit_strategy_at_locator(locator: str) -> list[tuple[str, str]]:
    """Read only an explicitly cited P/A row and accept typed fields only."""
    if not locator:
        return []
    if ":" not in locator:
        return []
    rel, raw_line = locator.rsplit(":", 1)
    if not raw_line.isdigit():
        return []
    path = ROOT / rel
    if not path.is_file():
        return []
    line_no = int(raw_line)
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return []
    if line_no < 1 or line_no > len(lines):
        return []
    line = lines[line_no - 1]
    found: list[tuple[str, str]] = []
    if path.suffix.lower() in {".jsonl", ".ndjson"}:
        try:
            found.extend(find_enum_fields(json.loads(line), path.as_posix() + f":{line_no}"))
        except json.JSONDecodeError:
            pass
    elif path.suffix.lower() in {".tsv", ".csv"}:
        delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
        try:
            header = next(csv.reader([lines[0]], delimiter=delimiter))
            values = next(csv.reader([line], delimiter=delimiter))
            row = dict(zip(header, values))
            for key in ("strategy", "recommended_strategy", "rendering_strategy"):
                value = row.get(key, "").strip()
                if value in ENUM_STRATEGIES:
                    found.append((f"{path.as_posix()}:{line_no}.{key}", value))
        except (StopIteration, csv.Error):
            pass
    else:
        # Markdown is scanned only for an explicit labeled field, not for
        # strategy words in natural-language prose.
        match = re.search(r"(?:^|[|\s])(?:recommended_)?strategy\s*[:=]\s*([a-z-]+)(?:$|[|\s])", line, re.IGNORECASE)
        if match and match.group(1) in ENUM_STRATEGIES:
            found.append((f"{path.as_posix()}:{line_no}.labeled-strategy", match.group(1)))
    return found


def cited_row_locators(selection: dict[str, Any]) -> set[str]:
    locators = set()
    direct = selection.get("selection_locator", "")
    if direct:
        locators.add(direct)
    for route_record in selection.get("source_records", []):
        record = route_record.get("record", {})
        for key in ("P_locator", "C_locator"):
            value = record.get(key, "")
            if isinstance(value, str) and value:
                locators.add(value)
        if record.get("source_path") and record.get("source_line"):
            locators.add(f"{record['source_path']}:{record['source_line']}")
        for key in ("producer_source", "selection_source"):
            source = record.get(key)
            if isinstance(source, dict) and source.get("path") and source.get("line"):
                locators.add(f"{source['path']}:{source['line']}")
    return locators


def make_unique_id_map() -> list[dict[str, str]]:
    candidate_renderings = read_tsv(BASE / "nomenclature/rendering-candidates.tsv")
    candidate_entities = read_tsv(BASE / "termbase/entities.tsv")
    candidate_terms = read_tsv(BASE / "termbase/terms.tsv")
    existing_rend = {row["rendering_id"] for row in candidate_renderings}
    existing_ent = {row["entity_id"] for row in candidate_entities}
    existing_term = {row["term_id"] for row in candidate_terms}
    max_rend = max(int(value.split("-")[1]) for value in existing_rend)
    max_ent = max(int(value.split("-")[1]) for value in existing_ent)
    if max_rend != 6969 or max_ent != 1557:
        raise SystemExit(f"ID ceiling differs from locked map: REND={max_rend}, ENT={max_ent}")

    names_dir = ROOT / "build/native-construction/m3-p-names-titles-20261013/supplement-rendering-fields-20261013"
    places_dir = ROOT / "build/native-construction/m3-p-places-materials-20261013/supplement-rendering-fields-20261013"
    names_supp = {row["item_id"]: (row, line) for line, row in enumerate(read_jsonl(names_dir / "rendering-fields.jsonl"), 1)}
    places_supp = {row["item_id"]: (row, line) for line, row in enumerate(read_jsonl(places_dir / "rendering-fields.jsonl"), 1)}
    places_delta = {row["item_id"]: (row, line) for line, row in enumerate(read_jsonl(ROOT / "build/native-construction/m3-p-places-materials-20261013/localized-after-delta.jsonl"), 1)}
    names_owners = {row["item_id"]: row for row in read_jsonl(ROOT / "build/native-construction/m3-p-names-titles-20261013/build/owner-representation-preparation.jsonl")}

    rend_specs = [
        ("NOM-000030", "new-main", "names"),
        ("NOM-000175", "new-main", "places"),
        ("NOM-000322", "new-main", "names"),
        ("NOM-001327", "new-main", "places"),
        ("NOM-001996", "new-main", "names"),
        ("NOM-002732", "reuse-existing-main", "names"),
        ("NOM-003296", "new-main", "places"),
        ("NOM-003297", "new-main", "places"),
    ]
    rows: list[dict[str, str]] = []
    next_rend = max_rend + 1
    for item_id, action, scope in rend_specs:
        if scope == "names":
            record, line_no = names_supp[item_id]
            english = record.get("english_form", "")
            strategy = record.get("strategy", "")
            source_path = "build/native-construction/m3-p-names-titles-20261013/supplement-rendering-fields-20261013/rendering-fields.jsonl"
            lock_path = names_dir / "output-locks.json"
            source_line = line_no
            if item_id == "NOM-002732":
                rid = "REND-006384"
                if rid not in existing_rend:
                    raise SystemExit("NOM-002732's P-directed historical REND-006384 is missing")
                if not any(r["rendering_id"] == rid and r["item_id"] == item_id for r in candidate_renderings):
                    raise SystemExit("REND-006384 is present but not linked to NOM-002732")
            else:
                rid = f"REND-{next_rend:06d}"
                next_rend += 1
        else:
            record, line_no = places_supp[item_id]
            delta, delta_line = places_delta[item_id]
            english = record.get("english_form_guard", "")
            strategy = record.get("after", {}).get("strategy", "")
            if delta.get("after", {}).get("english_main") != english:
                raise SystemExit(f"P supplement/main delta mismatch for {item_id}")
            source_path = "build/native-construction/m3-p-places-materials-20261013/supplement-rendering-fields-20261013/rendering-fields.jsonl"
            lock_path = places_dir / "output-locks.json"
            source_line = line_no
            rid = f"REND-{next_rend:06d}"
            next_rend += 1
        if not english or strategy not in ENUM_STRATEGIES:
            raise SystemExit(f"P strategy/form missing for proposed REND {item_id}")
        if action == "new-main" and rid in existing_rend:
            raise SystemExit(f"new REND allocation collides: {rid}")
        rows.append({
            "id_type": "REND",
            "standard_id": rid,
            "item_id": item_id,
            "action": action,
            "candidate_english_form": english,
            "candidate_strategy": strategy,
            "source_locator": f"{source_path}:{source_line}",
            "source_output_locks_sha256": sha256(lock_path),
            "status": "candidate reservation only; pending same-scope P confirmation and C/A; no formal row",
        })

    # Reorder the four new place and four name entries by item order while
    # retaining the historical REND reuse and the deterministic 6970..6976 map.
    new_rows = [row for row in rows if row["action"] == "new-main"]
    expected = {
        "NOM-000030": "REND-006970",
        "NOM-000175": "REND-006971",
        "NOM-000322": "REND-006972",
        "NOM-001327": "REND-006973",
        "NOM-001996": "REND-006974",
        "NOM-003296": "REND-006975",
        "NOM-003297": "REND-006976",
    }
    for row in new_rows:
        item = row["item_id"]
        if row["standard_id"] != expected[item]:
            raise SystemExit(f"unexpected deterministic REND reservation for {item}: {row['standard_id']}")

    # New named-individual owners are exact EY01 P rows, assigned above the
    # verified current ENT ceiling; NOM-000929 reuses its exact TERM.
    for offset, item_id in enumerate(("NOM-001934", "NOM-002134", "NOM-002989"), 1):
        owner = names_owners[item_id]
        proposed = owner["proposed_fields"]
        if owner.get("table") != "entities" or proposed.get("category") != "named-individual":
            raise SystemExit(f"unexpected owner type/category for {item_id}")
        eid = f"ENT-{max_ent + offset:04d}"
        if eid in existing_ent:
            raise SystemExit(f"new ENT allocation collides: {eid}")
        rows.append({
            "id_type": "ENT",
            "standard_id": eid,
            "item_id": item_id,
            "action": "new named-individual owner",
            "candidate_english_form": proposed.get("en_preferred", ""),
            "candidate_strategy": "",
            "source_locator": f"build/native-construction/m3-p-names-titles-20261013/build/owner-representation-preparation.jsonl:item_id={item_id}",
            "source_output_locks_sha256": sha256(ROOT / "build/native-construction/m3-p-names-titles-20261013/build/output-locks.json"),
            "status": "candidate reservation only; P provisional fields, no formal row",
        })
    term_owner = names_owners["NOM-000929"]
    if term_owner.get("existing_owner_reuse") != "TERM-0503" or "TERM-0503" not in existing_term:
        raise SystemExit("NOM-000929's exact TERM-0503 reuse is not available")
    rows.append({
        "id_type": "TERM",
        "standard_id": "TERM-0503",
        "item_id": "NOM-000929",
        "action": "reuse existing power-title owner; no new TERM",
        "candidate_english_form": term_owner.get("proposed_fields", {}).get("en_preferred", ""),
        "candidate_strategy": "",
        "source_locator": "build/native-construction/m3-p-names-titles-20261013/build/owner-representation-preparation.jsonl:item_id=NOM-000929",
        "source_output_locks_sha256": sha256(ROOT / "build/native-construction/m3-p-names-titles-20261013/build/output-locks.json"),
        "status": "existing row; candidate P category/representation pending final confirmation",
    })
    rows.sort(key=lambda row: (row["id_type"], int(row["standard_id"].split("-")[1])))
    return rows


def prepare_shared_standard_base() -> dict[str, Any]:
    target = OUT / "common-base/standard-candidate-root"
    if not target.exists():
        target.mkdir(parents=True)
        for component in ("nomenclature", "termbase", "research"):
            shutil.copytree(BASE / component, target / component)
        shutil.copy2(ROOT / "data/nomenclature/manifest.json", target / "nomenclature/manifest.json")
        for support in ("schema.md", "input-dispositions.json", "m2-seed-obligations.tsv"):
            source = ROOT / "data/nomenclature" / support
            if source.exists():
                shutil.copy2(source, target / "nomenclature" / support)
        history = ROOT / "data/nomenclature/history"
        if history.exists():
            shutil.copytree(history, target / "nomenclature/history")
        receipt_source = ROOT / "data/governance/task-receipts.tsv"
        first_line = receipt_source.read_text(encoding="utf-8-sig").splitlines()[0]
        (target / "receipts.tsv").write_text(first_line + "\n", encoding="utf-8")
    elif not (target / "nomenclature/manifest.json").is_file() or not (target / "receipts.tsv").is_file():
        raise SystemExit("common candidate root exists but is incomplete; preserve it and use a new versioned output")

    output_hashes = {}
    for file in sorted(p for p in target.rglob("*") if p.is_file()):
        output_hashes[file.relative_to(target).as_posix()] = sha256(file)
    manifest = {
        "status": "shared standard-shaped M3 candidate base; no P/C/A completion and no acceptance",
        "root": target.relative_to(OUT).as_posix(),
        "base_outer_output_locks_sha256": sha256(ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/output-locks.json"),
        "base_candidate_output_locks_sha256": sha256(BASE / "output-locks.json"),
        "formal_m2_nomenclature_manifest_sha256": sha256(ROOT / "data/nomenclature/manifest.json"),
        "copied_components": {
            "nomenclature": sha256(BASE / "nomenclature/items.tsv"),
            "termbase": sha256(BASE / "termbase/terms.tsv"),
            "sources": sha256(BASE / "research/sources.tsv"),
        },
        "header_only_receipts": True,
        "output_files_sha256": output_hashes,
    }
    lock_path = OUT / "common-base/common-base-lock.json"
    rendered = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if lock_path.exists():
        old = json.loads(lock_path.read_text(encoding="utf-8"))
        if old != manifest:
            raise SystemExit("common-base lock differs; do not overwrite; create a new versioned base")
    else:
        lock_path.write_text(rendered, encoding="utf-8")
    return {"root": str(target), "files": len(output_hashes), "lock": str(lock_path)}


def make_current_field_exception_screen(scope_items: dict[str, set[str]]) -> list[dict[str, str]]:
    """Flag only CJK tails or clear multi-form joins in current P-scope fields."""
    cjk_re = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
    multi_re = re.compile(r"[;；/／|]")
    selection_rows = read_jsonl(BASE / "materialization/english-main-selections.jsonl")
    selections = {row["item_id"]: row for row in selection_rows}
    rendering_rows = read_tsv(BASE / "nomenclature/rendering-candidates.tsv")
    renderings = {row["rendering_id"]: row for row in rendering_rows}
    owner_projection = {row["item_id"]: row for row in read_tsv(BASE / "materialization/item-owner-projection-after.tsv")}

    main_after: dict[str, tuple[str, str]] = {}
    names_selection_path = ROOT / "build/native-construction/m3-p-names-titles-20261013/build/selection-constructions.jsonl"
    names_selection = read_jsonl(names_selection_path)
    for row in names_selection:
        after = row.get("after", {})
        if after.get("english_main"):
            main_after[row["item_id"]] = (after["english_main"], f"build/native-construction/m3-p-names-titles-20261013/build/selection-constructions.jsonl:{row['_line_1_based']}")
    places_delta_path = ROOT / "build/native-construction/m3-p-places-materials-20261013/localized-after-delta.jsonl"
    for row in read_jsonl(places_delta_path):
        after = row.get("after", {})
        if after.get("english_main"):
            main_after[row["item_id"]] = (after["english_main"], f"build/native-construction/m3-p-places-materials-20261013/localized-after-delta.jsonl:{row['_line_1_based']}")
    culture_delta_path = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/local-before-after.jsonl"
    for row in read_jsonl(culture_delta_path):
        after = row.get("after", {})
        if after.get("english_main"):
            main_after[row["item_id"]] = (after["english_main"], f"build/native-construction/m3-p-culture-techniques-20261013/local-before-after.jsonl:{row['_line_1_based']}")

    owner_after: dict[str, tuple[str, str]] = {}
    for row in read_jsonl(ROOT / "build/native-construction/m3-p-names-titles-20261013/build/owner-representation-preparation.jsonl"):
        value = row.get("proposed_fields", {}).get("en_preferred", "")
        if value:
            owner_after[row["item_id"]] = (value, f"build/native-construction/m3-p-names-titles-20261013/build/owner-representation-preparation.jsonl:item_id={row['item_id']}")
    for row in read_jsonl(ROOT / "build/native-construction/m3-p-names-titles-20261013/build/field-deltas.jsonl"):
        if row.get("field") == "en_preferred" and row.get("after"):
            owner_after[row["item_id"]] = (row["after"], f"build/native-construction/m3-p-names-titles-20261013/build/field-deltas.jsonl:{row['_line_1_based']}")
    for row in read_jsonl(ROOT / "build/native-construction/m3-p-culture-techniques-20261013/representation-confirmations.jsonl"):
        value = row.get("after_producer_choice", {}).get("en_preferred", "")
        if value:
            owner_after[row["item_id"]] = (value, f"build/native-construction/m3-p-culture-techniques-20261013/representation-confirmations.jsonl:{row['_line_1_based']}")
    for row in read_jsonl(ROOT / "build/native-construction/m3-p-places-materials-20261013/owner-confirmations.jsonl"):
        value = row.get("after", {}).get("en_preferred", "")
        if value:
            owner_after[row["item_id"]] = (value, f"build/native-construction/m3-p-places-materials-20261013/owner-confirmations.jsonl:{row['_line_1_based']}")

    # Owner projections are the locked mechanical base if no current P source
    # changes en_preferred. This is a field-only lookup, not a description scan.
    for item_id, row in owner_projection.items():
        if item_id not in owner_after and row.get("selected_english_after"):
            owner_after[item_id] = (row["selected_english_after"], row.get("source_locator", "item-owner-projection-after.tsv"))

    output: list[dict[str, str]] = []
    for group, ids in scope_items.items():
        for item_id in sorted(ids, key=lambda x: int(x.rsplit("-", 1)[1])):
            selection = selections.get(item_id, {})
            base_main = selection.get("english_main", "")
            main = main_after.get(item_id, (base_main, selection.get("selection_locator", "")))
            main_value, main_locator = main
            if not main_value:
                # Exact P additions without a corresponding preexisting main
                # are supplied through the locked headword supplements.
                for supplement_rel in (
                    "build/native-construction/m3-p-names-titles-20261013/supplement-rendering-fields-20261013/rendering-fields.jsonl",
                    "build/native-construction/m3-p-places-materials-20261013/supplement-rendering-fields-20261013/rendering-fields.jsonl",
                ):
                    supplement_path = ROOT / supplement_rel
                    if not supplement_path.exists():
                        continue
                    for row in read_jsonl(supplement_path):
                        if row.get("item_id") == item_id:
                            main_value = row.get("english_form") or row.get("english_form_guard", "")
                            main_locator = f"{supplement_rel}:{row['_line_1_based']}"
                            break
                    if main_value:
                        break
            if main_value:
                flags = []
                if cjk_re.search(main_value):
                    flags.append("CJK-tail");
                if multi_re.search(main_value):
                    flags.append("multi-form-separator")
                if flags:
                    output.append({"P_scope": group, "item_id": item_id, "field": "current-main", "candidate_value": main_value, "flags": ",".join(flags), "selected_REND": selection.get("rendering_id", ""), "source_locator": main_locator})

            rid = selection.get("rendering_id", "")
            rend = renderings.get(rid, {}) if rid else {}
            rend_value = rend.get("english_form", "")
            rend_locator = f"candidate-combination/nomenclature/rendering-candidates.tsv:rendering_id={rid}" if rid else ""
            if item_id in main_after:
                rend_value, rend_locator = main_after[item_id]
            if not rid and item_id in {"NOM-000030", "NOM-000175", "NOM-000322", "NOM-001327", "NOM-001996", "NOM-003296", "NOM-003297"}:
                rend_value = main_value
                rend_locator = main_locator
            if rend_value:
                flags = []
                if cjk_re.search(rend_value):
                    flags.append("CJK-tail")
                if multi_re.search(rend_value):
                    flags.append("multi-form-separator")
                if flags:
                    output.append({"P_scope": group, "item_id": item_id, "field": "selected-REND", "candidate_value": rend_value, "flags": ",".join(flags), "selected_REND": rid, "source_locator": rend_locator})

            owner = owner_after.get(item_id)
            if owner:
                owner_value, owner_locator = owner
                flags = []
                if cjk_re.search(owner_value):
                    flags.append("CJK-tail")
                if multi_re.search(owner_value):
                    flags.append("multi-form-separator")
                if flags:
                    projection = owner_projection.get(item_id, {})
                    output.append({"P_scope": group, "item_id": item_id, "field": "owner.en_preferred", "candidate_value": owner_value, "flags": ",".join(flags), "selected_REND": selection.get("rendering_id", ""), "source_locator": owner_locator or projection.get("source_locator", "")})
    output.sort(key=lambda row: (row["P_scope"], int(row["item_id"].rsplit("-", 1)[1]), row["field"]))
    return output


def main() -> None:
    # Current immutable assembly base is bound before reading the candidate.
    outer_lock = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/output-locks.json"
    inner_lock = BASE / "output-locks.json"
    lock_state = {
        "outer_output_locks_sha256": sha256(outer_lock),
        "candidate_output_locks_sha256": sha256(inner_lock),
    }

    scope_items: dict[str, set[str]] = {}
    scope_locator: dict[str, dict[str, str]] = {}
    for group in GROUP_SOURCES:
        scope_items[group], scope_locator[group] = p_scope_ids(group)

    selection_rows = read_jsonl(BASE / "materialization/english-main-selections.jsonl")
    selections = {row["item_id"]: row for row in selection_rows}
    rendering_rows = read_tsv(BASE / "nomenclature/rendering-candidates.tsv")
    renderings = {row["rendering_id"]: row for row in rendering_rows}
    name_rows = read_tsv(BASE / "nomenclature/name-analysis.tsv")
    names_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in name_rows:
        names_by_item[row["item_id"]].append(row)
    overlay_rows = read_jsonl(BASE / "materialization/m3-name-proposal-overlay.jsonl")
    overlays = {row["item_id"]: row for row in overlay_rows}

    supplement_path = ROOT / "build/native-construction/m3-p-names-titles-20261013/supplement-rendering-fields-20261013/rendering-fields.jsonl"
    supplement_rows = read_jsonl(supplement_path) if supplement_path.exists() else []
    supplements = {(row["item_id"], row["english_form"]): row for row in supplement_rows}

    # Only inspect direct machine payloads embedded in the already-locked
    # selection records. Unstructured N3 prose and English form cues are not
    # converted into strategy values.
    direct_locked_values: dict[str, list[tuple[str, str]]] = defaultdict(list)
    selection_by_item = selections
    for group, ids in scope_items.items():
        for item_id in ids:
            selection = selection_by_item.get(item_id)
            if not selection:
                continue
            for route_record in selection.get("source_records", []):
                route = route_record.get("route", "unknown-route")
                record = route_record.get("record", {})
                for field_path, strategy in find_enum_fields(record):
                    direct_locked_values[item_id].append((f"{route}:{field_path}", strategy))
            for locator in cited_row_locators(selection):
                for field_path, strategy in explicit_strategy_at_locator(locator):
                    direct_locked_values[item_id].append((field_path, strategy))

    columns = [
        "P_scope", "item_id", "package", "need", "selected_REND", "current_english",
        "selected_REND_strategy", "supplement_english_form", "supplement_strategy",
        "NAME_ids", "NAME_statuses", "NAME_recommended_strategy", "overlay_strategy",
        "exact_strategy_candidate", "candidate_value_source", "locked_structured_P_A_values",
        "locked_P_C_basis_locators", "scope_locator", "selection_locator",
        "selection_source_sha256", "effective_A_path", "effective_A_sha256",
    ]
    rows: list[dict[str, Any]] = []
    per_group = {}
    for group, ids in scope_items.items():
        counts = Counter()
        for item_id in sorted(ids, key=lambda x: int(x.rsplit("-", 1)[1])):
            selection = selections.get(item_id, {})
            rid = selection.get("rendering_id", "")
            english = selection.get("english_main", "")
            rendering = renderings.get(rid, {}) if rid else {}
            rend_strategy = rendering.get("strategy", "")
            if rid and rend_strategy:
                continue
            names = names_by_item.get(item_id, [])
            nonblank_names = [n for n in names if n.get("recommended_strategy", "") in ENUM_STRATEGIES]
            overlay = overlays.get(item_id, {})
            overlay_strategy = overlay.get("recommended_strategy", "") if overlay else ""
            typed_old = sorted(set(direct_locked_values.get(item_id, [])))
            item_supplements = [row for (supp_item, _), row in supplements.items() if supp_item == item_id]
            supp = supplements.get((item_id, english)) if english else (item_supplements[0] if len(item_supplements) == 1 else None)

            basis_locators: set[str] = set()
            for route_record in selection.get("source_records", []):
                record = route_record.get("record", {})
                for key in ("P_locator", "C_locator"):
                    value = record.get(key)
                    if value:
                        basis_locators.add(f"{route_record.get('route','')}.{key}={value}")
                for key in ("producer_source", "selection_source"):
                    source = record.get(key)
                    if isinstance(source, dict) and source.get("path"):
                        loc = f"{source['path']}:{source.get('line','')}".rstrip(":")
                        basis_locators.add(f"{route_record.get('route','')}.{key}={loc} [{source.get('sha256','')}]")
                if record.get("source_path"):
                    loc = f"{record['source_path']}:{record.get('source_line','')}".rstrip(":")
                    basis_locators.add(f"{route_record.get('route','')}.source={loc} [{record.get('source_sha256','')}]")

            candidate_sources: list[tuple[str, str]] = []
            if supp and supp.get("strategy") in ENUM_STRATEGIES:
                candidate_sources.append((supp["strategy"], f"names P supplement {supplement_path.relative_to(ROOT).as_posix()}:{supp['_line_1_based']}"))
            if overlay_strategy in ENUM_STRATEGIES:
                candidate_sources.append((overlay_strategy, "exact same-item M3 NAME overlay"))
            if nonblank_names:
                values = sorted({n["recommended_strategy"] for n in nonblank_names})
                ids_and_status = ",".join(f"{n['name_analysis_id']}[{n.get('status','')}]" for n in nonblank_names)
                if len(values) == 1:
                    candidate_sources.append((values[0], f"same-item NAME {ids_and_status}"))
            if typed_old:
                typed_values = sorted({value for _, value in typed_old})
                if len(typed_values) == 1:
                    candidate_sources.append((typed_values[0], "locked P/A structured strategy field"))

            # Keep only an unambiguous exact-value candidate. Conflicting direct
            # values are reported, never resolved by this mechanical outlet.
            unique_values = sorted({value for value, _ in candidate_sources})
            if len(unique_values) == 1:
                candidate_value = unique_values[0]
                candidate_source = "; ".join(sorted({source for value, source in candidate_sources if value == candidate_value}))
            elif len(unique_values) > 1:
                candidate_value = "CONFLICT"
                candidate_source = "; ".join(f"{value} from {source}" for value, source in candidate_sources)
            else:
                candidate_value = ""
                candidate_source = "No directly typed same-item value found in NAME/overlay/supplement/locked P/A payload; P supplies strategy."

            need = "selected strategy blank" if rid else "selected REND missing"
            counts[need] += 1
            counts["direct typed candidate available" if candidate_value and candidate_value != "CONFLICT" else "needs P strategy" if not candidate_value else "conflicting typed candidates"] += 1
            rows.append({
                "P_scope": group,
                "item_id": item_id,
                "package": selection.get("package", ""),
                "need": need,
                "selected_REND": rid,
                "current_english": english,
                "selected_REND_strategy": rend_strategy,
                "supplement_english_form": supp.get("english_form", "") if supp else "",
                "supplement_strategy": supp.get("strategy", "") if supp else "",
                "NAME_ids": ",".join(n["name_analysis_id"] for n in names),
                "NAME_statuses": ",".join(n.get("status", "") for n in names),
                "NAME_recommended_strategy": ",".join(f"{n['name_analysis_id']}={n['recommended_strategy']}" for n in nonblank_names),
                "overlay_strategy": overlay_strategy,
                "exact_strategy_candidate": candidate_value,
                "candidate_value_source": candidate_source,
                "locked_structured_P_A_values": "; ".join(f"{loc}={value}" for loc, value in typed_old),
                "locked_P_C_basis_locators": " | ".join(sorted(basis_locators)),
                "scope_locator": scope_locator[group].get(item_id, ""),
                "selection_locator": selection.get("selection_locator", ""),
                "selection_source_sha256": selection.get("selection_source_sha256", ""),
                "effective_A_path": selection.get("effective_A_path", ""),
                "effective_A_sha256": selection.get("effective_A_sha256", ""),
            })
        per_group[group] = dict(counts)

    rows.sort(key=lambda row: (row["P_scope"], int(row["item_id"].rsplit("-", 1)[1])))
    frozen_ledger = OUT / "strategy-gap-ledger.tsv"
    if frozen_ledger.exists():
        actual_ledger_sha = sha256(frozen_ledger)
        if actual_ledger_sha != FROZEN_LEDGER_SHA256:
            raise SystemExit(
                "strategy-gap-ledger.tsv is frozen for P handoff and differs from its recorded SHA-256; "
                "write any refreshed inventory to a new versioned filename."
            )
    else:
        write_tsv(frozen_ledger, columns, rows)
        actual_ledger_sha = sha256(frozen_ledger)
        if actual_ledger_sha != FROZEN_LEDGER_SHA256:
            raise SystemExit(f"initial strategy ledger hash mismatch: {actual_ledger_sha}")
    summary = {
        "candidate_only": True,
        "created_utc_date": "2026-10-13",
        "input_locks": lock_state,
        "scope_counts": {group: len(ids) for group, ids in scope_items.items()},
        "rows_in_frozen_ledger": len(rows),
        "frozen_ledger_sha256": FROZEN_LEDGER_SHA256,
        "per_scope_counts": per_group,
        "strategy_enum_from_scripts_novel_pipeline": sorted(ENUM_STRATEGIES),
        "candidate_composition_not_yet_run": True,
        "notes": [
            "Blank selected REND strategy and missing selected REND are separate conditions.",
            "Only explicit enum-valued same-item NAME/overlay/P-supplement/locked P-A fields are candidates; English forms and free-text review prose are never interpreted as strategy.",
            "Every carried candidate strategy remains subject to the corresponding real P confirmation and later independent C/A; this ledger confers no acceptance.",
        ],
    }
    (OUT / "strategy-gap-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    allocations = make_unique_id_map()
    id_map = OUT / "id-allocation-candidate.tsv"
    if id_map.exists():
        if sha256(id_map) != FROZEN_ID_MAP_SHA256:
            raise SystemExit("id-allocation-candidate.tsv is frozen; do not overwrite or silently reallocate IDs")
    else:
        write_tsv(
            id_map,
            ["id_type", "standard_id", "item_id", "action", "candidate_english_form", "candidate_strategy", "source_locator", "source_output_locks_sha256", "status"],
            allocations,
        )
        if sha256(id_map) != FROZEN_ID_MAP_SHA256:
            raise SystemExit(f"initial ID map hash mismatch: {sha256(id_map)}")
    shared_base = prepare_shared_standard_base()
    exception_rows = make_current_field_exception_screen(scope_items)
    write_tsv(
        OUT / "current-field-exceptions.tsv",
        ["P_scope", "item_id", "field", "candidate_value", "flags", "selected_REND", "source_locator"],
        exception_rows,
    )
    print(json.dumps({"out": str(OUT), "rows": len(rows), "scopes": per_group, "locks": lock_state, "id_allocation_rows": len(allocations), "shared_base": shared_base}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
