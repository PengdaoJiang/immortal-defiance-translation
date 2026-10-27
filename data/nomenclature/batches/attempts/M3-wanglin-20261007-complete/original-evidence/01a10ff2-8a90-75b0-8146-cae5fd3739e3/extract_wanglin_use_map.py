#!/usr/bin/env python3
"""Build a job-local, source-row-linked map for NOM-000005 use candidates."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path


JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
USE_JOB = REPO / "build/cli-construction/m3-han-names-uses-20261006-b/job-01"
NAME_JOB = REPO / "build/cli-construction/m3-han-names-naming-20261006-c/job-01"
SOURCE_MAP = USE_JOB / "use-candidates.jsonl"
PROGRESS_FILE = JOB / "reading-progress.json"

EXPECTED_SHA256 = {
    "use-candidates.jsonl": "04e026158fd7f7195102cb83fc7a987f4602757a1471c35c64316a1e3e6d7e03",
    "item-census.jsonl": "3ccea2c072d40d314c2dbad747413b02a4bece33ec5e544864d0e2ca5c8eb61a",
    "surface-census.jsonl": "fdf5ba488d7a860a344193f707c66df6bc2e6ba4ba32565cffba6a26970797d3",
    "manual-resolution-rules.json": "1048c6fba5e88737759c71f6296c4fe06d3f3ae276c661cf ee1568c3994fbb4e".replace(" ", ""),
    "use-review.md": "b7e5980f781c90c73484770f4111cd00647a76560ca0e3b9a50f4174af9dc75d",
    "naming.jsonl": "aebd20ad35ec62451e163e2e140d3ba4375f3809e3e893a311f4cff7749bbaad",
    "naming.md": "a83e31ad13a112207ed0d9765a7dde10fd553542ba5491d46ce0fccf5bf12013",
    "naming-issues.json": "040898825616d128a8797a4711cd59b614d2d628f27efb456354020c9af08a12",
    "supplemental-use-surfaces.json": "c58194dec14fb600085b8aa5dbba380344c36dc56e718a7dc0de9e6cf422ddf3",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def unit_is_in_range(ordinal: int, ranges: list[list[int]]) -> bool:
    return any(first <= ordinal <= last for first, last in ranges)


def natural_key(row: dict) -> tuple:
    kind = row["source_kind"]
    if kind == "paratext-paragraph":
        unit_order = 0
    else:
        unit_order = int(row.get("source_metadata", {}).get("source_unit_ordinal", 0))
    if kind == "source-unit-heading":
        local_order = (0, 0, 0)
    else:
        paragraph_id = row.get("paragraph_id") or ""
        paragraph_number = 0
        if "-P" in paragraph_id:
            try:
                paragraph_number = int(paragraph_id.rsplit("-P", 1)[1])
            except ValueError:
                pass
        start = row.get("span_0_based", [0])[0]
        local_order = (1, paragraph_number, start)
    return (unit_order, *local_order, row.get("candidate_id", ""))


def main() -> None:
    progress = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    resolved_heading_contexts = {
        item["anchor"]: item for item in progress.get("heading_contexts_resolved", [])
    }

    locked_inputs = {
        "use-candidates.jsonl": SOURCE_MAP,
        "item-census.jsonl": USE_JOB / "item-census.jsonl",
        "surface-census.jsonl": USE_JOB / "surface-census.jsonl",
        "manual-resolution-rules.json": USE_JOB / "manual-resolution-rules.json",
        "use-review.md": USE_JOB / "use-review.md",
        "naming.jsonl": NAME_JOB / "naming.jsonl",
        "naming.md": NAME_JOB / "naming.md",
        "naming-issues.json": USE_JOB / "naming-issues.json",
        "supplemental-use-surfaces.json": USE_JOB / "supplemental-use-surfaces.json",
    }
    actual_input_hashes = {name: sha256(path) for name, path in locked_inputs.items()}
    mismatches = {
        name: {"expected": EXPECTED_SHA256[name], "actual": digest}
        for name, digest in actual_input_hashes.items()
        if digest.lower() != EXPECTED_SHA256[name].lower()
    }
    if mismatches:
        raise SystemExit("Locked upstream input hash mismatch: " + json.dumps(mismatches))

    prior_reviewed_anchors: set[str] = set()
    all_rows: list[dict] = []
    with SOURCE_MAP.open(encoding="utf-8") as stream:
        for source_row, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("review_status") != "unreviewed-candidate":
                prior_reviewed_anchors.add(row["anchor"])
            if row.get("item_id") == "NOM-000005":
                row["_source_row"] = source_row
                all_rows.append(row)

    all_rows.sort(key=natural_key)
    map_path = JOB / "wanglin-use-map.jsonl"
    row_states = Counter()
    states_by_surface: dict[str, Counter] = {}
    body_paragraphs_by_state: dict[str, set[str]] = {}
    exact_locations = set()
    body_paragraphs = set()
    title_anchors = set()
    represented_candidate_rows = 0
    first_unread_mapping = None
    first_title_context_pending = None

    with map_path.open("w", encoding="utf-8", newline="\n") as output:
        for row in all_rows:
            kind = row["source_kind"]
            anchor = row["anchor"]
            ordinal = int(row.get("source_metadata", {}).get("source_unit_ordinal", 0))
            if anchor in prior_reviewed_anchors:
                read_state = "inherited-reviewed-context"
                basis = "anchor has a non-unreviewed manual resolution in the locked prior use index"
            elif kind == "paratext-paragraph" and anchor in progress.get("paratext_anchors_read", []):
                read_state = "read-in-current-job"
                basis = "exact paratext paragraph listed in reading-progress.json"
            elif kind == "critical-paragraph" and unit_is_in_range(ordinal, progress["body_unit_ranges_read"]):
                read_state = "read-in-current-job"
                basis = "all target candidate paragraphs in this source-unit range were read in full"
            elif kind == "source-unit-heading" and anchor in resolved_heading_contexts:
                read_state = "title-context-read-in-current-job"
                basis = resolved_heading_contexts[anchor].get("resolution", "local title referent read")
            elif kind == "source-unit-heading" and progress.get("all_candidate_heading_strings_read", False):
                read_state = "title-string-read-context-pending"
                basis = "heading string read; its narrative referent/context may remain pending"
            else:
                read_state = "unread"
                basis = "no literary reading is recorded for this anchor"

            location = {
                "candidate_id": row["candidate_id"],
                "surface": row["surface"],
                "source_kind": kind,
                "source_unit_id": row.get("source_unit_id"),
                "source_unit_ordinal": ordinal,
                "paragraph_id": row.get("paragraph_id"),
                "anchor": anchor,
                "span_0_based": row.get("span_0_based"),
                "source_candidate_row": row["_source_row"],
            }
            if read_state == "unread" and first_unread_mapping is None:
                first_unread_mapping = location
            if read_state == "title-string-read-context-pending" and first_title_context_pending is None:
                first_title_context_pending = location

            roles = row.get("surface_roles", [])
            mapping = {
                "item_id": row["item_id"],
                "name_analysis_id": row["name_analysis_id"],
                "surface": row["surface"],
                "surface_roles": roles,
                "source_kind": kind,
                "source_unit_id": row.get("source_unit_id"),
                "paragraph_id": row.get("paragraph_id"),
                "anchor": anchor,
                "span_0_based": row.get("span_0_based"),
                "candidate_id": row["candidate_id"],
                "source_candidate_row": row["_source_row"],
                "source_metadata": row.get("source_metadata", {}),
                "prior_review_status": row.get("review_status"),
                "prior_literary_use_resolution": row.get("literary_use_resolution"),
                "read_state": read_state,
                "read_basis": basis,
            }
            output.write(json.dumps(mapping, ensure_ascii=False, separators=(",", ":")) + "\n")
            row_states[read_state] += 1
            states_by_surface.setdefault(row["surface"], Counter())[read_state] += 1
            exact_locations.add((row["surface"], anchor, tuple(row.get("span_0_based", []))))
            if kind == "critical-paragraph":
                body_paragraphs.add(row["paragraph_id"])
                body_paragraphs_by_state.setdefault(read_state, set()).add(row["paragraph_id"])
            elif kind == "source-unit-heading":
                title_anchors.add(anchor)
            represented_candidate_rows += 1

    if represented_candidate_rows != 65160:
        raise SystemExit(f"Expected 65160 NOM-000005 mappings, found {represented_candidate_rows}")

    summary = {
        "schema": "m3-wanglin-actual-use-map-summary-v1",
        "literary_status": "partial internal production; unaccepted",
        "item_id": "NOM-000005",
        "source_candidate_file": "build/cli-construction/m3-han-names-uses-20261006-b/job-01/use-candidates.jsonl",
        "source_candidate_file_sha256": actual_input_hashes["use-candidates.jsonl"],
        "mapped_candidate_rows": represented_candidate_rows,
        "exact_surface_anchor_offset_locations": len(exact_locations),
        "distinct_body_paragraphs": len(body_paragraphs),
        "candidate_source_kind_counts": dict(Counter(row["source_kind"] for row in all_rows)),
        "candidate_rows_by_surface": dict(Counter(row["surface"] for row in all_rows)),
        "read_state_counts": dict(row_states),
        "read_state_counts_by_surface": {surface: dict(counts) for surface, counts in sorted(states_by_surface.items())},
        "body_paragraph_anchor_counts_by_read_state": {state: len(anchors) for state, anchors in sorted(body_paragraphs_by_state.items())},
        "candidate_heading_anchors": len(title_anchors),
        "heading_strings_read": progress.get("all_candidate_heading_strings_read", False),
        "paratext_anchors_read": progress.get("paratext_anchors_read", []),
        "body_unit_ranges_read": progress["body_unit_ranges_read"],
        "first_unread_mapping_in_natural_order": first_unread_mapping,
        "first_title_with_context_pending_in_natural_order": first_title_context_pending,
        "resolved_heading_contexts": progress.get("heading_contexts_resolved", []),
        "prior_reviewed_anchor_count_in_upstream_index": len(prior_reviewed_anchors),
        "target_item_anchors_inherited_from_upstream": len({row["anchor"] for row in all_rows if row["anchor"] in prior_reviewed_anchors}),
        "target_item_mappings_inherited_from_upstream": sum(row["anchor"] in prior_reviewed_anchors for row in all_rows),
        "map_order": "paratext first; then source-unit ordinal; chapter heading before its body paragraphs; paragraph and codepoint order",
        "candidate_semantics": "read_state records source-context reading only; it is not an acceptance or approval proportion",
    }
    summary_path = JOB / "wanglin-map-summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    tracked_artifacts = [
        JOB / "extract_wanglin_use_map.py",
        PROGRESS_FILE,
        JOB / "use-review.md",
        map_path,
        summary_path,
    ]
    handoff = {
        "schema": "m3-wanglin-actual-use-continuation-lock-v1",
        "literary_status": "partial internal production; unaccepted; no formal data changed",
        "scope": {
            "item_id": "NOM-000005",
            "canonical_zh": "王林",
            "current_n3_candidate": "Wang Lin",
            "candidate_mapping_rows": 65160,
            "source_candidate_surface_counts": dict(Counter(row["surface"] for row in all_rows)),
        },
        "upstream_locks": actual_input_hashes,
        "current_chinese_view": {
            "paragraphs_jsonl_sha256": sha256(REPO / "build/manifests/paragraphs.jsonl"),
            "source_units_jsonl_sha256": sha256(REPO / "build/manifests/source-units.jsonl"),
            "volumes_jsonl_sha256": sha256(REPO / "build/manifests/volumes.jsonl"),
            "paratext_jsonl_sha256": sha256(REPO / "build/manifests/paratext.jsonl"),
            "pipeline_sha256": sha256(REPO / "scripts/novel_pipeline.py"),
            "m1_critical_text_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "m2_snapshot_file_sha256": "104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B",
            "m2_chinese_projection_sha256": "56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247",
        },
        "reading_state": summary,
        "artifacts": {str(path.relative_to(JOB)): {"sha256": sha256(path), "bytes": path.stat().st_size} for path in tracked_artifacts},
        "reproduction": "From this job directory, run py -3 .\\extract_wanglin_use_map.py after updating reading-progress.json and use-review.md with actual work.",
    }
    (JOB / "handoff-locks.json").write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
