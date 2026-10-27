#!/usr/bin/env python3
"""Build a locked, partial M3 candidate for the frozen culture/species P scopes.

This is a candidate-only materializer.  It copies the immutable standard base,
applies only locked exact fields, and emits producer-confirmation inputs.  It
never writes formal data/, docs/, scripts/, receipts, or acceptance state.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
BUILD_OUT = OUT / "composed-output-final"
COMMON = ROOT / "build/native-construction/m3-final-single-combination-20261013/common-base"
BASE = COMMON / "standard-candidate-root"
FS = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination"
DEST = BUILD_OUT / "candidate-root"
PACKS = BUILD_OUT / "producer-confirmation-inputs"
ENUMS = {"pinyin", "established-term", "semantic-calque", "descriptive-compound", "hybrid", "literary-neologism"}

LOCKS = {
    "common_base_lock": (COMMON / "common-base-lock.json", "F93F4CE6A6B72E59DA27BDB28CE00B68FDA251D55BB0CFF7BBE8713B83194F55"),
    "culture_original": (ROOT / "build/native-construction/m3-p-culture-techniques-20261013/output-locks.json", "DA9F0DA7A4B369C831CA9347A576049BA2B95D4F9B2D36A0D92C8C709A813711"),
    "culture_supplement": (ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/supplement-bundle-lock.json", "42C514F24727BC03A9D9E617C2E00982A1970B047369157ED3F98FDDA40FDEFE"),
    "species_original": (ROOT / "build/native-construction/m3-p-species-artifacts-20261013/output-locks.json", "B4F2DB28B73B6F4DCD03CCF1A5292908742430A2E65C1CE9B5C52F528BAEB30B"),
    "species_supplement": (ROOT / "build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/output-locks.json", "9FB96F404289A618418385D197E643DA0E4F245ED463B09F806009133C27B2B8"),
}

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()

def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))

def read_jsonl(path: Path) -> list[dict[str, Any]]:
    out = []
    with path.open(encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            if line.strip():
                d = json.loads(line)
                d["_line_1_based"] = n
                out.append(d)
    return out

def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        return list(r.fieldnames or []), list(r)

def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

def write_tsv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows({k: row.get(k, "") for k in columns} for row in rows)

def verify_lock(lock_path: Path, expected: str) -> dict[str, Any]:
    actual = sha(lock_path)
    if actual != expected:
        raise RuntimeError(f"lock file SHA mismatch: {lock_path}: {actual} != {expected}")
    doc = read_json(lock_path)
    checked = []
    records = list(doc.get("files", [])) + list(doc.get("components", [])) + list(doc.get("addendum_sources", []))
    for rec in records:
        raw = Path(rec["path"])
        candidates = [ROOT / raw, lock_path.parent / raw, lock_path.parent / raw.name]
        file = next((p for p in candidates if p.is_file()), None)
        if file is None:
            raise RuntimeError(f"locked file missing: {lock_path}: {rec['path']}")
        got = sha(file)
        size = file.stat().st_size
        if got != rec["sha256"].upper() or size != rec["bytes"]:
            raise RuntimeError(f"locked file mismatch: {file}: SHA={got}, bytes={size}")
        checked.append({"path": file.relative_to(ROOT).as_posix(), "sha256": got, "bytes": size})
    for rel, expected_file_sha in doc.get("output_files_sha256", {}).items():
        file = COMMON / "standard-candidate-root" / rel
        if not file.is_file() or sha(file) != expected_file_sha.upper():
            raise RuntimeError(f"common-base component mismatch: {file}")
        checked.append({"path": file.relative_to(ROOT).as_posix(), "sha256": sha(file), "bytes": file.stat().st_size})
    return {"path": lock_path.relative_to(ROOT).as_posix(), "sha256": actual, "checked_files": len(checked), "files": checked}

def assert_exact(row: dict[str, str], field: str, before: Any, after: Any, locator: str, ledger: list[dict[str, Any]]) -> None:
    b, a = "" if before is None else str(before), "" if after is None else str(after)
    current = row.get(field, "")
    if current == b:
        row[field] = a
        outcome = "applied"
    elif current == a:
        outcome = "idempotent"
    else:
        raise RuntimeError(f"field conflict {locator} {field}: current={current!r}; before={b!r}; after={a!r}")
    if b != a:
        ledger.append({"locator": locator, "field": field, "before": b, "after": a, "outcome": outcome})

def merge_tsv(root: Path, rel: str, key: dict[str, str], field: str, before: Any, after: Any, loc: str, ledger: list[dict[str, Any]]) -> None:
    p = root / rel
    cols, rows = read_tsv(p)
    matches = [r for r in rows if all(r.get(k, "") == v for k, v in key.items())]
    if len(matches) != 1:
        raise RuntimeError(f"expected one row for {rel} {key}, got {len(matches)} ({loc})")
    assert_exact(matches[0], field, before, after, loc, ledger)
    write_tsv(p, cols, rows)

def apply_flat_delta(root: Path, d: dict[str, Any], ledger: list[dict[str, Any]]) -> None:
    rel = d.get("table", "")
    if not rel.endswith(".tsv"):
        return
    key = d.get("key") or d.get("row_key") or {}
    field = d.get("field", "")
    if not field:
        return
    merge_tsv(root, rel, key, field, d.get("before"), d.get("after"), d.get("decision_ref", d.get("basis_document", d.get("producer_task_id", "locked P delta"))), ledger)

def copy_locked_source_files(lock_path: Path, output_root: Path, source_label: str) -> list[dict[str, str]]:
    doc = read_json(lock_path)
    copied = []
    for rec in doc.get("files", []):
        raw = Path(rec["path"])
        src = next((p for p in [ROOT / raw, lock_path.parent / raw, lock_path.parent / raw.name] if p.is_file()), None)
        if src is None:
            raise RuntimeError(f"cannot attach locked source: {rec['path']}")
        rel = src.relative_to(ROOT)
        dst = output_root / "evidence" / "source-artifacts" / source_label / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        if sha(dst) != rec["sha256"].upper() or dst.stat().st_size != rec["bytes"]:
            raise RuntimeError(f"source attachment changed while copying: {src}")
        copied.append({"source_path": rel.as_posix(), "attached_path": dst.relative_to(OUT).as_posix(), "sha256": sha(dst), "bytes": dst.stat().st_size})
    return copied

def attach_control_file(source: Path, output_root: Path, source_label: str) -> dict[str, str]:
    rel = source.relative_to(ROOT)
    dst = output_root / "evidence" / "locks" / source_label / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dst)
    return {"source_path":rel.as_posix(),"attached_path":dst.relative_to(OUT).as_posix(),"sha256":sha(dst),"bytes":dst.stat().st_size}

def main() -> None:
    if BUILD_OUT.exists():
        raise SystemExit("v2 output already exists; preserve it and create a new version directory")
    lock_report = {name: verify_lock(path, expected) for name, (path, expected) in LOCKS.items()}
    shutil.copytree(BASE, DEST)

    # Keep the original 6,459 source records and their routing as immutable candidate-side evidence.
    route_src = FS / "materialization/actual-use-routing-index.jsonl"
    raw_src = FS / "materialization/unrouted-actual-use-records.jsonl"
    payload_src = FS / "materialization/actual-use-payloads.jsonl"
    for src in (route_src, raw_src, payload_src):
        (DEST / "materialization").mkdir(exist_ok=True)
        shutil.copyfile(src, DEST / "materialization" / src.name)
    # Preserve exact 18-package membership map and bounded condition carrier.
    for rel in ("m3-package-membership-after-reservations.tsv", "conditional-forms-and-local-limits.jsonl"):
        shutil.copyfile(FS / "materialization" / rel, DEST / "materialization" / rel)

    table_rel = {
        "items": "nomenclature/items.tsv",
        "rendering-candidates": "nomenclature/rendering-candidates.tsv",
        "english-main-selections": "nomenclature/english-main-selections.tsv",
        "english-precedents": "nomenclature/english-precedents.tsv",
        "terms": "termbase/terms.tsv",
        "entities": "termbase/entities.tsv",
        "sources": "research/sources.tsv",
    }
    table_data: dict[str, tuple[list[str], list[dict[str, str]]]] = {k: read_tsv(DEST / rel) for k, rel in table_rel.items()}
    idx: dict[str, dict[str, dict[str, str]]] = {}
    key_fields = {"items": "item_id", "rendering-candidates": "rendering_id", "english-main-selections": "item_id", "english-precedents": "precedent_id", "terms": "term_id", "entities": "entity_id", "sources": "source_id"}
    for name, (_, rows) in table_data.items():
        idx[name] = {r[key_fields[name]]: r for r in rows}

    # Exact membership: culture is its locked inheritance index; species/artifacts is the four exact M3 package union.
    culture_path = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/scope-inheritance.jsonl"
    culture_inheritance = read_jsonl(culture_path)
    culture_ids = {r["item_id"] for r in culture_inheritance}
    membership = read_tsv(FS / "materialization/m3-package-membership-after-reservations.tsv")[1]
    species_package_names = {"species", "abilities", "artifacts", "0079"}
    species_members = [r for r in membership if r["package"] in species_package_names]
    species_ids = {r["item_id"] for r in species_members}
    if len(culture_ids) != 954 or len(species_ids) != 687 or culture_ids & species_ids:
        raise RuntimeError(f"locked scope mismatch: culture={len(culture_ids)} species={len(species_ids)} overlap={len(culture_ids & species_ids)}")
    scope_ids = {"culture-techniques": culture_ids, "species-artifacts": species_ids}
    scope_report: dict[str, Any] = {}
    ledger: list[dict[str, Any]] = []

    # Bind all owner IDs from the locked FS01 post-reservation projection.
    owner_projection = {r["item_id"]: r for r in read_tsv(FS / "materialization/item-owner-projection-after.tsv")[1]}
    for group, ids in scope_ids.items():
        for item_id in sorted(ids):
            item = idx["items"].get(item_id)
            proj = owner_projection.get(item_id)
            if item is None:
                raise RuntimeError(f"missing standard item/owner projection: {group} {item_id}")
            if proj:
                if not proj.get("candidate_standard_owner_id"):
                    raise RuntimeError(f"blank candidate owner projection: {group} {item_id}")
                assert_exact(item, "canonical_owner_id", proj.get("current_canonical_owner_id", ""), proj["candidate_standard_owner_id"], f"owner-projection:{item_id}", ledger)
            elif not item.get("canonical_owner_id"):
                raise RuntimeError(f"missing standard owner and projection: {group} {item_id}")

    # Culture owner representations: exact FB before row to the frozen same-P proposed row.
    for d in read_jsonl(ROOT / "build/native-construction/m3-p-culture-techniques-20261013/representation-confirmations.jsonl"):
        item_id = d["item_id"]
        if item_id not in culture_ids:
            continue
        owner_id = d.get("existing_term_id") or d.get("existing_entity_id") or ""
        table = "terms" if d.get("existing_term_id") else "entities"
        owner = idx[table].get(owner_id)
        if not owner:
            raise RuntimeError(f"culture owner row missing {item_id}/{owner_id}")
        bef, aft = d.get("before_FB", {}), d.get("after_producer_choice", {})
        for field, value in aft.items():
            if field in owner and value != bef.get(field, ""):
                assert_exact(owner, field, bef.get(field, ""), value, f"culture-representation:{item_id}/{owner_id}", ledger)

    # Species owner representation proposals: exact locked standard_id/category/pinyin.
    _, species_owner_rows = read_tsv(ROOT / "build/native-construction/m3-p-species-artifacts-20261013/owner-representation-confirmations.tsv")
    for d in species_owner_rows:
        if d["item_id"] not in species_ids:
            continue
        table = "terms" if d["table"] == "terms" else "entities"
        owner = idx[table].get(d["standard_id"])
        if not owner:
            raise RuntimeError(f"species owner row missing {d['item_id']}/{d['standard_id']}")
        for field in ("category", "pinyin"):
            after = d.get(field, "")
            if after != owner.get(field, ""):
                # The frozen candidate base itself is the precise before byte state.
                assert_exact(owner, field, owner.get(field, ""), after, f"species-owner-confirmation:{d['item_id']}/{d['standard_id']}", ledger)

    # Apply locked flat before/after tables. Notes are included only where the frozen P explicitly proposed them;
    # their complete original and proposed strings remain attached for same-P final confirmation.
    source_specs = {
        "species_original_local": ROOT / "build/native-construction/m3-p-species-artifacts-20261013/local-field-delta.jsonl",
        "species_strategy": ROOT / "build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/strategy-delta.jsonl",
        "species_english": ROOT / "build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/english-field-delta.jsonl",
        "culture_strategy": ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/strategy-deltas.jsonl",
        "culture_carriers": ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/carrier-and-root-deltas.jsonl",
    }
    changes_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for spec, path in source_specs.items():
        for d in read_jsonl(path):
            item_id = d.get("item_id", "")
            group = "culture-techniques" if spec.startswith("culture") else "species-artifacts"
            if item_id not in scope_ids[group]:
                continue
            field, before, after = d.get("field"), d.get("before"), d.get("after")
            if d.get("table", "").endswith(".tsv") and field:
                key = d.get("key") or d.get("row_key") or {}
                rel = d["table"]
                table_name = next((k for k,v in table_rel.items() if v == rel), None)
                if not table_name:
                    continue
                keyid = key.get(key_fields[table_name])
                if keyid is None:
                    declared_key = d.get("key_field")
                    keyid = d.get("key_value") if declared_key == key_fields[table_name] else None
                if keyid is None:
                    keyid = d.get("rendering_id", d.get("standard_id", item_id)) if table_name == "rendering-candidates" else d.get("standard_id", item_id)
                row = idx[table_name].get(keyid)
                if row is None:
                    raise RuntimeError(f"delta target absent {spec} {item_id} {rel} {key}")
                assert_exact(row, field, before, after, f"{spec}:{d.get('_line_1_based')}:{item_id}", ledger)
                changes_by_item[item_id].append({k:v for k,v in d.items() if not k.startswith("_")})
            # Preserve non-TSV materialization changes as exact attached proposal records.
            elif d.get("operation"):
                changes_by_item[item_id].append({k:v for k,v in d.items() if not k.startswith("_")})

    # Culture exact localized current fields (7 rows), preserving full conditions and limits.
    culture_local = []
    for d in read_jsonl(culture_path.parent / "local-before-after.jsonl"):
        if d.get("item_id") not in culture_ids:
            continue
        rel = d.get("carrier", {}).get("path", "")
        if rel.endswith(".tsv"):
            key = d.get("carrier", {}).get("key", {})
            for field, after in (d.get("after") or {}).items():
                before = (d.get("before") or {}).get(field, "")
                table_name = next((k for k,v in table_rel.items() if v == rel), None)
                if table_name:
                    keyid = key.get(key_fields[table_name], d.get("item_id", ""))
                    row = idx[table_name].get(keyid)
                    if row is None: raise RuntimeError(f"culture local target missing {d.get('item_id')} {rel} {key}")
                    assert_exact(row, field, before, after, f"culture-local:{d['_line_1_based']}:{d['item_id']}", ledger)
        culture_local.append({k:v for k,v in d.items() if not k.startswith("_")})
        changes_by_item[d["item_id"]].append({k:v for k,v in d.items() if not k.startswith("_")})

    # Species ENPR adoption and Fo Guang Shan source_kind are exact locked rows.
    adoptions = read_json(ROOT / "build/native-construction/m3-p-species-artifacts-20261013/enpr-adoptions.json")
    enpr_map_path = FS / "materialization/enpr-local-id-map.tsv"
    enpr_map = {r["local_precedent_id"]:r["standard_precedent_id"] for r in read_tsv(enpr_map_path)[1]}
    for record in adoptions["records"]:
        item_id = record["item_id"]
        if item_id not in species_ids:
            continue
        standard_id = enpr_map.get(record["precedent_id"])
        if not standard_id:
            raise RuntimeError(f"locked ENPR ID mapping missing {record['precedent_id']}")
        old = idx["english-precedents"].get(standard_id)
        if old is None:
            raise RuntimeError(f"ENPR row missing {standard_id}")
        for field in table_data["english-precedents"][0]:
            value = standard_id if field == "precedent_id" else record.get(field, "")
            if value != old.get(field, ""):
                assert_exact(old, field, old.get(field, ""), value, f"species-ENPR:{record['precedent_id']}=>{standard_id}", ledger)
        changes_by_item[item_id].append({"record_type":"ENPR adoption", "standard_precedent_id":standard_id, **record})
    kind_delta = read_json(ROOT / "build/native-construction/m3-p-species-artifacts-20261013/source-kind-delta.json")
    source_id = kind_delta["source_id"]
    source = idx["sources"].get(source_id)
    if source is None:
        raise RuntimeError(f"source row missing {source_id}")
    for field in kind_delta["changed_fields"]:
        assert_exact(source, field, kind_delta["before"][field], kind_delta["after"][field], f"species-source-kind:{source_id}", ledger)

    # Species bounded constructions: apply exact selection fields; retain full JSON operations separately.
    cond_path = DEST / "materialization/conditional-forms-and-local-limits.jsonl"
    cond_rows = [{k:v for k,v in r.items() if not k.startswith("_")} for r in read_jsonl(cond_path)]
    cond_by_id = {r.get("item_id"): r for r in cond_rows}
    species_constructions = read_jsonl(ROOT / "build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/local-construction-delta.jsonl")
    for d in species_constructions:
        if d.get("key", {}).get("item_id") not in species_ids:
            continue
        if d.get("operation") == "replace_field":
            target = idx["english-main-selections"].get(d["key"]["item_id"])
            if target is None: raise RuntimeError(f"selection missing {d['key']}")
            assert_exact(target, d["field"], d.get("before"), d.get("after"), f"species-construction:{d['_line_1_based']}", ledger)
        elif d.get("operation") == "insert_record_if_absent":
            item_id = d["key"]["item_id"]
            after = d["after"]
            old = cond_by_id.get(item_id)
            if old is None:
                cond_rows.append(after); cond_by_id[item_id] = after
            elif old != after:
                raise RuntimeError(f"condition record collision {item_id}")
        changes_by_item[d["key"]["item_id"]].append({k:v for k,v in d.items() if not k.startswith("_")})
    write_jsonl(cond_path, cond_rows)

    # Write table projections back. English NAME table and Chinese notes stay byte-identical to common base.
    for name, (cols, rows) in table_data.items():
        write_tsv(DEST / table_rel[name], cols, rows)
    if sha(DEST / "nomenclature/name-analysis.tsv") != sha(BASE / "nomenclature/name-analysis.tsv"):
        raise RuntimeError("NAME projection changed; M2 Chinese notes/NAME rows must remain byte-identical in this partial v2")
    for group, ids in scope_ids.items():
        for item_id in ids:
            item = idx["items"][item_id]
            assert_exact(item, "research_status", item.get("research_status", ""), "approved", f"candidate-final-status:{item_id}", ledger)
            selection = idx["english-main-selections"].get(item_id)
            if not selection or not selection.get("rendering_id"):
                raise RuntimeError(f"missing selected rendering {item_id}")
            rend = idx["rendering-candidates"].get(selection["rendering_id"])
            if not rend: raise RuntimeError(f"selected REND absent {item_id}/{selection['rendering_id']}")
            assert_exact(rend, "status", rend.get("status", ""), "approved", f"candidate-final-REND-status:{item_id}/{rend['rendering_id']}", ledger)
            owner_id = item.get("canonical_owner_id", "")
            owner_table = "terms" if owner_id.startswith("TERM-") else "entities" if owner_id.startswith("ENT-") else ""
            owner = idx.get(owner_table, {}).get(owner_id) if owner_table else None
            if not owner: raise RuntimeError(f"candidate owner absent {item_id}/{owner_id}")
            assert_exact(owner, "status", owner.get("status", ""), "approved", f"candidate-final-owner-status:{item_id}/{owner_id}", ledger)

    # Group scope items by the exact 18 locked package IDs, not by English strings.
    dossiers = read_tsv(DEST / "nomenclature/dossiers.tsv")[1]
    batch_by_item = {r["item_id"]: r["research_batch_id"] for r in dossiers if r.get("stage") == "M3" and r.get("research_batch_id")}
    by_group_batch: dict[tuple[str,str], list[str]] = defaultdict(list)
    item_group = {item:"culture-techniques" for item in culture_ids} | {item:"species-artifacts" for item in species_ids}
    for item_id, group in item_group.items():
        batch = batch_by_item.get(item_id)
        if batch:
            by_group_batch[(group,batch)].append(item_id)
    if sum(map(len, by_group_batch.values())) != 1641:
        raise RuntimeError(f"package membership route mismatch, grouped {sum(map(len, by_group_batch.values()))}")

    # Index all exact raw-use records using the locked routing file's 1-based line.
    routes = read_jsonl(route_src)
    raw_records = read_jsonl(raw_src)
    raw_by_key = {r["source_record_key"]: {k:v for k,v in r.items() if not k.startswith("_")} for r in raw_records}
    route_by_key = {r["source_record_key"]: r for r in routes}
    usage_by_item: dict[str,list[dict[str,Any]]] = defaultdict(list)
    for route in routes:
        raw = raw_by_key.get(route["source_record_key"])
        if raw is None:
            raise RuntimeError(f"routed raw record missing: {route['source_record_key']}")
        clean_route = {k:v for k,v in route.items() if not k.startswith("_")}
        for item_id in sorted(set(route.get("linked_item_ids", []) + route.get("cross_package_item_ids", [])) & set(item_group)):
            usage_by_item[item_id].append({"route": clean_route, "source_record": raw})

    # Attach full locked P inputs once per scope, preserving source bytes and effective histories by path/hash.
    attachments: dict[str,list[dict[str,str]]] = {}
    evidence_dirs = {
        "culture-techniques": PACKS / "evidence-culture",
        "species-artifacts": PACKS / "evidence-species",
    }
    culture_supp_lock = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/output-locks.json"
    species_supp_lock = ROOT / "build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/output-locks.json"
    attachments["culture-techniques"] = (
        copy_locked_source_files(LOCKS["culture_original"][0], evidence_dirs["culture-techniques"], "culture-original")
        + copy_locked_source_files(culture_supp_lock, evidence_dirs["culture-techniques"], "culture-supplement")
        + [attach_control_file(LOCKS["culture_original"][0], evidence_dirs["culture-techniques"], "culture-original"), attach_control_file(LOCKS["culture_supplement"][0], evidence_dirs["culture-techniques"], "culture-bundle"), attach_control_file(culture_supp_lock, evidence_dirs["culture-techniques"], "culture-supplement")]
        + [{"source_path": "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md", "attached_path": str((evidence_dirs["culture-techniques"] / "evidence/source-artifacts/culture-five-elements-proposal-addendum.md").relative_to(OUT)).replace("\\","/"), "sha256": sha(ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md"), "bytes": (ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md").stat().st_size}]
    )
    five = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md"
    five_dst = evidence_dirs["culture-techniques"] / "evidence/source-artifacts/culture-five-elements-proposal-addendum.md"
    five_dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(five, five_dst)
    excerpts = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-current-source-excerpts.jsonl"
    excerpt_dst = evidence_dirs["culture-techniques"] / "evidence/source-artifacts/culture-five-elements-current-source-excerpts.jsonl"
    shutil.copyfile(excerpts, excerpt_dst)
    attachments["culture-techniques"].append({"source_path":excerpts.relative_to(ROOT).as_posix(),"attached_path":excerpt_dst.relative_to(OUT).as_posix(),"sha256":sha(excerpts),"bytes":excerpts.stat().st_size})
    attachments["species-artifacts"] = (
        copy_locked_source_files(LOCKS["species_original"][0], evidence_dirs["species-artifacts"], "species-original")
        + copy_locked_source_files(species_supp_lock, evidence_dirs["species-artifacts"], "species-supplement")
        + [attach_control_file(LOCKS["species_original"][0], evidence_dirs["species-artifacts"], "species-original"), attach_control_file(LOCKS["species_supplement"][0], evidence_dirs["species-artifacts"], "species-supplement")]
    )

    batch_ids = sorted({r["research_batch_id"] for r in dossiers if r.get("stage") == "M3" and r.get("status") != "superseded" and r.get("research_batch_id")})
    registry_ids = {r["receipt_id"] for r in read_tsv(ROOT / "data/governance/task-receipts.tsv")[1]}
    if len(batch_ids) != 18:
        raise RuntimeError(f"expected 18 active M3 package IDs for reservation, found {len(batch_ids)}")
    reservations=[]
    next_id=6001
    for batch in batch_ids:
        for role, suffix in (("producer","producer"),("counter-reviewer","counter-review"),("adjudicator","adjudication")):
            receipt=f"RCP-20261013-{next_id}"
            if receipt in registry_ids:
                raise RuntimeError(f"planned reservation already exists in official registry: {receipt}")
            reservations.append({"batch_id":batch,"role":role,"reserved_receipt_id":receipt,"future_output_path":f"data/nomenclature/batches/attempts/{batch}.final-20261013.{suffix}.json","reservation_only":"true"})
            next_id += 1
    write_tsv(BUILD_OUT / "receipt-id-reservations.tsv", ["batch_id","role","reserved_receipt_id","future_output_path","reservation_only"], reservations)
    receipt_by_batch={}
    for r in reservations:
        receipt_by_batch.setdefault(r["batch_id"],{})[r["role"]]=r["reserved_receipt_id"]

    package_reports = []
    membership_by_item = {r["item_id"]:r for r in membership}
    inheritance_by_item = {r["item_id"]:r for r in culture_inheritance}
    for (group,batch), item_ids in sorted(by_group_batch.items()):
        package_dir = PACKS / batch
        package_dir.mkdir(parents=True, exist_ok=True)
        per_item = []
        field_records = []
        uses = []
        for item_id in sorted(item_ids):
            item = idx["items"][item_id]
            selection = idx["english-main-selections"][item_id]
            owner_id = item["canonical_owner_id"]
            owner = idx["terms"].get(owner_id) or idx["entities"].get(owner_id)
            rend = idx["rendering-candidates"][selection["rendering_id"]]
            enprs = [r for r in table_data["english-precedents"][1] if r["item_id"] == item_id]
            names = [r for r in read_tsv(DEST / "nomenclature/name-analysis.tsv")[1] if r["item_id"] == item_id]
            source_ids = {r["source_id"] for r in enprs if r.get("source_id")}
            sources = [r for r in table_data["sources"][1] if r["source_id"] in source_ids]
            membership_row = membership_by_item[item_id]
            inh = inheritance_by_item.get(item_id)
            per_item.append({
                "candidate_state": "proposed-final-fields; producer confirmation required; no P/C/A receipt",
                "item": dict(item), "selection": dict(selection), "selected_rendering": dict(rend),
                "owner_table": "terms" if owner_id.startswith("TERM-") else "entities", "owner": dict(owner),
                "english_precedents": enprs, "name_analysis_english_and_chinese_rows": names, "linked_research_sources": sources,
                "effective_locked_history": {"selection_locator": membership_row.get("selection_locator"), "selection_source_sha256": membership_row.get("selection_source_sha256"), "effective_package_A_path": membership_row.get("effective_package_A_path"), "effective_package_A_sha256": membership_row.get("effective_package_A_sha256"), "scope_inheritance": {k:v for k,v in (inh or {}).items() if not k.startswith("_")}},
                "actual_use_record_count": len(usage_by_item[item_id]),
            })
            field_records.extend(changes_by_item.get(item_id, []))
            uses.extend(usage_by_item[item_id])
        # Deduplicate shared use records by exact source key while preserving all referenced item IDs.
        by_use_key = {}
        for u in uses:
            k = u["route"]["source_record_key"]
            if k in by_use_key:
                by_use_key[k]["package_linked_item_ids"] = sorted(set(by_use_key[k].get("package_linked_item_ids", [])) | set(u["route"].get("linked_item_ids", [])) | set(u["route"].get("cross_package_item_ids", [])))
            else:
                by_use_key[k] = {"package_linked_item_ids": sorted(set(u["route"].get("linked_item_ids", [])) | set(u["route"].get("cross_package_item_ids", []))), **u}
        write_jsonl(package_dir / "items.jsonl", per_item)
        write_jsonl(package_dir / "field-deltas-and-P-proposals.jsonl", field_records)
        write_jsonl(package_dir / "actual-use-records.jsonl", list(by_use_key.values()))
        write_jsonl(package_dir / "actual-use-head-projection-deltas.jsonl", [d for d in read_jsonl(ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/current-use-head-projection-deltas.jsonl") if d.get("item_id") in set(item_ids)])
        write_jsonl(package_dir / "conditional-form-carriers.jsonl", [r for r in cond_rows if r.get("item_id") in set(item_ids)])

        sys.path.insert(0, str(ROOT / "scripts"))
        import novel_pipeline
        item_map = {r["item_id"]:r for r in table_data["items"][1]}
        np_tables = {
            "english-precedents": table_data["english-precedents"][1],
            "rendering-candidates": table_data["rendering-candidates"][1],
            "name-analysis": read_tsv(DEST / "nomenclature/name-analysis.tsv")[1],
        }
        source_meta = {r["source_id"]:r for r in table_data["sources"][1]}
        owner_tables = {"terms":table_data["terms"][1], "entities":table_data["entities"][1], "aliases":read_tsv(DEST/"termbase/aliases.tsv")[1], "term-variants":read_tsv(DEST/"termbase/term-variants.tsv")[1], "relations":read_tsv(DEST/"termbase/relations.tsv")[1]}
        subject = novel_pipeline.m3_n2n4_batch_subject_sha256(item_ids, item_owners=item_map, tables=np_tables, research_source_metadata=source_meta, termbase_tables=owner_tables)
        manifest = {
            "artifact_kind": "producer-confirmation-input; not a standard producer dossier or receipt",
            "batch_id": batch, "scope": group, "item_count": len(item_ids), "item_ids": sorted(item_ids),
            "candidate_root": "../../candidate-root", "candidate_item_batch_subject_sha256": subject,
            "m2_snapshot_sha256": "423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53",
            "m2_chinese_projection_sha256": "9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC",
            "input_manifest_sha256": None,
            "input_manifest_note": "Not computed: requires the official current M2 acceptance-reuse guard at the real producer confirmation. No guard was skipped or fabricated.",
            "future_receipts": {"producer": {"receipt_id_reserved_only":receipt_by_batch[batch]["producer"],"path":f"data/nomenclature/batches/attempts/{batch}.final-20261013.producer.json"}, "counter_review": {"receipt_id_reserved_only":receipt_by_batch[batch]["counter-reviewer"],"path":f"data/nomenclature/batches/attempts/{batch}.final-20261013.counter-review.json"}, "adjudication": {"receipt_id_reserved_only":receipt_by_batch[batch]["adjudicator"],"path":f"data/nomenclature/batches/attempts/{batch}.final-20261013.adjudication.json"}},
            "current_effective_A_paths": sorted({r["effective_locked_history"]["effective_package_A_path"] for r in per_item if r["effective_locked_history"].get("effective_package_A_path")}),
            "source_attachment_manifest": attachments[group],
            "p_supplement_status": "all proposed fields remain subject to exact same-P confirmation and later independent C/A; no acceptance or official receipt exists",
        }
        write_json(package_dir / "producer-confirmation-input.json", manifest)
        package_reports.append({"batch_id":batch,"scope":group,"item_count":len(item_ids),"subject_sha256":subject,"actual_use_records":len(by_use_key),"field_proposal_rows":len(field_records),"candidate_path":(package_dir.relative_to(OUT)).as_posix()})

    # Write final partial candidate tables and immutable change ledger.
    for name, (cols, _) in table_data.items():
        write_tsv(DEST / table_rel[name], cols, table_data[name][1])
    write_jsonl(BUILD_OUT / "field-change-ledger.jsonl", ledger)
    write_json(BUILD_OUT / "input-locks.json", {"status":"verified frozen inputs", "locks":lock_report, "common_base_path":str(BASE.relative_to(ROOT)).replace("\\","/"), "common_base_root_sha256":sha(COMMON / "common-base-lock.json"), "composer_script_path":str(Path(__file__).relative_to(ROOT)).replace("\\","/"), "composer_script_sha256":sha(Path(__file__))})
    write_json(BUILD_OUT / "qa.json", {
        "status":"partial candidate ready for same-P confirmation input; no literary acceptance",
        "standard_root_inherited_files":len([p for p in DEST.rglob('*') if p.is_file()]),
        "culture_scope_items":len(culture_ids),"species_scope_items":len(species_ids),
        "overlap":0,"package_confirmation_inputs":package_reports,
        "field_changes":len(ledger),"actual_use_source_records_preserved":len(routes),
        "raw_actual_use_source_records_preserved":len(raw_records),
        "receipt_id_reservations_only":len(reservations),
        "name_analysis_byte_identical_to_common_base":sha(DEST/"nomenclature/name-analysis.tsv")==sha(BASE/"nomenclature/name-analysis.tsv"),
        "formal_receipts_written":0,"manifest_english_naming_complete":read_json(DEST/"nomenclature/manifest.json").get("english_naming_complete"),
        "uncompleted_scopes":["names-titles (strategy supplement P confirmation still to package)","places-materials (five local carrier repairs pending same-P supplement); all other locked proposals not yet merged into this partial root"],
    })
    # Lock all generated outputs except the lock itself.
    files=[]
    for p in sorted(BUILD_OUT.rglob("*")):
        if p.is_file() and p.name != "output-locks.json":
            files.append({"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size})
    files.append({"path":Path(__file__).relative_to(ROOT).as_posix(),"sha256":sha(Path(__file__)),"bytes":Path(__file__).stat().st_size})
    write_json(BUILD_OUT/"output-locks.json", {"status":"locked partial candidate and exact P confirmation inputs; no P/C/A receipt or acceptance", "producer_task_id":"/root/m3_final_single_combination", "files":files})
    print(json.dumps({"output":BUILD_OUT.relative_to(ROOT).as_posix(),"packages":package_reports,"field_changes":len(ledger),"lock_sha256":sha(BUILD_OUT/"output-locks.json")},ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
