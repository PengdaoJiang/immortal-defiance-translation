#!/usr/bin/env python3
"""Rebuild the Chinese-only N4 exact-use candidate index for this job.

This script indexes governed surfaces against generated critical text and the
current metadata indexes. It deliberately labels every hit as a candidate;
Codex literary review is recorded separately in review-decisions.jsonl.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


TASK_ID = "01a10fc8-75c1-7751-bff0-ef7cccc21a13"  # this job's thread.started
EXPECTED_ITEMS = 276
JOB_DIR = Path(__file__).resolve().parent
REPO_ROOT = JOB_DIR.parents[3]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    count = 0
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
            stream.write("\n")
            count += 1
    return count


def read_chinese_owner_surfaces(
    relative_path: str, id_column: str, form_column: str
) -> dict[str, str]:
    """Read only owner IDs and Chinese canonical forms; never inspect EN fields."""
    path = REPO_ROOT / relative_path
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        header = next(reader)
        id_index = header.index(id_column)
        form_index = header.index(form_column)
        result: dict[str, str] = {}
        for row in reader:
            owner_id = row[id_index]
            zh_form = row[form_index]
            if owner_id and zh_form:
                result[owner_id] = zh_form
    return result


def load_review_decisions() -> dict[str, dict[str, Any]]:
    path = JOB_DIR / "review-decisions.jsonl"
    if not path.exists():
        return {}
    decisions: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            candidate_id = row.get("candidate_id")
            if not candidate_id or candidate_id in decisions:
                raise ValueError(
                    f"review-decisions.jsonl:{line_number}: missing or duplicate candidate_id"
                )
            decisions[candidate_id] = row
    return decisions


def load_manual_rules() -> list[dict[str, Any]]:
    value = read_json(JOB_DIR / "manual-resolution-rules.json")
    return value.get("rules", [])


def surface_key(item_id: str, surface: str) -> str:
    return f"{item_id}\0{surface}"


def candidate_id(item_id: str, surface: str, anchor: str, start: int) -> str:
    payload = f"{item_id}\0{surface}\0{anchor}\0{start}".encode("utf-8")
    return "USE-" + hashlib.sha256(payload).hexdigest()[:24].upper()


def critical_paragraph_records(path: Path) -> Iterable[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            yield {
                "anchor": row["paragraph_id"],
                "source_kind": "critical-paragraph",
                "source_unit_id": row.get("source_unit_id"),
                "paragraph_id": row["paragraph_id"],
                "text": row["zh_critical"],
            }


def metadata_records(path: Path, *, record_kind: str) -> Iterable[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if record_kind == "source-unit-heading":
                text = row.get("heading_critical", "")
                anchor = f"{row['source_unit_id']}#heading"
                source_unit_id = row["source_unit_id"]
            elif record_kind == "volume-heading":
                text = row.get("heading_critical", "")
                anchor = f"{row['volume_id']}#heading"
                source_unit_id = None
            elif record_kind == "paratext-paragraph":
                text = row.get("zh_critical", "")
                anchor = row["paragraph_id"]
                source_unit_id = row.get("source_unit_id")
            else:
                raise ValueError(record_kind)
            if text:
                yield {
                    "anchor": anchor,
                    "source_kind": record_kind,
                    "source_unit_id": source_unit_id,
                    "paragraph_id": anchor,
                    "text": text,
                }


def main() -> None:
    item_path = REPO_ROOT / "data/nomenclature/items.tsv"
    name_path = REPO_ROOT / "data/nomenclature/name-analysis.tsv"
    form_path = REPO_ROOT / "data/nomenclature/forms.tsv"
    manifest_path = REPO_ROOT / "data/nomenclature/manifest.json"
    snapshot_path = REPO_ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    sources_path = REPO_ROOT / "data/research/sources.tsv"
    supplemental_surfaces_path = JOB_DIR / "supplemental-use-surfaces.json"
    paragraphs_path = REPO_ROOT / "build/manifests/paragraphs.jsonl"
    source_units_path = REPO_ROOT / "build/manifests/source-units.jsonl"
    paratext_path = REPO_ROOT / "build/manifests/paratext.jsonl"
    volumes_path = REPO_ROOT / "build/manifests/volumes.jsonl"
    pipeline_path = REPO_ROOT / "scripts/novel_pipeline.py"

    items = {row["item_id"]: row for row in read_tsv(item_path)}
    analyses = read_tsv(name_path)
    target_analyses = [
        row
        for row in analyses
        if row["status"] != "superseded"
        and row["structure_type"] == "han-surname-given"
        and items.get(row["item_id"], {}).get("research_status") != "deprecated"
    ]
    target_ids = {row["item_id"] for row in target_analyses}
    if len(target_analyses) != EXPECTED_ITEMS or len(target_ids) != EXPECTED_ITEMS:
        raise ValueError(
            f"expected {EXPECTED_ITEMS} distinct active items; got "
            f"{len(target_analyses)} rows / {len(target_ids)} item IDs"
        )

    forms_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    for form in read_tsv(form_path):
        if form["item_id"] in target_ids:
            forms_by_item[form["item_id"]].append(form)

    owner_ids = {
        items[item_id]["canonical_owner_id"]
        for item_id in target_ids
        if items[item_id]["canonical_owner_id"]
    }
    owner_surfaces: dict[str, str] = {}
    if any(owner_id.startswith("ENT-") for owner_id in owner_ids):
        owner_surfaces.update(
            read_chinese_owner_surfaces(
                "data/termbase/entities.tsv", "entity_id", "zh_canonical"
            )
        )
    if any(owner_id.startswith("TERM-") for owner_id in owner_ids):
        owner_surfaces.update(
            read_chinese_owner_surfaces("data/termbase/terms.tsv", "term_id", "zh")
        )

    items_by_id = {item_id: items[item_id] for item_id in target_ids}
    analyses_by_item = {row["item_id"]: row for row in target_analyses}
    roles: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for item_id in sorted(target_ids):
        item = items_by_id[item_id]
        roles[item_id][item["zh_form"]].append(
            {"role": "item-canonical", "form_id": "", "relation_type": "canonical"}
        )
        owner_id = item["canonical_owner_id"]
        owner_surface = owner_surfaces.get(owner_id, "")
        if owner_surface:
            roles[item_id][owner_surface].append(
                {
                    "role": "canonical-owner-surface",
                    "form_id": owner_id,
                    "relation_type": "canonical-owner",
                }
            )
        for form in forms_by_item[item_id]:
            roles[item_id][form["zh_form"]].append(
                {
                    "role": "registered-form",
                    "form_id": form["form_id"],
                    "relation_type": form["relation_type"],
                }
            )

    supplemental_surfaces = read_json(supplemental_surfaces_path).get("surfaces", [])
    for record in supplemental_surfaces:
        item_id = record["item_id"]
        if item_id not in target_ids:
            raise ValueError(f"supplemental surface item is outside the target set: {item_id}")
        roles[item_id][record["surface"]].append(
            {
                "role": "unregistered-use-surface-candidate",
                "form_id": "",
                "relation_type": "not-a-forms.tsv-row",
                "basis_id": record["basis_id"],
            }
        )

    candidates_by_surface: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item_id, surfaces in roles.items():
        for surface, surface_roles in surfaces.items():
            if surface:
                candidates_by_surface[surface].append(
                    {
                        "item_id": item_id,
                        "name_analysis_id": analyses_by_item[item_id]["name_analysis_id"],
                        "roles": surface_roles,
                    }
                )

    manifest = read_json(manifest_path)
    screening = manifest["screening_evidence"]
    dispositions_path = REPO_ROOT / screening["path"]
    actual_dispositions_sha = sha256(dispositions_path)
    if actual_dispositions_sha != screening["sha256"].upper():
        raise ValueError("manifest screening_evidence hash does not match its locked file")
    disposition_root = read_json(dispositions_path)
    groups_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    selected_claim_ids: set[str] = set()
    for group in disposition_root["dispositions"]:
        for item_id in target_ids.intersection(group.get("item_ids", [])):
            selected = sorted(set(group.get("required_claim_ids", [])))
            groups_by_item[item_id].append(
                {
                    "group_id": group["group_id"],
                    "mode": group["mode"],
                    "required_claim_ids": selected,
                    "rationale": group.get("rationale"),
                    "limits": group.get("limits"),
                    "in_book_interpretation": group.get("in_book_interpretation"),
                }
            )
            selected_claim_ids.update(selected)
    if target_ids - set(groups_by_item):
        raise ValueError("one or more target items have no current M2 disposition")

    selected_origins: list[dict[str, Any]] = []
    selected_source_ids: set[str] = set()
    if selected_claim_ids:
        with (REPO_ROOT / "data/nomenclature/chinese-origins.tsv").open(
            "r", encoding="utf-8-sig", newline=""
        ) as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            for row in reader:
                if row.get("claim_id") in selected_claim_ids:
                    selected_origins.append(
                        {
                            key: row.get(key, "")
                            for key in (
                                "claim_id",
                                "item_id",
                                "lineage",
                                "claim_type",
                                "claim_text",
                                "status",
                                "source_id",
                                "locator",
                                "evidence_excerpt_or_fact",
                                "accessed_at",
                                "evidence_receipt_id",
                                "context_anchor",
                                "notes",
                            )
                            if key in reader.fieldnames
                        }
                    )
                    if row.get("source_id"):
                        selected_source_ids.add(row["source_id"])
    found_claim_ids = {row["claim_id"] for row in selected_origins}
    if selected_claim_ids != found_claim_ids:
        raise ValueError(
            "selected claim IDs do not resolve exactly: "
            f"missing={sorted(selected_claim_ids - found_claim_ids)}"
        )
    source_catalog: dict[str, dict[str, str]] = {}
    with sources_path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        source_fields = (
            "source_id",
            "language",
            "source_kind",
            "authority_level",
            "title",
            "publisher_or_owner",
            "locator",
            "accessed_at",
        )
        for row in reader:
            if row.get("source_id") in selected_source_ids:
                source_catalog[row["source_id"]] = {
                    key: row.get(key, "") for key in source_fields
                }
    if selected_source_ids != set(source_catalog):
        raise ValueError(
            "selected M2 source IDs do not resolve exactly in data/research/sources.tsv: "
            f"missing={sorted(selected_source_ids - set(source_catalog))}"
        )
    selected_claims_path = JOB_DIR / "m2-selected-claims.jsonl"
    selected_claim_rows = []
    for row in sorted(selected_origins, key=lambda item: item["claim_id"]):
        row["source_record"] = source_catalog.get(row.get("source_id", ""))
        selected_claim_rows.append(row)
    selected_claim_count = write_jsonl(selected_claims_path, selected_claim_rows)

    unit_meta: dict[str, dict[str, Any]] = {}
    # Keep only location metadata from this index; heading text is separately
    # searched below as a governed metadata source.
    with source_units_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            unit_meta[row["source_unit_id"]] = {
                "source_unit_ordinal": row.get("ordinal"),
                "volume_id": row.get("volume_id"),
                "declared_start": row.get("declared_start"),
                "declared_occurrence": row.get("declared_occurrence"),
                "source_unit_title_zh": row.get("title_zh"),
            }
    volume_meta: dict[str, str] = {}
    with volumes_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            volume_meta[row["volume_id"]] = row.get("title_zh", "")

    decisions = load_review_decisions()
    manual_rules = load_manual_rules()
    used_rule_ids: Counter[str] = Counter()
    use_path = JOB_DIR / "use-candidates.jsonl"
    item_hits: Counter[str] = Counter()
    surface_hits: Counter[tuple[str, str]] = Counter()
    source_kind_hits: Counter[str] = Counter()
    all_candidate_ids: set[str] = set()
    unique_surface_hits: set[tuple[str, str, int]] = set()
    reviewed_surface_hits: set[tuple[str, str, int]] = set()
    reviewed_mapping_rows = 0

    def resolution_for(
        surface: str, anchor: str, source_unit_id: str | None
    ) -> dict[str, Any] | None:
        matches = []
        for rule in manual_rules:
            if rule["surface"] != surface:
                continue
            if anchor in rule.get("anchors", []):
                matches.append(rule)
            elif source_unit_id and source_unit_id in rule.get("source_unit_ids", []):
                matches.append(rule)
        if len(matches) > 1:
            raise ValueError(
                f"multiple manual resolution rules match {surface!r} at {anchor}"
            )
        return matches[0] if matches else None

    def iter_use_rows() -> Iterable[dict[str, Any]]:
        nonlocal reviewed_mapping_rows
        sources = (
            critical_paragraph_records(paragraphs_path),
            metadata_records(source_units_path, record_kind="source-unit-heading"),
            metadata_records(volumes_path, record_kind="volume-heading"),
            metadata_records(paratext_path, record_kind="paratext-paragraph"),
        )
        for source_group in sources:
            for source in source_group:
                text = source["text"]
                for surface, owners in candidates_by_surface.items():
                    offset = 0
                    while True:
                        start = text.find(surface, offset)
                        if start < 0:
                            break
                        end = start + len(surface)
                        offset = start + 1
                        unique_surface_hits.add((surface, source["anchor"], start))
                        for owner in owners:
                            item_id = owner["item_id"]
                            uid = candidate_id(item_id, surface, source["anchor"], start)
                            if uid in all_candidate_ids:
                                raise ValueError(f"duplicate candidate ID {uid}")
                            all_candidate_ids.add(uid)
                            row: dict[str, Any] = {
                                "candidate_id": uid,
                                "item_id": item_id,
                                "name_analysis_id": owner["name_analysis_id"],
                                "surface": surface,
                                "surface_roles": owner["roles"],
                                "source_kind": source["source_kind"],
                                "source_unit_id": source.get("source_unit_id"),
                                "paragraph_id": source["paragraph_id"],
                                "anchor": source["anchor"],
                                "span_0_based": [start, end],
                                "passage_text_zh_critical": text,
                                "review_status": "unreviewed-candidate",
                            }
                            rule = resolution_for(
                                surface, source["anchor"], source.get("source_unit_id")
                            )
                            if rule:
                                used_rule_ids[rule["rule_id"]] += 1
                                reviewed_surface_hits.add(
                                    (surface, source["anchor"], start)
                                )
                                referent_id = rule.get("referent_item_id")
                                row["review_status"] = (
                                    "reviewed-as-resolved-referent"
                                    if referent_id == item_id
                                    else "reviewed-as-other-or-non-name-candidate"
                                )
                                row["literary_use_resolution"] = {
                                    "review_rule_id": rule["rule_id"],
                                    "disposition": rule["disposition"],
                                    "referent_item_id": referent_id,
                                    "usage_pattern": rule["usage_pattern"],
                                    "reason": rule["reason"],
                                }
                                reviewed_mapping_rows += 1
                            unit_id = source.get("source_unit_id")
                            if unit_id in unit_meta:
                                row["source_metadata"] = {
                                    **unit_meta[unit_id],
                                    "volume_title_zh": volume_meta.get(
                                        unit_meta[unit_id].get("volume_id"), ""
                                    ),
                                }
                            decision = decisions.get(uid)
                            if decision:
                                for key, value in decision.items():
                                    if key != "candidate_id":
                                        row[key] = value
                                row["review_status"] = "reviewed-by-codex"
                            item_hits[item_id] += 1
                            surface_hits[(item_id, surface)] += 1
                            source_kind_hits[source["source_kind"]] += 1
                            yield row

    use_count = write_jsonl(use_path, iter_use_rows())
    unknown_decisions = set(decisions) - all_candidate_ids
    if unknown_decisions:
        raise ValueError(
            "review decisions refer to missing candidate IDs: "
            f"{sorted(unknown_decisions)[:10]}"
        )
    unused_rules = sorted(
        rule["rule_id"] for rule in manual_rules if not used_rule_ids[rule["rule_id"]]
    )
    if unused_rules:
        raise ValueError(f"manual rules did not match any current candidate: {unused_rules}")

    surfaces_rows: list[dict[str, Any]] = []
    for item_id in sorted(target_ids):
        item = items_by_id[item_id]
        analysis = analyses_by_item[item_id]
        for surface, surface_roles in sorted(roles[item_id].items()):
            surfaces_rows.append(
                {
                    "item_id": item_id,
                    "name_analysis_id": analysis["name_analysis_id"],
                    "item_canonical_zh": item["zh_form"],
                    "surname_zh": analysis["surname_zh"],
                    "given_name_zh": analysis["given_name_zh"],
                    "surface": surface,
                    "surface_roles": surface_roles,
                    "candidate_hits": surface_hits[(item_id, surface)],
                }
            )
    surface_census_path = JOB_DIR / "surface-census.jsonl"
    surface_count = write_jsonl(surface_census_path, surfaces_rows)

    item_rows: list[dict[str, Any]] = []
    for item_id in sorted(target_ids):
        item = items_by_id[item_id]
        analysis = analyses_by_item[item_id]
        item_rows.append(
            {
                "item_id": item_id,
                "name_analysis_id": analysis["name_analysis_id"],
                "research_status": item["research_status"],
                "kind": item["kind"],
                "item_canonical_zh": item["zh_form"],
                "canonical_owner_id": item["canonical_owner_id"],
                "first_source_unit": item["first_source_unit"],
                "context_anchor": item["context_anchor"],
                "surname_zh": analysis["surname_zh"],
                "given_name_zh": analysis["given_name_zh"],
                "literal_elements": analysis["literal_elements"],
                "allusion_or_resonance": analysis["allusion_or_resonance"],
                "relationship_scope": analysis["relationship_scope"],
                "disclosure_constraint": analysis["disclosure_constraint"],
                "forms": [
                    {
                        "form_id": form["form_id"],
                        "zh_form": form["zh_form"],
                        "relation_type": form["relation_type"],
                        "context_anchor": form["context_anchor"],
                    }
                    for form in forms_by_item[item_id]
                ],
                "m2_dispositions": groups_by_item[item_id],
                "selected_required_claim_ids": sorted(
                    {
                        claim_id
                        for group in groups_by_item[item_id]
                        for claim_id in group["required_claim_ids"]
                    }
                ),
                "candidate_use_count": item_hits[item_id],
            }
        )
    item_census_path = JOB_DIR / "item-census.jsonl"
    item_count = write_jsonl(item_census_path, item_rows)

    snapshot = read_json(snapshot_path)
    input_paths = [
        item_path,
        name_path,
        form_path,
        manifest_path,
        dispositions_path,
        JOB_DIR / "manual-resolution-rules.json",
        REPO_ROOT / "data/nomenclature/chinese-origins.tsv",
        snapshot_path,
        sources_path,
        paragraphs_path,
        source_units_path,
        paratext_path,
        volumes_path,
        pipeline_path,
        supplemental_surfaces_path,
    ]
    inputs = {
        str(path.relative_to(REPO_ROOT)).replace("\\", "/"): {
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
        }
        for path in input_paths
    }
    summary = {
        "task_id_from_thread_started": TASK_ID,
        "route": "M3 N4 actual-use support; not an acceptance artifact",
        "active_target_item_count": len(target_ids),
        "distinct_item_surface_count": len(surfaces_rows),
        "candidate_use_count_all_sources": use_count,
        "unique_surface_anchor_hit_count": len(unique_surface_hits),
        "reviewed_candidate_count": len(reviewed_surface_hits),
        "reviewed_candidate_mapping_rows": reviewed_mapping_rows,
        "manual_resolution_rule_match_counts": dict(sorted(used_rule_ids.items())),
        "candidate_use_count_by_source_kind": dict(sorted(source_kind_hits.items())),
        "candidate_hits_per_item": {
            "min": min(item_hits.values(), default=0),
            "max": max(item_hits.values(), default=0),
            "items_with_zero_candidates": sum(item_hits[item_id] == 0 for item_id in target_ids),
            "items_with_one_or_more_candidates": sum(item_hits[item_id] > 0 for item_id in target_ids),
        },
        "selected_required_claim_ids": sorted(selected_claim_ids),
        "selected_claim_count": selected_claim_count,
        "screening_evidence_path": screening["path"],
        "screening_evidence_sha256": screening["sha256"],
        "m2_snapshot_status": snapshot.get("status"),
        "m2_projection_sha256": snapshot.get("chinese_projection_sha256"),
        "m2_snapshot_file_sha256": sha256(snapshot_path),
        "candidate_semantics": "unmatched substring hits remain candidates; only locations matched by manual-resolution-rules.json carry a Codex use disposition",
    }
    summary_path = JOB_DIR / "candidate-summary.json"
    write_json(summary_path, summary)

    output_paths = [
        JOB_DIR / "rebuild_use_candidates.py",
        item_census_path,
        surface_census_path,
        selected_claims_path,
        use_path,
        summary_path,
        JOB_DIR / "use-review.md",
        JOB_DIR / "naming-issues.json",
    ]
    locks = {
        "schema": "m3-n4-han-name-use-handoff-locks-v1",
        "task_id": TASK_ID,
        "task_id_basis": "the thread.started event in this job's host-maintained stdout.jsonl",
        "created_for_date": "2026-10-06",
        "literary_status": "unaccepted; exact-use candidate index generated; Codex review remains partial",
        "scope": {
            "selection": "research_status != deprecated; current name-analysis status != superseded; structure_type == han-surname-given",
            "expected_and_observed_item_count": len(target_ids),
            "item_ids": sorted(target_ids),
            "source_text": "build/manifests/paragraphs.jsonl field zh_critical; preserve paragraph_id",
            "metadata_text": [
                "build/manifests/source-units.jsonl field heading_critical",
                "build/manifests/volumes.jsonl field heading_critical",
                "build/manifests/paratext.jsonl field zh_critical",
            ],
            "surface_basis": "items.zh_form; current owner Chinese canonical only where item.canonical_owner_id resolves; all forms.tsv rows for target items; supplemental-use-surfaces.json entries are unregistered N4 search candidates only",
            "m2_basis": "only required_claim_ids selected by each target item's locked current screening disposition, plus that disposition's rationale and limits",
            "excluded_from_reasoning": [
                "English-precedent rows and rendering candidates",
                "old English editions and platform catalogs",
                "unselected M2 claims and superseded name-analysis rows",
                "source-cleaning log and diplomatic-only paragraph text",
            ],
            "boundary": "all extracted exact-string hits remain candidates until the linked Codex literary review records a disposition; this index alone does not claim that every candidate is a personal-name use or that all actual-use review is complete",
        },
        "m2_locks_from_current_project": {
            "snapshot_status": snapshot.get("status"),
            "snapshot_file_sha256": inputs[
                "data/editorial/m2-chinese-nomenclature-snapshot.json"
            ]["sha256"],
            "snapshot_declared_lock": "104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B",
            "chinese_projection_sha256": snapshot.get("chinese_projection_sha256"),
            "expected_projection_sha256": "56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247",
            "m1_critical_text_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "pipeline_sha256": "E5162A5ABACFB8EA2B7CC0B9EDA42935030DD0651584B45ABF4CD18C0B6D156C",
        },
        "input_files": inputs,
        "job_artifacts_excluding_this_lock_file": {
            str(path.relative_to(JOB_DIR)).replace("\\", "/"): {
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }
            for path in output_paths
        },
        "counts": summary,
        "reproduction": "From this job directory: py -3 .\\rebuild_use_candidates.py",
    }
    write_json(JOB_DIR / "handoff-locks.json", locks)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
