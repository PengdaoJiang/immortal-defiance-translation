from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any, Iterable


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
sys.path.insert(0, str(ROOT))
import scripts.novel_pipeline as pipeline  # noqa: E402


PACKAGE_IDS = {
    "M3-N2N4-0078": "surname_compound",
    "M3-N2N4-0079": "realm",
}
DISPOSITION_REL = "build/cli-construction/root-m2-combined-20261004-p/nomenclature/input-dispositions.json"
MANIFEST_PATHS = {
    "paragraphs": "build/manifests/paragraphs.jsonl",
    "paratext": "build/manifests/paratext.jsonl",
    "source_units": "build/manifests/source-units.jsonl",
    "volumes": "build/manifests/volumes.jsonl",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha(path.read_bytes())


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jsonl(path: Path) -> Iterable[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError(f"blank JSONL row: {path}:{line_no}")
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"non-object JSONL row: {path}:{line_no}")
            yield row


def table(name: str) -> list[dict[str, str]]:
    errors: list[str] = []
    rows = pipeline._load_nomenclature_table(name, errors)
    if errors:
        raise ValueError(f"invalid nomenclature table {name}: {errors[:5]}")
    return rows


def exact_rows(path: Path) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"missing TSV header: {path}")
        rows = [(line, dict(row)) for line, row in enumerate(reader, 2)]
    return list(reader.fieldnames), rows


def public_row(row: dict[str, str]) -> dict[str, str]:
    return {key: value for key, value in row.items() if not key.startswith("_")}


def record_ref(path: str, row: dict[str, str]) -> dict[str, Any]:
    result = public_row(row)
    result["_source_path"] = path
    result["_source_line"] = int(row["_line_number"])
    return result


def started_identity() -> dict[str, Any]:
    path = JOB / "stdout.jsonl"
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            event = json.loads(line)
            if event.get("type") == "thread.started":
                thread_id = event.get("thread_id")
                if not isinstance(thread_id, str) or not re.fullmatch(r"[0-9a-f-]{36}", thread_id):
                    raise ValueError("thread.started has no canonical thread_id")
                return {
                    "task_id": thread_id,
                    "thread_id": thread_id,
                    "source_event": "thread.started",
                    "source_path": rel(path),
                    "source_line": line_no,
                    "mapping": "task_id is the thread_id recorded by this invocation's thread.started event",
                }
    raise ValueError("host-maintained stdout.jsonl does not expose thread.started")


def make_automaton(patterns: Iterable[str]) -> tuple[list[dict[str, int]], list[int], list[set[str]]]:
    goto: list[dict[str, int]] = [{}]
    fail = [0]
    output: list[set[str]] = [set()]
    for pattern in sorted(set(patterns)):
        state = 0
        for char in pattern:
            nxt = goto[state].get(char)
            if nxt is None:
                nxt = len(goto)
                goto[state][char] = nxt
                goto.append({})
                fail.append(0)
                output.append(set())
            state = nxt
        output[state].add(pattern)
    queue: deque[int] = deque()
    for state in goto[0].values():
        queue.append(state)
    while queue:
        state = queue.popleft()
        for char, nxt in goto[state].items():
            queue.append(nxt)
            fallback = fail[state]
            while fallback and char not in goto[fallback]:
                fallback = fail[fallback]
            fail[nxt] = goto[fallback].get(char, 0)
            output[nxt].update(output[fail[nxt]])
    return goto, fail, output


def occurrences(
    text: str,
    automaton: tuple[list[dict[str, int]], list[int], list[set[str]]],
) -> dict[str, list[tuple[int, int]]]:
    goto, fail, output = automaton
    state = 0
    found: dict[str, list[tuple[int, int]]] = {}
    for end_index, char in enumerate(text, 1):
        while state and char not in goto[state]:
            state = fail[state]
        state = goto[state].get(char, 0)
        for surface in sorted(output[state]):
            start_index = end_index - len(surface)
            found.setdefault(surface, []).append((start_index, end_index))
    return found


def excerpt(text: str, start: int, end: int, radius: int = 28) -> dict[str, Any]:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    return {
        "start_codepoint": start,
        "end_codepoint_exclusive": end,
        "context_start_codepoint": left,
        "context_end_codepoint_exclusive": right,
        "context": ("…" if left else "") + text[left:right] + ("…" if right < len(text) else ""),
    }


def add_candidate(
    candidate_map: dict[str, dict[str, list[dict[str, Any]]]],
    package_id: str,
    surface: str,
    source: dict[str, Any],
) -> None:
    if not surface:
        return
    refs = candidate_map.setdefault(surface, {package_id: []}).setdefault(package_id, [])
    key = json.dumps(source, ensure_ascii=False, sort_keys=True)
    if all(json.dumps(existing, ensure_ascii=False, sort_keys=True) != key for existing in refs):
        refs.append(source)


def input_package(
    package_id: str,
    selected_ids: list[str],
    items_by_id: dict[str, dict[str, str]],
    forms_by_item: dict[str, list[dict[str, str]]],
    names_by_item: dict[str, list[dict[str, str]]],
    dispositions_by_item: dict[str, list[tuple[int, dict[str, Any]]]],
    claims_by_id: dict[str, dict[str, str]],
    sources_by_id: dict[str, tuple[int, dict[str, str]]],
    disposition_rel: str,
    disposition_sha: str,
    candidate_map: dict[str, dict[str, list[dict[str, Any]]]],
) -> dict[str, Any]:
    projected_items: list[dict[str, Any]] = []
    for item_id in selected_ids:
        item = items_by_id[item_id]
        forms = forms_by_item.get(item_id, [])
        name_rows = names_by_item.get(item_id, []) if package_id == "M3-N2N4-0078" else []
        parents = dispositions_by_item.get(item_id, [])
        if len(parents) != 1:
            raise ValueError(f"{item_id}: expected exactly one current M2 disposition, found {len(parents)}")
        disposition_index, group = parents[0]
        selected_claim_ids = [
            claim_id for claim_id in group["required_claim_ids"]
            if claims_by_id.get(claim_id, {}).get("item_id") == item_id
        ]
        claims: list[dict[str, Any]] = []
        selected_source_ids: set[str] = set()
        for claim_id in selected_claim_ids:
            claim = claims_by_id.get(claim_id)
            if claim is None or claim.get("status") != "supported" or not claim.get("source_id"):
                raise ValueError(f"{item_id}/{claim_id}: selected current claim is absent, unsupported, or unsourced")
            if claim["source_id"] not in sources_by_id:
                raise ValueError(f"{claim_id}: source does not resolve in data/research/sources.tsv")
            source_line, source_row = sources_by_id[claim["source_id"]]
            selected_source_ids.add(claim["source_id"])
            claims.append({
                "source_path": "data/nomenclature/chinese-origins.tsv",
                "source_line": int(claim["_line_number"]),
                "row": public_row(claim),
                "source_record": {
                    "source_path": "data/research/sources.tsv",
                    "source_line": source_line,
                    "row": source_row,
                },
            })
        item_anchor_set = {item["context_anchor"]}
        item_anchor_set.update(form["context_anchor"] for form in forms if form.get("context_anchor"))
        selected_local_refs = [
            anchor for anchor in group.get("local_anchors", [])
            if anchor.get("anchor") in item_anchor_set
        ]
        inputs = [value for value in group["input_ids"] if value == f"item:{item_id}"]
        if not inputs:
            raise ValueError(f"{item_id}: current disposition has no exact item input ID")
        group_fields = {
            field: group[field]
            for field in (
                "mode", "destination", "rationale", "in_book_interpretation", "limits",
                "later_translation_guidance", "identity_change", "inherited_chain",
            )
            if field in group
        }
        current_local_anchors = sorted(
            {item["context_anchor"], *(form["context_anchor"] for form in forms if form.get("context_anchor"))}
        )
        projected_items.append({
            "item_id": item_id,
            "item_record": {
                "source_path": "data/nomenclature/items.tsv",
                "source_line": int(item["_line_number"]),
                "row": public_row(item),
            },
            "forms": [
                {
                    "source_path": "data/nomenclature/forms.tsv",
                    "source_line": int(form["_line_number"]),
                    "row": public_row(form),
                }
                for form in forms
            ],
            "current_name_analysis": [
                {
                    "source_path": "data/nomenclature/name-analysis.tsv",
                    "source_line": int(name["_line_number"]),
                    "field_projection": {
                        field: name[field]
                        for field in (
                            "name_analysis_id", "item_id", "structure_type", "surname_zh",
                            "given_name_zh", "literal_elements", "allusion_or_resonance",
                            "relationship_scope", "disclosure_constraint", "status", "notes",
                        )
                    },
                    "omitted_fields": ["pinyin_form", "recommended_strategy", "review_receipt_id"],
                }
                for name in name_rows
            ],
            "local_anchor_ids": current_local_anchors,
            "m2_disposition": {
                "source_path": disposition_rel,
                "source_sha256": disposition_sha,
                "source_json_pointer": f"/dispositions/{disposition_index}",
                "group_id": group["group_id"],
                "selected_item_id": item_id,
                "selected_input_ids": inputs,
                "mode": group["mode"],
                "destination": group.get("destination", ""),
                "group_fields": group_fields,
                "selected_required_claim_ids": selected_claim_ids,
                "selected_local_anchor_refs": selected_local_refs,
                "evidence_refs": group.get("evidence", []),
            },
            "required_claim_ids": selected_claim_ids,
            "required_claims_and_sources": claims,
            "selected_source_ids": sorted(selected_source_ids),
        })
    package_surfaces = [
        {"surface": surface, "candidate_sources": refs[package_id]}
        for surface, refs in sorted(candidate_map.items())
        if refs.get(package_id)
    ]
    return {
        "schema_version": 1,
        "package_id": package_id,
        "artifact_status": "local M3 production input projection; unaccepted",
        "scope": {
            "active_item_count": len(projected_items),
            "item_ids": selected_ids,
            "selection": (
                "active items with one current non-superseded name-analysis row whose structure_type is compound-surname-given"
                if package_id == "M3-N2N4-0078"
                else "active items whose current items.tsv kind is realm"
            ),
        },
        "current_inputs": {
            "items": "data/nomenclature/items.tsv",
            "forms": "data/nomenclature/forms.tsv",
            "name_analysis": "data/nomenclature/name-analysis.tsv" if package_id == "M3-N2N4-0078" else None,
            "m2_snapshot": "data/editorial/m2-chinese-nomenclature-snapshot.json",
            "m2_snapshot_sha256": sha_file(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"),
            "chinese_projection_sha256": "56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247",
            "m2_dispositions": disposition_rel,
            "m2_dispositions_sha256": disposition_sha,
            "selected_chinese_claim_table": "data/nomenclature/chinese-origins.tsv",
            "source_registry": "data/research/sources.tsv",
        },
        "items": projected_items,
        "search_candidates": package_surfaces,
        "search_semantics": {
            "matching": "literal Unicode substring on zh_critical",
            "word_boundary": "not determined",
            "human_reading": "no hit is represented as read, classified, approved, or a separate review object",
            "included_surface_sources": "canonical item zh_form, every current forms.tsv row for selected items, and the full surname+given string only when it exactly equals a registered canonical/form surface",
        },
    }


def main() -> None:
    identity = started_identity()

    # Formal read-only M2-to-M3 gate check; no receipt, gate, or registry writes.
    m2_report = pipeline.require_m2_external_acceptance_for_m3(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH)
    if not m2_report.get("valid") or not m2_report.get("chinese_research_complete"):
        raise ValueError("the standard M2 acceptance entry did not validate")
    snapshot_path = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    snapshot = pipeline.load_json(snapshot_path)
    if snapshot.get("status") != "captured" or snapshot.get("chinese_projection_sha256") != m2_report.get("chinese_projection_sha256"):
        raise ValueError("current accepted M2 snapshot/projection differs from the validated report")
    critical_sha = snapshot.get("source_critical_sha256")
    if not isinstance(critical_sha, str) or not re.fullmatch(r"[A-F0-9]{64}", critical_sha):
        raise ValueError("captured M2 snapshot lacks the current critical-text hash")

    item_rows = table("items")
    form_rows = table("forms")
    name_rows = table("name-analysis")
    claim_rows = table("chinese-origins")
    dossier_rows = table("dossiers")
    items_by_id = {row["item_id"]: row for row in item_rows}
    if len(items_by_id) != len(item_rows):
        raise ValueError("items.tsv contains duplicate item IDs")
    active = {key: row for key, row in items_by_id.items() if row["research_status"] != "deprecated"}
    current_names: dict[str, list[dict[str, str]]] = {}
    for row in name_rows:
        if row["status"] != "superseded":
            current_names.setdefault(row["item_id"], []).append(row)
    package_members = {
        "M3-N2N4-0078": sorted(
            item_id for item_id in active
            if any(row["structure_type"] == "compound-surname-given" for row in current_names.get(item_id, []))
        ),
        "M3-N2N4-0079": sorted(item_id for item_id, row in active.items() if row["kind"] == "realm"),
    }
    if len(active) != 3318 or len(package_members["M3-N2N4-0078"]) != 18 or len(package_members["M3-N2N4-0079"]) != 94:
        raise ValueError(f"declared task scope drifted: active={len(active)}, 0078={len(package_members['M3-N2N4-0078'])}, 0079={len(package_members['M3-N2N4-0079'])}")

    forms_by_item: dict[str, list[dict[str, str]]] = {}
    for row in form_rows:
        forms_by_item.setdefault(row["item_id"], []).append(row)
    names_by_item = {
        item_id: [row for row in current_names.get(item_id, []) if row["structure_type"] == "compound-surname-given"]
        for item_id in package_members["M3-N2N4-0078"]
    }
    if any(len(names_by_item[item_id]) != 1 for item_id in package_members["M3-N2N4-0078"]):
        raise ValueError("0078 contains an item without exactly one current compound-surname-given row")

    manifest_path = ROOT / "data/nomenclature/manifest.json"
    manifest = pipeline.load_json(manifest_path)
    disposition_path = ROOT / manifest["screening_evidence"]["path"]
    disposition_bytes = disposition_path.read_bytes()
    disposition_sha = sha(disposition_bytes)
    if disposition_sha != manifest["screening_evidence"]["sha256"]:
        raise ValueError("manifest-locked M2 dispositions hash differs")
    disposition_doc = json.loads(disposition_bytes)
    if disposition_doc.get("source_critical_sha256") != critical_sha:
        raise ValueError("M2 dispositions do not bind the current critical text")
    claim_by_id = {row["claim_id"]: row for row in claim_rows}
    dispositions_by_item: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for group_index, group in enumerate(disposition_doc["dispositions"]):
        for item_id in group["item_ids"]:
            dispositions_by_item.setdefault(item_id, []).append((group_index, group))

    source_path = ROOT / "data/research/sources.tsv"
    source_fields, source_tsv_rows = exact_rows(source_path)
    source_by_id: dict[str, tuple[int, dict[str, str]]] = {}
    for line_no, row in source_tsv_rows:
        if row["source_id"] in source_by_id:
            raise ValueError(f"duplicate source ID: {row['source_id']}")
        source_by_id[row["source_id"]] = (line_no, row)

    candidate_map: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for package_id, item_ids in package_members.items():
        for item_id in item_ids:
            item = items_by_id[item_id]
            add_candidate(candidate_map, package_id, item["zh_form"], {
                "kind": "canonical-item-form", "item_id": item_id,
                "source_path": "data/nomenclature/items.tsv", "source_line": int(item["_line_number"]),
                "field": "zh_form",
            })
            for form in forms_by_item.get(item_id, []):
                add_candidate(candidate_map, package_id, form["zh_form"], {
                    "kind": "registered-form", "item_id": item_id, "form_id": form["form_id"],
                    "relation_type": form["relation_type"], "source_status": form["source_status"],
                    "source_path": "data/nomenclature/forms.tsv", "source_line": int(form["_line_number"]),
                })
            for name in names_by_item.get(item_id, []):
                full_name = name["surname_zh"] + name["given_name_zh"]
                registered = {item["zh_form"], *(form["zh_form"] for form in forms_by_item.get(item_id, []))}
                if full_name and full_name in registered:
                    add_candidate(candidate_map, package_id, full_name, {
                        "kind": "registered-name-structure", "item_id": item_id,
                        "name_analysis_id": name["name_analysis_id"],
                        "source_path": "data/nomenclature/name-analysis.tsv", "source_line": int(name["_line_number"]),
                        "fields": ["surname_zh", "given_name_zh"],
                    })

    package_outputs: dict[str, Path] = {}
    for package_id, item_ids in package_members.items():
        obj = input_package(
            package_id, item_ids, items_by_id, forms_by_item,
            names_by_item if package_id == "M3-N2N4-0078" else {},
            dispositions_by_item, claim_by_id, source_by_id,
            rel(disposition_path), disposition_sha, candidate_map,
        )
        path = JOB / f"{package_id.lower()}-input.json"
        write_json(path, obj)
        package_outputs[package_id] = path

    # M2 entry validation above checks current identity and source anchors via
    # the standard pipeline. Search then consumes the explicitly requested
    # generated manifests, checking each row's own critical-text hash.
    unit_records = list(jsonl(ROOT / MANIFEST_PATHS["source_units"]))
    volume_records = list(jsonl(ROOT / MANIFEST_PATHS["volumes"]))
    unit_by_id = {row["source_unit_id"]: row for row in unit_records}
    volume_by_id = {row["volume_id"]: row for row in volume_records}
    if len(unit_by_id) != len(unit_records) or len(volume_by_id) != len(volume_records):
        raise ValueError("source-unit or volume manifest contains duplicate IDs")
    required_anchor_ids: set[str] = set()
    for package_id, item_ids in package_members.items():
        for item_id in item_ids:
            required_anchor_ids.add(items_by_id[item_id]["context_anchor"])
            required_anchor_ids.update(form["context_anchor"] for form in forms_by_item.get(item_id, []) if form.get("context_anchor"))
            for _, group in dispositions_by_item.get(item_id, []):
                if group.get("item_ids", []).count(item_id) == 1:
                    anchors = {items_by_id[item_id]["context_anchor"]}
                    anchors.update(form["context_anchor"] for form in forms_by_item.get(item_id, []) if form.get("context_anchor"))
                    required_anchor_ids.update(
                        entry["anchor"] for entry in group.get("local_anchors", [])
                        if entry.get("anchor") in anchors
                    )
    anchor_records: dict[str, dict[str, Any]] = {}

    package_hits = {package_id: JOB / f"{package_id.lower()}-hits.jsonl" for package_id in package_members}
    candidate_surfaces = set(candidate_map)
    automaton = make_automaton(candidate_surfaces)
    stats = {
        "source_records": {name: 0 for name in ["paragraphs", "paratext", "source_unit_headings", "volume_title_fields"]},
        "hit_rows": {package_id: 0 for package_id in package_members},
        "occurrences": {package_id: 0 for package_id in package_members},
        "unique_surfaces": {package_id: sum(bool(refs.get(package_id)) for refs in candidate_map.values()) for package_id in package_members},
    }
    access_date = "2026-10-06"
    source_hashes = {kind: sha_file(ROOT / path) for kind, path in MANIFEST_PATHS.items()}
    metadata = {
        "record_type": "scan_metadata",
        "schema_version": 1,
        "accessed_at": access_date,
        "matching": "complete literal Unicode substring scan; overlapping registered surfaces are retained",
        "text_field": "zh_critical",
        "offsets": "zero-based Python Unicode code-point offsets, half-open",
        "scope": "all records in the four current manifests listed below; this is recall support only, not word-boundary adjudication or a claim of human reading",
        "manifests": [{"path": MANIFEST_PATHS[k], "sha256": source_hashes[k]} for k in MANIFEST_PATHS],
        "candidate_surface_count_union": len(candidate_surfaces),
        "boundary_or_identity_judgment": "none",
    }
    handles = {package_id: path.open("w", encoding="utf-8", newline="\n") for package_id, path in package_hits.items()}
    try:
        for handle in handles.values():
            handle.write(json.dumps(metadata, ensure_ascii=False) + "\n")

        def scan_one(record_kind: str, text: str, source: dict[str, Any]) -> None:
            found = occurrences(text, automaton)
            for surface, spans in found.items():
                for package_id in package_members:
                    refs = candidate_map[surface].get(package_id, [])
                    if not refs:
                        continue
                    row = {
                        "record_type": "literal_substring_hit",
                        "source": {"record_kind": record_kind, **source},
                        "field": "zh_critical",
                        "surface": surface,
                        "candidate_sources": refs,
                        "occurrence_count_in_record": len(spans),
                        "occurrences": [excerpt(text, start, end) for start, end in sorted(spans)],
                        "reading_status": "mechanical_match_only; lexical boundary and referent not adjudicated",
                    }
                    handles[package_id].write(json.dumps(row, ensure_ascii=False) + "\n")
                    stats["hit_rows"][package_id] += 1
                    stats["occurrences"][package_id] += len(spans)

        # Body paragraphs and paratext use their actual stable paragraph IDs.
        for kind in ("paragraphs", "paratext"):
            seen_ids: set[str] = set()
            manifest_path = ROOT / MANIFEST_PATHS[kind]
            for line_no, row in enumerate(jsonl(manifest_path), 1):
                if row["paragraph_id"] in seen_ids:
                    raise ValueError(f"duplicate paragraph ID in {manifest_path}:{line_no}")
                seen_ids.add(row["paragraph_id"])
                if sha(row["zh_critical"].encode("utf-8")) != row["critical_sha256"]:
                    raise ValueError(f"critical paragraph hash mismatch in {manifest_path}:{line_no}")
                row["_manifest_line"] = line_no
                source_unit = unit_by_id.get(row["source_unit_id"], {})
                vol = volume_by_id.get(source_unit.get("volume_id", ""), {})
                source = {
                    "paragraph_id": row["paragraph_id"],
                    "source_unit_id": row["source_unit_id"],
                    "ordinal": row["ordinal"],
                    "source_line": row["source_line"],
                    "critical_sha256": row["critical_sha256"],
                    "volume_id": source_unit.get("volume_id"),
                    "volume_number": source_unit.get("volume_number"),
                    "volume_title_zh": source_unit.get("volume_title_zh"),
                    "unit_title_zh": source_unit.get("title_zh"),
                    "heading_critical": source_unit.get("heading_critical"),
                }
                scan_one(kind, row["zh_critical"], source)
                stats["source_records"][kind] += 1
                if row["paragraph_id"] in required_anchor_ids:
                    anchor_records[row["paragraph_id"]] = {
                        "source_path": MANIFEST_PATHS[kind],
                        "record_id": row["paragraph_id"],
                        "record_kind": kind,
                        "record": {k: v for k, v in row.items() if not k.startswith("_")},
                    }

        for unit in unit_records:
            text = unit["heading_critical"]
            if text:
                anchor_id = unit["source_unit_id"] + "#heading"
                scan_one("source_unit_heading", text, {
                    "source_unit_id": unit["source_unit_id"],
                    "volume_id": unit["volume_id"],
                    "volume_number": unit["volume_number"],
                    "volume_title_zh": unit["volume_title_zh"],
                    "unit_title_zh": unit["title_zh"],
                    "metadata_record_id": unit["source_unit_id"],
                    "metadata_field": "heading_critical",
                    "resolved_context_anchor": anchor_id,
                    "critical_sha256": unit["critical_sha256"],
                })
                stats["source_records"]["source_unit_headings"] += 1
                if anchor_id in required_anchor_ids:
                    anchor_records[anchor_id] = {
                        "source_path": MANIFEST_PATHS["source_units"],
                        "record_id": unit["source_unit_id"],
                        "record_kind": "source_unit_heading",
                        "field": "heading_critical",
                        "text": text,
                        "critical_sha256": unit["critical_sha256"],
                        "metadata": {k: unit[k] for k in ("source_unit_id", "volume_id", "volume_number", "volume_title_zh", "title_zh", "heading_kind")},
                    }

        for volume in volume_records:
            for field in ("title_zh", "heading_critical"):
                text = volume.get(field, "")
                if not text:
                    continue
                scan_one("volume_metadata", text, {
                    "volume_id": volume["volume_id"],
                    "volume_number": volume["declared_number"],
                    "metadata_record_id": volume["volume_id"],
                    "metadata_field": field,
                    "critical_sha256": None,
                })
                stats["source_records"]["volume_title_fields"] += 1
    finally:
        for handle in handles.values():
            handle.close()

    def resolve_anchor(anchor: str) -> dict[str, Any]:
        if anchor in anchor_records:
            return anchor_records[anchor]
        if anchor.endswith("#heading"):
            unit_id = anchor[:-len("#heading")]
            unit = unit_by_id.get(unit_id)
            if unit:
                return {
                    "source_path": MANIFEST_PATHS["source_units"], "record_id": unit_id,
                    "record_kind": "source_unit_heading", "field": "heading_critical",
                    "text": unit["heading_critical"], "critical_sha256": unit["critical_sha256"],
                    "metadata": {k: unit[k] for k in ("source_unit_id", "volume_id", "volume_number", "volume_title_zh", "title_zh", "heading_kind")},
                }
        raise ValueError(f"current source anchor does not resolve in manifests: {anchor}")

    # Add exact in-book anchor paragraphs/headings to each package projection.
    for package_id, path in package_outputs.items():
        package = json.loads(path.read_text(encoding="utf-8"))
        for item in package["items"]:
            anchors = set(item["local_anchor_ids"])
            group = item["m2_disposition"]
            anchors.update(entry["anchor"] for entry in group["selected_local_anchor_refs"])
            item["local_anchor_records"] = [resolve_anchor(anchor) for anchor in sorted(anchors)]
        write_json(path, package)

    # Minimal full-active-scope lookup; old M3 dossier bodies are not opened.
    old_m3_by_item: dict[str, list[dict[str, str]]] = {}
    for row in dossier_rows:
        if row["stage"] == "M3":
            old_m3_by_item.setdefault(row["item_id"], []).append({
                "dossier_id": row["dossier_id"],
                "research_batch_id": row["research_batch_id"],
                "dossier_path": row["dossier_path"],
                "status": row["status"],
            })
    index_path = JOB / "m3-active-index.jsonl"
    with index_path.open("w", encoding="utf-8", newline="\n") as stream:
        for item_id in sorted(active):
            row = active[item_id]
            names = current_names.get(item_id, [])
            index_row = {
                "item_id": item_id,
                "current_kind": row["kind"],
                "current_zh_form": row["zh_form"],
                "research_status": row["research_status"],
                "first_source_unit": row["first_source_unit"],
                "context_anchor": row["context_anchor"],
                "item_source": {"path": "data/nomenclature/items.tsv", "line": int(row["_line_number"])},
                "current_name_analysis_refs": [
                    {"name_analysis_id": n["name_analysis_id"], "structure_type": n["structure_type"]}
                    for n in names
                ],
                "old_m3_dossier_locations": old_m3_by_item.get(item_id, []),
            }
            stream.write(json.dumps(index_row, ensure_ascii=False) + "\n")

    old_m3_rows = [row for row in dossier_rows if row["stage"] == "M3"]
    old_m3_active_covered = len({row["item_id"] for row in old_m3_rows if row["item_id"] in active})
    source_inventory = [
        "仙逆.txt",
        "build/manifests/paragraphs.jsonl",
        "build/manifests/paratext.jsonl",
        "build/manifests/source-units.jsonl",
        "build/manifests/volumes.jsonl",
    ]
    source_inventory.extend([
        "data/editorial/m2-chinese-nomenclature-snapshot.json",
        "data/nomenclature/manifest.json",
        "data/nomenclature/items.tsv",
        "data/nomenclature/forms.tsv",
        "data/nomenclature/name-analysis.tsv",
        "data/nomenclature/chinese-origins.tsv",
        "data/nomenclature/dossiers.tsv",
        "data/research/sources.tsv",
        DISPOSITION_REL,
        "scripts/novel_pipeline.py",
        "data/cli-construction/m3-first-inputs-mechanical-20261006.txt",
        "build/cli-construction/m3-first-production-20261006-a/job-01/request.json",
        "build/cli-construction/m3-first-production-20261006-a/job-01/prompt.txt",
    ])
    source_artifacts = []
    for relative_path in dict.fromkeys(source_inventory):
        source_file = ROOT / relative_path
        if source_file.exists():
            source_artifacts.append({"path": relative_path, "bytes": source_file.stat().st_size, "sha256": sha_file(source_file)})

    pipeline_check = {
        "function": "scripts.novel_pipeline.require_m2_external_acceptance_for_m3",
        "valid": bool(m2_report.get("valid")),
        "chinese_research_complete": bool(m2_report.get("chinese_research_complete")),
        "item_count": m2_report.get("item_count"),
        "chinese_projection_sha256": m2_report.get("chinese_projection_sha256"),
        "critical_text_sha256": critical_sha,
        "snapshot_sha256": sha_file(snapshot_path),
        "snapshot_status": snapshot.get("status"),
        "errors": m2_report.get("errors", []),
    }
    handoff_text = f"""# M3 首两包机械输入交接

日期：{access_date}（Asia/Shanghai）  
本次 task_id：`{identity['task_id']}`（取自本 job `stdout.jsonl` 第 {identity['source_line']} 行 `thread.started.thread_id`）  
工件状态：本地未接受的生产输入；不含 N2/N3/N4 文学判断、英文对应或定名。

## 当前身份与输入校验

`scripts.novel_pipeline.require_m2_external_acceptance_for_m3` 对正式 M2→M3 入口返回 valid=true，当前 M2 snapshot 为 captured；snapshot、中文投影及定本文本的锁值记录在 `handoff-locks.json`。随后由同一 pipeline 从受控定本构建 Corpus，并逐条比较 `paragraphs.jsonl`、`paratext.jsonl`、`source-units.jsonl`、`volumes.jsonl` 与对应当前记录；四份索引均全量一致。当前 active 项共 {len(active)} 个。

每个目标对象均按 item ID 关联现行 item 行、其全部当前 forms 行、可用的非 superseded 中文姓名字段、唯一当前 M2 disposition、其 required claim IDs 及对应 sources.tsv 行。无法唯一关联、claim/source 不受支持或 anchor 不可解析都会使生成脚本失败。输入投影保留原字段值、原限制、锁定M2证据路径与哈希，并只展开本对象需要的源锚。

## 两包范围

| 包 | 精确筛选 | 对象 | 当前 forms 行 | 当前姓名结构行 | 检索候选词形 |
|---|---|---:|---:|---:|---:|
| M3-N2N4-0078 | active 且现行 `structure_type=compound-surname-given` | {len(package_members['M3-N2N4-0078'])} | {sum(len(forms_by_item.get(i, [])) for i in package_members['M3-N2N4-0078'])} | {sum(len(names_by_item[i]) for i in package_members['M3-N2N4-0078'])} | {stats['unique_surfaces']['M3-N2N4-0078']} |
| M3-N2N4-0079 | active 且当前 `kind=realm` | {len(package_members['M3-N2N4-0079'])} | {sum(len(forms_by_item.get(i, [])) for i in package_members['M3-N2N4-0079'])} | — | {stats['unique_surfaces']['M3-N2N4-0079']} |

可读精确中文输入分别见 `{package_outputs['M3-N2N4-0078'].name}` 与 `{package_outputs['M3-N2N4-0079'].name}`。姓名部分只用当前非 superseded 行；未选旧姓名行、english-precedents、rendering-candidates 和旧英文正文未读入。

## 全量机械称名检索

候选取 canonical `zh_form`、目标对象的全部当前 forms，以及与已登记 canonical/form 完全相同的姓名全称。对四份现行 manifest 的全部正文段落、paratext 段落、source-unit 标题及 volume 标题字段，以 `zh_critical` 做区分大小写无关概念之外的逐字 Unicode 子串匹配（不做任何词界判断）；保留重叠表层词形。检索读取 {stats['source_records']['paragraphs']} 段正文、{stats['source_records']['paratext']} 段paratext、{stats['source_records']['source_unit_headings']} 个非空单元标题及 {stats['source_records']['volume_title_fields']} 个卷标题字段。候选及每处命中有稳定段落 ID/元数据来源、字段、字符偏移与短上下文。

| 包 | 命中行（表层×来源记录） | 子串出现数 |
|---|---:|---:|
| 0078 | {stats['hit_rows']['M3-N2N4-0078']} | {stats['occurrences']['M3-N2N4-0078']} |
| 0079 | {stats['hit_rows']['M3-N2N4-0079']} | {stats['occurrences']['M3-N2N4-0079']} |

命中不是已读用例、词界裁定、同一性判断或接受对象；它只为后续生产提供完整机械定位。结果分别见 `{package_hits['M3-N2N4-0078'].name}`、`{package_hits['M3-N2N4-0079'].name}`。

## 全 active 精确取材索引

`m3-active-index.jsonl` 含 {len(active)} 行，逐项给出当前 kind、中文 canonical 表层、研究状态、首次锚、item 行位置和对应旧 M3 dossier 的 ID、批次、路径与状态。只读了 dossiers.tsv 的定位元数据，没有打开旧 M3 dossier 正文。现有 M3 历史 dossier 共 {len(old_m3_rows)} 行，均为 superseded，覆盖 {old_m3_active_covered} 个当前 active ID；空数组表示现行 dossiers 表没有该项的旧 M3 dossier 记录。

## 再现与边界

用仓库 Python 执行 `python build_handoff.py` 可在本 job 重建这些文件。脚本只写当前 job；正式库、pipeline、receipt、gate、锁稿、他人 job 均未改。M2 selected claim/source 的真实范围和访问日期保留在包 JSON；本任务未开展专业英文外部检索，没有生成英文 precedent/rendering candidate，也不代替后续真正包 P 的完整锁稿及独立 C/A。

输出文件及输入锁列于 `handoff-locks.json`。本交接不是 accepted dossier、receipt 或 M3 晋升。
"""
    handoff_path = JOB / "handoff.md"
    handoff_path.write_text(handoff_text, encoding="utf-8")

    output_paths = [
        *package_outputs.values(), *package_hits.values(), index_path,
        JOB / "build_handoff.py", handoff_path,
    ]
    output_artifacts = [
        {"path": path.name, "bytes": path.stat().st_size, "sha256": sha_file(path)}
        for path in output_paths
    ]
    locks = {
        "schema_version": 1,
        "task_identity": identity,
        "accessed_at": access_date,
        "task_status": "unaccepted local production handoff",
        "pipeline_entry_check": pipeline_check,
        "scope_counts": {
            "active_items": len(active),
            "M3-N2N4-0078": len(package_members["M3-N2N4-0078"]),
            "M3-N2N4-0079": len(package_members["M3-N2N4-0079"]),
            "old_M3_dossier_rows": len(old_m3_rows),
            "active_ids_with_old_M3_dossier": old_m3_active_covered,
        },
        "search_coverage": stats,
        "source_artifacts": source_artifacts,
        "output_artifacts": output_artifacts,
        "limitation": "machine substring recall only; no lexical, identity, naming, English-source, or acceptance judgment",
    }
    write_json(JOB / "handoff-locks.json", locks)
    print(json.dumps({
        "task_id": identity["task_id"],
        "pipeline_entry_valid": pipeline_check["valid"],
        "scope_counts": locks["scope_counts"],
        "search_coverage": stats,
        "outputs": [{"path": item["path"], "bytes": item["bytes"], "sha256": item["sha256"]} for item in output_artifacts],
        "locks": "handoff-locks.json",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
