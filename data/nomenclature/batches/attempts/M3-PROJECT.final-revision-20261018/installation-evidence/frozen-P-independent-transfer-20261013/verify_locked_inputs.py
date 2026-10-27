from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path.cwd()
OUT = ROOT / "build/native-construction/m3-final-independent-channel-20261013"
BASE = ROOT / "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination"
FN02_DELTA = ROOT / "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/localized-after-delta.jsonl"
P = {
    "culture": {
        "dir": ROOT / "build/native-construction/m3-p-culture-techniques-20261013",
        "expected_lock": "DA9F0DA7A4B369C831CA9347A576049BA2B95D4F9B2D36A0D92C8C709A813711",
        "input_count": 54,
        "output_count": 10,
    },
    "species": {
        "dir": ROOT / "build/native-construction/m3-p-species-artifacts-20261013",
        "expected_lock": "B4F2DB28B73B6F4DCD03CCF1A5292908742430A2E65C1CE9B5C52F528BAEB30B",
        "input_count": 68,
        "output_count": 9,
    },
    "places": {
        "dir": ROOT / "build/native-construction/m3-p-places-materials-20261013",
        "expected_lock": "42C2DE0A0C4020F0A5E89E4A2169D00BCD8C9E0BAF567943560A4249B9F35767",
        "input_count": 61,
        "output_count": 8,
    },
    "names_titles": {
        "dir": ROOT / "build/native-construction/m3-p-names-titles-20261013/build",
        "expected_lock": "606AA7A72933B6BC9D79E1945C19815A51D74636868A08B660210CE3118157EC",
        "input_count": 44,
        "output_count": 13,
    },
}

checks: list[dict] = []
locked_inputs: dict[str, dict] = {}
locked_outputs: dict[str, dict] = {}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def add_check(name: str, ok: bool, detail: str) -> None:
    checks.append({"check": name, "passed": bool(ok), "detail": detail})


def record_file(path: Path, role: str, expected_hash: str | None = None, expected_bytes: int | None = None) -> bool:
    try:
        data = path.read_bytes()
    except OSError:
        locked_inputs[str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)] = {
            "role": role, "sha256": None, "bytes": None, "verified": False
        }
        return False
    h = sha(data)
    ok = (expected_hash is None or h == expected_hash.upper()) and (expected_bytes is None or len(data) == expected_bytes)
    key = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    entry = {"role": role, "sha256": h, "bytes": len(data), "verified": ok}
    if expected_hash is not None:
        entry["expected_sha256"] = expected_hash.upper()
    if expected_bytes is not None:
        entry["expected_bytes"] = expected_bytes
    locked_inputs[key] = entry
    return ok


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_tsv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def indexed(path: Path, key: str):
    rows = read_tsv(path)
    return {row[key]: row for row in rows}


def find_unique(rows: list[dict], keys: dict[str, str]):
    hits = [row for row in rows if all(row.get(k, "") == v for k, v in keys.items())]
    return hits[0] if len(hits) == 1 else None


def counter_json(counter: Counter) -> dict[str, int]:
    return {"|".join(map(str, key)) if isinstance(key, tuple) else str(key): value for key, value in counter.items()}


def register_parent_locks() -> None:
    banned = "m3-final-candidate-and-independent-channel-20261013-fs/job-01"
    input_mismatches = []
    output_mismatches = []
    lock_summary = {}
    for name, meta in P.items():
        d = meta["dir"]
        ip, op = d / "input-locks.json", d / "output-locks.json"
        iobj, oobj = read_json(ip), read_json(op)
        input_entries = iobj.get("files", iobj.get("inputs", []))
        output_entries = oobj.get("files", oobj.get("outputs", []))
        own_lock_sha = sha(op.read_bytes())
        add_check(f"{name}: exact frozen output-lock SHA", own_lock_sha == meta["expected_lock"], own_lock_sha)
        add_check(f"{name}: declared input/output counts", len(input_entries) == meta["input_count"] and len(output_entries) == meta["output_count"], f"inputs={len(input_entries)} outputs={len(output_entries)}")

        record_file(ip, f"{name} frozen input-lock manifest")
        record_file(op, f"{name} frozen output-lock manifest")
        in_bad = []
        for e in input_entries:
            rel = e.get("path", "")
            if banned in rel:
                in_bad.append({"path": rel, "status": "not inspected by scope boundary"})
                continue
            f = ROOT / rel
            ok = record_file(f, f"{name} declared input", e.get("sha256"), e.get("bytes"))
            if not ok:
                key = str(f.relative_to(ROOT))
                actual = locked_inputs.get(key, {})
                in_bad.append({
                    "path": rel,
                    "status": "missing or hash/size mismatch",
                    "expected_sha256": e.get("sha256"),
                    "actual_sha256": actual.get("sha256"),
                    "expected_bytes": e.get("bytes"),
                    "actual_bytes": actual.get("bytes"),
                })
        out_bad = []
        for e in output_entries:
            rel = Path(e.get("path", ""))
            candidates = [ROOT / rel, d / rel]
            f = next((candidate for candidate in candidates if candidate.exists()), candidates[-1])
            ok = record_file(f, f"{name} frozen P output", e.get("sha256"), e.get("bytes"))
            if not ok:
                out_bad.append((str(rel), "missing or hash/size mismatch"))
        input_mismatches.extend((name, x) for x in in_bad)
        output_mismatches.extend((name, x) for x in out_bad)
        lock_summary[name] = {
            "input_lock_sha256": sha(ip.read_bytes()),
            "output_lock_sha256": own_lock_sha,
            "input_entries": len(input_entries),
            "output_entries": len(output_entries),
            "input_mismatches": in_bad,
            "output_mismatches": out_bad,
        }
    add_check("all four P input locks: current source hashes and sizes", not input_mismatches, f"mismatches={len(input_mismatches)}")
    add_check("all four P output locks: current frozen output hashes and sizes", not output_mismatches, f"mismatches={len(output_mismatches)}")
    add_check("unfrozen job-01 combination output not inspected", True, "No job-01 path was opened; checks use the fixed FB base and completed FN02 output only.")
    return lock_summary


def verify_culture() -> dict:
    d = P["culture"]["dir"]
    deltas = read_jsonl(d / "local-before-after.jsonl")
    reps = read_jsonl(d / "representation-confirmations.jsonl")
    members = read_jsonl(d / "scope-inheritance.jsonl")
    items = indexed(BASE / "nomenclature/english-main-selections.tsv", "item_id")
    terms = indexed(BASE / "termbase/terms.tsv", "term_id")
    renderings = indexed(BASE / "nomenclature/rendering-candidates.tsv", "rendering_id")
    base_tables = {
        "nomenclature/english-main-selections.tsv": read_tsv(BASE / "nomenclature/english-main-selections.tsv"),
        "nomenclature/rendering-candidates.tsv": read_tsv(BASE / "nomenclature/rendering-candidates.tsv"),
        "termbase/terms.tsv": read_tsv(BASE / "termbase/terms.tsv"),
    }
    before_mismatches = []
    for r in deltas:
        carrier = r["carrier"]
        path = carrier["path"]
        keys = carrier["key"]
        row = find_unique(base_tables[path], keys)
        if row is None or any(row.get(k) != v for k, v in r["before"].items()):
            before_mismatches.append(r["item_id"] + "/" + path)
    add_check("culture: seven exact existing-carrier before values", len(deltas) == 7 and not before_mismatches, f"rows={len(deltas)} before_mismatches={before_mismatches}")
    add_check("culture: only the seven scoped carrier operations, no new IDs", len(deltas) == 7 and all(r["carrier"].get("existing_key_only") for r in deltas) and all(r["item_id"] in terms or r["item_id"] in items for r in deltas), f"items={sorted({r['item_id'] for r in deltas})}")
    carrier_after_bad = []
    by_item = {}
    for r in deltas:
        by_item.setdefault(r["item_id"], []).append(r)
    for item, term_id, rendering_id in [("NOM-001765", "TERM-1416", "REND-005532"), ("NOM-002662", "TERM-1753", "REND-006320")]:
        rows = by_item.get(item, [])
        sel = next((r for r in rows if r["carrier"]["path"] == "nomenclature/english-main-selections.tsv"), None)
        ren = next((r for r in rows if r["carrier"]["path"] == "nomenclature/rendering-candidates.tsv"), None)
        own = next((r for r in rows if r["carrier"]["path"] == "termbase/terms.tsv"), None)
        main = (sel or {}).get("after", {}).get("english_main")
        if not (sel and ren and own and sel["carrier"]["key"].get("rendering_id") == rendering_id and own["carrier"]["key"].get("term_id") == term_id and main == ren["after"].get("english_form") == own["after"].get("en_preferred")):
            carrier_after_bad.append(item)
    add_check("culture: inherited English corrections propagate identically across main, REND, and TERM carriers", not carrier_after_bad, f"mismatches={carrier_after_bad}")

    group_counts = Counter(r.get("group") for r in members)
    unique_members = len({r.get("item_id") for r in members})
    rep_unique = len({r.get("item_id") for r in reps})
    pinyin_delta = sum(r.get("before_FB", {}).get("pinyin") != r.get("after_producer_choice", {}).get("pinyin") for r in reps)
    existing_reps = [r for r in reps if r.get("scope") == "existing TERM representation"]
    new_owner_reps = [r for r in reps if r.get("scope") == "new local owner representation"]
    category_fills = sum(r.get("category_disposition") == "adopt exact proposed fill" for r in existing_reps)
    retained_categories = sum(r.get("category_disposition") == "inherit existing category unchanged" for r in existing_reps)
    new_owner_routes = sum(r.get("category_disposition") == "adopt neutral terms/other route; no conceptual identity change" for r in new_owner_reps)
    pinyin_retained = sum(r.get("before_FB", {}).get("pinyin") == r.get("after_producer_choice", {}).get("pinyin") and bool(r.get("after_producer_choice", {}).get("pinyin")) for r in existing_reps)
    ey_existing = read_tsv(ROOT / "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-03/build/existing-term-field-drafts.tsv")
    ey_new = read_tsv(ROOT / "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-03/build/other-local-owner-drafts.tsv")
    ey_pinyin_fields = sum(bool(r.get("pinyin_after_draft")) for r in ey_existing)
    ey_category_fields = sum(not r.get("category_before") and bool(r.get("category_after_draft")) for r in ey_existing)
    ey_category_retained = sum(bool(r.get("category_before")) and r.get("category_before") == r.get("category_after_draft") for r in ey_existing)
    formal_items = indexed(ROOT / "data/nomenclature/items.tsv", "item_id")
    unchanged_m2 = all(
        r.get("M2_anchor_unchanged") == formal_items.get(r.get("item_id"), {}).get("context_anchor")
        and r.get("M2_kind_unchanged") == formal_items.get(r.get("item_id"), {}).get("kind")
        and r.get("before_FB", {}).get("zh") == r.get("after_producer_choice", {}).get("zh") == formal_items.get(r.get("item_id"), {}).get("zh_form")
        and r.get("before_FB", {}).get("first_source_unit") == r.get("after_producer_choice", {}).get("first_source_unit")
        for r in reps
    )
    add_check("culture: 954 inherited members / 606 unique representation confirmations", unique_members == 954 and len(members) == 954 and rep_unique == 606 and len(reps) == 606, f"members={len(members)} unique={unique_members}; representations={len(reps)} unique={rep_unique}; groups={dict(group_counts)}")
    add_check("culture: M2 Chinese anchor, kind, text, and source unit unchanged in all 606 confirmations", unchanged_m2, f"pinyin_changes={pinyin_delta}; formal M2 rows={len(formal_items)}")
    add_check("culture: 85 new routes + 521 existing TERM rows; 132 fills / 389 inherited categories; 520 pinyin no-ops + 1 reading change", len(new_owner_reps) == 85 and len(existing_reps) == 521 and category_fills == 132 and retained_categories == 389 and new_owner_routes == 85 and pinyin_retained == 520 and pinyin_delta == 1, f"new_routes={new_owner_routes}; existing_terms={len(existing_reps)}; category_fill={category_fills}; category_inherit={retained_categories}; pinyin_same={pinyin_retained}; pinyin_change={pinyin_delta}")
    add_check("culture: inherited EY draft contains exactly 652 field proposals (520 pinyin + 132 categories)", len(ey_existing) == 521 and len(ey_new) == 85 and ey_pinyin_fields == 520 and ey_category_fields == 132 and ey_category_retained == 389, f"existing_draft_rows={len(ey_existing)}; new_owner_rows={len(ey_new)}; pinyin_fields={ey_pinyin_fields}; category_fills={ey_category_fields}; category_retained={ey_category_retained}")

    fnrows = read_jsonl(FN02_DELTA)
    fn_by_item = {r.get("item_id"): r for r in fnrows}
    overlaps = []
    for r in deltas:
        ref = r.get("inherited_delta_input")
        if not ref:
            continue
        fn = fn_by_item.get(r["item_id"])
        if fn is None:
            overlaps.append(r["item_id"] + ":missing FN02 record")
            continue
        p_after = r["after"]
        fn_after = fn["after"]
        common = [k for k in ("english_main", "raw_selected_expression", "conditional_forms", "conditional_limit") if k in p_after]
        if any(p_after[k] != fn_after.get(k) for k in common):
            overlaps.append(r["item_id"] + ":P/FN02 after mismatch")
    add_check("culture: FN02 overlap after values exactly agree for copied fields", len(overlaps) == 0 and sum(bool(r.get("inherited_delta_input")) for r in deltas) == 2, f"overlap_rows=2 mismatches={overlaps}")
    return {"deltas": len(deltas), "representation_confirmations": len(reps), "members": len(members), "groups": dict(group_counts), "existing_TERM_rows": len(existing_reps), "new_local_owner_routes": new_owner_routes, "pinyin_retained": pinyin_retained, "pinyin_changes": pinyin_delta, "category_fills": category_fills, "category_inheritances": retained_categories, "old_EY_draft_fields": ey_pinyin_fields + ey_category_fields}


def verify_species() -> dict:
    d = P["species"]["dir"]
    deltas = read_jsonl(d / "local-field-delta.jsonl")
    lifecycle = read_jsonl(d / "term-lifecycle-dispositions.jsonl")
    source_delta = read_json(d / "source-kind-delta.json")
    enpr = read_json(d / "enpr-adoptions.json")
    terms = indexed(BASE / "termbase/terms.tsv", "term_id")
    entities = indexed(BASE / "termbase/entities.tsv", "entity_id")
    source_rows = indexed(BASE / "research/sources.tsv", "source_id")
    expected_table = {"termbase/terms.tsv": terms, "termbase/entities.tsv": entities}
    before_mismatches = []
    duplicate_ops = []
    seen = set()
    for r in deltas:
        key = (r.get("standard_id"), r.get("field"))
        if key in seen:
            duplicate_ops.append(key)
        seen.add(key)
        table = expected_table.get(r.get("table"))
        row = table.get(r.get("standard_id")) if table else None
        if row is None or row.get(r["field"]) != r.get("before"):
            before_mismatches.append((r.get("item_id"), r.get("field")))
    field_counts = Counter(r.get("field") for r in deltas)
    allowed = {"pinyin", "en_preferred", "description", "definition_or_scope", "notes"}
    add_check("species: 27 unique owner field operations; exact FB before values", len(deltas) == 27 and not duplicate_ops and not before_mismatches, f"fields={dict(field_counts)} before_mismatches={before_mismatches} duplicate_ops={duplicate_ops}")
    add_check("species: deltas do not alter Chinese identity/category/IDs", all(r.get("field") in allowed for r in deltas) and not any(r.get("field") in {"zh", "zh_canonical", "category", "term_id", "entity_id"} for r in deltas), f"fields={dict(field_counts)}")

    owner_rows = read_tsv(d / "owner-representation-confirmations.tsv")
    owner_mismatches = []
    pinyin_overrides = {r.get("standard_id"): r.get("after") for r in deltas if r.get("field") == "pinyin"}
    for r in owner_rows:
        table = terms if r.get("table") == "terms" else entities
        row = table.get(r.get("standard_id"))
        expected_pinyin = pinyin_overrides.get(r.get("standard_id"), None if row is None else row.get("pinyin"))
        if row is None or row.get("category") != r.get("category") or expected_pinyin != r.get("pinyin"):
            owner_mismatches.append((r.get("item_id"), r.get("standard_id")))
    owner_counts = Counter((r.get("table"), r.get("category")) for r in owner_rows)
    add_check("species: 399 distinct representation confirmations match current FB kind/pinyin", len(owner_rows) == 399 and len({r.get("item_id") for r in owner_rows}) == 399 and not owner_mismatches, f"owner_counts={counter_json(owner_counts)} mismatches={owner_mismatches[:10]}")

    life_bad = []
    for r in lifecycle:
        actual = terms.get(r.get("term_id"))
        if actual is None or actual.get("status") != r.get("before") or r.get("before") != "provisional" or r.get("after") != "provisional" or r.get("operation") != "retain-no-op":
            life_bad.append(r.get("term_id"))
    add_check("species: 28 lifecycle entries are actual provisional-to-provisional no-ops", len(lifecycle) == 28 and not life_bad, f"count={len(lifecycle)} mismatches={life_bad}")

    source_actual = source_rows.get(source_delta.get("source_id"))
    source_diffs = [k for k in source_delta.get("before", {}) if source_delta["before"].get(k) != source_delta.get("after", {}).get(k)]
    source_ok = source_actual == source_delta.get("before") and source_diffs == ["source_kind"] and source_delta.get("changed_fields") == ["source_kind"] and source_delta["before"].get("accessed_at") == source_delta["after"].get("accessed_at")
    add_check("species: FGS row has one source_kind-only proposed delta; source/date/limits unchanged", source_ok, f"changed_fields={source_diffs}; access_date={source_delta['after'].get('accessed_at')}")
    roar = terms.get("TERM-1924")
    roar_delta = [r for r in deltas if r.get("standard_id") == "TERM-1924"]
    add_check("species: NOM-003125 keeps TERM-1924 identity/status while proposing only the local roar root", roar is not None and roar.get("status") == "provisional" and len(roar_delta) == 2 and {r.get("field") for r in roar_delta} == {"en_preferred", "notes"}, f"status={None if roar is None else roar.get('status')}; fields={[r.get('field') for r in roar_delta]}")

    src_path = ROOT / enpr["source_path"]
    src_rows = read_tsv(src_path)
    src_by_id = {r.get("precedent_id"): r for r in src_rows}
    enpr_bad = []
    for r in enpr.get("records", []):
        source = src_by_id.get(r.get("precedent_id"))
        if source is None:
            enpr_bad.append((r.get("precedent_id"), "missing source row"))
        else:
            common = set(r) & set(source)
            if any(str(r[k]) != str(source[k]) for k in common):
                enpr_bad.append((r.get("precedent_id"), "source field mismatch"))
    types = Counter((r.get("evidence_type"), r.get("status")) for r in enpr.get("records", []))
    negative_controls = [r for r in enpr.get("records", []) if r.get("english_form") == "kalpa"]
    add_check("species: 21 ENPR records match source rows and retain bounded dispositions", len(enpr.get("records", [])) == 21 and len({r.get("precedent_id") for r in enpr.get("records", [])}) == 21 and not enpr_bad and len(negative_controls) == 5 and all(r.get("status") == "excluded" for r in negative_controls), f"records={len(enpr.get('records', []))} types={counter_json(types)} mismatches={enpr_bad[:10]}")
    return {"deltas": len(deltas), "field_counts": dict(field_counts), "representation_confirmations": len(owner_rows), "lifecycle_noops": len(lifecycle), "FGS_changed_fields": source_diffs, "ENPR_records": len(enpr.get("records", [])), "ENPR_types": counter_json(types)}


def verify_places() -> dict:
    d = P["places"]["dir"]
    deltas = read_jsonl(d / "localized-after-delta.jsonl")
    owners = read_jsonl(d / "owner-confirmations.jsonl")
    members = read_jsonl(d / "member-inheritance.jsonl")
    selection_rows = read_tsv(BASE / "nomenclature/english-main-selections.tsv")
    terms = indexed(BASE / "termbase/terms.tsv", "term_id")
    entities = indexed(BASE / "termbase/entities.tsv", "entity_id")
    fn_rows = read_jsonl(FN02_DELTA)
    fn_by_item = {r.get("item_id"): r for r in fn_rows}
    fn_raw_lines = FN02_DELTA.read_bytes().splitlines()
    before_bad, owner_bad, fn_bad = [], [], []
    for r in deltas:
        c = r["fb_carrier"]
        selection = find_unique(selection_rows, {"item_id": c["key"]["item_id"], "rendering_id": c["key"].get("rendering_id", "")})
        if selection is None or any(selection.get(k) != v for k, v in r.get("before", {}).items() if k in selection):
            before_bad.append(r["item_id"])
        oc = r.get("owner_carrier") or {}
        if oc:
            table = terms if oc.get("path", "").endswith("terms.tsv") else entities
            owner_row = table.get(oc.get("key"))
            if owner_row is None or owner_row.get(oc.get("field")) != oc.get("before"):
                owner_bad.append(r["item_id"])
        if r.get("decision_kind") == "exact-inheritance-of-adjudicated-FN02-after":
            record = fn_by_item.get(r["item_id"])
            ref = r.get("fn02_input") or {}
            embedded = ref.get("record")
            n = ref.get("line_1_based", 0)
            line_ok = 1 <= n <= len(fn_raw_lines) and sha(fn_raw_lines[n - 1]) == str(ref.get("line_sha256", "")).upper() and json.loads(fn_raw_lines[n - 1]) == record
            if record is None or embedded != record or not line_ok:
                fn_bad.append(r["item_id"] + ":FN02 record mismatch")
            elif any(r["after"].get(k) != record.get("after", {}).get(k) for k in ("english_main", "raw_selected_expression", "conditional_forms", "conditional_limit")):
                fn_bad.append(r["item_id"] + ":after mismatch")
    kind_counts = Counter(r.get("decision_kind") for r in deltas)
    add_check("places: 15 exact FB selection and owner before carriers", len(deltas) == 15 and not before_bad and not owner_bad, f"selection_before_mismatches={before_bad}; owner_before_mismatches={owner_bad}")
    add_check("places: 11 FN02 afters exactly inherited; four new heads are separately marked", kind_counts.get("exact-inheritance-of-adjudicated-FN02-after") == 11 and kind_counts.get("new-representative-headword-with-inherited-constructions") == 4 and not fn_bad, f"kinds={dict(kind_counts)} FN02_mismatches={fn_bad}")
    expected_heads = {
        "NOM-000175": ("sea of blood", {"a sea of blood", "the sea of blood"}),
        "NOM-001327": ("Flamevein Peak", {"Flamevein Peak", "Mount Flamevein"}),
        "NOM-003296": ("the state of Wu", {"the state of Wu", "Wu"}),
        "NOM-003297": ("the state of Sun", {"the state of Sun", "Sun"}),
    }
    new_head_bad = []
    for item, (head, forms) in expected_heads.items():
        r = next((x for x in deltas if x["item_id"] == item), None)
        actual_forms = {x.get("form") for x in (r or {}).get("after", {}).get("conditional_forms", [])}
        if r is None or r["after"].get("english_main") != head or actual_forms != forms or not r["after"].get("conditional_limit"):
            new_head_bad.append(item)
    member_counts = Counter(r.get("package") for r in members)
    add_check("places: four new main heads carry distinct actual conditions and local limits", not new_head_bad, f"mismatches={new_head_bad}")
    add_check("places: 644 inherited members, six package counts, no duplicate item IDs", len(members) == 644 and len({r.get("item_id") for r in members}) == 644, f"packages={dict(member_counts)}")
    owner_bad = []
    for r in owners:
        std = r.get("fb_standard_owner_id_unchanged")
        table = terms if r.get("carrier_table") == "terms" else entities
        actual = table.get(std)
        if not std or actual is None or actual != r.get("before"):
            owner_bad.append(r.get("item_id"))
    add_check("places: 326 owner before records match FB; Chinese/category/pinyin and IDs are carrier-preserved", len(owners) == 326 and len({r.get("item_id") for r in owners}) == 326 and not owner_bad, f"owner_mismatches={owner_bad[:10]}")

    green = {}
    for item in ("NOM-001335", "NOM-003126"):
        r = next((x for x in selection_rows if x.get("item_id") == item), None)
        green[item] = None if r is None else r.get("english_main")
    green_ok = green == {"NOM-001335": "Green Demon Province", "NOM-003126": "the Temple of the Green Demon Scorpion"} and not any(r.get("item_id") in green for r in deltas)
    add_check("places: local Green Demon place/interface rows remain unchanged", green_ok, f"FB={green}; changed_rows={[r['item_id'] for r in deltas if r['item_id'] in green]}")
    seven = [r for r in members if r.get("package") == "0078"]
    no_0078_changes = not any(r.get("item_id") in {x.get("item_id") for x in seven} for r in deltas)
    add_check("places: 0078 18-member inherited scope retained without local delta", len(seven) == 18 and no_0078_changes, f"members={len(seven)} changed={[r['item_id'] for r in deltas if r.get('item_id') in {x.get('item_id') for x in seven}]}")
    return {"deltas": len(deltas), "inherited_FN02": kind_counts.get("exact-inheritance-of-adjudicated-FN02-after", 0), "new_heads": kind_counts.get("new-representative-headword-with-inherited-constructions", 0), "owner_confirmations": len(owners), "members": len(members), "package_counts": dict(member_counts), "green_demon_current_values": green, "0078_scope_rows": len(seven)}


def verify_names_titles() -> dict:
    d = P["names_titles"]["dir"]
    deltas = read_jsonl(d / "field-deltas.jsonl")
    constructions = read_jsonl(d / "selection-constructions.jsonl")
    owner_preps = read_jsonl(d / "owner-representation-preparation.jsonl")
    repairs = read_jsonl(d / "organization-description-repairs.jsonl")
    inheritance = read_tsv(d / "scope-inheritance-index.tsv")
    retired = read_json(d / "retired-owner-delta.json")
    decisions = read_json(d / "producer-decisions.json")
    terms = indexed(BASE / "termbase/terms.tsv", "term_id")
    entities = indexed(BASE / "termbase/entities.tsv", "entity_id")
    selections = read_tsv(BASE / "nomenclature/english-main-selections.tsv")
    item_rows = indexed(ROOT / "data/nomenclature/items.tsv", "item_id")

    before_bad, delta_dups = [], []
    seen_delta = set()
    for r in deltas:
        key = (r.get("local_owner_key"), r.get("field"))
        if key in seen_delta:
            delta_dups.append(key)
        seen_delta.add(key)
        binding = r.get("candidate_binding_hint", "")
        if binding:
            table = terms if r.get("table") == "terms" else entities
            row = table.get(binding)
            if row is None or row.get(r["field"]) != r.get("before"):
                before_bad.append((r.get("item_id"), r.get("field"), binding))
    field_counts = Counter(r.get("field") for r in deltas)
    add_check("names/titles: 104 unique field deltas; bound before values match FB", len(deltas) == 104 and not delta_dups and not before_bad, f"fields={dict(field_counts)} mismatches={before_bad[:12]} duplicate_ops={len(delta_dups)}")

    owners_by_key = {r.get("local_owner_key"): r for r in owner_preps}
    unbound_bad = []
    for r in deltas:
        if r.get("candidate_binding_hint"):
            continue
        local = owners_by_key.get(r.get("local_owner_key"))
        proposed = (local or {}).get("proposed_fields", {})
        if local is not None and r.get("field") in proposed and proposed.get(r["field"]) != r.get("after"):
            unbound_bad.append((r.get("item_id"), r.get("field")))
    add_check("names/titles: unassigned-owner deltas agree with the same local owner proposal", not unbound_bad, f"mismatches={unbound_bad[:10]}")

    construction_bad = []
    for r in constructions:
        key = {"item_id": r.get("item_id"), "rendering_id": r.get("candidate_rendering_hint", "")}
        row = find_unique(selections, key)
        if row is None or any(row.get(k) != v for k, v in r.get("before", {}).items()):
            construction_bad.append(r.get("item_id") + ":before")
        after = r.get("after", {})
        try:
            parsed = json.loads(after.get("conditional_constructions", "") or "[]")
        except json.JSONDecodeError:
            parsed = None
        if parsed != r.get("conditional_forms") or not after.get("conditional_limit"):
            construction_bad.append(r.get("item_id") + ":conditions")
    add_check("names/titles: 15 main/condition records map to exact FB before and stored conditions", len(constructions) == 15 and not construction_bad, f"mismatches={construction_bad}")

    repair_bad = []
    delta_by_item_field = {(r.get("item_id"), r.get("field")): r for r in deltas}
    for r in repairs:
        delta = delta_by_item_field.get((r.get("item_id"), "description"))
        source_item = item_rows.get(r.get("item_id"))
        if delta is None or delta.get("before") != r.get("before") or delta.get("after") != r.get("after"):
            repair_bad.append(r.get("item_id") + ":delta")
        if source_item is None or source_item.get("notes") != r.get("after"):
            repair_bad.append(r.get("item_id") + ":M2 notes source")
    add_check("names/titles: 70 description repairs exactly match M2 notes and field delta", len(repairs) == 70 and not repair_bad, f"mismatches={repair_bad[:12]}")

    old_owner = entities.get("ENT-0348")
    changed = [k for k in retired.get("before", {}) if retired["before"].get(k) != retired.get("after", {}).get(k)]
    ret_ok = old_owner == retired.get("before") and changed == ["first_source_unit", "notes"] and retired.get("changed_fields") == changed and all(retired["before"].get(k) == retired["after"].get(k) for k in retired["before"] if k not in changed)
    add_check("names/titles: ENT-0348 exact before; only first_source_unit and notes proposed", ret_ok, f"changed_fields={changed}")

    scope_counts = Counter(r.get("package") for r in inheritance)
    owner_keys = {r.get("local_owner_key") for r in owner_preps}
    owner_unique = len(owner_keys) == 426 and len({r.get("item_id") for r in owner_preps}) == 426
    add_check("names/titles: 426 unique owner proposals and 1,070 inherited members", owner_unique and len(inheritance) == 1070 and len({r.get("item_id") for r in inheritance}) == 1070, f"owners={len(owner_preps)} members={len(inheritance)} packages={dict(scope_counts)}")

    row929 = terms.get("TERM-0503")
    d929 = [r for r in deltas if r.get("item_id") == "NOM-000929" and r.get("candidate_binding_hint") == "TERM-0503"]
    reuse_ok = row929 is not None and row929.get("category") == "species" and row929.get("en_preferred") == "Mosquito-Beast King" and {(r.get("field"), r.get("after")) for r in d929} >= {("category", "power-title"), ("en_preferred", "mosquito-beast king")}
    add_check("names/titles: NOM-000929 explicitly reuses existing TERM-0503; no new ID", reuse_ok, f"candidate_before={{'category': {None if row929 is None else row929.get('category')!r}, 'en_preferred': {None if row929 is None else row929.get('en_preferred')!r}}}; delta_fields={[r.get('field') for r in d929]}")

    named = [r for r in deltas if r.get("item_id") in {"NOM-001934", "NOM-002134", "NOM-002989"} and r.get("field") == "category"]
    named_ok = len(named) == 3 and all(r.get("after") == "named-individual" and not r.get("candidate_binding_hint") for r in named)
    add_check("names/titles: three individual-name records use unallocated named-individual proposals", named_ok, f"records={len(named)}")

    interface_ids = {"NOM-001340", "NOM-002150", "NOM-003202", "NOM-003336"}
    interface_rows = {r.get("item_id"): r for r in constructions if r.get("item_id") in interface_ids}
    interface_heads = {
        "NOM-001340": "Green Demon emissary",
        "NOM-002150": "Red Butterfly's master",
        "NOM-003202": "Sacred Lady of the Way of Heaven's Gate",
        "NOM-003336": "priest",
    }
    interface_bad = [i for i, head in interface_heads.items() if i not in interface_rows or interface_rows[i].get("after", {}).get("english_main") != head or not interface_rows[i].get("after", {}).get("conditional_limit")]
    add_check("names/titles: four new cross-package roots remain explicit P proposals with conditions", not interface_bad, f"mismatches={interface_bad}")
    return {"owner_proposals": len(owner_preps), "field_deltas": len(deltas), "field_counts": dict(field_counts), "constructions": len(constructions), "description_repairs": len(repairs), "members": len(inheritance), "package_counts": dict(scope_counts), "retired_owner_changed_fields": changed, "term_0503_reuse": reuse_ok, "named_individual_records": len(named), "cross_package_interfaces": len(interface_rows)}


def main() -> None:
    lock_summary = register_parent_locks()
    # Fixed cross-package baselines are read-only and already included in the relevant P input locks.
    for rel in [
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/output-locks.json",
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/nomenclature/english-main-selections.tsv",
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/nomenclature/rendering-candidates.tsv",
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/termbase/terms.tsv",
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/termbase/entities.tsv",
        "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/research/sources.tsv",
        "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/localized-after-delta.jsonl",
        "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification/REPORT.md",
        "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification/locks.json",
        "data/nomenclature/items.tsv",
    ]:
        record_file(ROOT / rel, "fixed FB/FN02 or formal M2 comparison source")
    results = {
        "culture_techniques": verify_culture(),
        "species_artifacts": verify_species(),
        "places_materials": verify_places(),
        "names_titles": verify_names_titles(),
    }
    failed = [c for c in checks if not c["passed"]]
    payload = {
        "schema": "m3-final-independent-channel-mechanical-checks/v1",
        "canonical_task_path": "/root/m3_final_independent_channel",
        "date": "2026-10-13",
        "status": "mechanical-only; no literary C/A, candidate confirmation, acceptance, formal receipt, or whole-stage QA",
        "lock_summary": lock_summary,
        "package_results": results,
        "checks": checks,
        "failed_check_count": len(failed),
        "failed_checks": failed,
        "scope_boundary": "No access to the running combination outlet job-01. The only candidate base read is the fixed FB job-01 snapshot; FN02 is the completed job-02 output.",
    }
    (OUT / "mechanical-checks.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    input_lock = {
        "schema": "m3-independent-channel-input-lock/v1",
        "canonical_task_path": "/root/m3_final_independent_channel",
        "status": "exact bytes inspected; hash equality is mechanical evidence only",
        "files": [dict(path=path, **meta) for path, meta in sorted(locked_inputs.items())],
    }
    (OUT / "input-locks.json").write_text(json.dumps(input_lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_paths = [OUT / "verify_locked_inputs.py", OUT / "mechanical-checks.json", OUT / "input-locks.json", OUT / "REPORT.md"]
    out_files = []
    for path in output_paths:
        if path.exists():
            data = path.read_bytes()
            out_files.append({"path": str(path.relative_to(ROOT)), "sha256": sha(data), "bytes": len(data)})
    output_lock = {
        "schema": "m3-independent-channel-output-lock/v1",
        "canonical_task_path": "/root/m3_final_independent_channel",
        "status": "independent mechanical report only; not acceptance",
        "files": out_files,
        "self_hash": "Excluded; verify the listed report, inputs, and generator independently.",
    }
    (OUT / "output-locks.json").write_text(json.dumps(output_lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"failed_checks": len(failed), "results": results, "output_lock_files": len(out_files)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
