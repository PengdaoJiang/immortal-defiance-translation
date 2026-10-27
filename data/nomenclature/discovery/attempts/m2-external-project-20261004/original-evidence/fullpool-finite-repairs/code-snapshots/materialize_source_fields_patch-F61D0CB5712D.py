from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


JOB = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
ROOT_CANDIDATE = REPO / "build/cli-construction/root-m2-combined-20261004-l"
SOURCES_PATH = ROOT_CANDIDATE / "research/sources.tsv"
VALIDATION_PATH = ROOT_CANDIDATE / "validation.json"
DISPOSITIONS_PATH = ROOT_CANDIDATE / "nomenclature/input-dispositions.json"
ORIGINS_PATH = ROOT_CANDIDATE / "nomenclature/chinese-origins.tsv"
PIPELINE_PATH = REPO / "scripts/novel_pipeline.py"
PIPELINE_SHA256 = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"

FIELD_INDEX = {"tier": 1, "source_kind": 3, "authority_level": 4}
CONTRACT_FIELDS = ["tier", "source_kind", "authority_level"]

# These are the 18 non-dictionary rows reported by validation.json.  The
# precise carrier and qualification remain in the unchanged title, owner,
# locator, allowed_use, and notes fields.
KIND_REPAIRS = {
    "SRC-M2-L499B-011": "scripture-edition",
    "SRC-M2-L499B-015": "institutional-reference",
    "SRC-M2-L499B-023": "scripture-edition",
    "SRC-M2-L499B-028": "classical-text",
    "SRC-M2-L499B-029": "institutional-reference",
    "SRC-M2-L499B-030": "institutional-reference",
    "SRC-M2-L499B-032": "institutional-reference",
    "SRC-M2-L499B-034": "institutional-reference",
    "SRC-M2-L499B-035": "institutional-reference",
    "SRC-M2-L499B-041": "dictionary",
    "SRC-M2-L499B-060": "institutional-reference",
    "SRC-M2-L499B-065": "classical-text",
    "SRC-M2-L499B-090": "classical-text",
    "SRC-M2-L499B-093": "classical-text",
    "SRC-M2-L499B-095": "classical-text",
    "SRC-M2-F198-0006": "institutional-reference",
    "SRC-M2-F198-0008": "institutional-reference",
    "SRC-M2-L115-003": "institutional-reference",
}
TIER_REPAIRS = {
    # NTU-hosted, reflowed CBETA e-book: retain institutional authority and
    # encode its qualified reference-carrier status without promoting it to
    # primary authority or calling it a facsimile.
    "SRC-M2-L115-003": "authoritative-reference",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def row_content(raw: bytes) -> bytes:
    return raw.rstrip(b"\r\n")


def read_tsv_bytes(path: Path) -> tuple[bytes, list[bytes], list[str]]:
    data = path.read_bytes()
    raw_lines = data.splitlines(keepends=True)
    first = row_content(raw_lines[0]).decode("utf-8-sig")
    header = first.split("\t")
    return data, raw_lines, header


def source_key(notes: str) -> str | None:
    match = re.search(
        r"(?:原图键=|source_key=|来源键[：=])([^;；\n]+)", notes
    )
    return match.group(1).strip() if match else None


def main() -> None:
    if sha256(PIPELINE_PATH.read_bytes()) != PIPELINE_SHA256:
        raise SystemExit("frozen pipeline SHA does not match the declared lock")

    validation_bytes = VALIDATION_PATH.read_bytes()
    validation = json.loads(validation_bytes.decode("utf-8"))
    errors = validation.get("errors", [])
    source_error_entries = [
        error for error in errors if "data/research/sources.tsv:" in error
    ]
    line_numbers = sorted(
        {
            int(match.group(1))
            for error in source_error_entries
            if (match := re.search(r"data/research/sources\.tsv:(\d+):", error))
        }
    )
    if len(line_numbers) != 91 or len(source_error_entries) != 106:
        raise SystemExit(
            f"unexpected locked source error scope: {len(line_numbers)} rows, "
            f"{len(source_error_entries)} errors"
        )

    source_bytes, raw_lines, header = read_tsv_bytes(SOURCES_PATH)
    if header != [
        "source_id",
        "tier",
        "language",
        "source_kind",
        "authority_level",
        "title",
        "publisher_or_owner",
        "locator",
        "accessed_at",
        "allowed_use",
        "notes",
    ]:
        raise SystemExit("source registry header differs from the frozen contract")
    if len(raw_lines) - 1 != 840:
        raise SystemExit("source registry row count differs from the locked candidate")

    rows_by_line: dict[int, dict[str, str]] = {}
    line_by_source: dict[str, int] = {}
    for line_number, raw in enumerate(raw_lines[1:], start=2):
        values = row_content(raw).decode("utf-8").split("\t")
        if len(values) != len(header):
            raise SystemExit(f"malformed source row at line {line_number}")
        row = dict(zip(header, values, strict=True))
        rows_by_line[line_number] = row
        line_by_source[row["source_id"]] = line_number

    target_ids = {rows_by_line[line]["source_id"] for line in line_numbers}
    moe_dictionary_ids = {
        rows_by_line[line]["source_id"]
        for line in line_numbers
        if rows_by_line[line]["tier"] == "institutional-terminology"
        and rows_by_line[line]["source_kind"] == "dictionary"
        and rows_by_line[line]["authority_level"] == "institutional"
        and "教育部"
        in (
            rows_by_line[line]["title"]
            + rows_by_line[line]["publisher_or_owner"]
        )
    }
    if len(moe_dictionary_ids) != 73:
        raise SystemExit(
            f"expected 73 existing education-ministry dictionary rows, "
            f"found {len(moe_dictionary_ids)}"
        )
    if set(KIND_REPAIRS) != target_ids - moe_dictionary_ids:
        missing = sorted((target_ids - moe_dictionary_ids) - set(KIND_REPAIRS))
        extra = sorted(set(KIND_REPAIRS) - (target_ids - moe_dictionary_ids))
        raise SystemExit(f"non-dictionary scope mismatch; missing={missing}, extra={extra}")

    dispositions_doc = json.loads(DISPOSITIONS_PATH.read_text(encoding="utf-8"))
    dispositions = dispositions_doc["dispositions"]
    groups_by_claim: dict[str, list[dict[str, Any]]] = {}
    for group in dispositions:
        for claim_id in group.get("required_claim_ids", []):
            groups_by_claim.setdefault(claim_id, []).append(group)
    required_claim_ids = set(groups_by_claim)

    # Scan only claim_id, item_id, and source_id as deterministic linkage keys;
    # claim prose and unselected historical rows are not loaded into this P.
    with ORIGINS_PATH.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        origin_header = next(reader)
        indices = {name: origin_header.index(name) for name in ("claim_id", "item_id", "source_id")}
        claims_by_source: dict[str, list[dict[str, str]]] = {}
        for values in reader:
            if len(values) != len(origin_header):
                continue
            claim_id = values[indices["claim_id"]]
            source_id = values[indices["source_id"]]
            if source_id in target_ids and claim_id in required_claim_ids:
                claims_by_source.setdefault(source_id, []).append(
                    {"claim_id": claim_id, "item_id": values[indices["item_id"]]}
                )

    member_external_by_source: dict[str, list[dict[str, Any]]] = {}
    for group in dispositions:
        chain = group.get("inherited_chain", {})
        for member_index, member in enumerate(chain.get("members", [])):
            for external_index, external in enumerate(member.get("external_claims", [])):
                source_id = external.get("source_id")
                if source_id not in target_ids:
                    continue
                notes = external.get("notes", "")
                member_external_by_source.setdefault(source_id, []).append(
                    {
                        "group_id": group.get("group_id", ""),
                        "member_index": member_index,
                        "external_claim_index": external_index,
                        "claim_type": external.get("claim_type", ""),
                        "lineage": external.get("lineage", ""),
                        "scope": (
                            "TP-only inherited support; not a current required_claim_id"
                            if "TP-only" in notes
                            else "inherited member external_claim"
                        ),
                    }
                )

    modified_lines = list(raw_lines)
    changes: list[dict[str, Any]] = []
    for line_number in line_numbers:
        original_row = rows_by_line[line_number]
        source_id = original_row["source_id"]
        new_row = dict(original_row)
        if source_id in moe_dictionary_ids:
            new_row["tier"] = "authoritative-reference"
            reason_code = "education_dictionary_uses_authoritative_reference_tier"
        else:
            new_row["source_kind"] = KIND_REPAIRS[source_id]
            reason_code = "map_precise_carrier_to_existing_broad_source_kind"
            if source_id in TIER_REPAIRS:
                new_row["tier"] = TIER_REPAIRS[source_id]
                reason_code = "institutional_host_and_reflowed_text_remain_reference_tier"

        raw = raw_lines[line_number - 1]
        content = row_content(raw)
        ending = raw[len(content) :]
        byte_fields = content.split(b"\t")
        for field_name in CONTRACT_FIELDS:
            if original_row[field_name] != new_row[field_name]:
                byte_fields[FIELD_INDEX[field_name]] = new_row[field_name].encode("utf-8")
        updated_content = b"\t".join(byte_fields)
        modified_lines[line_number - 1] = updated_content + ending

        selected = sorted(
            claims_by_source.get(source_id, []),
            key=lambda claim: (claim["claim_id"], claim["item_id"]),
        )
        selected_claims = []
        group_ids: set[str] = set()
        evidence_locks: dict[tuple[str, str], None] = {}
        for claim in selected:
            claim_group_ids = sorted(
                group.get("group_id", "")
                for group in groups_by_claim.get(claim["claim_id"], [])
            )
            group_ids.update(claim_group_ids)
            for group in groups_by_claim.get(claim["claim_id"], []):
                for evidence in group.get("evidence", []):
                    path = evidence.get("path", "")
                    if path.endswith((".counter-review.md", ".adjudication.md")):
                        evidence_locks[(path, evidence.get("sha256", ""))] = None
            selected_claims.append(
                {
                    "claim_id": claim["claim_id"],
                    "item_id": claim["item_id"],
                    "disposition_group_ids": claim_group_ids,
                }
            )

        changed_fields = {
            name for name in CONTRACT_FIELDS if original_row[name] != new_row[name]
        }
        if not changed_fields or not changed_fields <= {"tier", "source_kind"}:
            raise SystemExit(f"unexpected field change plan for {source_id}")
        changes.append(
            {
                "line": line_number,
                "source_id": source_id,
                "source_key": source_key(original_row["notes"]),
                "before_row_sha256": sha256(content),
                "after_row_sha256": sha256(updated_content),
                "before_fields": {name: original_row[name] for name in CONTRACT_FIELDS},
                "after_fields": {name: new_row[name] for name in CONTRACT_FIELDS},
                "changed_fields": sorted(changed_fields),
                "reason_code": reason_code,
                "selected_required_claims": selected_claims,
                "current_disposition_group_ids": sorted(group_ids),
                "member_external_claims": member_external_by_source.get(source_id, []),
                "source_qualification_evidence": [
                    {"path": path, "sha256": digest}
                    for path, digest in sorted(evidence_locks)
                ],
            }
        )

    candidate_bytes = b"".join(modified_lines)
    candidate_path = JOB / "sources.candidate.tsv"
    candidate_path.write_bytes(candidate_bytes)
    candidate_sha256 = sha256(candidate_bytes)

    # Run the frozen project validator in memory against the complete source
    # candidate and the already locked candidate tables.  No formal files are
    # written or promoted by validate_nomenclature.
    sys.path.insert(0, str(REPO))
    import scripts.novel_pipeline as pipeline

    _, _, _, _, corpus, critical_sha256 = pipeline._current_corpus_for_assembly()
    report = pipeline.validate_nomenclature(
        corpus,
        critical_sha256,
        nomenclature_dir=ROOT_CANDIDATE / "nomenclature",
        manifest_path=ROOT_CANDIDATE / "nomenclature/manifest.json",
        research_sources_path=candidate_path,
        receipt_path=ROOT_CANDIDATE / "governance/task-receipts.tsv",
        coverage_path=REPO / "data/nomenclature/0-inventory-coverage.tsv",
        _chinese_only=True,
    )
    remaining_source_errors = [
        error for error in report.get("errors", []) if "sources.tsv:" in error
    ]
    if remaining_source_errors:
        raise SystemExit(
            "frozen source contract still reports candidate source errors: "
            + " | ".join(remaining_source_errors[:12])
        )

    patch = {
        "schema_version": "source-fields-patch-v1",
        "status": "proposed_unaccepted",
        "created_on": "2026-10-04",
        "input_candidate_root": str(ROOT_CANDIDATE),
        "input_sources_path": str(SOURCES_PATH),
        "input_sources_sha256": sha256(source_bytes),
        "input_validation_path": str(VALIDATION_PATH),
        "input_validation_sha256": sha256(validation_bytes),
        "input_validation_total_error_count": len(errors),
        "input_dispositions_path": str(DISPOSITIONS_PATH),
        "input_dispositions_sha256": sha256(DISPOSITIONS_PATH.read_bytes()),
        "input_chinese_origins_path": str(ORIGINS_PATH),
        "input_chinese_origins_sha256": sha256(ORIGINS_PATH.read_bytes()),
        "pipeline_path": str(PIPELINE_PATH),
        "pipeline_sha256": PIPELINE_SHA256,
        "candidate_sources_path": str(candidate_path),
        "candidate_sources_sha256": candidate_sha256,
        "source_validation_before": {
            "error_rows": len(line_numbers),
            "error_entries": len(source_error_entries),
            "line_numbers": line_numbers,
        },
        "source_validation_after": {
            "error_entries": 0,
            "validated_by": "scripts.novel_pipeline.validate_nomenclature",
            "overall_candidate_valid": bool(report.get("valid")),
            "overall_error_count": len(report.get("errors", [])),
            "non_source_errors_reported_in_full_validator": len(
                [error for error in report.get("errors", []) if "sources.tsv:" not in error]
            ),
        },
        "change_summary": {
            "education_ministry_dictionary_rows": len(moe_dictionary_ids),
            "other_invalid_source_rows": len(KIND_REPAIRS),
            "rows_with_current_required_claims": sum(
                bool(claims_by_source.get(source_id)) for source_id in target_ids
            ),
            "rows_with_member_external_claims": sum(
                bool(member_external_by_source.get(source_id)) for source_id in target_ids
            ),
            "fields_changed": sorted(
                {field for change in changes for field in change["changed_fields"]}
            ),
            "non_contract_source_fields_changed": [],
            "unresolved_schema_conflicts": [],
        },
        "changes": changes,
    }
    output_path = JOB / "source-fields.patch.json"
    output_path.write_text(
        json.dumps(patch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(
        json.dumps(
            {
                "patch": str(output_path),
                "candidate_sources": str(candidate_path),
                "rows": len(changes),
                "source_errors_before": len(source_error_entries),
                "source_errors_after": len(remaining_source_errors),
                "candidate_sha256": candidate_sha256,
                "overall_candidate_valid": bool(report.get("valid")),
                "overall_errors_remaining": len(report.get("errors", [])),
                "member_external_claim_rows": [
                    change["source_id"]
                    for change in changes
                    if change["member_external_claims"]
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
