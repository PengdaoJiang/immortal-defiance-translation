#!/usr/bin/env python3
"""Reproducible, job-local materialization of the persons/orgs/titles/0080 stream.

This script only reads locked project inputs and writes under this job's build/.
It does not assign nomenclature IDs, edit source artifacts, or record acceptance.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path


RUN_COPY = Path(__file__).resolve()
ROOT = Path(r".")
SCRIPT = ROOT / Path("build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-01/build/prepare_stream.py")
JOB_BUILD = RUN_COPY.parent
JOB = JOB_BUILD.parent
OUT = JOB_BUILD / "candidate-preparation"
ORIGINAL_OUT = ROOT / Path("build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-01/build/candidate-preparation")
BASE = ROOT / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"
ATT = ROOT / "data/nomenclature/batches/attempts"

EXPECTED = {
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/handoff.md": "894274D28EA482D7E913612A67C625B6E81847A75F97CC269A033915B9F077B9",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/materialization/m3-materialization-manifest.json": "059E932C53F1F4C5F43774BFA235548605A26CF9B7401DA0DAFEB4A98E55AB79",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/nomenclature/english-selection-projection.tsv": "F8F680D8C9FB65E39BD5D89375E04FF237600A9524007A3FF7A505014B7776D5",
    "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery/candidate/materialization/rendering-linkage-gaps.tsv": "FC4FEFFE381AA965991FB3183C14D39777FDF8AC941B192836A6AF69BFAA0165",
    "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/adjudication.md": "556C6708258D14399FDE547328855D4F26CC558C057AABDEFDAF9761F7A03BBC",
    "data/nomenclature/batches/attempts/M3-organizations-five-spans-20261011-final/adjudication.md": "513526300EA9203F2760D3F74D6AB63EFAECEAEAEAD1D2794F8057185F2F0A3F",
    "data/nomenclature/batches/attempts/M3-organizations-five-spans-20261011-final/exact-adoptions.json": "FDD957170B8FAEDCC1E8E1D317D51DFE7D8C10F165CD5442C8F4FE193586591B",
    "data/nomenclature/batches/attempts/M3-daomo-titles-20261011-final/adjudication.md": "70F3A3BCCB3A998EC3A2444CD2230191E3912EAE08971A5609DAC49F939D6D43",
    "data/nomenclature/batches/attempts/M3-titles-20261011-residual-carriers-final/adjudication.md": "6BC92F208A51D50546A705B827B2B22FBD75AF4A6ECA0C9838C2F7657D207125",
    "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adjudication.md": "D0E393B981C9055170A2B067CC25B08A75085812FBAEFF9AA97BAF2864C4D51A",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md": "F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/item-review.tsv": "FC463E1A9B4CFE0C45CF061FDB6EECE6050F8DD74F712426ABAED92C1DCC3C14",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/use-review.tsv": "822072A4FA69CC92AF98B79694F3EB8CDAA5ED7A082E1651DA17773AFD6B69E4",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/counter-review.md": "07F060EAB439F9E6B1A6870D1B39FC00A82B4FF417CF1F6C6C20448FCC7D8D29",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/producer.md": "82BC8DC70922DBFE9E9B7BAF9FBD2EC77310AC0143CF0E4F0487BFD5DC05A2A2",
    "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/precise-delta.json": "59DA73D0628E842A4AD56FEEF444FC01BDAD40209AB532CAA1475784F5CDAC00",
    "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7/candidate/packages/0080/producer-candidate.json": "84DE4C81382C32C0C8B258E88FAA1FF43DE98512DE8E8874DB06CE4ECED26A61",
    "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json": "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/zh-critical.txt": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/m2-chinese-nomenclature-snapshot.json": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
    "build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/decisions.md": "C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md": "82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478",
    "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/item-review.md": "B332E7CAA4A3318A6E31B4041C8DF035B224D55CC86E3747EA58D4C0A41C316D",
    "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/use-review.md": "BBA64C564E273F7C5D2E9BFBD1327655040A5741FF248EEA6CC33D888131124E",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        out_relative = resolved.relative_to(OUT.resolve())
    except ValueError:
        return resolved.relative_to(ROOT).as_posix()
    return (ORIGINAL_OUT / out_relative).resolve().relative_to(ROOT).as_posix()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in rows)
    path.write_text(data, encoding="utf-8", newline="\n")


def write_tsv(path: Path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for row in rows:
            cooked = {}
            for k in headers:
                v = row.get(k, "")
                if isinstance(v, (dict, list)):
                    v = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
                cooked[k] = str(v).replace("\t", " ").replace("\r", " ").replace("\n", " ")
            w.writerow(cooked)


def canonical_json_sha(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha(raw)


def source_record(path: Path, locator: str, excerpt: str = ""):
    return {"path": rel(path), "sha256": file_sha(path), "locator": locator, "excerpt": excerpt}


def resolve_project_path(p: str) -> Path:
    return ROOT / Path(p.replace("\\", "/"))


def read_source_line(path: Path, line_1: int):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return lines[line_1 - 1] if 1 <= line_1 <= len(lines) else ""


def find_lines(path: Path, token: str):
    return [(i + 1, line) for i, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines()) if token in line]


def load_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def json_pointer_value(doc, pointer: str):
    value = doc
    for token in pointer.lstrip("/").split("/") if pointer else []:
        token = token.replace("~1", "/").replace("~0", "~")
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def source_lock(path: Path, purpose: str):
    return {"path": rel(path), "sha256": file_sha(path), "bytes": path.stat().st_size, "purpose": purpose}


def require_hashes():
    actual = {}
    for p, expected in EXPECTED.items():
        path = resolve_project_path(p)
        got = file_sha(path)
        actual[p] = {"expected": expected, "actual": got, "matches": got == expected}
        if got != expected:
            raise ValueError(f"locked input hash mismatch: {p}: {got} != {expected}")
    return actual


def parse_choice_source(choice_row, n2_table):
    raw = choice_row["n2_keys"]
    head = raw.split("；", 1)[0].strip()
    keys = [x.strip() for x in re.split(r"[,，、]", head) if x.strip()]
    return [{"source_key": k, "source_record": n2_table.get(k, "")} for k in keys]


def main():
    if not str(OUT.resolve()).startswith(str(JOB.resolve())):
        raise ValueError("output path escapes the current job")
    hashes = require_hashes()
    OUT.mkdir(parents=True, exist_ok=True)

    cand = BASE / "candidate"
    paths = {
        "base_handoff": BASE / "handoff.md",
        "base_manifest": cand / "materialization/m3-materialization-manifest.json",
        "selection": cand / "nomenclature/english-selection-projection.tsv",
        "gaps": cand / "materialization/rendering-linkage-gaps.tsv",
        "package_membership": cand / "materialization/m3-package-membership.tsv",
        "effective_use_index": cand / "materialization/effective-use-source-index.tsv",
        "items": cand / "nomenclature/items.tsv",
        "renderings": cand / "nomenclature/rendering-candidates.tsv",
        "precedent_bindings": cand / "materialization/english-precedent-source-bindings.tsv",
        "explicit_n2_bindings": cand / "materialization/explicit-n2-source-bindings.tsv",
        "precedents": cand / "nomenclature/english-precedents.tsv",
        "name_analysis": cand / "nomenclature/name-analysis.tsv",
        "use_0080_delta": cand / "materialization/0080-use-delta-linked.jsonl",
        "use_0080_coverage": cand / "materialization/0080-use-coverage-linked.jsonl",
        "sources": ROOT / "data/research/sources.tsv",
        "entities": ROOT / "data/termbase/entities.tsv",
        "terms": ROOT / "data/termbase/terms.tsv",
        "old_zh_critical": ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/zh-critical.txt",
        "old_paragraphs": ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl",
        "old_m2_snapshot": ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/m2-chinese-nomenclature-snapshot.json",
        "0080_name_projection": ROOT / "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7/candidate/packages/0080/producer-candidate.json",
    }
    base_manifest = load_json(paths["base_manifest"])
    selections = read_tsv(paths["selection"])
    gaps = read_tsv(paths["gaps"])
    memberships = read_tsv(paths["package_membership"])
    effective_use = read_tsv(paths["effective_use_index"])
    item_rows = read_tsv(paths["items"])
    rendering_rows = read_tsv(paths["renderings"])
    precedent_bindings = read_tsv(paths["precedent_bindings"])
    explicit_n2 = read_tsv(paths["explicit_n2_bindings"])
    official_precedents = read_tsv(paths["precedents"])
    entities = read_tsv(paths["entities"])
    terms = read_tsv(paths["terms"])
    source_registry = read_tsv(paths["sources"])
    name_analysis_rows_all = read_tsv(paths["name_analysis"])
    name_analysis_by_id = {}
    for row in name_analysis_rows_all:
        name_analysis_by_id.setdefault(row["name_analysis_id"], []).append(row)
    name_projection_source = load_json(paths["0080_name_projection"])
    n2n4 = ATT / "M3-N2N4-0080-20261007-representation"
    n2n4_item_review_path = n2n4 / "item-review.tsv"
    n2n4_use_review_path = n2n4 / "use-review.tsv"
    n2n4_adjudication_path = n2n4 / "adjudication.md"
    n2n4_precise_delta_path = n2n4 / "precise-delta.json"
    n2n4_precise_delta = load_json(n2n4_precise_delta_path)
    n2n4_item_reviews = read_tsv(n2n4_item_review_path)
    n2n4_use_reviews = read_tsv(n2n4_use_review_path)
    n2n4_item_review_by_id = {x["item_id"]: x for x in n2n4_item_reviews}
    n2n4_use_review_by_delta = {x["delta_id"]: x for x in n2n4_use_reviews}
    n2n4_adjudication_text = n2n4_adjudication_path.read_text(encoding="utf-8-sig")
    n2n4_a_task_match = re.search(r"A为([0-9a-f-]{36})", n2n4_adjudication_text)
    n2n4_a_task_id = n2n4_a_task_match.group(1) if n2n4_a_task_match else ""
    if not n2n4_a_task_id:
        raise ValueError("0080 effective A task ID is absent from its locked adjudication")
    n2n4_c_task_match = re.search(r"独立C为\s*([0-9a-f-]{36})", n2n4_adjudication_text)
    n2n4_c_task_id = n2n4_c_task_match.group(1) if n2n4_c_task_match else ""
    if not n2n4_c_task_id or not n2n4_precise_delta.get("producer_task_id"):
        raise ValueError("0080 effective P/C task IDs are absent from their locked package")
    name_projection_source_sha = file_sha(paths["0080_name_projection"])
    n2n4_adjudication_sha = file_sha(n2n4_adjudication_path)
    n2n4_counter_review_path = n2n4 / "counter-review.md"
    n2n4_counter_review_text = n2n4_counter_review_path.read_text(encoding="utf-8-sig")

    scope = {"persons", "organizations", "titles", "0080"}
    selected_by_id = {x["item_id"]: x for x in selections if x["package"] in scope}
    gap_by_id = {x["item_id"]: x for x in gaps if x["item_id"] in selected_by_id}
    if len(selected_by_id) != 1033 or len(gap_by_id) != 636:
        raise ValueError(f"scope changed: selected={len(selected_by_id)}, gaps={len(gap_by_id)}")
    expected_gap_counts = {"persons": 126, "organizations": 188, "titles": 321, "0080": 1}
    got_gap_counts = {}
    for pkg in scope:
        got_gap_counts[pkg] = sum(1 for item_id in gap_by_id if selected_by_id[item_id]["package"] == pkg)
    if got_gap_counts != expected_gap_counts:
        raise ValueError(f"gap counts changed: {got_gap_counts}")

    selection_src_sha = {x["item_id"]: x for x in selections}
    membership_by_id = {x["item_id"]: x for x in memberships}
    use_by_id = {x["item_id"]: x for x in effective_use}
    item_by_id = {x["item_id"]: x for x in item_rows}
    rend_by_id = {}
    for x in rendering_rows:
        rend_by_id.setdefault(x["item_id"], []).append(x)
    prec_by_item = {}
    for x in precedent_bindings:
        if x["item_id"] in selected_by_id:
            prec_by_item.setdefault(x["item_id"], []).append(x)
    n2_by_item = {}
    for x in explicit_n2:
        if x["item_id"] in selected_by_id:
            n2_by_item.setdefault(x["item_id"], []).append(x)

    # Exact late-A materializations.
    orga = ATT / "M3-organizations-additions-20261011-english-final"
    orga_c_source_review = orga / "C-source-review.md"
    orgspan = ATT / "M3-organizations-five-spans-20261011-final"
    daomo = ATT / "M3-daomo-titles-20261011-final"
    residual = ATT / "M3-titles-20261011-residual-carriers-final"
    interfaces = ATT / "M3-titles-20261011-fourteen-interfaces-final"
    reservation_path = ROOT / "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json"
    reservation = load_json(reservation_path)
    reserved = {x["local_key"]: x["item_id"] for x in reservation["items"]}

    org_choices = read_tsv(orga / "P-choices.tsv")
    org_item_a = read_tsv(orga / "item-adjudication.tsv")
    org_item_c = read_tsv(orga / "C-item-opinions.tsv") if (orga / "C-item-opinions.tsv").exists() else read_tsv(orga / "C-item-opinions.tsv")
    org_use_p = read_tsv(orga / "P-use-map.tsv")
    org_use_a = read_tsv(orga / "use-adjudication.tsv")
    org_use_c = read_tsv(orga / "C-use-dispositions.tsv")
    org_construction_a = read_tsv(orga / "construction-adjudication.tsv")
    org_heading_a = read_tsv(orga / "supplement-heading-adjudication.tsv")
    org_choices_by_key = {x["local_key"]: x for x in org_choices}
    org_item_a_by_key = {x["local_key"]: x for x in org_item_a}
    org_item_c_by_key = {x["local_key"]: x for x in org_item_c}
    org_map_by_line = {str(i + 2): x for i, x in enumerate(org_use_p)}
    org_c_by_line = {str(i + 2): x for i, x in enumerate(org_use_c)}

    exact_spans = load_json(orgspan / "exact-adoptions.json")
    org_local_use_a = read_tsv(orgspan / "use-adjudication.tsv")
    org_local_units = {x["unit_id"]: x for x in exact_spans["units"]}
    org_local_use_by_line = {x["P_use_map_line"]: x for x in org_local_use_a}

    daomo_fields = load_json(daomo / "field-adjudication.json")
    daomo_combinations = load_json(daomo / "combination-adjudication.json")
    daomo_uses = load_jsonl(daomo / "use-adjudication.jsonl")
    residual_p = load_json(residual / "P-precise-payload.json")
    residual_a = load_json(residual / "adoption-index.json")
    interface_p = load_json(interfaces / "P-precise-payload.json")
    interface_a = load_json(interfaces / "adoption-index.json")
    overlay_dir = cand / "materialization/local-adjudication-overlays/titles"
    interface_routes_p = load_jsonl(overlay_dir / "P-actual-use-routes.jsonl")
    interface_bindings_p = load_json(overlay_dir / "P-local-use-bindings.json")["bindings"]
    interface_decisions_p = load_json(overlay_dir / "P-local-use-decisions.json")["decisions"]
    interface_routes_c = read_tsv(overlay_dir / "C-route-dispositions.tsv")
    interface_decisions_c = load_json(overlay_dir / "C-local-use-review.json")["decisions"]
    interface_c_ops = load_json(overlay_dir / "C-delta-review.json")["operations"]

    # Merge route records for the 14-interface A. Each retained P route is joined to its C row and A disposition.
    if not (len(interface_routes_p) == len(interface_a["routes"]) == len(interface_routes_c) == 287):
        raise ValueError("fourteen-interface route counts do not agree")
    if not (len(interface_decisions_p) == len(interface_decisions_c) == len(interface_a["local_decisions"]) == 39):
        raise ValueError("fourteen-interface local decision counts do not agree")
    for i, (p_decision, c_decision, a_decision) in enumerate(zip(interface_decisions_p, interface_decisions_c, interface_a["local_decisions"]), 1):
        p_decision_hash = canonical_json_sha(p_decision)
        c_decision_hash = canonical_json_sha(c_decision)
        if c_decision.get("decision_one_based") != i or a_decision.get("decision_one_based") != i:
            raise ValueError(f"interface decision order mismatch at {i}")
        if p_decision_hash != c_decision.get("reviewed_record_sha256_canonical_json") or p_decision_hash != a_decision.get("record_sha256_canonical_json"):
            raise ValueError(f"interface decision P/C/A hash chain mismatch at {i}")
        if c_decision_hash != a_decision.get("C_record_sha256_canonical_json"):
            raise ValueError(f"interface decision A does not bind exact C row at {i}")
    interface_after = []
    for i, p in enumerate(interface_routes_p):
        a = interface_a["routes"][i]
        c = interface_routes_c[i]
        if a["route_one_based"] != i + 1 or int(c["route_one_based"]) != i + 1:
            raise ValueError(f"interface route order mismatch at {i+1}")
        p_hash = canonical_json_sha(p)
        if p_hash != a["record_sha256_canonical_json"]:
            raise ValueError(f"interface P route hash mismatch at {i+1}")
        if p_hash != c["P_route_record_sha256_canonical_json"] or canonical_json_sha(c) != a.get("C_record_sha256_canonical_json"):
            raise ValueError(f"interface route P/C/A hash chain mismatch at {i+1}")
        if (p.get("item_id"), p.get("anchor"), p.get("source_surface"), p.get("span_zero_based")) != (c.get("item_id"), c.get("anchor"), c.get("source_surface"), json.loads(c["span_zero_based"])):
            raise ValueError(f"interface route P/C anchor join mismatch at {i+1}")
        local_ds = []
        for di, d in enumerate(interface_decisions_p, 1):
            if d["item_id"] == p["item_id"] and (not d.get("anchors") or p["anchor"] in d["anchors"]):
                local_ds.append({"P_decision_index": di, "P": d, "C": interface_decisions_c[di - 1], "A": interface_a["local_decisions"][di - 1]})
        local_bs = []
        for bi, b in enumerate(interface_bindings_p, 1):
            if b["item_id"] == p["item_id"] and b["anchor"] == p["anchor"] and b["source_surface"] == p["source_surface"]:
                if any(span in b["spans_zero_based"] for span in [p["span_zero_based"]]):
                    local_bs.append({"P_binding_index": bi, "P": b})
        disp = a["A_disposition"]
        after_value = p.get("nominal_base") if disp != "exclude_other_institution" else ""
        interface_after.append({
            "source_kind": "fourteen-interface-actual-use-route",
            "item_id": p["item_id"], "form_id": p.get("form_id"), "anchor": p["anchor"],
            "paragraph_sha256": p["paragraph_sha256"], "span_zero_based": p["span_zero_based"],
            "manifest_line": p["manifest_line"], "recall_line": p["recall_line"], "source_surface": p["source_surface"],
            "effective_name_fragment_after": after_value,
            "after_mode": "local nominal fragment; surrounding syntax and locked voice/number/determiner/modality/relation are inherited" if after_value else "excluded from this title owner; preserve other-institution use",
            "P_route": p, "C_route": c, "A_route": a,
            "local_decision_chain": local_ds, "precise_bindings": local_bs,
            "A_reason_ref": a.get("reason_ref"),
        })

    # Exact main-form replacements; only use values explicitly adopted by the named As.
    main_overrides = []
    preview_by_item = {x["item_id"]: x for x in interface_p["previews"]}
    for preview in interface_p["previews"]:
        item_id = preview["item_id"]
        prior = selected_by_id.get(item_id, {}).get("english_main", "")
        main_overrides.append({
            "item_id": item_id, "package": "titles", "source_kind": "fourteen-interface-A",
            "base_selected_english": prior, "P_old_main": preview["old_main"], "effective_english_after": preview["new_main"],
            "existing_exact_rendering_rows": [x for x in rend_by_id.get(item_id, []) if x["english_form"] == preview["new_main"]],
            "A_disposition": "adopted exact local interface; see locked A adoption-index and complete P/C chain",
            "P_preview": preview,
        })
    for combo in daomo_combinations["combinations"]:
        rc = combo["reviewed_combination"]
        if rc.get("use") == "main":
            item_id = rc["item_id"]
            main_overrides.append({
                "item_id": item_id, "package": "titles", "source_kind": "daomo-titles-A",
                "base_selected_english": selected_by_id.get(item_id, {}).get("english_main", ""),
                "P_old_main": rc["old"], "effective_english_after": rc["new"],
                "existing_exact_rendering_rows": [x for x in rend_by_id.get(item_id, []) if x["english_form"] == rc["new"]],
                "P_C_A_combination": combo,
                "A_field_operation": next((x for x in daomo_fields["operations"] if x["reviewed_operation"].get("item_id") == item_id), None),
            })

    after_by_item = {}
    for x in main_overrides:
        prior = after_by_item.get(x["item_id"])
        if prior and prior["effective_english_after"] != x["effective_english_after"]:
            raise ValueError(f"overlapping effective main values conflict for {x['item_id']}")
        after_by_item[x["item_id"]] = x

    # Main rendering gap records retain exact producer/review evidence and use only local refs.
    local_renderings = []
    multi_expression = []
    reuse_renderings = []
    source_text_cache = {}
    person_p_task_ids = {
        "inherited": "01a1148f-9ada-70f2-a555-f2ba34d7971e",
        "current": "01a1154b-0673-7170-8715-0d3e1aae2915",
    }
    person_p_decisions = {
        "inherited": ROOT / "build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/decisions.md",
        "current": ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md",
    }
    person_c_task_id = "01a1157b-60bf-79d1-879b-1b2c591e74ea"
    person_c_items = ROOT / "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/item-review.md"
    person_c_use = ROOT / "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/use-review.md"
    for item_id, gap in sorted(gap_by_id.items()):
        sel = selected_by_id[item_id]
        pkg = sel["package"]
        value = after_by_item.get(item_id, {}).get("effective_english_after", sel["english_main"])
        base_value = sel["english_main"]
        row = item_by_id[item_id]
        a_idx = use_by_id[item_id]
        src_path = resolve_project_path(sel["source_path"])
        source_text = source_text_cache.setdefault(str(src_path), src_path.read_text(encoding="utf-8-sig").splitlines())
        source_line_text = source_text[int(sel["source_line"]) - 1] if sel.get("source_line", "").isdigit() and int(sel["source_line"]) <= len(source_text) else ""
        ev = [{"role": "selection-locator", "path": sel["source_path"], "sha256": sel["source_sha256"], "locator": sel["source_locator"], "excerpt": source_line_text}]
        p_locator = ""
        c_locator = ""
        upstream_ids = {}
        if pkg == "persons":
            p_version = "inherited" if "inherited-decisions" in sel["source_path"].lower() else "current"
            p_file = person_p_decisions[p_version]
            p_lines = find_lines(p_file, item_id)
            if len(p_lines) != 1:
                raise ValueError(f"person effective P decision must have one exact row: {item_id} {p_version} rows={len(p_lines)}")
            p_line, p_text = p_lines[0]
            p_locator = f"{rel(p_file)}:{p_line}"
            ev.append({**source_record(p_file, f"{item_id} exact effective P decision line {p_line}", p_text), "role": "effective-P-decision", "source_task_id": person_p_task_ids[p_version]})
            a_file = resolve_project_path(a_idx["effective_A_path"])
            a_excerpt = read_source_line(a_file, 1)
            ev.append({"role": "effective-A", "path": a_idx["effective_A_path"], "sha256": a_idx["effective_A_sha256"], "locator": "adjudication.md; package A adopts the complete effective P/C scope", "excerpt": a_excerpt, "source_task_id": a_idx["effective_A_id"]})
            c_lines = find_lines(person_c_items, item_id)
            if len(c_lines) != 1:
                raise ValueError(f"person direct C item review must have one exact row: {item_id} rows={len(c_lines)}")
            c_line, c_text = c_lines[0]
            c_locator = f"{rel(person_c_items)}:{c_line}"
            ev.append({**source_record(person_c_items, f"{item_id} exact C item-review line {c_line}", c_text), "role": "counter-review", "source_task_id": person_c_task_id})
            upstream_ids = {"P_task_id": person_p_task_ids[p_version], "C_task_id": person_c_task_id, "A_task_id": a_idx["effective_A_id"]}
        elif pkg == "organizations":
            c_row = next((x for x in read_tsv(ATT / "M3-organizations-20261007-complete/item-opinions.tsv") if x["item_id"] == item_id), None)
            p_files = [ATT / "M3-organizations-20261007-complete/producer-inherited.md", ATT / "M3-organizations-20261007-complete/producer.md"]
            p_hits = [(p, find_lines(p, item_id)) for p in p_files]
            p_file, p_lines = next(((p, hits) for p, hits in p_hits if hits), (p_files[0], []))
            if p_lines:
                ev.append(source_record(p_file, f"exact P line {p_lines[0][0]}", p_lines[0][1]))
                p_locator = f"{rel(p_file)}:{p_lines[0][0]}"
            if c_row:
                ev.append({"role": "counter-review", "path": "data/nomenclature/batches/attempts/M3-organizations-20261007-complete/item-opinions.tsv", "sha256": file_sha(ATT / "M3-organizations-20261007-complete/item-opinions.tsv"), "record": c_row})
                c_locator = c_row.get("C_group_ref", "")
            a_file = ATT / "M3-organizations-20261007-complete/adjudication.md"
            ev.append(source_record(a_file, "211-item adoption and package limits", read_source_line(a_file, 1)))
        elif pkg == "titles":
            a_row = next((x for x in read_tsv(ATT / "M3-titles-20261011-delegated-final/item-adjudication.tsv") if x["item_id"] == item_id), None)
            if a_row:
                p_file = resolve_project_path(a_row["A_covered_P_line_path"])
                p_line = int(a_row["producer_line"])
                ev.append(source_record(p_file, f"line {p_line}; producer {a_row['producer']}", read_source_line(p_file, p_line)))
                p_locator = f"{rel(p_file)}:{p_line}"
                ev.append({"role": "effective-A-and-C", "path": "data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv", "sha256": file_sha(ATT / "M3-titles-20261011-delegated-final/item-adjudication.tsv"), "record": a_row})
                c_locator = a_row.get("A_group_ref", "")
            ev.append(source_record(ATT / "M3-titles-20261011-delegated-final/adjudication.md", "effective title A; exact row above governs", ""))
        elif pkg == "0080":
            ev.append({"role": "effective-0080-package-record", "path": sel["source_path"], "sha256": sel["source_sha256"], "locator": sel["source_locator"], "excerpt": source_line_text})
            exact_seed = [x for x in rend_by_id.get(item_id, []) if x["english_form"] == value]
            if len(exact_seed) != 1:
                raise ValueError(f"0080 existing rendering source row is missing or ambiguous: {item_id}")
            rendering_id = exact_seed[0]["rendering_id"]
            p_rows = [(i, x) for i, x in enumerate(n2n4_precise_delta.get("row_appends", [])) if x.get("table") == "rendering-candidates" and x.get("row", {}).get("rendering_id") == rendering_id and x.get("row", {}).get("item_id") == item_id]
            c_lines = find_lines(n2n4_item_review_path, item_id)
            a_lines = find_lines(n2n4_adjudication_path, rendering_id)
            if len(p_rows) != 1 or len(c_lines) != 1 or not a_lines:
                raise ValueError(f"0080 selected rendering P/C/A evidence is missing or ambiguous: {item_id}")
            p_index, p_row = p_rows[0]
            c_line, c_text = c_lines[0]
            a_line, a_text = a_lines[0]
            p_locator = f"{rel(n2n4_precise_delta_path)}#/row_appends/{p_index}/row"
            c_locator = f"{rel(n2n4_item_review_path)}:{c_line}"
            ev.append({"role": "locked-P-rendering-row", "path": rel(n2n4_precise_delta_path), "sha256": file_sha(n2n4_precise_delta_path), "locator": p_locator, "record": p_row["row"], "producer_confirmation_task_id": n2n4_precise_delta["producer_task_id"], "note": "Exact existing rendering row materialization; no new literary selection is made here."})
            ev.append({**source_record(n2n4_item_review_path, f"{item_id} exact C item-review line {c_line}", c_text), "role": "counter-review", "source_task_id": n2n4_c_task_id})
            ev.append({**source_record(n2n4_adjudication_path, f"line {a_line}; adoption of {rendering_id}", a_text), "role": "effective-A", "source_task_id": n2n4_a_task_id})
            upstream_ids = {"rendering_confirmation_P_task_id": n2n4_precise_delta["producer_task_id"], "C_task_id": n2n4_c_task_id, "A_task_id": n2n4_a_task_id}

        common = {
            "item_id": item_id, "package": pkg, "english_main_before_local_A": base_value,
            "english_main_effective_after_local_A": value, "gap": gap["linkage_status"],
            "candidate_rendering_ids_at_ED03": gap["candidate_rendering_ids"],
            "candidate_rendering_forms_at_ED03": gap["candidate_rendering_forms"],
            "candidate_rendering_statuses_at_ED03": gap["candidate_rendering_statuses"],
            "canonical_owner_id_as_locked": row["canonical_owner_id"],
            "effective_A_id": a_idx["effective_A_id"], "effective_A_path": a_idx["effective_A_path"],
            "effective_A_sha256": a_idx["effective_A_sha256"], "selection_locator": sel["source_locator"],
            "selection_source_sha256": sel["source_sha256"], "P_locator": p_locator, "C_locator": c_locator,
            "M2_dossier_ids": membership_by_id[item_id]["m2_dossier_ids"], "review_evidence": ev,
        }
        common.update(upstream_ids)
        if gap["linkage_status"] == "locked-multi-expression-single-field-limit":
            multi_expression.append({**common, "local_rendering_key": "", "disposition": "retain every reviewed conditional form and use; no single unconditional row", "final_P_confirmation_needed": True})
            continue
        if gap["linkage_status"] == "explicit-package-projection-gap":
            exact = [x for x in rend_by_id.get(item_id, []) if x["english_form"] == value]
            if len(exact) != 1:
                raise ValueError(f"expected one exact extant rendering row for {item_id}, found {len(exact)}")
            reuse_renderings.append({**common, "rendering_row": exact[0], "owner_id": row["canonical_owner_id"], "source_precedent_rows": prec_by_item.get(item_id, []), "limits": "Reuse this exact existing shortlisted row; do not promote it or substitute REND-003252/003253."})
            continue
        if gap["linkage_status"] not in {"no-exact-rendering-row", "exact-form-row-rejected"}:
            raise ValueError(f"unhandled rendering gap disposition: {item_id} {gap['linkage_status']}")
        exact_available = [x for x in rend_by_id.get(item_id, []) if x["english_form"] == value and x["status"] in {"shortlisted", "approved"}]
        lref = "" if exact_available else f"local-rendering::{item_id}"
        local_renderings.append({**common, "local_rendering_key": lref, "english_form": value, "existing_exact_rendering_rows_for_effective_value": exact_available})

    # The reserved 37 organization object IDs are consumed as identifiers only; no Chinese canonical rows are emitted.
    org_additions = []
    for choice in org_choices:
        if choice["scope_type"] != "adopted-Chinese-object":
            continue
        local_key = choice["local_key"]
        item_id = reserved.get(local_key)
        if not item_id:
            raise ValueError(f"new organization object lacks authorized reserved NOM ID: {local_key}")
        aa = org_item_a_by_key[local_key]
        cc = org_item_c_by_key.get(local_key, {})
        org_additions.append({
            "local_rendering_key": f"local-rendering::{item_id}", "item_id_reserved": item_id,
            "producer_local_key": local_key, "selected_english": aa["P_selected_rendering_adopted"], "english_form": aa["P_selected_rendering_adopted"],
            "scoped_variants_adopted": aa["P_scoped_variants_adopted"], "A_disposition": aa["A_disposition"],
            "A_reason": aa["A_reason"], "limits_reference": aa["limits_reference"],
            "P_selected_analysis": choice["comparison_six_tests_limits"], "P_n2_keys": choice["n2_keys"],
            "C_disposition": cc.get("C_disposition", ""), "C_reason": cc.get("C_reason", ""),
            "P_line": choice, "C_line": cc, "A_line": aa,
        })
    if len(org_additions) != 37 or set(x["producer_local_key"] for x in org_additions) != set(reserved):
        raise ValueError("37 organization IDs do not match the adjudicated 37 object keys")

    org_unit_routes = {}
    org_use_after = []
    for a in org_use_a:
        pline = a["P_use_map_line"]
        p = org_map_by_line[pline]
        c = org_c_by_line.get(a.get("C_use_dispositions_line", ""), {})
        local = org_local_use_by_line.get(pline)
        unit = org_local_units.get(local["unit_id"]) if local else None
        unit_id = local["unit_id"] if local else ""
        disp = a["A_disposition"]
        needs_new_unit = "bounded-new-P-C-A-required" in disp
        if needs_new_unit:
            after_fragment = ""
            after_mode = "old construction excluded; use exact local unit in organization-five-span-after.jsonl"
        elif "inherit-exact-effective-old-route" in disp:
            after_fragment = p["english_name_fragment"]
            after_mode = "inherit exact effective old route; no new A child"
        else:
            after_fragment = p["english_name_fragment"]
            after_mode = "exact P route under this A disposition; fragment only, retain every source condition and limit"
        record = {
            "source_kind": "organizations-additions-actual-use-route", "P_line_including_header": pline,
            "local_key": p["local_key"], "reserved_item_id": reserved.get(p["local_key"], ""),
            "anchor": p["anchor"], "source_span_zero_based": [int(p["start"]), int(p["end"])],
            "paragraph_sha256": p["paragraph_sha256"], "surface": p["surface"],
            "effective_name_fragment_after": after_fragment, "after_mode": after_mode,
            "A_disposition": disp, "A_finding": a.get("finding", ""), "A_reason_ref": a["ruling_reference"],
            "P_use": p, "C_disposition": c, "A_use": a,
            "five_span_successor": {"route": local, "unit": unit} if local else None,
        }
        org_use_after.append(record)
        if unit_id:
            org_unit_routes.setdefault(unit_id, []).append({"P_use_map_line": pline, "anchor": p["anchor"], "surface": p["surface"], "span": [int(p["start"]), int(p["end"])]})
    if len(org_use_after) != 1239:
        raise ValueError(f"organization actual use route count changed: {len(org_use_after)}")

    org_units_after = []
    for unit_id, u in org_local_units.items():
        org_units_after.append({"unit_id": unit_id, "anchor": u["anchor"], "paragraph_sha256": u["paragraph_sha256"], "english_unit_after": u["english_unit"], "limits": u["limits"], "spans_consumed_together": org_unit_routes.get(unit_id, []), "A_disposition": "adopt-exact-locked-P", "A_id": exact_spans["adjudicator_task_id"]})

    # Local source-key associations for the 37 adopted English forms; no ENPR IDs are assigned.
    n2_doc_path = orga / "P-n2-sources.md"
    n2_lines = n2_doc_path.read_text(encoding="utf-8-sig").splitlines()
    n2_rows = {}
    for line_no, line in enumerate(n2_lines, 1):
        if not line.startswith("|") or line.startswith("|本稿键|") or line.startswith("|---"):
            continue
        cells = [x.strip() for x in line.strip("|").split("|")]
        if len(cells) >= 3:
            n2_rows[cells[0]] = {"line": line_no, "raw_source_row": line, "source_summary": cells[1], "scope_and_limits": cells[2]}
    new_org_n2 = []
    for choice in org_choices:
        if choice["scope_type"] != "adopted-Chinese-object":
            continue
        for source_use in parse_choice_source(choice, n2_rows):
            if not source_use["source_record"]:
                raise ValueError(f"missing exact source-key evidence for {choice['local_key']}:{source_use['source_key']}")
            source_line = source_use["source_record"]["raw_source_row"]
            urls = sorted(set(re.findall(r"https?://[^\s)\]|]+", source_line)))
            citations = []
            for url in urls:
                clean_url = url.rstrip(".,;:")
                registry_rows = [x for x in source_registry if x.get("locator", "").rstrip("/") == clean_url.rstrip("/")]
                citations.append({
                    "url": clean_url,
                    "P_stated_access_dates": sorted(set(re.findall(r"20\d{2}-\d{2}-\d{2}", source_line))),
                    "source_registry_records": registry_rows,
                    "registry_match_status": "matched" if registry_rows else "not-present-at-ED03-source-registry-snapshot",
                })
            new_org_n2.append({"local_precedent_key": f"local-precedent::{choice['local_key']}::{source_use['source_key']}", "local_key": choice["local_key"], "reserved_item_id": reserved[choice["local_key"]], "english_form": org_item_a_by_key[choice["local_key"]]["P_selected_rendering_adopted"], "P_n2_sources_path": rel(n2_doc_path), "P_n2_sources_sha256": file_sha(n2_doc_path), "url_citations": citations, **source_use})

    # Daomo title uses: preserve all 260 effective A dispositions, including exclusions and source dependencies.
    daomo_after = []
    for r in daomo_uses:
        p = r["P_record"]
        d = r["A_disposition"]
        value = p.get("english_naming_fragment")
        if d.startswith("exclude-") or d == "exclude-from-two-titles":
            value = ""
        daomo_after.append({"source_kind": "daomo-title-actual-use", "anchor": p.get("paragraph_id"), "paragraph_sha256": p.get("paragraph_sha256"), "span_zero_based": p.get("span_codepoints_zero_based"), "source_surface": p.get("old_zh"), "item_id": p.get("item_id"), "effective_english_fragment_after": value or "", "after_mode": d, "P_record": p, "C_record": r.get("C_record"), "A_disposition": d, "A_reason": r.get("A_reason"), "source_dependency": "current M1/M2 successor binding required" if d == "adopt-with-uninstalled-source-dependency" else ""})
    if len(daomo_after) != 260:
        raise ValueError("Daomo title A use coverage is not 260")

    # Residual title/organization carriers: exact operations and all actual combinations/conditions.
    residual_payload = {
        "P_payload_path": rel(residual / "P-precise-payload.json"), "P_payload_sha256": file_sha(residual / "P-precise-payload.json"),
        "A_adoption_index_path": rel(residual / "adoption-index.json"), "A_adoption_index_sha256": file_sha(residual / "adoption-index.json"),
        "operations": residual_p["operations"], "uses": residual_p["uses"], "carrier_previews": residual_p["carrier_previews"],
        "A_adopted_operations": residual_a.get("adopted_operations"), "A_adopted_uses": residual_a.get("adopted_uses"),
        "A_complete_adoption_index": residual_a, "installation_limit": residual_a.get("application_limit"),
    }

    # 0080 payloads are inherited exactly from ED03; copy the complete usable rows, not only their index.
    use_0080_delta = load_jsonl(paths["use_0080_delta"])
    use_0080_coverage = load_jsonl(paths["use_0080_coverage"])
    if len(use_0080_delta) != 487 or len(use_0080_coverage) != 553:
        raise ValueError("0080 use payload counts changed")
    name_analysis_0080 = []
    projected_name_items = [x for x in name_projection_source["item_records"] if x.get("name_analysis_projection")]
    if len(projected_name_items) != 252:
        raise ValueError(f"0080 inherited NAME projection count changed: {len(projected_name_items)}")
    for producer_record in projected_name_items:
        item_id = producer_record["item_id"]
        projection = producer_record["name_analysis_projection"]
        current_rows = name_analysis_by_id.get(projection["name_analysis_id"], [])
        c_item = n2n4_item_review_by_id.get(item_id)
        if len(current_rows) != 1 or not c_item:
            raise ValueError(f"0080 NAME/C row missing or ambiguous: {item_id}/{projection['name_analysis_id']}")
        current_row = current_rows[0]
        for field in ("name_analysis_id", "pinyin_form", "recommended_strategy", "status"):
            if current_row.get(field, "") != projection.get(field, ""):
                raise ValueError(f"0080 inherited NAME projection differs from current row: {projection['name_analysis_id']} {field}")
        if current_row.get("item_id") != item_id or c_item.get("selected_english") != producer_record.get("selected_english"):
            raise ValueError(f"0080 NAME candidate and exact C row do not join: {item_id}")
        name_analysis_0080.append({
            "item_id": item_id, "producer_candidate_path": rel(paths["0080_name_projection"]),
            "producer_candidate_sha256": name_projection_source_sha,
            "locked_P_item_record": producer_record, "P_name_analysis_projection": projection,
            "unchanged_candidate_name_analysis_row": current_row, "C_item_review_row": c_item,
            "A_task_id": n2n4_a_task_id,
            "A_adjudication_path": rel(n2n4_adjudication_path), "A_adjudication_sha256": n2n4_adjudication_sha,
            "A_scope_locator": "adjudication.md; adopts the 252 NAME projections with unchanged projected fields; package acceptance not claimed",
        })
    c_use_joined_0080 = []
    coverage_by_delta = {}
    for row in use_0080_coverage:
        coverage_by_delta.setdefault(row["delta_id"], []).append(row)
    if len(n2n4_use_review_by_delta) != 487:
        raise ValueError("0080 C use review count does not match the 487 inherited use delta")
    for delta in use_0080_delta:
        c_use = n2n4_use_review_by_delta.get(delta["delta_id"])
        if not c_use:
            raise ValueError(f"0080 C use review missing: {delta['delta_id']}")
        span_c = json.loads(c_use["span_0_based"])
        c_items = re.findall(r"NOM-\d{6}", c_use["item_ids"])
        if (c_use["anchor"], span_c, c_use["surface"], c_use["reviewed_english"], c_use["reviewed_route"], c_items) != (delta["anchor"], delta["span_0_based"], delta["surface"], delta["english"], delta["route"], delta["item_ids"]):
            raise ValueError(f"0080 P/C use payload mismatch: {delta['delta_id']}")
        c_use_joined_0080.append({
            "delta_id": delta["delta_id"], "effective_use_after": delta, "C_use_review_row": c_use,
            "coverage_rows_for_delta": coverage_by_delta.get(delta["delta_id"], []),
            "A_task_id": n2n4_a_task_id,
            "A_adjudication_path": rel(n2n4_adjudication_path), "A_adjudication_sha256": n2n4_adjudication_sha,
            "A_scope_locator": "adjudication.md; adopts the locked 487 actual-use decisions and states their inherited limits",
        })

    # Owner projection is literal current-table state; blanks remain blank and no owner IDs are manufactured.
    owner_rows = []
    entity_by_id = {x["entity_id"]: x for x in entities}
    term_by_id = {x["term_id"]: x for x in terms}
    for item_id in sorted(gap_by_id):
        it = item_by_id[item_id]
        owner = it["canonical_owner_id"]
        target = entity_by_id.get(owner) if owner.startswith("ENT-") else term_by_id.get(owner) if owner.startswith("TERM-") else None
        owner_rows.append({"item_id": item_id, "package": selected_by_id[item_id]["package"], "canonical_owner_id": owner, "owner_record_kind": "entity" if owner.startswith("ENT-") else "term" if owner.startswith("TERM-") else "", "owner_record_present": bool(target), "owner_record": target or {}, "source_items_path": rel(paths["items"]), "source_items_sha256": file_sha(paths["items"]), "source_item_kind": it["kind"], "source_locator": selected_by_id[item_id]["source_locator"]})
    for x in org_additions:
        owner_rows.append({"item_id": x["item_id_reserved"], "package": "organizations-additions-37", "canonical_owner_id": "", "owner_record_kind": "", "owner_record_present": False, "owner_record": {}, "source_items_path": "", "source_items_sha256": "", "source_item_kind": "", "source_locator": f"reserved NOM only; M2/M3 owner promotion not performed; local_key={x['producer_local_key']}"})

    # Existing ENPR/source bindings are byte-preserved candidate projections; no new IDs are allocated.
    relevant_ids = set(gap_by_id) | set(after_by_item) | {"NOM-001452"}
    prec_rows = [x for x in precedent_bindings if x["item_id"] in relevant_ids]
    explicit_n2_rows = [x for x in explicit_n2 if x["item_id"] in relevant_ids]
    official_prec_by_id = {x["precedent_id"]: x for x in official_precedents}
    prec_payload = [{"source_binding": x, "candidate_english_precedent_row": official_prec_by_id.get(x["precedent_id"], {})} for x in prec_rows]
    explicit_payload = explicit_n2_rows

    # The 0080 selected form has a pre-existing exact REND-004264 row; keep the two older alternatives intact.
    song_rows = [x for x in rendering_rows if x["item_id"] == "NOM-001452" and x["english_form"] == "Great Heavenly Venerable Song Tian"]
    if len(song_rows) != 1 or song_rows[0]["rendering_id"] != "REND-004264":
        raise ValueError("NOM-001452 exact existing REND row changed")

    # Package base use evidence: only use payloads and analyses from the four in-scope locked packages.
    persons_use = ROOT / "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/use-review.md"
    org_use_current = ATT / "M3-organizations-20261007-complete/use-decisions.tsv"
    org_use_inherited = ATT / "M3-organizations-20261007-complete/use-decisions-inherited.tsv"
    org_use_current_rows = read_tsv(org_use_current)
    org_use_inherited_rows = read_tsv(org_use_inherited)
    title_delta = load_json(ATT / "M3-titles-20261011-delegated-final/delta-adjudication.json")
    title_delta_joined = []
    title_delta_input_paths = {ATT / "M3-titles-20261011-delegated-final/delta-adjudication.json"}
    producer_docs = {}
    counter_docs = {}
    source_use_lines = {}
    source_use_hashes = {}
    unresolved_source_anchors = set()
    for a_record in title_delta["records"]:
        p_path = resolve_project_path(a_record["producer_path"])
        c_path = resolve_project_path(a_record["counter_path"])
        title_delta_input_paths.update([p_path, c_path])
        if str(p_path) not in producer_docs:
            producer_docs[str(p_path)] = load_json(p_path)
        if str(c_path) not in counter_docs:
            counter_docs[str(c_path)] = load_json(c_path)
        p_record = json_pointer_value(producer_docs[str(p_path)], a_record["producer_pointer"])
        c_record = json_pointer_value(counter_docs[str(c_path)], a_record["counter_pointer"])
        p_hash = canonical_json_sha(p_record)
        if p_hash != a_record["producer_record_sha256_canonical_json"]:
            raise ValueError(f"title delta P payload hash mismatch: {a_record['category']} {a_record['index']}")
        if c_record.get("record_sha256_canonical_json") != p_hash:
            raise ValueError(f"title delta C payload does not review exact P record: {a_record['category']} {a_record['index']}")
        anchor = p_record.get("anchor") or p_record.get("source_anchor") or ""
        if anchor:
            unresolved_source_anchors.add(anchor)
        source_line_record = None
        source_line_lock = None
        if p_record.get("source_file") and p_record.get("line_1_based"):
            source_use_path = resolve_project_path(p_record["source_file"])
            title_delta_input_paths.add(source_use_path)
            line_no = int(p_record["line_1_based"])
            if str(source_use_path) not in source_use_lines:
                source_use_lines[str(source_use_path)] = source_use_path.read_text(encoding="utf-8-sig").splitlines()
                source_use_hashes[str(source_use_path)] = file_sha(source_use_path)
            lines = source_use_lines[str(source_use_path)]
            line = lines[line_no - 1] if 1 <= line_no <= len(lines) else ""
            source_line_record = json.loads(line) if line else None
            if not source_line_record or source_line_record.get("source_anchor") != anchor or source_line_record.get("surface") != p_record.get("surface"):
                raise ValueError(f"title delta source-use locator mismatch: {a_record['category']} {a_record['index']}")
            source_line_lock = {"path": rel(source_use_path), "sha256": source_use_hashes[str(source_use_path)], "line_1_based": line_no}
        title_delta_joined.append({
            "category": a_record["category"], "index": a_record["index"],
            "A_record": a_record, "P_record": p_record, "C_record": c_record,
            "P_after_field_as_locked": p_record.get("new", p_record.get("new_head", p_record.get("new_value", ""))),
            "source_use_map_record": source_line_record, "source_use_map_lock": source_line_lock,
            "source_context": None,
        })
    paragraphs_path = paths["old_paragraphs"]
    paragraphs_sha = file_sha(paragraphs_path)
    paragraph_by_id = {}
    with paragraphs_path.open("r", encoding="utf-8") as paragraph_stream:
        for line in paragraph_stream:
            paragraph = json.loads(line)
            paragraph_id = paragraph.get("paragraph_id")
            if paragraph_id in unresolved_source_anchors:
                paragraph_by_id[paragraph_id] = paragraph
    for joined in title_delta_joined:
        p_record = joined["P_record"]
        anchor = p_record.get("anchor") or p_record.get("source_anchor") or ""
        paragraph = paragraph_by_id.get(anchor)
        if paragraph:
            if joined["category"] == "dasi_uses" and p_record.get("source_sha256") != paragraph.get("critical_sha256"):
                raise ValueError(f"title DaSi source witness mismatch at {anchor}")
            joined["source_context"] = {
                "kind": "old-B571-paragraph",
                "witness_path": rel(paragraphs_path), "witness_sha256": paragraphs_sha,
                "paragraph_record": paragraph,
            }
            unresolved_source_anchors.discard(anchor)
        elif anchor.endswith("#heading"):
            joined["source_context"] = {
                "kind": "old-B571-chapter-heading-anchor",
                "witness_path": rel(paragraphs_path), "witness_sha256": paragraphs_sha,
                "paragraph_stream_status": "chapter-heading anchors are not paragraph records in this witness file",
                "anchor": anchor, "surface": p_record.get("surface", ""),
                "span_zero_based": p_record.get("span_0_based"),
                "source_sha256_as_locked_in_P": p_record.get("source_sha256", ""),
                "source_title_as_locked_in_P": p_record.get("source_title", ""),
            }
            unresolved_source_anchors.discard(anchor)
        elif joined["category"] == "dasi_uses":
            raise ValueError(f"title DaSi actual use lacks exact locked paragraph: {anchor}")
    if unresolved_source_anchors:
        raise ValueError(f"title delta source anchors missing from locked old witness: {len(unresolved_source_anchors)}")
    inherited_use_context = [
        {"package": "persons", "source": source_lock(persons_use, "effective C use-review inherited through package A"), "payload_text": persons_use.read_text(encoding="utf-8-sig")},
        {"package": "organizations", "source": source_lock(org_use_current, "effective current organization use decisions"), "payload_rows": org_use_current_rows},
        {"package": "organizations", "source": source_lock(org_use_inherited, "effective inherited organization use decisions"), "payload_rows": org_use_inherited_rows},
        {"package": "titles", "source": source_lock(ATT / "M3-titles-20261011-delegated-final/delta-adjudication.json", "effective title package delta; late local As supersede only their exact spans"), "joined_record_count": len(title_delta_joined), "payload_file": "title-inherited-delta-use-after.jsonl"},
        {"package": "0080", "source": source_lock(paths["use_0080_delta"], "complete inherited use delta payload"), "row_count": len(use_0080_delta)},
        {"package": "0080", "source": source_lock(paths["use_0080_coverage"], "complete inherited use coverage payload"), "row_count": len(use_0080_coverage)},
    ]

    # Hash-lock all direct input files used in this preparation.
    input_paths = set(paths.values())
    person_a_file = ATT / "M3-persons-20261007-complete/adjudication.md"
    person_c_counter = ROOT / "build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/counter-review.md"
    person_p_producers = [ROOT / "build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/producer.md", ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/producer.md"]
    input_paths.update([reservation_path, orga / "P-choices.tsv", orga / "item-adjudication.tsv", orga / "C-item-opinions.tsv", orga / "P-use-map.tsv", orga / "C-use-dispositions.tsv", orga / "use-adjudication.tsv", orga / "construction-adjudication.tsv", orga / "supplement-heading-adjudication.tsv", orga / "P-n2-sources.md", orga_c_source_review, orga / "adjudication.md", orgspan / "exact-adoptions.json", orgspan / "use-adjudication.tsv", orgspan / "operation-adjudication.tsv", orgspan / "adjudication.md", daomo / "field-adjudication.json", daomo / "combination-adjudication.json", daomo / "use-adjudication.jsonl", daomo / "adjudication.md", residual / "P-precise-payload.json", residual / "adoption-index.json", residual / "adjudication.md", interfaces / "P-precise-payload.json", interfaces / "adoption-index.json", interfaces / "adjudication.md", overlay_dir / "P-actual-use-routes.jsonl", overlay_dir / "P-local-use-bindings.json", overlay_dir / "P-local-use-decisions.json", overlay_dir / "C-route-dispositions.tsv", overlay_dir / "C-local-use-review.json", overlay_dir / "C-delta-review.json", person_a_file, person_c_items, person_c_use, person_c_counter, *person_p_decisions.values(), *person_p_producers, persons_use, org_use_current, org_use_inherited, ATT / "M3-titles-20261011-delegated-final/item-adjudication.tsv", ATT / "M3-titles-20261011-delegated-final/form-adjudication.tsv", ATT / "M3-titles-20261011-delegated-final/adjudication.md", ATT / "M3-titles-20261011-delegated-final/input-locks.json", *title_delta_input_paths])
    input_paths.update([n2n4 / "producer.md", n2n4 / "precise-delta.json", n2n4_counter_review_path, n2n4_item_review_path, n2n4_use_review_path, n2n4_adjudication_path])
    for carrier in local_renderings + multi_expression + reuse_renderings:
        for evidence in carrier.get("review_evidence", []):
            evidence_path = evidence.get("path")
            evidence_sha = evidence.get("sha256")
            if evidence_path and evidence_sha:
                evidence_file = resolve_project_path(evidence_path)
                actual_evidence_sha = file_sha(evidence_file)
                if actual_evidence_sha != evidence_sha:
                    raise ValueError(f"rendering evidence hash mismatch: {evidence_path}: {actual_evidence_sha} != {evidence_sha}")
                input_paths.add(evidence_file)
    # Write actual candidate-preparation payloads.
    write_jsonl(OUT / "local-rendering-projections.jsonl", local_renderings)
    write_jsonl(OUT / "organizations-37-main-forms.jsonl", org_additions)
    write_jsonl(OUT / "effective-main-overrides.jsonl", main_overrides)
    write_jsonl(OUT / "multi-expression-holds.jsonl", multi_expression)
    write_jsonl(OUT / "existing-rendering-reuse.jsonl", reuse_renderings)
    write_jsonl(OUT / "owner-projection.jsonl", owner_rows)
    write_jsonl(OUT / "existing-precedent-bindings.jsonl", prec_payload)
    write_jsonl(OUT / "existing-explicit-n2-bindings.jsonl", explicit_payload)
    write_jsonl(OUT / "organizations-37-local-precedent-keys.jsonl", new_org_n2)
    write_jsonl(OUT / "organizations-37-n2-source-review-context.jsonl", [{
        "P_n2_sources_path": rel(n2_doc_path), "P_n2_sources_sha256": file_sha(n2_doc_path),
        "P_n2_sources_text": n2_doc_path.read_text(encoding="utf-8-sig"),
        "C_source_review_path": rel(orga_c_source_review), "C_source_review_sha256": file_sha(orga_c_source_review),
        "C_source_review_text": orga_c_source_review.read_text(encoding="utf-8-sig"),
        "limit": "Shared source-family explanations and citation dates are inherited from these locked P/C records; no new external research is asserted.",
    }])
    write_jsonl(OUT / "organizations-37-use-after.jsonl", org_use_after)
    write_jsonl(OUT / "organizations-37-use-units-after.jsonl", org_units_after)
    write_jsonl(OUT / "organizations-five-span-adoption.jsonl", [{"exact_adoptions": exact_spans, "A_use_rows": org_local_use_a, "A_operations": read_tsv(orgspan / "operation-adjudication.tsv")}])
    write_jsonl(OUT / "daomo-title-use-after.jsonl", daomo_after)
    write_jsonl(OUT / "daomo-title-field-and-combination-after.jsonl", [{"field_adjudication": daomo_fields, "combination_adjudication": daomo_combinations}])
    write_jsonl(OUT / "residual-title-organization-carriers-after.jsonl", [residual_payload])
    write_jsonl(OUT / "title-interface-operations-after.jsonl", [{"P_operations": interface_p["operations"], "C_operations": interface_c_ops, "A_operations": interface_a["operations"], "A_scope": interface_a["local_disposition"]}])
    write_jsonl(OUT / "title-interface-decisions-bindings-after.jsonl", [{"P_decisions": interface_decisions_p, "C_decisions": interface_decisions_c, "A_decisions": interface_a["local_decisions"], "P_bindings": interface_bindings_p, "A_bindings": interface_a["bindings"]}])
    write_jsonl(OUT / "title-interface-use-after.jsonl", interface_after)
    write_jsonl(OUT / "title-inherited-delta-use-after.jsonl", title_delta_joined)
    write_jsonl(OUT / "0080-name-analysis-inherited.jsonl", name_analysis_0080)
    write_jsonl(OUT / "0080-name-analysis-adjudication-context.jsonl", [{
        "P_candidate_path": rel(paths["0080_name_projection"]), "P_candidate_sha256": name_projection_source_sha,
        "P_producer_path": rel(n2n4 / "producer.md"), "P_producer_sha256": file_sha(n2n4 / "producer.md"),
        "P_precise_delta_path": rel(n2n4 / "precise-delta.json"), "P_precise_delta_sha256": file_sha(n2n4 / "precise-delta.json"),
        "C_counter_review_path": rel(n2n4_counter_review_path), "C_counter_review_sha256": file_sha(n2n4_counter_review_path),
        "C_item_review_path": rel(n2n4_item_review_path), "C_item_review_sha256": file_sha(n2n4_item_review_path),
        "A_task_id": n2n4_a_task_id, "A_adjudication_path": rel(n2n4_adjudication_path),
        "A_adjudication_sha256": n2n4_adjudication_sha, "A_adjudication_text": n2n4_adjudication_text,
        "C_counter_review_text": n2n4_counter_review_text,
    }])
    write_jsonl(OUT / "0080-use-delta-adjudicated.jsonl", c_use_joined_0080)
    write_jsonl(OUT / "0080-use-delta-inherited.jsonl", use_0080_delta)
    write_jsonl(OUT / "0080-use-coverage-inherited.jsonl", use_0080_coverage)
    write_jsonl(OUT / "inherited-effective-use-payloads.jsonl", inherited_use_context)

    # Lock every source path/hash pair carried inside the delivered payloads, including nested inherited P/C/A evidence.
    verified_embedded_sources = {}
    def collect_locked_refs(value):
        if isinstance(value, dict):
            path_hash_pairs = []
            for field, source_path in value.items():
                hash_field = "sha256" if field == "path" else f"{field[:-5]}_sha256" if field.endswith("_path") else ""
                source_sha = value.get(hash_field) if hash_field else None
                if isinstance(source_path, str) and isinstance(source_sha, str) and re.fullmatch(r"[0-9A-Fa-f]{64}", source_sha):
                    path_hash_pairs.append((source_path, source_sha))
            for source_path, source_sha in path_hash_pairs:
                source_file = resolve_project_path(source_path)
                source_key = str(source_file.resolve()).casefold()
                prior_sha = verified_embedded_sources.get(source_key)
                if prior_sha and prior_sha.upper() != source_sha.upper():
                    raise ValueError(f"conflicting embedded source hashes for {source_path}: {prior_sha} != {source_sha}")
                actual_source_sha = prior_sha or file_sha(source_file)
                if actual_source_sha.upper() != source_sha.upper():
                    raise ValueError(f"embedded source hash mismatch: {source_path}: {actual_source_sha} != {source_sha}")
                verified_embedded_sources[source_key] = actual_source_sha
                input_paths.add(source_file)
            for nested in value.values():
                collect_locked_refs(nested)
        elif isinstance(value, list):
            for nested in value:
                collect_locked_refs(nested)

    for payload_path in sorted(OUT.glob("*.jsonl")):
        for line_number, line in enumerate(payload_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                collect_locked_refs(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid generated JSONL before source-lock closure: {payload_path.name}:{line_number}") from exc
    input_locks = [source_lock(p, "read-only locked input") for p in sorted(input_paths, key=lambda x: rel(x))]

    multi_ids = {x["item_id"] for x in multi_expression}
    reused_ids = {x["item_id"] for x in reuse_renderings}
    local_ids = {x["item_id"] for x in local_renderings}
    if len(local_renderings) != 632 or len(multi_ids) != 3 or reused_ids != {"NOM-001452"} or local_ids & multi_ids or local_ids & reused_ids:
        raise ValueError(f"rendering coverage reconciliation failed: local={len(local_renderings)}, multi={len(multi_ids)}, reuse={reused_ids}")
    if len(owner_rows) != 673:
        raise ValueError(f"owner projection row count unexpected: {len(owner_rows)}")
    if any(re.search(r"\b(?:REND|ENPR|TERM|ENT|FORM|NAME|ALIAS|TERMVAR)-\d+", x.get("local_rendering_key", "")) for x in local_renderings + org_additions):
        raise ValueError("a local rendering key resembles an allocated standard ID")
    if any(x.get("rendering_id") == "REND-004264" and x.get("english_form") != "Great Heavenly Venerable Song Tian" for x in [song_rows[0]]):
        raise ValueError("reused REND row does not match the locked selection")

    blank_owner_count = sum(1 for x in owner_rows if x.get("item_id") in gap_by_id and not x.get("canonical_owner_id"))
    missing_owner_record_count = sum(1 for x in owner_rows if x.get("item_id") in gap_by_id and x.get("canonical_owner_id") and not x.get("owner_record_present"))
    if missing_owner_record_count:
        raise ValueError(f"existing owner IDs without exact termbase rows: {missing_owner_record_count}")

    blank_owner_by_package = {
        pkg: sum(1 for x in owner_rows if x.get("item_id") in gap_by_id and x.get("package") == pkg and not x.get("canonical_owner_id"))
        for pkg in sorted(scope)
    }
    blank_owner_summary = ", ".join(f"{pkg}: {count}" for pkg, count in sorted(blank_owner_by_package.items()))
    title_delta_categories = {}
    for x in title_delta_joined:
        title_delta_categories[x["category"]] = title_delta_categories.get(x["category"], 0) + 1
    org_citation_urls = [c for x in new_org_n2 for c in x["url_citations"]]
    counts = {
        "package_main_selection_rows_inherited": len(selected_by_id),
        "selected_main_form_gaps": len(gap_by_id), "gap_counts_by_package": got_gap_counts,
        "local_rendering_references_for_selected_forms": len(local_renderings),
        "reserved_organization_main_forms": len(org_additions),
        "effective_main_override_records": len(main_overrides),
        "multi_expression_rows_held_for_final_P_confirmation": len(multi_expression),
        "existing_exact_rendering_rows_reused": len(reuse_renderings),
        "owner_projection_rows": len(owner_rows), "owner_projection_blank_existing_items": blank_owner_count,
        "owner_projection_blank_by_package": blank_owner_by_package,
        "existing_precedent_source_binding_rows": len(prec_payload), "existing_explicit_n2_binding_rows": len(explicit_payload),
        "organizations_37_local_precedent_associations": len(new_org_n2),
        "organizations_37_cited_source_urls": len(org_citation_urls),
        "organizations_37_urls_matched_to_source_registry": sum(1 for x in org_citation_urls if x["source_registry_records"]),
        "organization_addition_use_routes": len(org_use_after), "organization_addition_effective_units": len(org_units_after),
        "daomo_title_actual_use_spans": len(daomo_after), "title_interface_actual_use_routes": len(interface_after),
        "title_interface_operations": len(interface_p["operations"]), "title_interface_decisions": len(interface_decisions_p),
        "effective_main_values_changed_by_local_A": sum(1 for x in main_overrides if x["base_selected_english"] != x["effective_english_after"]),
        "title_interface_bindings": len(interface_bindings_p), "0080_inherited_use_delta_rows": len(use_0080_delta),
        "0080_inherited_use_coverage_rows": len(use_0080_coverage), "0080_inherited_name_analysis_rows": len(name_analysis_0080),
        "0080_C_joined_use_delta_rows": len(c_use_joined_0080),
        "title_inherited_delta_records_joined_P_C_A": len(title_delta_joined),
        "title_inherited_delta_category_counts": title_delta_categories,
        "title_inherited_delta_source_contexts_attached": sum(1 for x in title_delta_joined if x["source_context"]),
        "title_inherited_Nie_source_use_map_records": sum(1 for x in title_delta_joined if x["source_use_map_record"]),
    }
    verification = {
        "input_hashes_match_host_supplied_locks": True,
        "ED03_counts_reconciled": True,
        "source_P_C_A_payload_joins_checked": True,
        "local_keys_only_for_new_renderings": True,
        "reserved_NOM_range_consumed_without_new_NOM_allocation": True,
        "no_new_REND_ENPR_TERM_ENT_FORM_NAME_ALIAS_TERMVAR_ids": True,
        "existing_values_unchanged_except_adopted_local_A_overlays": True,
        "no_receipts_or_acceptance_state_written": True,
        "base_candidate_validator_status": "inherited from ED03 handoff: 18 nomenclature errors and 29 termbase errors; not rerun or treated as accepted",
        "counts": counts,
    }
    write_json(OUT / "verification.json", verification)

    manifest = {
        "purpose": "Mechanical M3 English materialization handoff for persons, organizations, titles and 0080",
        "preparation_script": {"path": rel(SCRIPT), "sha256": file_sha(SCRIPT)},
        "base_delivery": {"handoff": rel(paths["base_handoff"]), "handoff_sha256": file_sha(paths["base_handoff"]), "manifest": rel(paths["base_manifest"]), "manifest_sha256": file_sha(paths["base_manifest"])},
        "scope": counts,
        "local_key_contract": "local-rendering::<NOM-id>; reserved NOM IDs appear only where the root has already reserved them; no standard REND/ENPR/TERM/ENT/FORM/NAME/ALIAS/TERMVAR IDs are allocated",
        "source_version_limit": "Inherited literary P/C/A were made against B571/D82B. D9A4 M1 is current, but M2 is stale; this output performs no new English research and no new source-version acceptance binding.",
        "not_performed": ["literary selection", "new English precedent research", "P/C/A review", "formal ID allocation", "formal merge", "acceptance", "M4/TP5", "pilot or full translation"],
    }
    write_json(OUT / "manifest.json", manifest)

    output_locks = []
    for p in sorted([x for x in OUT.iterdir() if x.is_file() and x.name != "handoff-locks.json"], key=lambda x: x.name):
        output_locks.append({"path": rel(p), "sha256": file_sha(p), "bytes": p.stat().st_size})
    write_json(OUT / "handoff-locks.json", {"input_locks": input_locks, "output_locks": output_locks, "lock_contract": "No task identity or editorial role is asserted here; source Codex IDs remain exactly those in the locked P/C/A inputs."})

    multi_list = ", ".join(x["item_id"] + " (" + x["english_main_before_local_A"] + ")" for x in multi_expression)
    handoff = f"""# Persons / organizations / titles / 0080 materialization handoff

This is a mechanical, job-local candidate preparation. It is not a new P/C/A, formal merge, receipt, or acceptance. The selected values below come from the exact locked effective A and P/C payloads; this job adds no literary decision and no external English research.

## Delivered scope

- ED03 covers 1,033 selected forms in these four streams. Its 636 rendering gaps reconcile to persons 126, organizations 188, titles 321, and 0080 one.
- The 632 single-form gaps receive explicit local rendering keys and exact `english_form` values with P/C/A source evidence. Six rows whose former exact REND is rejected remain linked to that unchanged history; the local values do not rewrite those rows.
- Three single-field multi-expression items are held as complete evidence records for final P representation confirmation: {multi_list}.
- NOM-001452 is linked to its existing exact REND-004264 row, with its shortlisted status and all prior alternatives unchanged. REND-003252 and REND-003253 are not used as the selected row.
- The 37 organization names use the root's reserved NOM-003359–NOM-003395 mapping (37 objects only). Their English A values, exact P six-test payloads, C opinions and A reasons are present. Seven interfaces and two White Tiger uses do not create objects.
- Local A after-values are materialized for the organization 1,239-route map and five-span successor, all 260 Daomo title spans, four residual carrier operations / three uses, and all 25 title-interface operations with their 110 bindings and 287 joined P/C/A routes. The full inherited 0080 use delta and coverage payloads (487 and 553 rows) are included.
- The complete inherited title delta is joined record-by-record across all 425 A entries, exact P payload pointers, exact C review pointers, and the locked B571 paragraph witness for paragraph anchors. Chapter-heading anchors retain their exact P surface, span and source hash; no heading line is reconstructed. The 175 Nie and 106 DaSi use records carry located source context and their stated limits. These are inherited records, not reopened adjudications.
- The exact 252-row 0080 NAME projection from the locked producer-candidate is joined to its existing candidate rows and C item opinions under the effective A. All projected fields match the existing rows. The 487 actual-use rows are joined one-to-one with C review reasons and their coverage references; all 553 coverage rows are retained. No M2 successor binding is made.

## Owner and precedent projection

Existing owner pointers are copied only where the current candidate table already records them and the exact ENT/TERM row exists. The 389 blank owner pointers remain blank ({blank_owner_summary}); the 37 reserved organization objects receive no inferred owner ID. The local N2 keys for the 37 organization names retain the exact source rows, cited URLs, P-stated access dates, matched source-registry records where present, and scope limits without assigning ENPR IDs. Existing ENPR/source-binding rows and explicit 0080 bindings are preserved verbatim.

## Version and unresolved work

Inherited English decisions and actual-use records remain on their exact older B571/D82B witness. Current M1 is D9A4, while current M2 remains stale; this handoff therefore does not bind the old English decisions to the new Chinese/M2 chain. The two Daomo spans marked with a source dependency retain only the adjudicated Ancestor forms and their rebind condition; no Heavenly is added. Four Daomo shape questions remain unresolved and are not expanded into full English names.

The current ED03 candidate still carries its reported validator findings (18 nomenclature, 29 termbase). This stream ran targeted hash, scope-count, ID, and payload-join checks only; those existing findings were not converted into a green acceptance claim. See `verification.json`, `manifest.json`, and `handoff-locks.json`.

## Files

The generated JSONL files are the merge-ready local-key payloads. `local-rendering-projections.jsonl`, `owner-projection.jsonl`, `existing-precedent-bindings.jsonl`, and `existing-explicit-n2-bindings.jsonl` connect them to exact ED03 rows without assigning IDs. `organizations-37-use-after.jsonl`, `organizations-37-use-units-after.jsonl`, `title-inherited-delta-use-after.jsonl`, `daomo-title-use-after.jsonl`, `residual-title-organization-carriers-after.jsonl`, `title-interface-use-after.jsonl`, `0080-name-analysis-inherited.jsonl`, and the 0080 use files carry actual payloads and limits. `0080-name-analysis-adjudication-context.jsonl` retains the package P/C/A context. Unsupported strategy, register, etymology, and owner identity are not inferred from the selected English.
"""
    (OUT / "handoff.md").write_text(handoff, encoding="utf-8", newline="\n")
    # Lock all generated outputs, the handoff, and the reproducible local script; omit only this lock itself.
    output_locks = []
    for p in sorted([x for x in OUT.iterdir() if x.is_file() and x.name != "handoff-locks.json"], key=lambda x: x.name):
        output_locks.append({"path": rel(p), "sha256": file_sha(p), "bytes": p.stat().st_size})
    output_locks.append(source_lock(SCRIPT, "job-local reproducible materializer"))
    write_json(OUT / "handoff-locks.json", {"input_locks": input_locks, "output_locks": output_locks, "lock_contract": "No task identity or editorial role is asserted here; source Codex IDs remain exactly those in the locked P/C/A inputs."})
    print(json.dumps({"output": rel(OUT), "counts": counts, "files": len(output_locks), "input_locks": len(input_locks)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
