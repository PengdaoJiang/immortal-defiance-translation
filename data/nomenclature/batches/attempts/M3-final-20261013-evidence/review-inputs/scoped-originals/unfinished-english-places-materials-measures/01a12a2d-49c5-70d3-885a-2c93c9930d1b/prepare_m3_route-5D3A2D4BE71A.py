from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
JOB = Path(__file__).resolve().parents[1]
ED = ROOT / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"
BASE = ED / "candidate"
OUT = JOB / "build/candidate-delivery"
THREAD_ID = "01a12a2d-49c5-70d3-885a-2c93c9930d1b"
PACKAGES = {"places", "materials", "formations", "measures", "wanglin", "0078"}
EXPECTED = {"places": 369, "materials": 146, "formations": 78, "measures": 18, "wanglin": 15, "0078": 18}
EXPECTED_GAPS = {"places": 305, "materials": 118, "formations": 68, "measures": 10, "wanglin": 8, "0078": 0}
LOCKED_ED = {
    "handoff.md": "894274D28EA482D7E913612A67C625B6E81847A75F97CC269A033915B9F077B9",
    "candidate/materialization/m3-materialization-manifest.json": "059E932C53F1F4C5F43774BFA235548605A26CF9B7401DA0DAFEB4A98E55AB79",
    "candidate/nomenclature/english-selection-projection.tsv": "F8F680D8C9FB65E39BD5D89375E04FF237600A9524007A3FF7A505014B7776D5",
    "candidate/materialization/rendering-linkage-gaps.tsv": "FC4FEFFE381AA965991FB3183C14D39777FDF8AC941B192836A6AF69BFAA0165",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_tsv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def write_tsv(path: Path, rows, fields=None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def apply_exact_text(text: str, old: str, new: str, count: int, locator: str) -> str:
    found = text.count(old)
    if found != count:
        raise ValueError(f"exact text occurrence mismatch at {locator}: {found} != {count}")
    return text.replace(old, new, count)


def apply_locked_line_text(current_text: str, base_text: str, selector: dict, old: str, new: str, locator: str) -> str:
    current_lines = current_text.splitlines(keepends=True)
    base_lines = base_text.splitlines(keepends=True)
    line_index = selector["line_1_based"] - 1
    if not 0 <= line_index < len(current_lines) or line_index >= len(base_lines):
        raise ValueError(f"locked line selector out of range: {locator}")
    base_core = base_lines[line_index].rstrip("\r\n")
    if sha_bytes(base_core.encode("utf-8")) != selector["line_sha256_utf8_without_eol"]:
        raise ValueError(f"locked line hash mismatch: {locator}")
    if selector.get("exact_fragment") and selector["exact_fragment"] not in base_core:
        raise ValueError(f"locked selector fragment absent from base line: {locator}")
    current_line = current_lines[line_index]
    eol = "\r\n" if current_line.endswith("\r\n") else "\n" if current_line.endswith("\n") else ""
    core = current_line[:-len(eol)] if eol else current_line
    if core.count(old) != 1:
        raise ValueError(f"locked line old span mismatch at {locator}: {core.count(old)}")
    current_lines[line_index] = core.replace(old, new, 1) + eol
    return "".join(current_lines)


INPUT_HASHES: dict[str, str] = {}
OUTPUT_HASHES: dict[str, str] = {}


def register_input(path: Path, label: str | None = None) -> str:
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = sha_file(path)
    key = label or path.resolve().relative_to(ROOT.resolve()).as_posix()
    prior = INPUT_HASHES.setdefault(key, digest)
    if prior != digest:
        raise ValueError(f"input changed during preparation: {key}")
    return digest


def copy_input(source: Path, destination: Path, source_label: str | None = None) -> dict:
    digest = register_input(source, source_label)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    if sha_file(destination) != digest:
        raise IOError(f"copy hash mismatch: {source}")
    return {
        "source": source_label or source.resolve().relative_to(ROOT.resolve()).as_posix(),
        "sha256": digest,
        "copy": destination.relative_to(OUT).as_posix(),
    }


def write_output(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    OUTPUT_HASHES[path.relative_to(OUT).as_posix()] = sha_file(path)


def root_path(source_ref: str) -> Path:
    return ROOT / Path(source_ref.replace("/", "\\"))


# This job's candidate bundle remains an unsubmitted draft until the host handoff.
# Re-running refreshes only this job-owned bundle and regenerates all of its locks.
OUT.mkdir(parents=True, exist_ok=True)

# Confirm the frozen handoff base before reading or deriving any candidate values.
for rel, expected_hash in LOCKED_ED.items():
    actual = sha_file(ED / rel)
    if actual != expected_hash:
        raise ValueError(f"ED03 lock mismatch {rel}: {actual} != {expected_hash}")

selection = read_tsv(BASE / "nomenclature/english-selection-projection.tsv")
gaps = read_tsv(BASE / "materialization/rendering-linkage-gaps.tsv")
linkage = read_tsv(BASE / "materialization/rendering-linkage.tsv")
all_renderings = read_tsv(BASE / "nomenclature/rendering-candidates.tsv")
all_precedents = read_tsv(BASE / "nomenclature/english-precedents.tsv")
all_items = read_tsv(BASE / "nomenclature/items.tsv")
all_forms = read_tsv(BASE / "nomenclature/forms.tsv")
all_entities = read_tsv(BASE / "termbase/entities.tsv")
all_terms = read_tsv(BASE / "termbase/terms.tsv")
use_index = read_tsv(BASE / "materialization/effective-use-source-index.tsv")
places_form_a_path = ROOT / "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/item-form-adjudication.tsv"
places_form_a_rows = {r["id"]: r for r in read_tsv(places_form_a_path)}
register_input(places_form_a_path)
places_delta_path = ROOT / "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/delta-adjudications.json"
places_delta = read_json(places_delta_path)
register_input(places_delta_path)
places_text_ops = defaultdict(list)
for _op in places_delta["operations"]:
    _po = _op["reviewed_P_operation"]
    if not _po["path"].endswith(".json"):
        places_text_ops[_po["path"]].append(_op)
places_effective_texts = {}
for _path, _ops in places_text_ops.items():
    _source = root_path(_path)
    _bytes = _source.read_bytes()
    _digest = sha_bytes(_bytes)
    if any(x["reviewed_P_operation"]["file_sha256"] != _digest for x in _ops):
        raise ValueError(f"places exact P source hash mismatch: {_path}")
    _base_text = _bytes.decode("utf-8-sig")
    _text = _base_text
    for _op in _ops:
        _po = _op["reviewed_P_operation"]
        _text = apply_locked_line_text(_text, _base_text, _po["selector"], _po["old"], _po["new"], f"places {_op['operation_index_0_based']} {_path}")
    places_effective_texts[_path] = _text

selection_by_id = {r["item_id"]: r for r in selection}
items_by_id = {r["item_id"]: r for r in all_items}
use_by_id = {r["item_id"]: r for r in use_index}
entities_by_id = {r["entity_id"]: r for r in all_entities}
terms_by_id = {r["term_id"]: r for r in all_terms}
gaps_by_id = {r["item_id"]: r for r in gaps}
route_rows = [r for r in selection if r["package"] in PACKAGES]
route_ids = {r["item_id"] for r in route_rows}
route_gaps = [gaps_by_id[i] for i in route_ids if i in gaps_by_id]
gap_counts = Counter(selection_by_id[r["item_id"]]["package"] for r in route_gaps)
selection_counts = Counter(r["package"] for r in route_rows)
if dict(selection_counts) != EXPECTED:
    raise ValueError(f"route selection counts changed: {dict(selection_counts)}")
expected_nonzero_gaps = {k: v for k, v in EXPECTED_GAPS.items() if v}
if dict(gap_counts) != expected_nonzero_gaps:
    raise ValueError(f"route gap counts changed: {dict(gap_counts)}")
if len(route_rows) != 644 or len(route_gaps) != 509:
    raise ValueError(f"route totals changed: selections={len(route_rows)}, gaps={len(route_gaps)}")

# Preserve the exact selection record and its locked P source line for every unfinished item.
renderings_by_item = defaultdict(list)
for r in all_renderings:
    renderings_by_item[r["item_id"]].append(r)
precedents_by_item = defaultdict(list)
for r in all_precedents:
    precedents_by_item[r["item_id"]].append(r)

rendering_additions = []
precedent_rows = []
selection_copies = {}
for gap in sorted(route_gaps, key=lambda x: x["item_id"]):
    chosen = selection_by_id[gap["item_id"]]
    src = root_path(chosen["source_path"])
    source_hash = register_input(src)
    if source_hash != chosen["source_sha256"]:
        raise ValueError(f"selected P source hash mismatch: {chosen['source_locator']}")
    lines = src.read_text(encoding="utf-8-sig").splitlines()
    selection_locator = chosen["source_locator"]
    a_item_record = places_form_a_rows.get(chosen["item_id"]) if chosen["package"] == "places" else None
    if chosen["source_line"].isdigit():
        p_source_ref = chosen["source_path"]
        line_no = int(chosen["source_line"])
    elif chosen["package"] == "places" and (
        chosen["source_line"].startswith("inherited-selection:")
        or chosen["source_path"].endswith("M3-places-20261011-delegated-final/adjudication.md")
    ):
        a_item_record = places_form_a_rows.get(chosen["item_id"])
        if not a_item_record:
            raise ValueError(f"inherited places selection has no exact A row: {chosen['item_id']}")
        match = re.search(r"\(./(.+):(\d+)\)", a_item_record["P_location_locked"])
        if not match:
            raise ValueError(f"locked P location is not a resolvable local file/line: {a_item_record['P_location_locked']}")
        p_source_ref = match.group(1).replace("\\", "/")
        line_no = int(match.group(2))
    else:
        raise ValueError(f"unresolved nonnumeric selection locator: {chosen['source_locator']}")
    p_source = root_path(p_source_ref)
    p_hash = register_input(p_source)
    p_lines = places_effective_texts.get(p_source_ref, p_source.read_text(encoding="utf-8-sig")).splitlines()
    if not 1 <= line_no <= len(p_lines):
        raise ValueError(f"selected P line out of range: {chosen['source_locator']}")
    p_record = p_lines[line_no - 1]
    if p_record.startswith("### NOM-"):
        end = next((i for i in range(line_no, len(p_lines)) if p_lines[i].startswith("### NOM-") or p_lines[i].startswith("## ")), len(p_lines))
        p_record = "\n".join(p_lines[line_no - 1:end]).strip()
    key = chosen["source_path"]
    if key not in selection_copies:
        rel_name = f"evidence/selection/{sha_bytes(key.encode('utf-8'))[:12]}-{src.name}"
        selection_copies[key] = copy_input(src, OUT / rel_name)
    english_after = chosen["english_main"]
    local_a_rendering_override = None
    if chosen["item_id"] == "NOM-001390":
        phrase = re.search(r"1390完整说明形选 \*\*(.+?)\*\*", p_record)
        if not phrase:
            raise ValueError("places A successor does not expose the 1390 complete selected form")
        english_after = phrase.group(1)
        local_a_rendering_override = {
            "before_ED03_projection": chosen["english_main"],
            "after_A": english_after,
            "A_delta_operation_indexes": [0, 3],
            "A_locator": "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/delta-adjudications.json",
            "A_sha256": sha_file(places_delta_path),
            "status": "apply exact current A successor; do not retain the superseded Nirvana/Celestial-Worthies projection",
        }
    exact_p_match = english_after.casefold() in p_record.casefold()
    projection_mismatch = None if exact_p_match else {
        "ED03_selected_english": english_after,
        "locked_P_record": p_record,
        "A_disposition": a_item_record,
        "status": "retain both exact values and route the field to root for local reconciliation; no mechanical re-selection",
    }
    prior_rows = [r for r in renderings_by_item[chosen["item_id"]] if r["english_form"] == english_after]
    p_copy_ref = f"evidence/places/producer-source/{sha_bytes(p_source_ref.encode('utf-8'))[:12]}-{p_source.name}"
    if p_source_ref not in places_text_ops:
        copy_input(p_source, OUT / p_copy_ref, p_source_ref)
    elif p_source_ref in places_text_ops:
        p_copy_ref = f"candidate/effective-use-after/places/sources/{sha_bytes(p_source_ref.encode('utf-8'))[:12]}-{p_source.name}"
    local_ref = f"local:{chosen['package']}:{chosen['item_id']}"
    a = use_by_id[chosen["item_id"]]
    a_path = root_path(a["effective_A_path"])
    if register_input(a_path) != a["effective_A_sha256"]:
        raise ValueError(f"effective A hash mismatch for {chosen['item_id']}: {a['effective_A_path']}")
    rendering_additions.append({
        "local_rendering_ref": local_ref,
        "formal_rendering_id": None,
        "package": chosen["package"],
        "item_id": chosen["item_id"],
        "english_form": english_after,
        "ED03_english_main_before_local_A": chosen["english_main"] if english_after != chosen["english_main"] else None,
        "local_A_rendering_override": local_a_rendering_override,
        "selected_value_exactly_present_in_locked_P_record": exact_p_match,
        "projection_mismatch_for_root": projection_mismatch,
        "linkage_gap_status": gap["linkage_status"],
        "expression_handling": "retain the exact selected expression, including slash-linked or conditional alternatives; no mechanical split or unconditional canonicalization" if "/" in english_after else "single selected string copied exactly",
        "producer_record_verbatim": p_record,
        "producer_source": {"path": p_source_ref, "line": line_no, "sha256": p_hash, "locator": f"{p_source_ref}:{line_no}", "effective_copy": p_copy_ref},
        "selection_projection_source": {"path": chosen["source_path"], "source_line": chosen["source_line"], "sha256": source_hash, "locator": selection_locator},
        "places_A_item_disposition": a_item_record,
        "effective_adjudicator": {"id": a["effective_A_id"], "path": a["effective_A_path"], "sha256": a["effective_A_sha256"]},
        "prior_same_form_rendering_rows": prior_rows,
        "existing_item_precedent_ids": [p["precedent_id"] for p in precedents_by_item.get(chosen["item_id"], [])],
        "exact_selected_form_precedent_ids": [p["precedent_id"] for p in precedents_by_item.get(chosen["item_id"], []) if p["english_form"] == english_after],
        "existing_item_precedent_state": "existing item-bound ENPR rows linked below" if precedents_by_item.get(chosen["item_id"]) else "no existing ENPR row for this item; no new external research is within this preparation task",
        "field_policy": "No strategy, register, etymology, owner, or review prose is inferred from the English string. The locked P record and effective A provide the exact literary evidence; any standard-schema field not stated there remains for the final assembler to resolve from that evidence.",
        "candidate_status": "mechanically prepared; root reconciliation required for the exact P/ED value mismatch" if projection_mismatch else "mechanically prepared; not accepted",
    })
    for precedent in precedents_by_item.get(chosen["item_id"], []):
        precedent_rows.append({
            "local_rendering_ref": local_ref,
            "item_id": chosen["item_id"],
            "precedent_id": precedent["precedent_id"],
            "english_form": precedent["english_form"],
            "domain": precedent["domain"],
            "source_id": precedent["source_id"],
            "locator": precedent["locator"],
            "evidence_type": precedent["evidence_type"],
            "status": precedent["status"],
            "sense_scope": precedent["sense_scope"],
            "cultural_assumptions": precedent["cultural_assumptions"],
            "strengths": precedent["strengths"],
            "risks": precedent["risks"],
            "notes": precedent["notes"],
            "matches_current_after_english_form": precedent["english_form"] == english_after,
            "association_scope": "exact selected English form" if precedent["english_form"] == english_after else "same item only; does not establish adoption or correspondence to the current selected form",
            "relation_limit": "Existing item-bound precedent copied as evidence only; no new ENPR ID and no assertion that the selected rendering is externally attested.",
        })

write_jsonl(OUT / "candidate/rendering-additions.local.jsonl", rendering_additions)
write_tsv(OUT / "candidate/precedent-associations.tsv", precedent_rows)
projection_mismatches = [r for r in rendering_additions if r["projection_mismatch_for_root"]]
write_jsonl(OUT / "candidate/projection-mismatches-for-root.jsonl", projection_mismatches)
if [r["item_id"] for r in projection_mismatches] != ["NOM-003126"]:
    raise ValueError(f"unexpected selected-value/P-record mismatch set: {[r['item_id'] for r in projection_mismatches]}")

# Carry the exact 0079 title-head dependency exposed by the places A; do not edit that package.
title_item = "NOM-001389"
title_selection = selection_by_id[title_item]
title_link = next(r for r in linkage if r["item_id"] == title_item)
title_candidate = next(r for r in all_renderings if r["rendering_id"] == title_link["rendering_id"])
retained_title_fields = places_delta["retained_BX_actual_fields"]
head_field = next(x for x in retained_title_fields if x["exact_P_field"]["value"].get("selector", {}).get("json_pointer") == "/producer_choice")
title_head_before = head_field["exact_P_field"]["value"]["old"]
title_head_after = head_field["exact_P_field"]["value"]["new"]
if title_head_before != title_selection["english_main"] or title_head_after != "Heavenly Venerable’s Nie Trials":
    raise ValueError("0079 title head interface changed or no longer matches the exact places A delta")
title_source = root_path(title_selection["source_path"])
title_source_digest = register_input(title_source)
if title_source_digest != title_selection["source_sha256"]:
    raise ValueError("0079 selection projection source hash mismatch")
copy_input(title_source, OUT / f"evidence/0079-interface/{title_source.name}", title_selection["source_path"])
cross_package_interface = {
    "local_interface_ref": "interface:places:NOM-001389",
    "owner_package": title_selection["package"],
    "item_id": title_item,
    "ED03_selection": title_selection,
    "ED03_linkage": title_link,
    "ED03_linked_candidate_row": title_candidate,
    "current_BX_retained_P_A_fields": retained_title_fields,
    "exact_head_transition": {"old": title_head_before, "after_A": title_head_after},
    "places_1390_dependent_form": next(x["english_form"] for x in rendering_additions if x["item_id"] == "NOM-001390"),
    "A_disposition": head_field["A_disposition"],
    "A_source": {"path": "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/delta-adjudications.json", "sha256": sha_file(places_delta_path)},
    "action_for_root": "carry the already adjudicated BX old-to-new head interface into the 0079 final projection and reconcile its linked proposed REND row; no new literary selection or edit to 0079 was made in this job",
}
write_jsonl(OUT / "candidate/cross-package-interfaces-for-root.jsonl", [cross_package_interface])

# Existing exact rendering rows stay linked as-is; they are not emitted again.
inherited_links = [
    r for r in linkage
    if r["item_id"] in route_ids and r["linkage_status"] in {"exact-form-single-row", "exact-explicit-package-rendering-id"}
]
write_tsv(OUT / "candidate/inherited-rendering-links.tsv", inherited_links)
if len(inherited_links) != 135:
    raise ValueError(f"expected 135 inherited exact links, got {len(inherited_links)}")

# Owner projection references existing ENT/TERM rows without changing either source table.
owner_projection = []
for chosen in sorted(route_rows, key=lambda x: x["item_id"]):
    item = items_by_id[chosen["item_id"]]
    owner_id = item["canonical_owner_id"]
    record = entities_by_id.get(owner_id) if owner_id.startswith("ENT-") else terms_by_id.get(owner_id) if owner_id.startswith("TERM-") else None
    owner_projection.append({
        "package": chosen["package"],
        "item_id": chosen["item_id"],
        "zh_form": item["zh_form"],
        "canonical_owner_id": owner_id,
        "owner_table": "entities.tsv" if owner_id.startswith("ENT-") else "terms.tsv" if owner_id.startswith("TERM-") else None,
        "owner_record": record,
        "owner_resolution": "exact existing row" if record else "no canonical owner recorded" if not owner_id else "owner ID unresolved in current candidate tables",
    })
write_jsonl(OUT / "candidate/item-owner-projection.jsonl", owner_projection)

# Existing forms and their accepted A coverage are attached unchanged; no FORM IDs are assigned.
scoped_forms = [r for r in all_forms if r["item_id"] in route_ids]
write_tsv(OUT / "candidate/forms-after.tsv", scoped_forms)
places_form_a = ROOT / "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/item-form-adjudication.tsv"
places_form_copy = copy_input(places_form_a, OUT / "evidence/places/item-form-adjudication.tsv")


def copy_root_file(rel: str, out_rel: str | None = None) -> Path:
    source = root_path(rel)
    destination = OUT / (out_rel or f"evidence/source-files/{sha_bytes(rel.encode('utf-8'))[:12]}-{source.name}")
    copy_input(source, destination, rel)
    return source


# Evidence bundle: the effective A artifacts and the P/C payloads they cite.
EVIDENCE_FILES = {
    "places": [
        "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md",
        "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/delta-adjudications.json",
        "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/use-adjudication-index.tsv",
        "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/use-adjudications.json",
        "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/additional-adjudication.tsv",
        "build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02/use-review.md",
        "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/use-review.md",
        "build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01/use-review.md",
        "build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01/producer.md",
        "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/producer.md",
    ],
    "materials": [
        "data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-choices.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-usage.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-complete/counter-review.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-complete/counter-item-opinions.tsv",
        "data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/adjudication.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/precise-delta.json",
        "data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/counter-review.md",
        "data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/producer.md",
        "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/usage-map.md",
        "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/item-use-index.tsv",
    ],
    "formations": [
        "data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md",
        "data/nomenclature/batches/attempts/M3-formations-20261007-local-final/adjudication.md",
        "data/nomenclature/batches/attempts/M3-formations-20261007-local-final/precise-delta.json",
        "data/nomenclature/batches/attempts/M3-formations-20261007-local-final/local-use-decisions.tsv",
        "data/nomenclature/batches/attempts/M3-formations-20261007-local-final/counter-review.md",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-renderings.tsv",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-forms.tsv",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-decisions.md",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-handoff.md",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/surface-uses.jsonl",
        "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/use-trace.jsonl",
    ],
    "measures": [
        "data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md",
        "data/nomenclature/batches/attempts/M3-measures-20261007-complete/counter-review.md",
        "data/nomenclature/batches/attempts/M3-measures-20261007-complete/source-checks.md",
        "data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/adjudication.md",
        "data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/precise-delta.json",
        "data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/counter-review.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/english-sources.md",
    ],
    "wanglin": [
        "data/nomenclature/batches/attempts/M3-wanglin-20261007-complete/adjudication.md",
        "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/adjudication.md",
        "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/precise-delta.json",
        "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/counter-review.md",
        "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/producer.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/choices.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/producer.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/representation.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/local-exceptions.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/english-evidence.md",
        "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json",
        "build/cli-construction/m3-wanglin-complete-counter-20261007-al/job-01/counter-review.md",
        "build/cli-construction/m3-wanglin-complete-counter-20261007-al/job-01/use-findings.md",
        "build/cli-construction/m3-wanglin-complete-counter-20261007-al/job-01/source-review.md",
    ],
    "0078": [
        "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md",
        "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-reproduction-final/adjudication.md",
    ],
}

evidence_manifest = []
for package, files in EVIDENCE_FILES.items():
    for rel in files:
        src = root_path(rel)
        dst = OUT / "evidence" / package / rel.replace("/", "__")
        evidence_manifest.append({"package": package, **copy_input(src, dst, rel)})

# Preserve and lock the ED source indexes used as this route's finite dispatch base.
for rel in [
    "candidate/materialization/effective-use-source-index.tsv",
    "candidate/materialization/rendering-linkage.tsv",
    "candidate/nomenclature/rendering-candidates.tsv",
    "candidate/nomenclature/english-precedents.tsv",
    "candidate/nomenclature/items.tsv",
    "candidate/nomenclature/forms.tsv",
    "candidate/termbase/entities.tsv",
    "candidate/termbase/terms.tsv",
]:
    evidence_manifest.append({"package": "ED03-base", **copy_input(ED / rel, OUT / "evidence/ED03" / rel.replace("/", "__"), f"ED03/{rel}")})

write_json(OUT / "input-evidence-manifest.json", {
    "basis": "ED03 locked base plus exact route P/C/A artifacts; copies are byte-locked evidence, not new review or acceptance",
    "records": evidence_manifest,
})


def set_json_pointer(root, pointer: str, value, expected=None):
    if pointer in ("", "/"):
        if expected is not None and root != expected:
            raise ValueError(f"JSON root old value mismatch: {root!r} != {expected!r}")
        return value
    parts = [p.replace("~1", "/").replace("~0", "~") for p in pointer.lstrip("/").split("/")]
    node = root
    for part in parts[:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    leaf = parts[-1]
    current = node[int(leaf)] if isinstance(node, list) else node[leaf]
    if expected is not None and current != expected:
        raise ValueError(f"JSON pointer old value mismatch at {pointer}: {current!r} != {expected!r}")
    if isinstance(node, list):
        node[int(leaf)] = value
    else:
        node[leaf] = value
    return root


def get_json_pointer(root, pointer: str):
    if pointer in ("", "/"):
        return root
    parts = [p.replace("~1", "/").replace("~0", "~") for p in pointer.lstrip("/").split("/")]
    node = root
    for part in parts:
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


# Materials: inherit the complete use record; apply only the ten effective A replacements.
materials_delta_path = ROOT / "data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/precise-delta.json"
materials_delta = read_json(materials_delta_path)
register_input(materials_delta_path)
materials_baseline = root_path(materials_delta["baseline_directory"])
material_groups = defaultdict(list)
for op in materials_delta["effective_replacements"]:
    material_groups[op["file"]].append(op)
material_after_records = []
for filename, ops in material_groups.items():
    source = materials_baseline / filename
    original = source.read_bytes()
    base_hash = sha_bytes(original)
    if any(op["file_sha256"] != base_hash for op in ops):
        raise ValueError(f"materials locked base hash mismatch: {filename}")
    text = original.decode("utf-8")
    for op in ops:
        if sha_bytes(op["old"].encode("utf-8")) != op["old_sha256"]:
            raise ValueError(f"materials delta old-span hash mismatch: {op['id']}")
        text = apply_exact_text(text, op["old"], op["new"], 1, f"materials {op['id']}")
        material_after_records.append({
            "operation_id": op["id"],
            "issue": op["issue"],
            "file": op["file"],
            "line": op["line"],
            "old": op["old"],
            "after": op["new"],
            "source_sha256": base_hash,
            "adjudication": "M3-materials-20261007-local-rework/precise-delta.json",
        })
    write_output(OUT / f"candidate/effective-use-after/materials/{filename}", text.encode("utf-8"))
copy_root_file("data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-usage.md", "candidate/effective-use-after/materials/producer-usage.md")
copy_root_file("build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/usage-map.md", "candidate/effective-use-after/materials/usage-map.md")
write_jsonl(OUT / "candidate/effective-use-after/materials/adjudicated-replacements.jsonl", material_after_records)
if len(material_after_records) != 10:
    raise ValueError(f"expected ten effective material replacements, got {len(material_after_records)}")


# Places: make a local successor copy of every exact A operation, then retain the full 175-use A payload.
places_use_path = ROOT / "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/use-adjudications.json"
places_use = read_json(places_use_path)
register_input(places_use_path)
places_groups = defaultdict(list)
for op in places_delta["operations"]:
    po = op["reviewed_P_operation"]
    places_groups[po["path"]].append(op)
places_op_after = []
for source_ref, ops in places_groups.items():
    source = root_path(source_ref)
    original = source.read_bytes()
    digest = sha_bytes(original)
    if any(x["reviewed_P_operation"]["file_sha256"] != digest for x in ops):
        raise ValueError(f"places P file hash mismatch: {source_ref}")
    if source_ref.endswith(".json"):
        value = json.loads(original.decode("utf-8-sig"))
        for op in ops:
            po = op["reviewed_P_operation"]
            pointer = po["selector"]["json_pointer"]
            set_json_pointer(value, pointer, po["new"], po["old"])
            places_op_after.append({"operation_index_0_based": op["operation_index_0_based"], "path": source_ref, "pointer": pointer, "old": po["old"], "after": po["new"], "A_disposition": op["A_disposition"], "A_reason": op["A_reason"]})
        data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    else:
        base_text = original.decode("utf-8-sig")
        text = base_text
        for op in ops:
            po = op["reviewed_P_operation"]
            text = apply_locked_line_text(text, base_text, po["selector"], po["old"], po["new"], f"places op {op['operation_index_0_based']} {source_ref}")
            places_op_after.append({"operation_index_0_based": op["operation_index_0_based"], "path": source_ref, "old": po["old"], "after": po["new"], "A_disposition": op["A_disposition"], "A_reason": op["A_reason"]})
        data = text.encode("utf-8")
    rel_key = sha_bytes(source_ref.encode("utf-8"))[:12]
    write_output(OUT / f"candidate/effective-use-after/places/sources/{rel_key}-{source.name}", data)
if len(places_op_after) != len(places_delta["operations"]):
    raise ValueError("not every places adjudication operation was materialized")
write_jsonl(OUT / "candidate/effective-use-after/places/adjudication-operations.jsonl", places_op_after)
if len(places_use.get("records", [])) != 175:
    raise ValueError(f"places A use count changed: {len(places_use.get('records', []))}")
write_jsonl(OUT / "candidate/effective-use-after/places/uses.jsonl", places_use["records"])


# Formations: apply all 21 A operations to local copies of the P rows and actual-use corpus.
formation_delta_path = ROOT / "data/nomenclature/batches/attempts/M3-formations-20261007-local-final/precise-delta.json"
formation_delta = read_json(formation_delta_path)
register_input(formation_delta_path)
formation_source_dir = root_path(formation_delta["base"]["directory"])
formation_ops = formation_delta["operations"]
formation_by_file = defaultdict(list)
for op in formation_ops:
    formation_by_file[op["file"]].append(op)
formation_after_use = None
formation_after_renderings = None
formation_op_records = []
for filename, ops in formation_by_file.items():
    source = formation_source_dir / filename
    original = source.read_bytes()
    if filename == "surface-uses.jsonl":
        raw_lines = original.decode("utf-8-sig").splitlines()
        records = [json.loads(x) for x in raw_lines if x.strip()]
        if len(records) != 3175:
            raise ValueError(f"formation use payload size changed: {len(records)}")
        changed = set()
        op_by_id = {op["id"]: op for op in ops}
        for op in ops:
            if op["kind"] == "rows-from-operation":
                source_op = next((x for x in formation_ops if x["id"] == op["values_from"]), None)
                if source_op is None or not source_op.get("new"):
                    raise ValueError(f"formation values-from unresolved: {op['id']}")
                selector = op["selector"]
                targets = [r for r in records if all(r.get(k) == v for k, v in selector.items())]
                if len(targets) != op["count"]:
                    raise ValueError(f"formation selector count mismatch: {op['id']} got {len(targets)}")
                for row in targets:
                    row[op["field"]] = source_op["new"]
                    changed.add(id(row))
                formation_op_records.append({"operation_id": op["id"], "count": len(targets), "field": op["field"], "after": source_op["new"], "values_from": op["values_from"]})
            elif op["kind"] == "rows":
                selector = op["selector"]
                targets = [r for r in records if all(r.get(k) == v for k, v in selector.items())]
                targets = [r for r in targets if r.get(op["field"]) == op["old"]]
                if len(targets) != op["count"]:
                    raise ValueError(f"formation exact row mismatch: {op['id']} got {len(targets)}")
                for row in targets:
                    row[op["field"]] = op["new"]
                    changed.add(id(row))
                formation_op_records.append({"operation_id": op["id"], "count": len(targets), "field": op["field"], "old": op["old"], "after": op["new"]})
        formation_after_use = records
    elif filename.endswith(".tsv"):
        rows = read_tsv(source)
        for op in ops:
            if op["kind"] != "rows":
                raise ValueError(f"unexpected formation TSV operation kind: {op['id']}")
            targets = [r for r in rows if all(r.get(k) == v for k, v in op["selector"].items())]
            targets = [r for r in targets if r.get(op["field"]) == op["old"]]
            if len(targets) != op["count"]:
                raise ValueError(f"formation TSV exact row mismatch: {op['id']} got {len(targets)}")
            for row in targets:
                row[op["field"]] = op["new"]
            formation_op_records.append({"operation_id": op["id"], "count": len(targets), "field": op["field"], "old": op["old"], "after": op["new"]})
        formation_after_renderings = rows
        write_tsv(OUT / f"candidate/effective-use-after/formations/{filename}", rows)
    else:
        text = original.decode("utf-8-sig")
        for op in ops:
            if op["kind"] != "text":
                raise ValueError(f"unexpected formation text operation kind: {op['id']}")
            text = apply_exact_text(text, op["old"], op["new"], op["count"], f"formations {op['id']}")
            formation_op_records.append({"operation_id": op["id"], "count": op["count"], "file": filename, "old": op["old"], "after": op["new"]})
        write_output(OUT / f"candidate/effective-use-after/formations/{filename}", text.encode("utf-8"))
if formation_after_use is None or len(formation_op_records) != len(formation_ops):
    raise ValueError("formation local A operation coverage incomplete")
write_jsonl(OUT / "candidate/effective-use-after/formations/surface-uses.jsonl", formation_after_use)
write_jsonl(OUT / "candidate/effective-use-after/formations/adjudication-operations.jsonl", formation_op_records)


# Measures: apply the local A's 18 exact JSONL row deltas, three map changes, and three prose spans.
measures_delta_path = ROOT / "data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/precise-delta.json"
measures_delta = read_json(measures_delta_path)
register_input(measures_delta_path)
row_groups = defaultdict(list)
for op in measures_delta["row_overrides"]:
    row_groups[op["selector"]["path"]].append(op)
measures_use_after = []
for source_ref, ops in row_groups.items():
    source = root_path(source_ref)
    original = source.read_bytes()
    digest = sha_bytes(original)
    if any(op["selector"]["sha256"] != digest for op in ops):
        raise ValueError(f"measures use-map source hash mismatch: {source_ref}")
    raw_lines = original.decode("utf-8-sig").splitlines()
    rows = [json.loads(line) for line in raw_lines if line.strip()]
    changed_lines = set()
    row_records = []
    for op in ops:
        selector = op["selector"]
        line_index = selector["line_1"] - 1
        if not 0 <= line_index < len(raw_lines):
            raise ValueError(f"measure selector line out of range: {op['id']}")
        raw_line = raw_lines[line_index].encode("utf-8")
        if sha_bytes(raw_line) != selector["row_sha256_utf8_without_newline"]:
            raise ValueError(f"measure selected row hash mismatch: {op['id']}")
        row = rows[line_index]
        if selector.get("paragraph_id") and row.get(selector["anchor_field"]) != selector["paragraph_id"]:
            raise ValueError(f"measure anchor mismatch: {op['id']}")
        if selector.get("item_id"):
            target = get_json_pointer(row, selector.get("target_pointer", "")) if selector.get("target_pointer") else row
            if isinstance(target, dict):
                observed_item = target.get(selector["item_field"])
            else:
                observed_item = target
            if observed_item != selector["item_id"]:
                raise ValueError(f"measure item mismatch: {op['id']}: {observed_item!r}")
        for change in op["field_changes"]:
            set_json_pointer(row, change["pointer"], change["new"], change["old"])
        changed_lines.add(line_index)
        row_records.append({
            "operation_id": op["id"],
            "package": "measures",
            "item_id": selector.get("item_id"),
            "paragraph_id": selector.get("paragraph_id"),
            "actual_english": op["actual_english"],
            "after_row": row,
            "field_changes": op["field_changes"],
            "A_reason": op["reason"],
            "preserve": op["preserve"],
            "source": op["source"],
        })
    write_jsonl(OUT / f"candidate/effective-use-after/measures/rows/{Path(source_ref).name}", rows)
    measures_use_after.extend(row_records)
if len(measures_use_after) != 18:
    raise ValueError(f"expected 18 effective measure-use rows, got {len(measures_use_after)}")
write_jsonl(OUT / "candidate/effective-use-after/measures/adjudicated-use-rows.jsonl", measures_use_after)

base_map_ref = measures_delta["base_map_overrides"][0]["selector"]["path"]
base_map_source = root_path(base_map_ref)
base_map_bytes = base_map_source.read_bytes()
base_map_hash = sha_bytes(base_map_bytes)
if any(op["selector"]["sha256"] != base_map_hash for op in measures_delta["base_map_overrides"]):
    raise ValueError("measure base use-map hash mismatch")
base_map_after = json.loads(base_map_bytes.decode("utf-8-sig"))
base_map_after_records = []
for op in measures_delta["base_map_overrides"]:
    for change in op["field_changes"]:
        set_json_pointer(base_map_after, change["pointer"], change["new"], change["old"])
    base_map_after_records.append({
        "operation_id": op["id"],
        "item_id": op["selector"].get("item_id"),
        "paragraph_id": op["selector"].get("paragraph_id"),
        "actual_english": op.get("actual_english"),
        "after": op["field_changes"],
        "A_reason": op.get("reason"),
        "preserve": op.get("preserve"),
    })
write_json(OUT / "candidate/effective-use-after/measures/base-use-map.json", base_map_after)
write_jsonl(OUT / "candidate/effective-use-after/measures/base-map-overrides.jsonl", base_map_after_records)
if len(base_map_after_records) != 3:
    raise ValueError("measure base map override count changed")

prose_overrides = measures_delta["prose_span_overrides"]
prose_groups = defaultdict(list)
for op in prose_overrides:
    prose_groups[op["selector"]["path"]].append(op)
prose_after_records = []
for prose_ref, ops in prose_groups.items():
    prose_source = root_path(prose_ref)
    prose_bytes = prose_source.read_bytes()
    prose_hash = sha_bytes(prose_bytes)
    if any(op["selector"]["sha256"] != prose_hash for op in ops):
        raise ValueError(f"measure prose source hash mismatch: {prose_ref}")
    prose_lines = prose_bytes.decode("utf-8-sig").splitlines()
    for op in ops:
        selector = op["selector"]
        line_index = selector["line_1"] - 1
        if not 0 <= line_index < len(prose_lines):
            raise ValueError(f"measure prose line out of range: {op['id']}")
        original_line = selector.get("text")
        if original_line is not None and prose_lines[line_index] != original_line:
            raise ValueError(f"measure prose exact line mismatch: {op['id']}")
        old_span = op["old_span"]
        if prose_lines[line_index].count(old_span) != 1:
            raise ValueError(f"measure prose span mismatch: {op['id']}")
        prose_lines[line_index] = prose_lines[line_index].replace(old_span, op["new_span"], 1)
        prose_after_records.append({"operation_id": op["id"], "source": prose_ref, "line": selector["line_1"], "old_span": old_span, "after_span": op["new_span"], "preserve": op["preserve"]})
    write_output(OUT / f"candidate/effective-use-after/measures/{prose_source.name}", ("\n".join(prose_lines) + "\n").encode("utf-8"))
write_jsonl(OUT / "candidate/effective-use-after/measures/prose-overrides.jsonl", prose_after_records)


# Wang Lin: retain the full reviewed P map and flatten all 51 exact late-A use values.
wanglin_delta_path = ROOT / "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/precise-delta.json"
wanglin_delta = read_json(wanglin_delta_path)
register_input(wanglin_delta_path)
wanglin_uses = []
for group in wanglin_delta["deltas"]:
    for use in group.get("uses", []):
        wanglin_uses.append({
            "review_item": group["review_item"],
            "A_reason": group["reason"],
            "effective_use_after": use,
            "late_A_source": "data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/precise-delta.json",
        })
if len(wanglin_uses) != 51:
    raise ValueError(f"expected 51 Wang Lin late-A use records, got {len(wanglin_uses)}")
write_jsonl(OUT / "candidate/effective-use-after/wanglin/uses.jsonl", wanglin_uses)
wanglin_map_ref = "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json"
copy_root_file(wanglin_map_ref, "candidate/effective-use-after/wanglin/base-use-map.json")


# 0078 is complete in ED03: inherit every use byte-for-byte and retain its local reproduction artifacts.
ed_0078 = ED / "candidate/packages/0078"
for name in ["effective-uses.jsonl", "producer-candidate.json", "row-diff.jsonl", "effective-use-line-diff.jsonl"]:
    source = ed_0078 / name
    target = OUT / "candidate/effective-use-after/0078" / name
    entry = copy_input(source, target, f"ED03/candidate/packages/0078/{name}")
    evidence_manifest.append({"package": "0078", **entry})
effective_0078 = OUT / "candidate/effective-use-after/0078/effective-uses.jsonl"
use_0078_rows = [json.loads(line) for line in effective_0078.read_text(encoding="utf-8").splitlines() if line]
if len(use_0078_rows) != 2041:
    raise ValueError(f"0078 use payload count changed: {len(use_0078_rows)}")


# Current M1 source bindings for the two A-identified places paragraphs.
places_r2 = places_delta["R2_source_units"]
paragraph_manifest_path = ROOT / "build/manifests/paragraphs.jsonl"
paragraph_manifest_hash = register_input(paragraph_manifest_path)
critical_path = ROOT / "build/zh-critical.txt"
critical_hash = register_input(critical_path)
paragraphs = {}
for line in paragraph_manifest_path.read_text(encoding="utf-8-sig").splitlines():
    if not line.strip():
        continue
    obj = json.loads(line)
    if obj.get("paragraph_id") in {x["source_anchor"] for x in places_r2}:
        paragraphs[obj["paragraph_id"]] = obj
source_revisions = []
for record in places_r2:
    current = paragraphs.get(record["source_anchor"])
    if not current:
        raise ValueError(f"current M1 paragraph missing: {record['source_anchor']}")
    source_revisions.append({
        "source_anchor": record["source_anchor"],
        "prior_A_source_sha256": record["current_text_sha256"],
        "current_critical_source": current,
        "current_critical_sha256": critical_hash,
        "paragraph_manifest_sha256": paragraph_manifest_hash,
        "patch_id": current.get("patch_id"),
        "adjudicated_english_after": record["new_english_unit"],
        "adjudicator_disposition": record["Chinese_dependency"],
        "A_payload_path": "data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/delta-adjudications.json",
        "A_payload_sha256": sha_file(places_delta_path),
        "binding_status": "local source revision recorded for final version binding; not a new English judgment or M2 rebinding",
    })
write_jsonl(OUT / "candidate/source-revision-bindings.jsonl", source_revisions)
if len(source_revisions) != 2:
    raise ValueError("expected exactly two source-revision bindings")


# The one owner issue spotted in ED03 belongs to the root assembler; it is not a table edit here.
items_by_id_all = {r["item_id"]: r for r in all_items}
owner_issue = {
    "scope": "single precise owner-interface finding from ED03 verification",
    "NOM-000813_current_item": items_by_id_all["NOM-000813"],
    "NOM-000514_current_item": items_by_id_all["NOM-000514"],
    "ENT-0348_retired_historical_owner": entities_by_id["ENT-0348"],
    "ENT-0199_current_owner": entities_by_id["ENT-0199"],
    "disposition_for_root": "NOM-000813 is the current corrected 叶无忧 person-name row at SU-000899 and is retired with no canonical owner. Its 夜无忧/ENT-0348 state is historical only. The active identity route is NOM-000514 叶无忧 → ENT-0199 (Ye Wuyou), first-source SU-000409. Retain SU-000899 only as the retirement locator. Do not add a second identity, alias, or first-appearance rule from the old row.",
    "affected_tables": ["candidate/nomenclature/items.tsv", "candidate/termbase/entities.tsv"],
    "action": "provide exact old-to-current interface to root/final assembler; no person or organization table is changed in this job",
}
write_json(OUT / "candidate/owner-interface-for-root.json", owner_issue)


def output_inventory():
    return {
        p.relative_to(OUT).as_posix(): sha_file(p)
        for p in sorted(OUT.rglob("*"))
        if p.is_file() and p.name not in {"handoff-locks.json", "output-sha256s.tsv"}
    }


# Re-emit the evidence manifest after all byte-identical 0078 payloads have been attached.
write_json(OUT / "input-evidence-manifest.json", {
    "basis": "ED03 locked base plus exact route P/C/A artifacts; copies are byte-locked evidence, not new review or acceptance",
    "records": evidence_manifest,
})

owner_unresolved = [r for r in owner_projection if r["owner_resolution"] == "owner ID unresolved in current candidate tables"]
gap_status_counts = Counter(r["linkage_gap_status"] for r in rendering_additions)
same_form_rejected = sum(1 for r in rendering_additions if any(x["status"] == "rejected" for x in r["prior_same_form_rendering_rows"]))
multi_expression = sum(1 for r in rendering_additions if r["linkage_gap_status"] == "locked-multi-expression-single-field-limit")
no_precedent = sum(1 for r in rendering_additions if not r["existing_item_precedent_ids"])
places_form_count = sum(1 for r in scoped_forms if selection_by_id[r["item_id"]]["package"] == "places")
current_critical_digest = critical_hash
if owner_unresolved:
    raise ValueError(f"unresolved current owner IDs in this route: {[r['item_id'] for r in owner_unresolved[:10]]}")
if gap_status_counts != Counter({"no-exact-rendering-row": 498, "exact-form-row-rejected": 7, "locked-multi-expression-single-field-limit": 4}):
    raise ValueError(f"route gap-status counts changed: {dict(gap_status_counts)}")
if places_form_count != 55:
    raise ValueError(f"places A form coverage expected 55 rows, got {places_form_count}")
if len(places_op_after) != 182 or len(places_use["records"]) != 175:
    raise ValueError("places A operation or effective-use payload is incomplete")
if len(formation_ops) != 21 or len(formation_after_use) != 3175:
    raise ValueError("formation A operation/use payload is incomplete")
if len(measures_use_after) != 18 or len(base_map_after_records) != 3 or len(prose_after_records) != 3:
    raise ValueError("measures A use-after payload is incomplete")

checks = [
    {"check": "four ED03 lock hashes", "status": "pass", "detail": "all four exact hashes verified before materialization"},
    {"check": "route scope and gap counts", "status": "pass", "detail": {"selections": dict(selection_counts), "gaps": dict(gap_counts), "gap_statuses": dict(gap_status_counts)}},
    {"check": "locked P source evidence", "status": "pass with one isolated value discrepancy", "detail": {"selected_records_with_exact_P_value": len(rendering_additions) - len(projection_mismatches), "mismatch_items": [r["item_id"] for r in projection_mismatches], "mismatch_payload": "candidate/projection-mismatches-for-root.jsonl"}},
    {"check": "effective A file hashes", "status": "pass", "detail": "each of 509 items resolves to its exact ED03 A path and hash"},
    {"check": "existing rendering reuse", "status": "pass", "detail": "135 exact rows inherited; 509 local refs added; no standard REND ID assigned; seven rejected rows retained only as history"},
    {"check": "multi-expression preservation", "status": "pass", "detail": "four selected multi-expression entries retained verbatim as whole conditional expression sets"},
    {"check": "precedent associations", "status": "pass", "detail": {"existing_item_bound_associations": len(precedent_rows), "items_without_existing_precedent": no_precedent, "new_ENPR_ids": 0}},
    {"check": "owner projection", "status": "pass", "detail": {"items": len(owner_projection), "linked_items": sum(bool(r["canonical_owner_id"]) for r in owner_projection), "unresolved_current_owner_ids": 0}},
    {"check": "form inheritance", "status": "pass", "detail": {"existing_form_rows": len(scoped_forms), "places_A_forms": places_form_count, "new_FORM_ids": 0}},
    {"check": "places A after payload", "status": "pass", "detail": {"operations": len(places_op_after), "actual_uses": len(places_use["records"])}},
    {"check": "materials A after payload", "status": "pass", "detail": {"effective_replacements": len(material_after_records), "full_usage_map_copied": True}},
    {"check": "formations A after payload", "status": "pass", "detail": {"operations": len(formation_ops), "surface_use_rows": len(formation_after_use), "operation_records": len(formation_op_records)}},
    {"check": "measures A after payload", "status": "pass", "detail": {"row_overrides": len(measures_use_after), "base_map_overrides": len(base_map_after_records), "prose_overrides": len(prose_after_records)}},
    {"check": "Wang Lin A after payload", "status": "pass", "detail": {"exact_late_A_uses": len(wanglin_uses), "base_use_map_copied": True}},
    {"check": "0078 inherited use payload", "status": "pass", "detail": {"rows": len(use_0078_rows), "byte_identical_to_ED03": sha_file(effective_0078) == sha_file(ed_0078 / "effective-uses.jsonl")}},
    {"check": "source revision binding", "status": "pass", "detail": {"paragraphs": len(source_revisions), "critical_sha256": current_critical_digest, "paragraph_manifest_sha256": paragraph_manifest_hash}},
    {"check": "0079 shared-head interface", "status": "pass with root handoff", "detail": {"item_id": title_item, "ED03_before": title_head_before, "A_after": title_head_after, "linked_candidate_id": title_link["rendering_id"]}},
    {"check": "owner interface handoff", "status": "pass", "detail": "NOM-000813/ENT-0348 historical route resolved to NOM-000514/ENT-0199; no persons or organizations table edited"},
    {"check": "acceptance and IDs", "status": "pass", "detail": "no receipt, acceptance state, or new standard REND/ENPR/TERM/ENT/FORM/NAME/ALIAS/TERMVAR ID generated"},
]
write_json(OUT / "early-focused-check.json", {
    "status": "pass for this scoped mechanical preparation only; not full candidate validation or acceptance",
    "checks": checks,
    "not_checked": [
        "final cross-stream combination and shared ID allocation",
        "full standard pipeline validation and project QA",
        "current M2 successor acceptance and final source-version binding",
        "literary re-review or independent C/A; this job does not perform those roles",
    ],
})

handoff = f"""# M3 English preparation handoff — job-04

This is a partial, mechanically prepared route bundle for `places`, `materials`, `formations`, `measures`, `wanglin`, and `0078`. It is not a formal merge, M3 acceptance, or receipt. Execution identity is the host's first `thread.started` thread ID `{THREAD_ID}`; it is not used as a P/C/A identity. No standard IDs were allocated.

## Scope delivered

- ED03 base locks verified before work. The route contains 644 selected objects: 369 places, 146 materials, 78 formations, 18 measures, 15 Wang Lin objects, and 18 objects in 0078.
- 135 exact rendering rows are inherited unchanged in `candidate/inherited-rendering-links.tsv`. The other 509 objects have local, nonstandard references in `candidate/rendering-additions.local.jsonl`: 498 have no exact rendering row, 7 have a same-form rejected historical row, and 4 have a locked multi-expression/single-field limit. Those four retain the full selected expression string and P record; no slash alternatives were split or made unconditional. The seven rejected REND rows are cited as prior rows and were not reused.
- Each local rendering entry carries the exact selected English, source file/line/hash, verbatim locked P row, effective A path/hash, and any same-item precedent records. `candidate/precedent-associations.tsv` contains only existing item-bound ENPR rows; it adds no English research or ENPR IDs. The selected form is not claimed to be externally attested. Items with no existing ENPR row are explicitly counted in `early-focused-check.json`.
- The ED03 NOM-001390 main value was a superseded Nirvana/Celestial-Worthies form. Its local after value follows the exact current places A/P full form, `the grounds of the Heavenly Venerable’s Nie Trials`. NOM-003126 has one exact projection discrepancy: ED03 says `Temple of Green Demon Scorpion`, while its locked P line says `the Temple of the Green Demon Scorpion`. Both values and the places A disposition are in `candidate/projection-mismatches-for-root.jsonl`; this job leaves the field for root reconciliation.
- A's 1390 construction depends on the shared 0079 item NOM-001389. ED03 still projects `Celestial Venerable’s Nie Trials` through proposed REND-004319; the locked BX successor A retains the exact transition to `Heavenly Venerable’s Nie Trials`. The complete seven-field P/A interface and 1390 dependent form are in `candidate/cross-package-interfaces-for-root.jsonl`. This job changes no 0079 rows.
- `candidate/item-owner-projection.jsonl` links all 644 items to the exact current ENT/TERM owner row where one exists. `candidate/forms-after.tsv` carries the 85 already registered FORM rows in this scope; the places A form disposition file covers its 55 forms. No new FORM ID was assigned.

## Effective use payloads and after values

- Places: the exact A successor operations are applied to local copies of their source files; all 182 operations and the 175-record A actual-use payload are under `candidate/effective-use-after/places/`. The two source-sensitive rows are separately rebound in `candidate/source-revision-bindings.jsonl` against current D9A4 M1 paragraphs. SU-001518-P0010 depends on the installed Chinese boundary; SU-001537-P0030 preserves the A's explicit “not necessarily half-and-half” limit.
- Materials: the 10 effective late-A replacements are applied to a local successor copy. The full unchanged producer usage and map are included with the after copy and exact operation records. Four historical retirements in that delta were not applied.
- Formations: all 21 precise local-A operations are applied to local copies. The complete 3,175-row surface-use payload is included, with the selected after values applied to its covered rows; P decisions, form/rendering files, use trace, A delta, and 14 local-use dispositions are attached.
- Measures: 18 exact use-row overrides, 3 base-map changes, and 3 prose spans have local after copies with selectors, actual English, and preserve limits.
- Wang Lin: the unchanged complete P use map is attached with all 51 exact late-A use after records and their source locks/map carriers.
- 0078: its 2,041-row `effective-uses.jsonl`, producer candidate, and both diff payloads are copied byte-for-byte from ED03.

## Source versions, owner interface, and remaining handoff

The current critical text hash is `{critical_hash}` and current paragraph manifest hash is `{paragraph_manifest_hash}`. The inherited literary A witness remains bound to historical B571 critical `{"B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"}`, paragraph manifest `{"4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD"}`, and M2 snapshot `{"D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA"}`. The current M2 snapshot `{"BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC"}` is stale; this bundle does not rebind it or treat future Chinese successor acceptance as complete. Full hashes for every direct input copy are in `input-evidence-manifest.json`; output hashes are in `handoff-locks.json`.

The one owner interface for the final assembler is `candidate/owner-interface-for-root.json`: historical NOM-000813/ENT-0348 at SU-000899 is retired; the current corrected row is NOM-000813 叶无忧 with no owner, and the active identity is NOM-000514 → ENT-0199 (Ye Wuyou), first source SU-000409. This job changed neither persons nor organizations tables.

The exact P/A content needed to construct missing standard-schema rendering rows is included verbatim and hash-locked. Fields such as strategy or register are not inferred from the selected English string; the final assembler must carry only values stated in the cited P/A analysis and keep any genuinely absent field explicit. The existing associations and use payloads are prepared; standard ID allocation, cross-stream combination, full pipeline validation, current-version binding, and formal acceptance remain with the root outlet. No literary conflict was newly adjudicated here.

## Checks

`early-focused-check.json` records the targeted structural, hash, count, and operation checks that ran after payload materialization. It does not certify the full candidate, cross-stream consistency, standard pipeline, M2 successor, or acceptance.
"""
(OUT / "handoff.md").write_text(handoff, encoding="utf-8")

# Hash every deliverable except the lock itself; the lock also pins the handoff and early check.
outputs = output_inventory()
write_tsv(OUT / "output-sha256s.tsv", [{"path": p, "sha256": h} for p, h in outputs.items()])
write_json(OUT / "handoff-locks.json", {
    "status": "partial mechanical handoff; not accepted",
    "scope": {"packages": sorted(PACKAGES), "selected_objects": 644, "rendering_gap_objects": 509},
    "execution_identity": {"thread_id": THREAD_ID, "source": "first host thread.started record; no receipt or P/C/A role claimed"},
    "base_locks": LOCKED_ED,
    "input_files": INPUT_HASHES,
    "output_files": outputs,
    "handoff_sha256": sha_file(OUT / "handoff.md"),
    "focused_check_sha256": sha_file(OUT / "early-focused-check.json"),
    "formal_acceptance": None,
    "new_standard_ids": [],
})





